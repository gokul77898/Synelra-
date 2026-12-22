"""Historical Python simulator, including the untouched controller and World.step."""
from experiments.general import *
from experiments.lockin_reference import delay,frozen_hash,Persistence
from syntrum.general import EpisodeLocal,NoEvidence,NoRecurrence
from copy import deepcopy
import pickle,zlib

def episode(b,seed,index,rule,held,expected=None):
    w=world(seed,22002 if held else 0,index,held)
    b.reset_episode()
    if expected:assert frozen_hash(b)==expected
    y=np.empty((24,3),dtype='u1')
    for j in range(24):
        obs=w.obs();pos=7*w.pos[0]+w.pos[1]
        a=b.fire(obs);move=int(rule[a])
        _,r,_=w.step(move)
        y[j]=sum(x*3**i for i,x in enumerate(obs)),a+4*obs[move]+16*(r>0),pos
        b.reinforce(r)
    if expected:assert frozen_hash(b)==expected
    return y

def replicate(seed):
    b=Persistence(seed);raw={};vals={}
    for i,rule in enumerate((A,B)):
        raw[f'train{i}']=np.stack([episode(b,seed,j,rule,False) for j in range(i*240,i*240+240)])
        raw[f'checkpoint{i}']=deepcopy(b)
    b.training=False;b.noise=np.random.default_rng([seed,22003])
    raw['before']=h=frozen_hash(b)
    for i,rule in enumerate((A,B)):
        l=np.stack([episode(b,seed,j,rule,True,h) for j in range(i*240,i*240+240)])
        raw[f'frozen{i}']=l
        vals['AB'[i]]=score(l).mean()
        vals['latency'+'AB'[i]]=latency(l)
    raw['after']=frozen_hash(b)
    assert h==raw['after']
    # Predetermined first 20 seeds cross-check the random three-rule breakdown.
    if seed%100<20:
        perms,durations=structure(seed);m=Persistence(seed);offset=0
        for i in range(3):
            stop=offset+int(durations[i])
            raw[f'multi_train{i}']=np.stack([episode(m,seed,j,perms[i],False) for j in range(offset,stop)])
            offset=stop
        raw['multi_state']=m
        for i in range(3):
            f=deepcopy(m);f.training=False;f.noise=np.random.default_rng([seed,22003])
            h=frozen_hash(f)
            l=np.stack([episode(f,seed,j,perms[i],True,h) for j in range(24)])
            raw[f'multi_test{i}']=l
            vals[f'k3_{i}']=score(l).mean()
    for name,net in [('base',Retrieval(seed)),('lock',Persistence(seed)),('local',EpisodeLocal(seed)),
                     ('off',Persistence(seed,False)),('noroute',NoEvidence(seed)),('norec',NoRecurrence(seed))]:
        training,z,parents=delay(net,seed)
        raw['delay_'+name]=training,z,parents
        for label,i in [('acquire',0),('retain',2),('new',3)]:
            vals[name+'_'+label]=z[i,:,3].mean()
    return raw,vals

def refjob(seed):
    tic=time.process_time()
    raw,vals=replicate(seed)
    p=ROOT/('reference' if seed in FINAL else 'refdev')/str(seed)
    with p.with_suffix('.pklz').open('xb') as f:f.write(zlib.compress(pickle.dumps(raw,5),3))
    d=dict(seed=seed,values=vals,before=raw['before'],after=raw['after'],seconds=time.process_time()-tic,
            sha=digest(p.with_suffix('.pklz')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['seconds']
