"""Reference implementation in the original Python simulator."""
from experiments.expansion import *
from experiments.lockin_reference import Persistence,frozen_hash,delay,pickle,zlib,deepcopy
from syntrum.expansion import Expand

def play(b,seed,rule,start,n,test=False):
    if test:
        b=deepcopy(b);b.training=False;h=frozen_hash(b)
        b.noise=np.random.default_rng([seed,23003])
        b.noise.standard_exponential((start,24,4))
    out=np.empty((n,24,3),'u1')
    for ep in range(n):
        w=world(seed,23002 if test else 0,start+ep,test)
        b.reset_episode()
        for t in range(24):
            x=w.obs();pos=7*w.pos[0]+w.pos[1]
            a=b.fire(x);y,r,_=w.step(int(rule[a]))
            out[ep,t]=sum(c*3**i for i,c in enumerate(x)),a+4*x[rule[a]]+16*(r>0),pos
            b.reinforce(r)
        if test:assert frozen_hash(b)==h
    return out

def refjob(seed):
    tic=time.process_time()
    random,special=rules(seed)
    raw={};values={}
    for name,ctor in [('fixed2',Persistence),('fixed8',lambda s:Expand(s,8,False)),('adaptive',Expand)]:
        b=ctor(seed)
        for i in range(3):
            key=f'{name}_t{i+1}'
            raw[key]=play(b,seed,random[i],240*i,240)
            if i in [1,2]:
                raw[key+'_parent']=deepcopy(b)
                scores=[]
                for j in range(i+1):
                    log=play(b,seed,random[j],0,24,True)
                    raw[f'{name}_k{i+1}r{j}']=log
                    scores.append(score(log).mean())
                values[f'{name}_{i+1}mean']=np.mean(scores)
                values[f'{name}_{i+1}joint']=float(min(scores)>0)
        raw[name+'_delay']=delay(ctor(seed),seed)
        p=raw[name+'_delay'][1]
        for k,j in [('delay',2),('acq',0),('new',3)]:values[f'{name}_{k}']=p[j,:,3].mean()
    if seed%100<10:
        b=Expand(seed)
        for j,k in enumerate(SEQUENCE):raw[f'seq{j}']=play(b,seed,special[k],j*240,240)
        raw['end']=deepcopy(b)
        for j in range(5):
            raw[f'end{j}']=play(b,seed,special[j],0,24,True)
            values[f'end{j}']=score(raw[f'end{j}']).mean()
    p=ROOT/('reference' if seed in FINAL else 'refdev')/str(seed)
    with p.with_suffix('.pklz').open('xb') as f:f.write(zlib.compress(pickle.dumps(raw,5),2))
    d=dict(seed=seed,values=values,sha=digest(p.with_suffix('.pklz')),
           rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,seconds=time.process_time()-tic)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f)
    return seed,d['seconds']
