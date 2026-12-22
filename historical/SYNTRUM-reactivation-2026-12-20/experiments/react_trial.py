"""Memory reactivation trial. Only this examiner handles the outdoor rule and labels."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextvars import ContextVar
from copy import deepcopy
from pathlib import Path
import time,sys,resource,pickle,zlib,json
from hashlib import sha256
import numpy as np
from experiments import motor_trial as trial
from experiments.correct_validate import measure as endpoints, PROBES, RETURN
from experiments.diagnosis_trial import episode,probe,scores,layouts,fingerprint,write
from experiments.diagnosis_world import world,RULES,SEQUENCE
from experiments.diagnosis_delay import EVENT,_record
from experiments.discovery_tasks import BLANK,design,response
from syntrum.reactivation import Reactivation,MODES,OFFLINE,REPORT,drift
from syntrum.diagnosis import guard,check,frozen

ROOT=Path('experiments/reactivation')
SEEDS={'dev':range(181000,181003),'final':range(182000,182100)}
ARMS=('baseline','importance','ewc','si',*MODES)
GROUP,HELD=10100,4
listener=ContextVar('listener')

class Observed(Reactivation):
    """Store per-call audit data outside the controller, inaccessible to its decisions."""
    def reactivate(self,*args,**kwargs):
        cpu=time.process_time()
        super().reactivate(*args,**kwargs)
        listener.get().append((self.last_report[0].copy(),time.process_time()-cpu))

def capture(b):
    saved=deepcopy(b)
    saved.__class__=Reactivation
    return saved

def live(seed,arm):
    if arm not in MODES:
        parents,training=trial.train(seed,arm)
        return parents,training,np.empty(0,dtype=REPORT),0.
    log=[]
    token=listener.set(log)
    try:
        parents=[]; training=[]
        b=Observed(seed,arm)
        for i,k in enumerate(SEQUENCE):
            training.append(np.stack([episode(b,world(seed,i,j,False),RULES[k])[0]
                for j in range(24 if i==0 else 16)]))
            parents.append(capture(b))
    finally:
        listener.reset(token)
    return parents,training,np.array([x[0] for x in log],dtype=REPORT),sum(x[1] for x in log)

def delayed(seed,arm):
    if arm not in MODES: return trial.delayed(seed,arm)
    b=Observed(seed,arm)
    cues,labels=design(seed)
    rng=np.random.default_rng([seed,900])
    training=np.empty((2,160),dtype=EVENT)
    probes=np.empty((2,2,32),dtype=EVENT)
    checkpoints=[]; hashes=[]; log=[]
    token=listener.set(log)
    try:
        for k in range(2):
            for t in range(160):
                s=int(rng.integers(4))
                gap=int(rng.choice([3,5,6]))
                a=response(b,cues[k],s,gap)
                r=int(a==labels[k,s])
                _record(training[k],t,b,s,gap,a,r)
                b.sense(BLANK,2)
                b.trace*=.75**2
                b.reinforce(r)
            checkpoints.append(capture(b))
            row=[]
            for j in range(2):
                q=frozen(trial.convert(b),'auto',[seed,902])
                q.outcome_trace=b.outcome_trace
                q.noise=np.random.default_rng([seed,901,j])
                h=guard(q)
                for t in range(32):
                    s,gap=t%4,4 if t<16 else 7
                    check(q,h)
                    a=response(q,cues[j],s,gap)
                    check(q,h)
                    _record(probes[k,j],t,q,s,gap,a,int(a==labels[j,s]))
                row.append(dict(before=h,after=guard(q),checks=64))
            hashes.append(row)
    finally:
        listener.reset(token)
    return dict(training=training,probes=probes,checkpoints=checkpoints,hashes=hashes,
                records=np.array([x[0] for x in log],dtype=REPORT))

def rest(seed,parents,worlds):
    """Five equal-work forks from identical learned states. No new training observations."""
    result={}
    for i,k in RETURN:
        source=parents[i]
        h=guard(source)
        memories=source.memory[:source.filled,1]
        initial=drift(memories,source.bank).mean()
        for mode in np.random.default_rng([seed,18111,i]).permutation(OFFLINE).tolist():
            b=deepcopy(source)
            records=np.empty(24,dtype=REPORT)
            tic=time.process_time()
            for j in range(24):
                b.reactivate(mode,recent_index=(b.steps+j)%24)
                records[j]=b.last_report[0]
            cpu=time.process_time()-tic
            assert guard(source)==h and b.steps==source.steps and b.training
            assert np.array_equal(b.memory,source.memory)
            kl=drift(memories,b.bank).mean()-initial
            entry=dict(parent=b,records=records,cpu=cpu,kl=float(kl),
                       l1=float(np.abs(b.bank-source.bank).sum()))
            for name,rule in [('old',k),('current',SEQUENCE[i])]:
                entry[name]=probe(seed,trial.convert(b),worlds,GROUP,rule,'auto',False)
            result[i,mode]=entry
    return result

def collect(seed,arm):
    tic=time.process_time()
    parents,training,records,replay_seconds=live(seed,arm)
    training_cpu=time.process_time()-tic
    worlds=layouts(seed,GROUP,HELD)
    probes={}
    for i,k,mode in PROBES:
        b=trial.source(parents,i,k,mode)
        probes[i,k,mode]=probe(seed,b,worlds,GROUP,k,'auto',False)
    d=dict(seed=seed,arm=arm,parents=parents,training=training,records=records,
           replay_seconds=replay_seconds,probes=probes,signatures=list(map(fingerprint,worlds)),
           delay=delayed(seed,arm),training_cpu=training_cpu)
    if arm=='none': d['offline']=rest(seed,parents,worlds)
    return d

def measure(d):
    m=endpoints(d)
    r=d['records']; b=d['parents'][-1]
    m.update(memory_bytes=sum(getattr(b,f).nbytes for f in
             ('memory','recent','last_event','last_report','cue','receptors')) if len(r) else 0,
             slots=len(r),writes=int((r['l1']>0).sum()),mean_l1=float(r['l1'].mean()) if len(r) else 0.,
             mean_kl_shift=float((r['newkl']-r['oldkl']).mean()) if len(r) else 0.,
             mean_change=float(r['change'].mean()) if len(r) else 0.,replay_seconds=d['replay_seconds'])
    if 'offline' in d:
        for mode in OFFLINE:
            z=[d['offline'][i,mode] for i,k in RETURN]
            for key in ('old','current','kl','cpu','l1'):
                m[f'offline_{mode}_{key}']=float(np.mean([scores(x[key]).mean() if key in
                   ('old','current') else x[key] for x in z]))
    return m

def run(job):
    seed,arm,phase=job
    p=ROOT/phase/arm/str(seed)
    p.parent.mkdir(parents=True,exist_ok=True)
    if any(p.with_suffix(ext).exists() for ext in ('.json','.pklz')): raise FileExistsError(p)
    cpu,wall=time.process_time(),time.monotonic()
    d=collect(seed,arm)
    result=measure(d)
    model_cpu=time.process_time()-cpu
    blob=zlib.compress(pickle.dumps(d,protocol=5),2)
    write(p.with_suffix('.pklz'),blob)
    result.update(seed=seed,arm=arm,training_cpu=d['training_cpu'],model_cpu=model_cpu,
        cpu=time.process_time()-cpu,elapsed=time.monotonic()-wall,size=len(blob),
        sha256=sha256(blob).hexdigest(),
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(p.with_suffix('.json'),json.dumps(result,allow_nan=False).encode())
    return seed,arm,round(result['cpu'],4),len(blob)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    p.add_argument('--workers',type=int,default=5)
    args=p.parse_args()
    if args.phase=='final':
        from experiments.react_lock import verify
        verify()
    jobs=[(seed,a,args.phase) for seed in SEEDS[args.phase]
        for a in np.random.default_rng([seed,18114]).permutation(ARMS).tolist()]
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,r in enumerate(pool.map(run,jobs),1):
            print(i,*r,round(time.monotonic()-start,2),flush=True)
