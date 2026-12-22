"""Independent implementation with original spiking receptors, episode resets and World.step."""
from experiments.reuse import *
from syntrum.reuse import Reuse
from syntrum.expansion import Expand
from experiments.lockin_reference import frozen_hash,delay,deepcopy,pickle,zlib

def simulate(b,seed,rule,start,n,test=False):
    if test:
        b=deepcopy(b);b.training=False;h=frozen_hash(b)
        b.noise=np.random.default_rng([seed,24003])
        b.noise.standard_exponential((start,24,4))
    out=np.empty((n,24,3),'u1')
    for ep in range(n):
        w=world(seed,24002 if test else 0,start+ep,test)
        b.reset_episode()
        for t in range(24):
            x=w.obs();pos=7*w.pos[0]+w.pos[1]
            a=b.fire(x);_,r,_=w.step(int(rule[a]))
            out[ep,t]=sum(c*3**i for i,c in enumerate(x)),a+4*x[rule[a]]+16*(r>0),pos
            b.reinforce(r)
        if test:assert frozen_hash(b)==h
    return out
def refjob(seed):
    tic=time.process_time()
    rs=order(seed)
    raw={};v={}
    for name,ctor in [('reuse',Reuse),('adaptive',Expand)]:
        b=ctor(seed)
        end=24 if name=='reuse' and seed%100<10 else 8 if name=='reuse' or seed%100<10 else 0
        for i in range(end):
            k=i+1
            raw[f'{name}_t{k}']=simulate(b,seed,rs[i],240*i,240)
            if k in (2,4,6,8,24):
                tag=f'{name}_{k}'
                raw[tag+'_state']=deepcopy(b)
                scores=[]
                for j in range(k):
                    log=simulate(b,seed,rs[j],0,24,True)
                    raw[tag+f'r{j}']=log
                    scores.append(score(log).mean())
                v[tag+'_mean']=float(np.mean(scores));v[tag+'_joint']=int(min(scores)>0)
        raw[name+'_delay']=delay(ctor(seed),seed)
        for key,index in [('old',2),('acq',0),('new',3)]:
            v[name+'_'+key]=float(raw[name+'_delay'][1][index,:,3].mean())
    p=OUT/('reference' if seed in FINAL else 'refdev')/str(seed)
    with p.with_suffix('.pklz').open('xb') as f:f.write(zlib.compress(pickle.dumps(raw,5),2))
    d=dict(seed=seed,values=v,sha=digest(p.with_suffix('.pklz')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,seconds=time.process_time()-tic)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f)
    return seed,d['seconds']
