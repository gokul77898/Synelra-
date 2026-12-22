"""Original Python simulator replication, no native controller calls during training."""
from copy import deepcopy
from experiments.lockin import *
from syntrum.lockin import Persistence
from experiments.discovery_tasks import design,BLANK
from experiments.continual import response
import pickle,zlib

def frozen_hash(b):
    # Existing diagnosis allowlist, plus reset-only quantities and the three new
    # activity variables. Fail closed if a learned attribute is introduced.
    from syntrum.diagnosis import TRANSIENT
    excluded=TRANSIENT|{'last_ports','deficit','surprise','outcome_trace','history_tag',
                        'bank_tag','last_receptor','fatigue','pending'}
    assert not b.training
    return hashlib.sha256(pickle.dumps({k:v for k,v in vars(b).items() if k not in excluded},5)).hexdigest()

def play(b,w,rule):
    b.reset_episode()
    log=np.empty((24,3),'u1')
    for i in range(24):
        obs=w.obs()
        a=b.fire(obs)
        pos=7*w.pos[0]+w.pos[1]
        _,r,_=w.step(RULES[rule][a])
        # Reconstruct the packed tile from pre-step sensory input.
        tile=obs[RULES[rule][a]]
        log[i]=sum(x*3**k for k,x in enumerate(obs)),a+4*tile+16*(r>0),pos
        b.reinforce(r)
    return log

def test(b,seed,k):
    q=deepcopy(b);q.training=False
    q.noise=np.random.default_rng([seed,11115])
    h=frozen_hash(q)
    log=np.stack([play(q,world(seed,11111,i,True),k) for i in range(12)])
    assert h==frozen_hash(q)
    return log

def delay(b,seed):
    cues,labels=design(seed)
    rng=np.random.default_rng([seed,900])
    logs=[];probes=[];parents=[]
    for k in (0,1):
        for _ in range(240):
            s=int(rng.integers(4));gap=int(rng.choice([3,5,6]))
            a=response(b,cues[k],s,gap)
            reward=int(a==labels[k,s])
            logs.append((k,s,gap,a,reward,*b.probabilities))
            b.sense(BLANK,2);b.trace*=.75**2
            b.reinforce(reward)
        parents.append(deepcopy(b))
        for j in (0,1):
            q=deepcopy(b);q.training=False
            q.noise=np.random.default_rng([seed,901,j])
            h=frozen_hash(q)
            trial=[]
            for i in range(64):
                s=i%4;gap=4 if i<32 else 7
                a=response(q,cues[j],s,gap)
                trial.append((s,gap,a,int(a==labels[j,s]),*q.probabilities))
            assert h==frozen_hash(q)
            probes.append(trial)
    return np.array(logs),np.array(probes),parents

def reference(job):
    seed,name,phase,blocks=job
    tic=time.process_time()
    ctor=Retrieval if name=='base' else Persistence
    b=ctor(seed)
    raw={};m={}
    for stage in range(blocks):
        k=stage%2
        l=np.stack([play(b,world(seed,0,i,False),k) for i in range(240*stage,240*(stage+1))])
        raw[stage]=deepcopy(b),l
        m[f'w{stage}']=(unpack(l[:20])[1]==1).mean()
        for j in (0,1):
            y=test(b,seed,j);raw[stage,j]=y
            m[f'r{stage}{j}']=score(y).mean()
    raw['delay']=delay(ctor(seed),seed)
    m['delay']=raw['delay'][1][2,:,3].mean()
    m['delay_acq']=raw['delay'][1][0,:,3].mean()
    m['delay_new']=raw['delay'][1][3,:,3].mean()
    m['cpu']=time.process_time()-tic
    m['rss']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    p=ROOT/phase/f'{seed}-{name}'
    data=zlib.compress(pickle.dumps(raw,protocol=5),2)
    with p.with_suffix('.pklz').open('xb') as f:f.write(data)
    m['sha']=hashlib.sha256(data).hexdigest()
    with p.with_suffix('.json').open('x') as f:json.dump(m,f)
    return seed,name,m
