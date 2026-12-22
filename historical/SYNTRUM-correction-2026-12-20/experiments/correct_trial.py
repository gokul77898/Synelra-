"""Single-contact causal study. The controller never sees the examiner's probes."""
import argparse, csv, io, json, pickle, resource, time, zlib, sys
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import numpy as np
from experiments.diagnosis_world import SEQUENCE, RULES, world
from experiments.diagnosis_trial import write, EVENT, fingerprint
from experiments.correct_kernel import evaluate, build
from experiments.correct_lock import lock
from syntrum.motor import make
from syntrum.diagnosis import guard

ROOT=Path('experiments/correction')
SEEDS={'dev':range(171000,171003),'fit':range(172000,172100),'test':range(173000,173100)}
ARMS=('importance','ewc')
HORIZONS=(10,50,100)
DOSE=(0.,.5,1.)
BLOCKS=8
REPS=16

class Local:
    """Read-only instrumentation. No references to rules, rewards in the future or probes."""
    def __init__(self,b):
        self.previous=np.zeros_like(b.bank)
        self.mean=np.zeros(12)
        self.change=np.zeros(12)
        self.coincidence=np.zeros_like(b.weight)
        self.second=np.zeros_like(b.bank)

    def observe(self,b,change):
        self.previous=change
        self.change=.95*self.change+.05*abs(b.pre-self.mean)
        self.mean=.95*self.mean+.05*b.pre
        self.coincidence=.95*self.coincidence+.05*np.outer(b.pre,b.motor)
        self.second=.995*self.second+.005*np.minimum(1,16*(b.routing[:,None,None]*b.trace)**2)

    def fields(self,b,index,step,reward):
        k,i,j=index
        delta=reward-b.predicted_reward
        old=b.bank_tag[index]
        c=b.routing[k]
        tag=.6*old+c*b.trace[i,j]
        return dict(x_delta=delta,x_absdelta=abs(delta),x_errfast=b.fast_error,x_errslow=b.slow_error,
                    x_importance=self.second[index],x_tag=tag,x_oldtag=old,
                    x_correlation=self.coincidence[i,j],x_pre=b.pre[i],x_post=b.motor[j],
                    x_probability=b.probabilities[j],x_fastreward=b.fast_reward,x_slowreward=b.slow_reward,
                    x_route=c,x_previous=self.previous[index],x_alignment=self.previous[index]*step,
                    x_stability=self.change[i],x_weight=b.bank[index],x_step=step,x_size=abs(step))

def sample(seed,arm):
    """Original live training. Capture pre-update state only at prospectively sampled times."""
    b=make(seed,arm)
    local=Local(b)
    tape=np.random.default_rng([seed,9091])
    training=[]; events=[]; starts=[]
    for stage,k in enumerate(SEQUENCE):
        ne=24 if stage==0 else 16
        log=np.empty((ne,24),dtype=EVENT)
        # Two disjoint half-stages, order randomized. No looking ahead for a large step.
        half=int(tape.integers(2))
        fixed=half*192+int(tape.integers(192))
        start=(1-half)*192+int(tape.integers(96))
        end=(2-half)*192-1
        found=False
        for ep in range(ne):
            w=world(seed,stage,ep,False)
            starts.append(fingerprint(w))
            b.reset_episode()
            for t in range(24):
                n=ep*24+t
                x,pos=w.obs(),w.pos
                a=b.fire(x); move=RULES[k][a]
                y,r,_=w.step(move)
                log[ep,t]=(x,pos,a,move,y,r,b.pre,b.routing,b.motor_potential,b.latencies,
                           b.predicted_reward,b.probabilities)
                surprise=bool(stage and not found and start<=n<=end and
                              (abs(r-b.predicted_reward)>=.35 or n==end))
                picked=stage and (n==fixed or surprise)
                if picked:
                    pre=deepcopy(b)
                    if surprise: found=True
                old=b.bank.copy()
                b.reinforce(r)
                change=b.bank-old
                if picked:
                    # At a uniform decision, sample proportional to absolute realized displacement.
                    mag=np.abs(change).ravel()
                    if mag.sum()==0.:
                        idx=np.flatnonzero(np.broadcast_to(b.contacts,b.bank.shape).ravel())[0]
                    elif surprise:
                        idx=mag.argmax()
                    else:
                        idx=np.random.default_rng([seed,9094,stage]).choice(len(mag),p=mag/mag.sum())
                    index=tuple(map(int,np.unravel_index(idx,b.bank.shape)))
                    if arm=='importance':
                        np.testing.assert_allclose(local.second,pre.protect_evidence,atol=1.e-14)
                    events.append(dict(event=2*(stage-1)+int(surprise),stage=stage,ep=ep,t=t,
                        sample='surprise' if surprise else 'uniform',index=index,
                        pre=pre,world_after=deepcopy(w),features=local.fields(pre,index,change[index],r),
                        reward=r,parent_after=guard(b),local=deepcopy(local)))
                local.observe(b,change)
        training.append(log)
    assert sorted(e['event'] for e in events)==list(range(10))
    return dict(arm=arm,seed=seed,training=training,starts=starts,
                events=sorted(events,key=lambda e:e['event']),terminal=b)

def branches(e):
    """Hold all other realized changes, including predictive learning, exactly constant."""
    pre=e['pre']; index=e['index']
    before=guard(pre)
    result=[]
    for dose in DOSE:
        b=deepcopy(pre)
        b.reinforce(e['reward'])
        if guard(b)!=e['parent_after']: raise ValueError('proposal did not replay')
        if dose!=1.:
            b.bank[index]=pre.bank[index]+dose*(b.bank[index]-pre.bank[index])
        b.weight[:]=np.einsum('k,kij->ij',b.routing,b.bank)
        b.training=False
        for arr in vars(b).values():
            if isinstance(arr,np.ndarray): arr.flags.writeable=False
        result.append(b)
    if before!=guard(pre): raise ValueError('source changed')
    for b in result[:-1]:
        expected=result[-1].bank.copy()
        expected[index]=b.bank[index]
        np.testing.assert_array_equal(expected,b.bank)
        assert not np.shares_memory(b.bank,result[-1].bank)
    return result

def tapes(seed,event,block):
    group=9400+event*BLOCKS+block
    rng=np.random.default_rng([seed,group,80])
    return ([world(seed,group,j,True) for j in range(5)],
            rng.standard_exponential((REPS,100,4)),rng.integers(17,size=(REPS,100),dtype=np.uint8))

def rules(e):
    s=e['stage']; k=SEQUENCE[s]
    return [k]+sorted(set(SEQUENCE[:s])-{k})

def rollout(seed,e):
    """Same seeded sensory environments, exponential clocks and resource draws per branch."""
    copies=branches(e); keys=rules(e)
    before=[guard(b) for b in copies]
    trace=np.empty((len(keys),3,BLOCKS,REPS,100,2),dtype='u1')
    layouts=[]
    for block in range(BLOCKS):
        worlds,clocks,ranks=tapes(seed,e['event'],block)
        layouts.extend(map(fingerprint,worlds))
        for ki,k in enumerate(keys):
            for d,b in enumerate(copies):
                trace[ki,d,block]=evaluate(b,worlds,clocks,ranks,RULES[k])
    if before!=[guard(b) for b in copies]: raise ValueError('frozen protection violation')
    # XOR reversible compression against the no-update branch. No trace is discarded.
    trace[:,1:]^=trace[:,:1]
    e.update(trace=trace,layouts=layouts,checks=before)

def unpack(e):
    tr=e['trace'].copy()
    tr[:,1:]^=tr[:,:1]
    return tr

def label(a,b):
    return 5 if a==0 or b==0 else 1+2*int(a<0)+int(b<0)

def metrics(seed,arm,e):
    tr=unpack(e)
    raw=tr[...,1]
    # Count in fifths to avoid floating sign errors at exact ties. Move costs cancel.
    value=5*((raw>>3).astype(np.int16))-((raw>>2)&1).astype(np.int16)
    ids=rules(e)
    for h in HORIZONS:
        score=value[...,:h].sum(-1)
        avg=score.mean((2,3))/5-.03*h
        full=score[:,2]-score[:,0]
        half=score[:,1]-score[:,0]
        c=full[0].mean()/5; p=full[1:].mean()/5
        alt=label(c,p)
        halves=[label(z[0].mean(),z[1:].mean()) for z in np.split(full,2,axis=1)]
        row=dict(seed=seed,arm=arm,event=e['event'],sample=e['sample'],horizon=h,
            current=c,previous=p,label=alt,strict_label=alt if halves==[alt,alt] else 5,
            **e['features'],stage=e['stage'],episode=e['ep'],decision=e['t'],
            bank=e['index'][0],sensor=e['index'][1],motor=e['index'][2],
            half_current=half[0].mean()/5,half_previous=half[1:].mean()/5,
            half_label=label(half[0].mean(),half[1:].mean()),split1=halves[0],split2=halves[1],
            changed_current=(full[0]!=0).mean(),changed_previous=(full[1:]!=0).mean())
        for j,d in enumerate(('off','half','full')):
            row[d+'_now']=avg[0,j]; row[d+'_old']=avg[1:,j].mean()
        for k in range(3):
            row['effect_'+'ABC'[k]]=full[ids.index(k)].mean()/5 if k in ids else ''
        yield row

def run(job):
    phase,seed,arm=job
    path=ROOT/phase/arm/f'{seed}.pklz'
    path.parent.mkdir(exist_ok=True,parents=True)
    start=time.monotonic(); cpu=time.process_time()
    d=sample(seed,arm)
    train=time.process_time()-cpu
    for e in d['events']: rollout(seed,e)
    records=[row for e in d['events'] for row in metrics(seed,arm,e)]
    payload=zlib.compress(pickle.dumps(d,protocol=5),2)
    write(path,payload)
    info=dict(sha256=sha256(payload).hexdigest(),size=len(payload),cpu=time.process_time()-cpu,
              elapsed=time.monotonic()-start,train_cpu=train,seed=seed,arm=arm,
              rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(path.with_suffix('.json'),json.dumps(info,indent=1).encode())
    return info,records

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=SEEDS)
    parser.add_argument('--workers',type=int,default=5)
    args=parser.parse_args()
    if args.phase!='dev': lock('causal')
    if args.phase=='test':
        lock('prediction')
        if not (ROOT/'fit/prediction/lock.json').is_file(): raise ValueError('fit first')
    build()
    start=time.monotonic(); rows=[]
    jobs=[(args.phase,s,a) for s in SEEDS[args.phase] for a in ARMS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,(info,records) in enumerate(pool.map(run,jobs),1):
            rows.extend(records)
            print(i,info['seed'],info['arm'],info['size'],round(info['cpu'],3),round(time.monotonic()-start,2),flush=True)
    f=io.StringIO()
    out=csv.DictWriter(f,list(rows[0]))
    out.writeheader(); out.writerows(rows)
    write(ROOT/args.phase/'events.csv',f.getvalue().encode())
    if args.phase!='dev': lock('causal')
if __name__=='__main__': main()
