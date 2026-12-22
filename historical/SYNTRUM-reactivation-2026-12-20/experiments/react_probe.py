"""Examiner-only comparison of replayed motor distributions and held-out performance."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import pickle
import resource
import sys
import time
import zlib
import numpy as np

from experiments.correct_kernel import evaluate, build
from experiments.diagnosis_world import SEQUENCE, RULES, world
from experiments.diagnosis_trial import EVENT, fingerprint, write
from experiments.diagnosis_verify import exact, require
from experiments.motor_trial import train
from experiments.motor_verify import check_world, check_sensory, check_clocks
from syntrum.diagnosis import guard
from syntrum.motor import make

ROOT=Path('experiments/reactivation/probe')
SEEDS={'dev':range(181000,181003),'final':range(182000,182100)}
BLOCKS, N=8,16


def schedule(seed):
    """Two uniform times per post-first stage, one in each half."""
    rng=np.random.default_rng([seed,10399])
    return {(stage,192*half+int(rng.integers(192))):2*(stage-1)+half
            for stage in range(1,6) for half in (0,1)}


def rules(stage):
    now=SEQUENCE[stage]
    return [now]+sorted(set(SEQUENCE[:stage])-{now})


def doses(event):
    """Recompute the identical online step from each saved fork, changing only motor efficacies."""
    pre=event['before']
    original=guard(pre)
    copies=[]
    for retain in (False,True):
        b=deepcopy(pre)
        b.reinforce(event['reward'])
        require(guard(b)==event['after_sha'],'online proposal mismatch')
        if not retain:
            b.bank[:]=pre.bank
            b.weight[:]=np.einsum('k,kij->ij',b.routing,b.bank)
        b.training=False
        for a in vars(b).values():
            if isinstance(a,np.ndarray):
                a.flags.writeable=False
        copies.append(b)
    require(guard(pre)==original,'parent mutated')
    require(not np.shares_memory(copies[0].bank,copies[1].bank),'fork alias')
    for name in ('predictor','protect_evidence','models','model_loss','model_offset','drive','routing'):
        exact(getattr(copies[0],name),getattr(copies[1],name),'nonmotor learning differs')
    return copies


def reactivate(pre,bank):
    """Clamp the recorded firing and route. Replay through present transmitting contacts."""
    from syntrum.reactivation import response_probs
    _,_,pi=memory(pre)
    require(not np.any(pre.bias),'nonzero bias')
    policy=response_probs(pre.memory[:pre.filled,1],bank)
    discrepancy=(pi*(np.log(pi)-np.log(policy))).sum(1)
    require(len(pi)>0 and np.isfinite(discrepancy).all(),'no usable memory')
    return policy,discrepancy


def tape(seed,event,block):
    group=10300+event*BLOCKS+block
    rng=np.random.default_rng([seed,group,83])
    worlds=[world(seed,group,j,True) for j in range(5)]
    return worlds,rng.standard_exponential((N,100,4)),rng.integers(17,size=(N,100),dtype='u1')


def run_probe(seed,e):
    copies=doses(e)
    sha=[guard(b) for b in copies]
    # Memory precedes this update. No fresh outcome or post-update observation enters it.
    policy,kl=zip(*(reactivate(e['before'],b.bank) for b in copies))
    ids=rules(e['stage'])
    trace=np.empty((len(ids),2,BLOCKS,N,100,2),dtype='u1')
    starts=[]
    for i in range(BLOCKS):
        w,clocks,ranks=tape(seed,e['event'],i)
        starts.extend(map(fingerprint,w))
        for j,k in enumerate(ids):
            for dose,b in enumerate(copies):
                trace[j,dose,i]=evaluate(b,w,clocks,ranks,RULES[k])
    require(sha==[guard(b) for b in copies],'frozen update')
    trace[:,1]^=trace[:,0]  # lossless differential representation
    return dict(trace=trace,starts=starts,hashes=sha,policy=np.stack(policy),kl=np.stack(kl),
                banks=np.stack([b.bank for b in copies]))


def unpack(e):
    tr=e['trace'].copy()
    tr[:,1]^=tr[:,0]
    return tr


def outcome(seed,e):
    trace=unpack(e)
    cmd=trace[...,1]%4
    wall=(trace[...,1]>>2)&1
    paid=trace[...,1]>>3
    totals=5*paid.sum(-1,dtype='i4')-wall.sum(-1,dtype='i4')
    scores=totals.mean((2,3))/5.-3.
    effects=totals[:,1]-totals[:,0]
    changed=np.any(cmd[:,1]!=cmd[:,0],axis=-1)
    kl=e['kl']
    before,after=e['banks']
    info=dict(seed=seed,event=e['event'],stage=e['stage'],episode=e['ep'],step=e['t'],
              memory=kl.shape[1],kl_before=kl[0].mean(),kl_after=kl[1].mean(),
              kl_change=(kl[1]-kl[0]).mean(),norm_change=np.sum(after**2-before**2),
              step_norm=np.linalg.norm(after-before),distribution_tv=abs(e['policy'][1]-e['policy'][0]).sum(1).mean()/2,
              current_off=scores[0,0],current_full=scores[0,1],
              previous_off=scores[1:,0].mean(),previous_full=scores[1:,1].mean(),
              current=effects[0].mean()/5,previous=effects[1:].mean()/5,
              current_divergence=changed[0].mean(),previous_divergence=changed[1:].mean())
    delta=kl[1]-kl[0]
    info['kl_even']=delta[::2].mean()
    info['kl_odd']=delta[1::2].mean()
    keys=rules(e['stage'])
    info['last_previous']=effects[keys.index(SEQUENCE[e['stage']-1])].mean()/5
    for j,k in enumerate('ABC'):
        info['effect_'+k]=float(effects[keys.index(j)].mean()/5) if j in keys else ''
    return info


def verify_case(seed,d):
    starts=[]
    require(d['seed']==seed and len(d['events'])==10 and len(d['training'])==6,'history')
    replay=seed%25==0
    reference=make(seed,'importance')
    noise=reference.noise
    for s,k in enumerate(SEQUENCE):
        train_worlds=[world(seed,s,i,False) for i in range(24 if s==0 else 16)]
        starts.extend(map(fingerprint,train_worlds))
        check_world(d['training'][s],train_worlds,k,replay)
        check_clocks(d['training'][s],noise)
    history=np.concatenate(d['training'])
    check_sensory(history)
    if replay:
        parents,logs=train(seed,'importance')
        for a,b in zip(d['training'],logs,strict=True):
            exact(a,b,'historical training replay')
        exact(d['terminal'].bank,parents[-1].bank,'terminal motor regression')
    held=[]; rows=[]; decisions=0
    for j,e in enumerate(d['events']):
        pre=e['before']
        s=e['stage']; n=e['ep']*24+e['t']
        require(e['event']==j==schedule(seed)[s,n],'event time')
        require(pre.steps==576+384*(s-1)+n,'step index')
        exact(pre.contacts,reference.contacts,'support')
        require(pre.bank.shape==(2,12,4),'capacity')
        record=d['training'][s][e['ep'],e['t']]
        require(record['reward']==e['reward'] and record['action']==pre.motor.argmax(),'sample')
        exact(record['route'],pre.routing,'pathway')
        verify_memory(pre,history.reshape(-1))
        copies=doses(e)
        require(e['hashes']==list(map(guard,copies)),'frozen state hashes')
        for i,b in enumerate(copies):
            exact(e['banks'][i],b.bank,'motor checkpoint')
            p,k=reactivate(pre,b.bank)
            exact(e['policy'][i],p,'reactivation')
            exact(e['kl'][i],k,'divergence')
        tr=unpack(e)
        require(tr.shape==(len(rules(s)),2,BLOCKS,N,100,2),'trace')
        require(tr[...,0].max()<81 and tr[...,1].max()<16,'event code')
        for z,k in enumerate(rules(s)):
            action=tr[z,...,1]&3
            tile=(tr[z,...,0]//(3**np.asarray(RULES[k],dtype='u1'))[action])%3
            exact(tile==1,(tr[z,...,1]&4)>0,'collision')
            food=np.roll(tile==2,1,axis=-1)
            food[...,::24]=False
            exact(food,(tr[z,...,1]&8)>0,'payment')
        if replay:
            check=run_probe(seed,e)
            exact(check['trace'],e['trace'],'counterfactual replay')
            require(check['starts']==e['starts'],'starting layouts')
        decisions+=tr[...,0].size
        held.extend(e['starts'])
        rows.append(outcome(seed,e))
    return rows,starts,held,decisions


def run(job):
    phase,seed=job
    start=time.monotonic(); cpu=time.process_time()
    d=collect(seed)
    live_cpu=time.process_time()-cpu
    for e in d['events']:
        e.update(run_probe(seed,e))
    raw=zlib.compress(pickle.dumps(d,protocol=5),2)
    base=ROOT/phase/f'{seed}.pklz'
    write(base,raw)
    rows,train_layouts,held,decisions=verify_case(seed,pickle.loads(zlib.decompress(base.read_bytes())))
    info=dict(seed=seed,decisions=decisions,sha256=sha256(raw).hexdigest(),size=len(raw),
              live_cpu=live_cpu,total_cpu=time.process_time()-cpu,elapsed=time.monotonic()-start,
              peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    require(sha256(base.read_bytes()).hexdigest()==info['sha256'],'artifact digest')
    return info,rows,train_layouts,held


def ci(values):
    return np.quantile(values,[.025,.975]).tolist()


def analysis(rows):
    ids=np.array([r['seed'] for r in rows])
    seeds=np.unique(ids)
    n=len(seeds)
    exact(ids,np.repeat(seeds,10),'seed ordering')
    draws=np.random.default_rng(1828301).multinomial(n,np.full(n,1/n),size=20000)
    field=lambda k:np.array([r[k] for r in rows])
    desc={}; tests={}
    for name in ('kl_before','kl_after','kl_change','norm_change','step_norm','distribution_tv',
                 'current','previous','last_previous','current_divergence','previous_divergence'):
        vals=field(name).reshape(n,10).mean(1)
        desc[name]=dict(mean=float(vals.mean()),ci=ci(draws@vals/n))
    risk=np.sign(field('kl_change'))
    norm=np.sign(field('norm_change'))
    same=(np.sign(field('kl_even'))==np.sign(field('kl_odd'))).reshape(n,10).mean(1)
    desc['kl_split_agreement']=dict(mean=float(same.mean()),ci=ci(draws@same/n))
    for skill in ('previous','current'):
        effect=field(skill)
        groups=np.array([effect<0,effect>0])
        # Each class gets half the weight, clustering all ten observations by independent seed.
        counts=groups.reshape(2,n,10).sum(2).T
        valid=(counts>0).sum(0)
        result=dict(counts=counts.sum(0).tolist(),support=valid.tolist(),
                    ties=int((effect==0).sum()),predicted_harm=int((risk>0).sum()),tied_score=int((risk==0).sum()),
                    false_alarms=int(((risk>0)&(effect>0)).sum()),missed_harm=int(((risk<0)&(effect<0)).sum()))
        numer=np.vstack([counts.sum(0),draws@counts])
        estimates={}
        for key,alarm in (('memory',risk),('norm',norm)):
            credit=.5+.5*np.stack([alarm,-alarm])
            hits=(groups*credit).reshape(2,n,10).sum(2).T
            with np.errstate(invalid='ignore'):
                accuracy=(np.vstack([hits.sum(0),draws@hits])/numer).mean(1)
            estimates[key]=accuracy
            good=accuracy[np.isfinite(accuracy)]
            result[key]=dict(balanced_accuracy=float(accuracy[0]) if len(good) else None,
                             ci=ci(good[1:]) if len(good)>1 else None)
        for ref,values in (('chance',.5),('norm',estimates['norm'])):
            d=estimates['memory']-values
            support=bool(valid.min()>=20 and np.isfinite(d).all())
            p=(1+(np.abs(d[1:]-d[0])>=abs(d[0])-1.e-12).sum())/(len(draws)+1) if support else 1.
            tests[skill+'_'+ref]=dict(difference=float(d[0]) if np.isfinite(d[0]) else None,
                                      ci=ci(d[1:]) if support else None,p=float(p),eligible=support)
        desc[skill+'_sign']=result
    level=0.
    for j,t in enumerate(sorted(tests.values(),key=lambda z:z['p'])):
        level=max(level,min(1.,(len(tests)-j)*t['p']))
        t['holm']=level
        t['passed']=bool(t['eligible'] and t['ci'][0]>0 and level<.05)
    return dict(summary=desc,tests=tests,passed=all(tests['previous_'+q]['passed'] for q in ('chance','norm')))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    p.add_argument('--workers',type=int,default=5)
    opts=p.parse_args()
    path=ROOT/opts.phase
    path.mkdir(exist_ok=False,parents=True)
    tic=time.monotonic()
    build()
    jobs=[(opts.phase,s) for s in SEEDS[opts.phase]]
    stats=[]; rows=[]; training=[]; held=[]
    with ProcessPoolExecutor(max_workers=opts.workers) as pool:
        for cost,r,starts,layouts in pool.map(run,jobs):
            stats.append(cost); rows.extend(r); training.extend(starts); held.extend(layouts)
            print(cost['seed'],cost['size'],round(cost['total_cpu'],2),round(time.monotonic()-tic,2),flush=True)
    require(not (set(training)&set(held)),'training overlap')
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    write(path/'events.csv',f.getvalue().encode())
    result=analysis(rows)
    result.update(phase=opts.phase,seeds=list(SEEDS[opts.phase]),archives=stats,training_overlap=0,
                  held_draws=len(held),held_unique=len(set(held)),frozen_decisions=sum(r['decisions'] for r in stats),
                  full_replay_seeds=[s for s in SEEDS[opts.phase] if s%25==0],
                  worker_peak_mib=max(r['peak_mib'] for r in stats),
                  total_worker_cpu=sum(r['total_cpu'] for r in stats),wall=time.monotonic()-tic)
    write(path/'summary.json',json.dumps(result,allow_nan=False,indent=1).encode())
    print(result['tests'],result['passed'],flush=True)

def memory(b):
    """Only the stored decision itself, avoiding duplicated context frames."""
    records=b.memory[:b.filled,1]
    return records['pre'].astype(float),records['route'],records['prob']


def verify_memory(b,history):
    require(b.memory.shape==(192,2) and b.filled==192,'reservoir size')
    observed=b.memory[:b.filled,1]
    idx=observed['id'].astype(int)-1
    require(idx.min()>=0 and idx.max()<b.steps and len(np.unique(idx))==len(idx),'reservoir chronology')
    actual=history[idx]
    for field in ('pre','route','action','obs','reward','prediction'):
        exact(actual[field],observed[field].astype(actual[field].dtype),'unfaithful memory '+field)
    exact(actual['motor_p'],observed['prob'].astype('f4'),'unfaithful stored policy')


def collect(seed):
    from syntrum.reactivation import Reactivation
    b=Reactivation(seed,'none')
    training=[]; events=[]
    times=schedule(seed)
    for s,k in enumerate(SEQUENCE):
        episodes=24 if s==0 else 16
        log=np.empty((episodes,24),dtype=EVENT)
        for ep in range(episodes):
            w=world(seed,s,ep,False)
            b.reset_episode()
            for t in range(24):
                x,pos=w.obs(),w.pos
                a=b.fire(x)
                actual=RULES[k][a]
                y,r,_=w.step(actual)
                log[ep,t]=x,pos,a,actual,y,r,b.pre,b.routing,b.motor_potential,b.latencies,b.predicted_reward,b.probabilities
                time_index=(s,24*ep+t)
                if time_index in times:
                    before=deepcopy(b)
                b.reinforce(r)
                if time_index in times:
                    events.append(dict(event=times[time_index],stage=s,ep=ep,t=t,
                                       before=before,reward=r,after_sha=guard(b)))
        training.append(log)
    return dict(seed=seed,events=events,training=training,terminal=b)


if __name__=='__main__':
    main()
