"""Five sequential contextual response skills, with immediate and delayed sensory conditions."""
import argparse
import copy
import json
import pickle
import resource
import sys
import time
from pathlib import Path
import numpy as np
from syntrum.continual import ContinualController, VARIANTS
from syntrum.neural import NeuralController

CUES = np.array([(0,0),(0,2),(1,0),(1,2),(2,1)])
METHODS = ('original', *VARIANTS)
TRAIN = 120
EVAL = 32


def examples(seed, delayed, evaluation):
    rng = np.random.default_rng(seed)
    for index in range(EVAL if evaluation else TRAIN):
        symbol = index%4 if evaluation else int(rng.integers(4))
        gap = int(rng.choice([4,7] if evaluation else [3,5,6])) if delayed else 0
        yield symbol, gap


def response(agent, cue, symbol, gap):
    modern = isinstance(agent,ContinualController)
    # Reset volatile state between trials. Background outcome trace spans trials.
    outcome = agent.outcome_trace if modern else 0.
    agent.reset_episode()
    if modern:
        agent.outcome_trace = outcome
    probe = np.array([-1,-1,symbol//2,symbol%2])
    if gap:
        stimulus = np.r_[cue,symbol//2,symbol%2]
        probe[:] = -1
        if modern:
            agent.sense(stimulus,5)
            agent.sense(np.full(4,-1),gap)
        else:
            agent.fire(np.maximum(0,stimulus))
            for _ in range(gap):
                agent.fire((0,0,0,0))
            agent.trace.fill(0.)
    else:
        probe[:2] = cue
    return agent.fire(probe if modern else np.maximum(0,probe))


def run(seed, method, delayed, out):
    start, cpu = time.perf_counter(),time.process_time()
    r = np.random.default_rng(seed)
    mapping = np.array([r.permutation(4) for _ in CUES])
    cues = CUES[r.permutation(5)]
    agent = NeuralController(seed) if method=='original' else ContinualController(seed,VARIANTS[method])
    root = out/('delay' if delayed else 'immediate')/str(seed)/method
    root.mkdir(parents=True)
    with (root/'trials.jsonl').open('w') as log:
        def write(stage,skill,trial,action,reward,eval_,prediction):
            print(json.dumps([stage,skill,*trial,action,reward,eval_,prediction]),file=log)
        def evaluate(stage):
            for skill,cue in enumerate(cues):
                frozen = copy.deepcopy(agent)
                if isinstance(frozen,ContinualController):
                    frozen.outcome_trace = 0.
                frozen.noise = np.random.default_rng(900000+seed*13+skill)
                for trial in examples(700000+seed*13+skill, delayed,True):
                    action = response(frozen,cue,*trial)
                    write(stage,skill,trial,action,int(action==mapping[skill,trial[0]]),True,
                          frozen.predicted_reward)
        evaluate(-1)
        for skill,cue in enumerate(cues):
            for i,trial in enumerate(examples(seed*13+skill,delayed,False)):
                action = response(agent,cue,*trial)
                reward = int(action==mapping[skill,trial[0]])
                prediction = agent.predicted_reward
                if delayed:
                    # Two neutral ticks pass before emitting the actual reward.
                    if isinstance(agent,ContinualController):
                        agent.sense(np.full(4,-1),2)
                    agent.trace *= .75**2
                agent.reinforce(reward)
                write(skill,skill,trial,action,reward,False,prediction)
                if isinstance(agent,ContinualController) and i%8==7:
                    agent.offline()
            evaluate(skill)
            (root/f'{skill}.pkl').write_bytes(pickle.dumps(agent,protocol=5))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (root/'meta.json').write_text(json.dumps(dict(wall=time.perf_counter()-start,
        cpu=time.process_time()-cpu,rss_mib=rss/(1048576 if sys.platform=='darwin' else 1024),
        grown=agent.grown,pruned=agent.pruned,replayed=getattr(agent,'replayed',0),
        budget=int(agent.contacts.sum()),cues=cues.tolist(),mapping=mapping.tolist())))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seeds',nargs=2,type=int,required=True)
    p.add_argument('--methods',nargs='+',choices=METHODS,default=METHODS)
    p.add_argument('--task',choices=['delay','immediate','both'],default='both')
    args=p.parse_args()
    for seed in range(*args.seeds):
        for delayed in (False,True):
            if args.task!='both' and delayed!=(args.task=='delay'):
                continue
            for method in args.methods:
                run(seed,method,delayed,args.output)
