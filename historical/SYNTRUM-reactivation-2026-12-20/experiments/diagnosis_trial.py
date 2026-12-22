"""Matched causal interventions. All mappings, layouts and scoring stay here."""
import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import pickle
import resource
import sys
import time
import zlib
import numpy as np

from experiments.diagnosis_world import world, RULES, SEQUENCE
from syntrum.diagnosis import ARMS, CONTROLS, frozen, guard, check
from syntrum.retrieval import Retrieval

ROOT = Path("experiments/diagnosis")
RETURNS = ((1, 0), (2, 1), (4, 0))  # zero-based checkpoint BEFORE return, upcoming rule
FINAL = ((5, 0), (5, 1), (5, 2))
CELLS = tuple((i, k) for i in range(6) for k in sorted(set(SEQUENCE[:i+1])))
FORCED = ('path0', 'path1')
NTEST, NCAL = 6, 8
EVENT = np.dtype([
    ('obs', 'u1', 4), ('pos', 'u1', 2), ('action', 'u1'), ('move', 'u1'),
    ('next', 'u1', 4), ('reward', 'f8'), ('pre', 'f4', 12),
    ('route', 'f8', 2), ('potential', 'f4', 4), ('latencies', 'f4', 4),
    ('prediction', 'f8'), ('motor_p', 'f4', 4)
])


def episode(b, w, mapping, digest=None, audit=False):
    b.reset_episode()
    log = np.empty(24, dtype=EVENT)
    details = []
    if digest:
        check(b, digest)
    for t in range(24):
        x, pos = w.obs(), w.pos
        action = b.fire(x)
        actual = mapping[action]
        y, reward, _ = w.step(actual)
        log[t] = x, pos, action, actual, y, reward, b.pre, b.routing, b.motor_potential, b.latencies, b.predicted_reward, b.probabilities
        if audit:
            details.append(dict(voltage=b.voltage.copy(), recurrent=b.recurrent_current.copy(),
                                eligibility=b.trace.copy(), synaptic=b.pre[:, None]*b.weight,
                                error=reward-b.predicted_reward, history=b.previous,
                                evidence=getattr(b, 'evidence', np.zeros(2)).copy()))
        b.reinforce(reward)
        if digest:
            check(b, digest)
    return log, details


def train(seed):
    # The unmodified historical parent gets exactly 24, then 16 episodes per stage.
    b = Retrieval(seed, 2)
    checkpoints, training = [], []
    for stage, k in enumerate(SEQUENCE):
        training.append(np.stack([episode(b, world(seed, stage, ep, False), RULES[k])[0]
                                   for ep in range(24 if stage == 0 else 16)]))
        checkpoints.append(deepcopy(b))
    return checkpoints, training


def layouts(seed, group, size):
    return [world(seed, group, i, True) for i in range(size)]


def fingerprint(w):
    return hashlib.sha256(w.grid.astype('u1').tobytes()+bytes(w.pos)).hexdigest()


def probe(seed, parent, worlds, group, k, arm, audit):
    b = frozen(parent, arm, [seed, group, 25])
    h = guard(b)
    logs, traces = [], []
    for i, w in enumerate(worlds):
        b.noise = np.random.default_rng([seed, group, i, 26])
        log, detail = episode(b, deepcopy(w), RULES[k], h, audit and i == 0)
        logs.append(log)
        if detail:
            traces.append(detail)
    after = guard(b)
    if h != after:
        raise ValueError('frozen probe changed')
    return dict(log=np.stack(logs), before=h, after=after, checks=25*len(logs),
                end_route=b.routing.copy(), detail=traces)


def collect(seed, storage_only=False):
    parents, training = train(seed)
    cal, test = layouts(seed, 7000, NCAL), layouts(seed, 7001, NTEST)
    signatures = [fingerprint(w) for w in cal+test]
    cells = {}
    for i, k in CELLS:
        arms = CONTROLS if storage_only or (i,k) not in RETURNS+FINAL else ARMS
        calibration = {arm: probe(seed, parents[i], cal, 7000, k, arm, False) for arm in FORCED}
        tests = {arm: probe(seed, parents[i], test, 7001, k, arm,
                            seed % 20 == 0 and (i,k) in RETURNS) for arm in arms}
        cells[i,k] = dict(cal=calibration, test=tests)
    return dict(seed=seed, parents=parents, training=training, layouts=cal+test,
                signatures=signatures, cells=cells)


def scores(probe):
    return probe['log']['reward'].sum(axis=1)


def selected(cell):
    # Independent calibration, rounded to remove binary reward arithmetic ties.
    delta = round(float(scores(cell['cal']['path0']).mean()-scores(cell['cal']['path1']).mean()), 10)
    return 'path0' if delta >= 0 else 'path1'


def write(path, data):
    if path.exists():
        raise FileExistsError(path)
    tmp = path.with_suffix(path.suffix+'.tmp')
    with tmp.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.rename(path)


def run(seed, phase):
    p = ROOT / phase / str(seed)
    p.parent.mkdir(exist_ok=True, parents=True)
    if p.with_suffix('.json').exists():
        raise FileExistsError(p)
    start, wall = time.process_time(), time.monotonic()
    data = collect(seed, phase == 'storage')
    nav = time.process_time() - start
    if phase != 'storage':
        from experiments.diagnosis_delay import run_delay
        from experiments.diagnosis_information import run_information
        data['delay'], data['delay_raw'] = run_delay(seed, ARMS)
        data['info'], data['info_raw'] = run_information(seed)
    run_cpu = time.process_time() - start
    payload = zlib.compress(pickle.dumps(data, protocol=5), 3)
    write(p.with_suffix('.pklz'), payload)
    costs = dict(seed=seed, sha256=hashlib.sha256(payload).hexdigest(),
                 nav_cpu=nav, run_cpu=run_cpu, cpu=time.process_time()-start,
                 elapsed=time.monotonic()-wall, size=len(payload),
                 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(p.with_suffix('.json'), json.dumps(costs, indent=2).encode())
    print(seed, round(costs['cpu'],2), costs['size'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['storage', 'dev', 'final'])
    parser.add_argument('offset', type=int, default=0, nargs='?')
    parser.add_argument('stride', type=int, default=1, nargs='?')
    args = parser.parse_args()
    if args.phase == 'final':
        from experiments.diagnosis_lock import verify
        verify()
        seeds = range(152000, 152100)
    else:
        seeds = range(151000, 151004)
    for s in seeds[args.offset::args.stride]:
        run(s, args.phase)
