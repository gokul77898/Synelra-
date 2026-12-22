"""Paired allocation experiments. A seed is the independent unit."""
import argparse
import copy
import json
import pickle
import resource
import time
from pathlib import Path
import numpy as np
from experiments.continual import response
from syntrum.connectivity import BUDGET, METHODS, PERIOD, ConnectivityController
from syntrum.world import World

CUES=np.array([(0,0),(0,2),(1,0),(1,2),(2,1)])
SKILL_STEPS=96
NAV_EPISODES=8
HORIZON=24
SEEDS={'development':(750,758),'final':(800,850)}


def obstacle_world(seed,held):
    world=World(seed)
    if held:
        world.grid[1:-1,1:-1]=0
        world.pos=world.empty()
        cells=[(i,j) for i in range(1,6) for j in range(1,6)
               if i!=world.pos[0] and j!=world.pos[1]]
        for i in world.rng.choice(len(cells),4,replace=False):
            world.grid[cells[i]]=1
        for _ in range(4):
            world.grid[world.empty()]=2
    return world


def skills(net,seed,log):
    rng=np.random.default_rng(seed)
    maps=np.array([rng.permutation(4) for _ in CUES])
    cues=CUES[rng.permutation(5)]
    evaluate_noise=np.random.default_rng(seed+890000).integers(2**32,size=5)
    metrics=[]
    for stage in range(-1,5):
        if stage>=0:
            for t in range(SKILL_STEPS):
                symbol=int(rng.integers(4))
                gap=int(rng.choice([3,5,6]))
                a=response(net,cues[stage],symbol,gap)
                reward=int(a==maps[stage,symbol])
                net.reinforce(reward)
                log.append([stage,stage,t,symbol,gap,a,reward,1])
        row=[]
        for skill in range(5):
            probe=copy.deepcopy(net)
            probe.outcome_trace=0.
            probe.noise=np.random.default_rng(evaluate_noise[skill])
            hits=[]
            for t in range(32):
                symbol=t%4
                gap=4 if t<16 else 7
                a=response(probe,cues[skill],symbol,gap)
                reward=int(a==maps[skill,symbol])
                log.append([stage,skill,t,symbol,gap,a,reward,0])
                hits.append(reward)
            row.append(float(np.mean(hits)))
        metrics.append(row)
    return metrics


def episode(net,env,shift,noise,training,held,stage,raw):
    w=obstacle_world(env,held)
    rng=np.random.default_rng(env+400000)
    net.reset_episode()
    score=0.
    for t in range(HORIZON):
        x=w.obs()
        a=net.fire(np.array(x))
        y,r,_=w.step((a+shift)%4)
        signal=r+noise*rng.choice([-1.,1.])
        if training:
            net.reinforce(signal)
        raw.append([stage,env,t,shift,*x,a,*y,r,signal,int(training)])
        score+=r
    return score


def navigation(net,seed,log):
    fresh=copy.deepcopy(net)
    def train(agent,stage,shift,noise,held=False):
        return [episode(agent,seed*100+stage*10+i,shift,noise,True,held,stage,log)
                for i in range(NAV_EPISODES)]
    def evaluate(agent,stage,shift,held):
        values=[]
        for k in range(6):
            env=1500000+seed*20+k
            probe=copy.deepcopy(agent)
            probe.noise=np.random.default_rng(env+500000)
            values.append(episode(probe,env,shift,0.,False,held,stage,log))
        return float(np.mean(values))
    train(net,0,0,0)
    acquired=evaluate(net,0,0,True)
    before=evaluate(net,0,1,True)
    train(net,1,1,0)
    after=evaluate(net,1,1,True)
    old=evaluate(net,1,0,True)
    clean=copy.deepcopy(net)
    train(net,2,1,.35)
    train(clean,2,1,0.)
    noisy=evaluate(net,2,1,True)
    clean_score=evaluate(clean,2,1,True)
    transfer=train(net,3,2,0,True)
    fresh_transfer=train(fresh,3,2,0,True)
    return dict(nav=acquired,recovery=after-before,old_nav=old,noise=noisy-clean_score,
                transfer=float(np.mean(transfer[:4])-np.mean(fresh_transfer[:4])))


def run(seed,method,out):
    path=out/method/str(seed)
    path.mkdir(parents=True)
    start=time.perf_counter()
    cpu=time.process_time()
    a=ConnectivityController(seed,method)
    b=ConnectivityController(seed,method)
    s,n=[],[]
    grid=np.array(skills(a,seed,s))
    nav=navigation(b,seed,n)
    for net in (a,b):
        assert net.contacts.sum()==BUDGET
        assert len(net.swaps)==(0 if method=='fixed' else net.steps//PERIOD)
        assert not np.any(net.weight[~net.contacts])
    np.savez_compressed(path/'raw.npz',skills=s,navigation=n,grid=grid)
    (path/'networks.pkl').write_bytes(pickle.dumps((a,b),protocol=5))
    (path/'metrics.json').write_text(json.dumps(dict(seed=seed,method=method,
        acquire=float(np.diag(grid[1:]).mean()),retain=float(grid[-1,:4].mean()),
        forgetting=float(np.mean([grid[i+1:,i].max()-grid[-1,i] for i in range(4)])),**nav,
        training=[a.steps,b.steps],swaps=[a.swaps,b.swaps],
        cpu=time.process_time()-cpu,wall=time.perf_counter()-start,
        rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576)))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('cohort',choices=SEEDS)
    p.add_argument('method',choices=METHODS)
    args=p.parse_args()
    for seed in range(*SEEDS[args.cohort]):
        run(seed,args.method,args.out)
