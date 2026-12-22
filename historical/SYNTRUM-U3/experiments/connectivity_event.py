"""Numerical and motor/environment equivalence plus isolated fixed-topology benchmarks."""
import argparse
import json
import resource
import time
import numpy as np
from syntrum.engine import Brain,Config
from syntrum.event_engine import EventBrain
from syntrum.world import World


def equivalence(seed):
    c=Config(n=128,degree=12,slots=16,budget=1.5,rewire_ticks=0)
    dense,sparse=Brain(c,seed),EventBrain(c,seed)
    same=dense.dst>=0
    w1,w2=World(seed),World(seed)
    rng=np.random.default_rng(seed)
    motor=np.random.default_rng(seed+1000).gumbel(size=(24,4))
    errors=[]
    for t in range(24):
        nr=[]
        for brain,w in ((dense,w1),(sparse,w2)):
            x=np.full(c.n,230.)
            x[np.arange(4)*3+w.obs()]=2800.
            counts=np.sum([brain.step(x) for _ in range(12)],axis=0)
            action=int(np.argmax(counts[-4:]+motor[t]))
            obs,r,_=w.step(action)
            brain.step(reward=r)
            nr.append((counts.tolist(),action,obs,r))
        assert nr[0]==nr[1]
        for name in ('v','w','ref','dend','queue','trace','rate'):
            np.testing.assert_allclose(getattr(dense,name),getattr(sparse,name),atol=2e-10,rtol=2e-11)
        np.testing.assert_allclose(dense.elig[same],sparse.tags,atol=2e-10,rtol=2e-11)
        np.testing.assert_allclose(dense.weight[same],sparse.strength,atol=2e-10,rtol=2e-11)
        errors.append(float(np.max(np.abs(dense.weight[same]-sparse.strength))))
    return dict(seed=seed,identical_steps=24,max_weight_error=max(errors))


def cost(backend,n,drive,seed):
    c=Config(n=n,degree=8,slots=16,rewire_ticks=0)
    setup=time.perf_counter()
    brain=(Brain if backend=='dense' else EventBrain)(c,seed)
    setup=time.perf_counter()-setup
    rng=np.random.default_rng(seed+5000)
    active=deliveries=pairs=0
    start=time.perf_counter()
    cpu=time.process_time()
    for t in range(1200):
        reward=.2 if t%64==0 else 0.
        spike=brain.step(rng.normal(drive,95,n),reward=reward)
        active+=int(spike.sum())
        if backend=='dense':
            deliveries+=int(spike.sum())*c.degree
            pairs+=c.n*c.slots*bool(spike.any() or reward)
    if backend=='event':
        deliveries,pairs=brain.deliveries,brain.pair_terms
    return dict(backend=backend,n=n,seed=seed,drive=drive,steps=1200,spikes=active,
                deliveries=deliveries,pair_evaluations=pairs,setup=setup,
                wall=time.perf_counter()-start,cpu=time.process_time()-cpu,
                rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cost',choices=['dense','event'])
    p.add_argument('--n',type=int)
    p.add_argument('--drive',type=int)
    p.add_argument('--seed',type=int)
    a=p.parse_args()
    if a.cost:
        print(json.dumps(cost(a.cost,a.n,a.drive,a.seed)))
    else:
        for seed in range(70,80):
            print(json.dumps(equivalence(seed)))
