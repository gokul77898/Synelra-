"""Fixed two-pathway motor memory experiment. All mappings remain examiner-only."""
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import argparse, json, pickle, time, resource, sys, zlib
import numpy as np
from experiments.diagnosis_world import RULES, SEQUENCE, world
from experiments.diagnosis_trial import layouts, probe, episode, fingerprint, scores, write
from experiments.discovery_tasks import BLANK, design, response
from experiments.diagnosis_delay import EVENT, _record
from syntrum.diagnosis import frozen, guard, check
from syntrum.retrieval import Retrieval
from syntrum.motor import ARMS, make

ROOT = Path('experiments/motor')
GROUP, EPISODES = 8200, 4
DEV = range(161000,161004)
FINAL = range(162000,162100)
# Training checkpoint just before each return, rule -> previous exposure.
RETURNS = {(1,0):0, (2,1):1, (4,0):2}
OLD = {**RETURNS, (5,1):3, (5,2):4}
CELLS = sorted(set(enumerate(SEQUENCE)) | set(OLD))
PROBES = [(i,k,m) for i,k in CELLS for m in ('auto','path0','path1')] + [(i,k,'old') for i,k in OLD]


def convert(b):
    # Frozen Probe inherits the same sensing/inference/motor law. Keep every
    # protection field on the clone for hashing, even though learning is off.
    clone = deepcopy(b)
    clone.__class__ = Retrieval
    return clone


def source(parents,stage,rule,mode):
    parent = convert(parents[stage])
    if mode == 'old':
        earlier = parents[OLD[stage,rule]]
        np.testing.assert_array_equal(parent.contacts, earlier.contacts)
        parent.bank[:] = earlier.bank
        parent.weight[:] = np.einsum('k,kij->ij',parent.routing,parent.bank)
    return parent


def train(seed,arm):
    b = make(seed,arm)
    parents, training = [], []
    for stage, rule in enumerate(SEQUENCE):
        z = [episode(b,world(seed,stage,ep,False),RULES[rule])[0]
             for ep in range(24 if stage==0 else 16)]
        training.append(np.stack(z))
        parents.append(deepcopy(b))
    return parents, training


def delayed(seed,arm):
    b = make(seed,arm)
    cues, labels = design(seed)
    rng = np.random.default_rng([seed,900])
    training = np.empty((2,160),dtype=EVENT)
    probes = np.empty((2,2,32),dtype=EVENT)
    checkpoints, hashes = [], []
    for k in range(2):
        for t in range(160):
            s = int(rng.integers(4))
            gap = int(rng.choice([3,5,6]))
            action = response(b,cues[k],s,gap)
            reward = int(action==labels[k,s])
            _record(training[k],t,b,s,gap,action,reward)
            b.sense(BLANK,2)
            b.trace *= .75**2
            b.reinforce(reward)
        checkpoints.append(deepcopy(b))
        row = []
        for j in range(2):
            q = frozen(convert(b),'auto',[seed,902])
            q.outcome_trace = b.outcome_trace
            q.noise = np.random.default_rng([seed,901,j])
            h = guard(q)
            for t in range(32):
                s, gap = t%4, 4 if t<16 else 7
                check(q,h)
                a = response(q,cues[j],s,gap)
                check(q,h)
                _record(probes[k,j],t,q,s,gap,a,int(a==labels[j,s]))
            row.append(dict(before=h,after=guard(q),checks=64))
        hashes.append(row)
    return dict(checkpoints=checkpoints,training=training,probes=probes,hashes=hashes)


def collect(seed,arm):
    tic = time.process_time()
    parents, training = train(seed,arm)
    training_cpu = time.process_time()-tic
    worlds = layouts(seed,GROUP,EPISODES)
    probes = {}
    for i,k,m in PROBES:
        b = source(parents,i,k,m)
        probes[i,k,m] = probe(seed,b,worlds,GROUP,k,'auto' if m=='old' else m,False)
    return dict(seed=seed,arm=arm,parents=parents,training=training,probes=probes,
                signatures=[fingerprint(w) for w in worlds], delay=delayed(seed,arm),
                training_cpu=training_cpu)


def measure(d):
    probes = d['probes']
    training = d['training']
    def ret(i,k,mode='auto'):
        return float(scores(probes[i,k,mode]).mean())
    def mean(x):
        return float(np.mean(list(x)))
    r = {f'{i}{"ABC"[k]}.{mode}':ret(i,k,mode) for i,k,mode in PROBES}
    for (i,k), earlier in OLD.items():
        # Choose by previous training activity alone. No selection on test outcomes.
        j = int(training[earlier]['route'][-4:].mean((0,1)).argmax())
        a = 'path'+str(j)
        key = f'{i}{"ABC"[k]}'
        r[key+'.dominant'] = j
        r[key+'.forced_drop'] = ret(earlier,k,a)-ret(i,k,a)
        r[key+'.gap'] = ret(i,k,'old')-ret(i,k)
        r[key+'.drift'] = float(np.linalg.norm((d['parents'][i].bank-d['parents'][earlier].bank)[j]))
    r['return'] = mean(ret(i,k) for i,k in RETURNS)
    r['historical'] = mean(ret(i,k,'old') for i,k in RETURNS)
    r['deterioration'] = r['historical']-r['return']
    r['forced_drop'] = mean(r[f'{i}{"ABC"[k]}.forced_drop'] for i,k in RETURNS)
    r['normal'] = ret(0,0)
    r['acquisition'] = mean([ret(1,1),ret(4,2)])
    r['adaptation'] = mean(training[i]['reward'][:4].sum(1).mean() for i in range(1,6))
    r['final'] = mean(ret(5,k) for k in range(3))
    r['late_A'] = ret(5,0)
    q = d['delay']['probes']['success'].mean(-1)
    r['delay'] = float(q[1,0])
    r['delay_acquisition'] = float(np.diag(q).mean())
    r['extra_bytes'] = sum(x.nbytes for name,x in vars(d['parents'][-1]).items()
                           if name.startswith('protect_') and isinstance(x,np.ndarray))
    return r


def run(item):
    seed,arm,phase = item
    p = ROOT/phase/arm/str(seed)
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.with_suffix('.json').exists() or p.with_suffix('.pklz').exists():
        raise FileExistsError(p)
    cpu, wall = time.process_time(),time.monotonic()
    data = collect(seed,arm)
    result = measure(data)
    model_cpu = time.process_time()-cpu
    payload = zlib.compress(pickle.dumps(data,protocol=5),1)
    write(p.with_suffix('.pklz'),payload)
    result.update(seed=seed,arm=arm,training_cpu=data['training_cpu'],model_cpu=model_cpu,
                  cpu=time.process_time()-cpu,elapsed=time.monotonic()-wall,size=len(payload),
                  sha256=sha256(payload).hexdigest(),
                  rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(p.with_suffix('.json'),json.dumps(result,allow_nan=False).encode())
    return seed,arm,round(result['cpu'],3),len(payload)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase',choices=['dev','final'])
    parser.add_argument('--workers',type=int,default=5)
    args = parser.parse_args()
    if args.phase=='final':
        from experiments.motor_lock import verify
        verify()
    start = time.monotonic()
    jobs = [(s,arm,args.phase) for s in (FINAL if args.phase=='final' else DEV)
            for arm in np.random.default_rng([s,8412]).permutation(ARMS).tolist()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,item in enumerate(pool.map(run,jobs),1):
            print(i,*item,round(time.monotonic()-start,3),flush=True)
