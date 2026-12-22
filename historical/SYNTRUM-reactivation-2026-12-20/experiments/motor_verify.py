"""Read-only verification of locally generated, trusted motor-study archives.

Check every decision's receptor, reward, movement and clock consistency.
For frozen probes recompute gate inference, mixed motor efficacy and the
protected state hash from archived checkpoints. Retrain one seed in 25,
replaying those world instances fully, including random food placements.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import pickle
import time
import zlib

import numpy as np

from experiments.diagnosis_verify import (require, exact, close, verify_guard,
                                          verify_race, verify_worlds, fingerprint)
from experiments.diagnosis_world import world, SEQUENCE, RULES
from experiments.discovery_tasks import design
from syntrum.diagnosis import frozen, guard
from syntrum.retrieval import Retrieval
from syntrum.world import World

GROUP = 8200
HELD = 4
DEVELOPMENT = range(161000, 161004)
FINAL = range(162000, 162100)


def topology(brain, mask):
    require(brain.bank.shape == (2, 12, 4) and brain.weight.shape == (12, 4),
            'motor capacity')
    exact(brain.contacts, mask, 'contact mask changed')
    require(not brain.bank[:, ~mask].any() and (np.abs(brain.bank) <= 5).all(),
            'weight outside support or range')
    require(not np.shares_memory(brain.bank[0], brain.bank[1]), 'aliased motor banks')
    require(brain.config.sensory == 'adaptive' and not brain.config.adaptation and
            not brain.rewiring and not brain.config.structure, 'network configuration')
    for name, v in vars(brain).items():
        if isinstance(v, np.ndarray) and np.issubdtype(v.dtype, np.floating):
            require(np.isfinite(v).all(), f'nonfinite {name}')


def check_world(log, starts, rule, replay):
    require(log.shape == (len(starts), 24), 'wrong horizon')
    exact(log['pos'][:, 0], [w.pos for w in starts], 'initial position')
    exact(log['obs'][:, 0], [w.obs() for w in starts], 'initial observations')
    require((log['next'] <= 2).all(), 'observation outside sensory code')
    exact(log['move'], np.asarray(RULES[rule])[log['action']], 'remapping')
    exact(log['next'][:, :-1], log['obs'][:, 1:], 'sensory continuity')
    dest = np.take_along_axis(log['obs'], log['move'][..., None], 2)[..., 0]
    paid = np.zeros_like(log['reward'])
    paid[:, 1:] = dest[:, :-1] == 2
    exact(log['reward'], paid - .03 - .2*(dest == 1), 'reward timing')
    delta = np.asarray(World.directions)[log['move']] * (dest != 1)[..., None]
    exact(log['pos'][:, :-1] + delta[:, :-1], log['pos'][:, 1:], 'movement')
    if replay:
        verify_worlds(log, starts, rule)


def check_sensory(log):
    """Replay the 12 adaptive sensory neurons, batching independent episodes."""
    obs = log['obs'].astype(int)
    ports = np.arange(4)*3
    weights = np.eye(12)*.72
    voltage = np.zeros((len(obs), 12))
    recurrent = np.zeros_like(voltage)
    for t in range(24):
        current = weights[obs[:, t]+ports].sum(axis=1)
        inhibition = .72-current
        shunt = np.exp(-5*inhibition)
        count = np.zeros_like(voltage)
        for _ in range(3):
            recurrent *= shunt
            voltage = np.maximum(0, .76*voltage + current + recurrent - inhibition)
            spike = voltage >= 1
            voltage -= spike
            count += spike
            recurrent = np.minimum(1.35, .88*recurrent+.37*spike)
        exact((count/3).astype('f4'), log['pre'][:, t], 'sensory firing fractions')


def check_clocks(log, noise):
    """During training the archive stores potential, not every pre-update bank."""
    key = 'route' if 'route' in log.dtype.names else 'routing'
    route = log[key]
    require(((route >= 0) & (route <= 1)).all(), 'training route range')
    close(route.sum(-1), 1., 'training route sum')
    chosen = log['action']
    latency = log['latencies']
    exact(np.take_along_axis(latency, chosen[..., None], -1)[..., 0],
          latency.min(-1), 'training motor winner')
    rates = np.exp(log['potential'].astype(float))
    expected = noise.standard_exponential(rates.shape)/rates
    # Training navigation preactivations are float32, stored rounded before
    # the exponentiation here. Delay preactivations retain float64 precision.
    tol = 4e-6 if key == 'route' else 1e-12
    close(latency, expected, 'training noise and firing rates', tol)
    if key == 'route':
        close(log['motor_p'], rates/rates.sum(axis=-1, keepdims=True),
              'training firing probabilities', tol)


def check_gate(log, b):
    """Evaluate every recorded one-step prediction from fixed, causal inputs."""
    route = log['route']
    pre = np.rint(log['pre'].astype(float)*3)/3
    previous = np.zeros_like(log['motor_p'], dtype=float)
    previous[:, 1:] = np.eye(4)[log['action'][:, :-1]]
    close(log['prediction'], np.concatenate([pre, previous], axis=-1) @ b.predictor,
          'reward prediction')
    exact(route[0, 0], b.routing, 'route at entry')
    exact(route[1:, 0], route[:-1, -1], 'route carry')
    if b.arm != 'auto':
        return
    a = log['action'][:, :-1]
    pred = np.einsum('eti,ketij->ketj', pre[:, :-1], b.models[:, a]) + b.model_offset[:, a]
    target = np.concatenate([pre[:, 1:], log['reward'][:, :-1, None]], axis=-1)
    error = target[None] - pred
    loss = (np.mean(error[..., :12]**2, -1) + .35*np.minimum(2., error[..., 12]**2))
    loss = np.moveaxis(loss, 0, -1)
    prior = (1-.12*b.drive)*route[:, :-1] + .06*b.drive
    score = np.log(.96*prior+.02)-6*(loss+1.5*np.maximum(0., loss-b.model_loss))
    weights = np.exp(score-score.max(axis=-1, keepdims=True))
    close(route[:, 1:], weights/weights.sum(axis=-1, keepdims=True),
          'autonomous pathway inference')


def training(data, starts, mask, counts, replay):
    from experiments.motor_trial import train
    seed = data['seed']
    parents = data['parents']
    logs = data['training']
    require(len(logs) == len(parents) == 6, 'incomplete training')
    noise = Retrieval(seed, 2).noise
    for i, rule in enumerate(SEQUENCE):
        topology(parents[i], mask)
        check_world(logs[i], starts[i], rule, replay)
        check_clocks(logs[i], noise)
        counts['training_decisions'] += logs[i].size
    if replay:
        snapshots, expected = train(seed, data['arm'])
        for a, b, x, y in zip(parents, snapshots, logs, expected):
            exact(x, y, 'training event replay')
            require(guard(a) == guard(b), 'training protected state replay')
            exact(a.routing, b.routing, 'training gate replay')
            exact(a.weight, b.weight, 'training motor replay')
            counts['training_replayed'] += x.size


def navigation(data, starts, held, clocks, mask, counts, replay):
    from experiments.motor_trial import PROBES, source
    seed = data['seed']
    training(data, starts, mask, counts, replay)
    probes = data['probes']
    require(set(PROBES) == set(probes), 'missing intervention')
    traces = list(data['training'])
    for key, q in probes.items():
        stage, rule, mode = key
        parent = source(data['parents'], stage, rule, mode)
        arm = 'auto' if mode == 'old' else mode
        p = data['parents'][stage]
        other = p
        if mode == 'old':
            idx = max(i for i in range(stage) if SEQUENCE[i] == rule)
            other = data['parents'][idx]
        exact(parent.bank, other.bank, 'motor checkpoint source')
        for attr in ('models', 'model_offset', 'model_loss', 'routing', 'drive', 'predictor'):
            exact(getattr(parent, attr), getattr(p, attr), 'frozen source '+attr)
        b = frozen(parent, arm, [seed, GROUP, 25])
        verify_guard(q, b, 25*len(held))
        log = q['log']
        check_world(log, held, rule, replay)
        verify_race(log, b, clocks)
        check_gate(log, b)
        exact(q['end_route'], log['route'][-1, -1], 'terminal route')
        counts['frozen_nav_probes'] += 1
        counts['frozen_nav_decisions'] += log.size
        counts['reported_nav_checks'] += q['checks']
        traces.append(log)
    check_sensory(np.concatenate(traces))
    if replay:
        counts['world_decisions_fully_replayed'] += sum(x.size for x in traces)


def delayed(data, mask, counts, symbols, gaps):
    from experiments.motor_trial import convert
    seed = data['seed']
    raw = data['delay']
    _, labels = design(seed)
    train = raw['training']
    require(train.shape == (2, 160), 'delay training size')
    exact(train['symbol'], symbols, 'delay training symbols')
    exact(train['gap'], gaps, 'delay training gaps')
    exact(train['success'], labels[np.arange(2)[:, None], symbols] == train['action'],
          'delay training outcome')
    check_clocks(train, Retrieval(seed, 2).noise)
    counts['delay_training_decisions'] += train.size
    probes = raw['probes']
    require(probes.shape == (2, 2, 32) and len(raw['checkpoints']) == 2, 'delay probes')
    for k, parent in enumerate(raw['checkpoints']):
        topology(parent, mask)
        for j in range(2):
            b = frozen(convert(parent), 'auto', [seed, 902])
            b.outcome_trace = parent.outcome_trace
            q = raw['hashes'][k][j]
            verify_guard(q, b, 64)
            log = probes[k, j]
            tape = np.random.default_rng([seed, 901, j]).standard_exponential((32, 4))
            verify_race(log, b, tape, delay=True)
            exact(log['symbol'], np.arange(32) % 4, 'delay symbol sequence')
            exact(log['gap'], np.repeat([4, 7], 16), 'delay length sequence')
            exact(log['success'], labels[j, log['symbol']] == log['action'], 'delay outcomes')
            require((log['routing'] == b.routing).all(), 'delay route changed between resets')
            counts['delay_probes'] += 1
            counts['delay_decisions'] += len(log)
            counts['reported_delay_checks'] += q['checks']


def verify_one(base, seed, arms):
    from experiments.motor_trial import measure
    counts, digests = Counter(), {}
    mask = Retrieval(seed, 2).contacts
    require(mask.shape == (12,4) and mask.sum() == 30, 'initial contact budget')
    starts = [[world(seed, i, ep, False) for ep in range(24 if i == 0 else 16)]
              for i in range(len(SEQUENCE))]
    held = [world(seed, GROUP, ep, True) for ep in range(HELD)]
    tape = np.stack([np.random.default_rng([seed, GROUP, ep, 26]).standard_exponential((24,4))
                     for ep in range(HELD)])
    rng = np.random.default_rng([seed, 900])
    pairs = np.array([(rng.integers(4), rng.choice([3,5,6])) for _ in range(320)])
    symbols, gaps = pairs.T.reshape(2,2,160)
    replay = (seed % 25 == 0)
    for arm in arms:
        path = base/arm/f'{seed}.pklz'
        payload = path.read_bytes()
        h = sha256(payload).hexdigest()
        meta = json.loads(path.with_suffix('.json').read_text())
        require(meta['seed'] == seed and meta['arm'] == arm and meta['size'] == len(payload)
                and meta['sha256'] == h, 'metadata mismatch')
        data = pickle.loads(zlib.decompress(payload))
        require(data['seed'] == seed and data['arm'] == arm, 'archive identity')
        try:
            require(data['signatures'] == [fingerprint(w.grid,w.pos) for w in held],
                    'held layout fingerprints')
            for b in data['parents'] + data['delay']['checkpoints']:
                require(getattr(b,'protect_arm','baseline') == arm, 'training arm identity')
            z = measure(data)
            for k, v in z.items():
                close(meta[k], v, 'metric replay '+k)
            counts['metrics_recomputed'] += len(z)
            require(meta['training_cpu'] == data['training_cpu'] and
                    0 < meta['training_cpu'] <= meta['model_cpu'] <= meta['cpu'] and
                    meta['elapsed'] > 0 and meta['rss'] > 0, 'performance log')
            navigation(data, starts, held, tape, mask, counts, replay)
            delayed(data, mask, counts, symbols, gaps)
        except Exception as exc:
            raise RuntimeError(f'failed validation for {path}') from exc
        digests[arm] = h
        counts['archives'] += 1
    layouts = {'training': [fingerprint(w.grid,w.pos) for row in starts for w in row],
               'held': [fingerprint(w.grid,w.pos) for w in held]}
    return counts, layouts, digests


def verify(phase, workers):
    from experiments.motor_trial import ROOT, ARMS
    base = ROOT/phase
    all_seeds = tuple(FINAL if phase == 'final' else DEVELOPMENT)
    if phase == 'dev':
        arms = [a for a in ARMS if (base/a).is_dir()]
        seeds = [s for s in all_seeds if all((base/a/f'{s}.json').exists() for a in arms)]
        require(arms and seeds, 'no completed development trials')
    else:
        arms, seeds = list(ARMS), all_seeds
        require(len(arms) == len(set(arms)) and len(arms) >= 2, 'invalid arm list')
        for a in arms:
            for ext in ('json','pklz'):
                require({p.stem for p in (base/a).glob('*.'+ext)} == set(map(str, seeds)),
                        f'incomplete {a} {ext}')
    from experiments.motor_trial import measure
    counts, digests = Counter(), {}
    layouts = {'training': [], 'held': []}
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        jobs = {s:pool.submit(verify_one, base, s, arms) for s in seeds}
        for s, job in jobs.items():
            total, signatures, hashes = job.result()
            counts.update(total)
            for name, entries in signatures.items():
                layouts[name].extend(entries)
            digests[s] = hashes
    overlap = len(set(layouts['training']) & set(layouts['held']))
    require(overlap == 0, 'held layout also used during training')
    return dict(passed=True, phase=phase, arms=arms, seeds=len(seeds), counts=dict(counts),
                nav_full_replay_seeds=[s for s in seeds if s%25 == 0],
                layout_totals={k:len(v) for k,v in layouts.items()},
                layout_unique={k:len(set(v)) for k,v in layouts.items()}, layout_overlap=overlap,
                sha256=digests, workers=workers, wall_seconds=time.monotonic()-start,
                scope=('Every archive checked for topology, endpoint hashes, navigation '
                       'transitions, sensory activity, frozen routes, motor races, delay '
                       'outcomes and clock streams. Full navigation training replay and '
                       'random food replacement replay on one seed in 25. Intermediate '
                       'hash counts reported by the runner, only endpoints reconstructed.'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['dev','final'])
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        raise FileExistsError(args.output)
    result = json.dumps(verify(args.phase,args.workers),allow_nan=False,indent=2)
    if args.output:
        with args.output.open('x') as f:
            f.write(result+'\n')
    else:
        print(result)
