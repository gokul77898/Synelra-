"""Examiner-only observation test. No imports by, or outputs to, a policy.

Fit once before testing via python -m experiments.diagnosis_information --fit.
The decoder recognizes experimental mappings from observable histories. It
never selects a motor command. Matched open-loop tapes avoid a dependence on
which policy happened to collect the observations.
"""
import argparse
from copy import deepcopy
from functools import lru_cache
import hashlib
from pathlib import Path
import time

import numpy as np
from experiments.diagnosis_world import RULES, world

MODEL = Path(__file__).with_name("diagnosis") / "information.npz"
FIT = range(151100, 151200)
HORIZONS = (0, 1, 4, 12, 24)
PAIRS = ((0, 1, "AB"), (0, 2, "AC"), (1, 2, "BC"))


def collect(seed):
    # The examiner stores grids for provenance only. All three clones of
    # a given layout start with identical pending reward and placement RNG.
    obs = np.empty((8, 3, 25, 4), dtype=np.int8)
    rewards = np.empty((8, 3, 24))
    motors = np.empty((8, 24), dtype=np.int8)
    grids, starts, hashes = [], [], []
    for ep in range(8):
        initial = world(seed, 8000, ep, True)
        grid = np.array(initial.grid, dtype=np.int8)
        start = np.array(initial.pos, dtype=np.int8)
        grids.append(grid)
        starts.append(start)
        hashes.append(hashlib.sha256(grid.tobytes() + start.tobytes()).hexdigest())
        motors[ep] = np.random.default_rng([seed, 8001, ep]).integers(4, size=24)
        for k, mapping in enumerate(RULES):
            env = deepcopy(initial)
            obs[ep, k, 0] = env.obs()
            for t, command in enumerate(motors[ep]):
                nxt, reward, done = env.step(mapping[command])
                if done and t < 23:
                    raise RuntimeError("Unexpected early termination")
                obs[ep, k, t + 1] = nxt
                rewards[ep, k, t] = reward
    if not np.all(obs[:, :, 0] == obs[:, :1, 0]):
        raise RuntimeError("Unmatched initial observations")
    return dict(obs=obs, motors=motors, rewards=rewards, grids=np.array(grids),
                starts=np.array(starts), layout_hash=np.array(hashes))


def _features(obs, motors, rewards, levels):
    """Encode only preceding sensation, efferent command and observed outputs."""
    state = obs @ np.array([1, 3, 9, 27])
    context = 4 * state[..., :-1] + motors[:, None, :]
    category = np.searchsorted(levels, rewards)
    if np.any(category >= len(levels)) or not np.array_equal(levels[category], rewards):
        raise ValueError("Unseen reward category")
    return state[..., 0], context, [*np.moveaxis(obs[..., 1:, :], -1, 0), category]


def _log_table(counts):
    smooth = counts + 0.5
    return np.log(smooth / smooth.sum(axis=-2, keepdims=True))


def fit():
    # Save raw development tapes too. The file is immutable during evaluation.
    start = time.process_time()
    runs = [collect(seed) for seed in FIT]
    data = {k: np.concatenate([r[k] for r in runs]) for k in runs[0]}
    levels = np.unique(data["rewards"])
    initial, contexts, outputs = _features(data["obs"], data["motors"],
                                           data["rewards"], levels)
    counts = np.zeros((81, 3), dtype=int)
    np.add.at(counts, (initial, np.arange(3)), 1)
    tables = {"initial": _log_table(counts)}
    for i, output in enumerate(outputs):
        counts = np.zeros((81 * 4, 3 if i < 4 else len(levels), 3), dtype=int)
        np.add.at(counts, (contexts, output, np.arange(3)[:, None]), 1)
        if not np.all(counts.sum(axis=(0, 1)) == len(FIT) * 8 * 24):
            raise RuntimeError("Incomplete fit")
        tables[f"factor{i}"] = _log_table(counts)
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    with MODEL.open("xb") as handle:
        np.savez_compressed(handle, seeds=np.array(FIT), levels=levels, **data, **tables)
    print(MODEL, hashlib.sha256(MODEL.read_bytes()).hexdigest(),
          "CPU seconds", time.process_time() - start)


@lru_cache(maxsize=1)
def _load():
    with np.load(MODEL, allow_pickle=False) as model:
        if not np.array_equal(model["seeds"], np.array(FIT)):
            raise RuntimeError("Wrong decoder training cohort")
        tables = [model[f"factor{i}"] for i in range(5)]
        return model["initial"], tables, model["levels"], set(model["layout_hash"])


def _accuracy(scores):
    # Axes are layout, generating rule, hypothesized rule. Labels participate
    # only in scoring. Split exact ties uniformly, including identical starts.
    winners = scores == scores.max(axis=-1, keepdims=True)
    credits = winners / winners.sum(axis=-1, keepdims=True)
    return float(np.diagonal(credits, axis1=1, axis2=2).mean())


def run_information(seed):
    if seed in FIT:
        raise ValueError("Decoder must never evaluate its fit seeds")
    initial_log, tables, levels, prior_layouts = _load()
    raw = collect(seed)
    obs, motors, rewards = raw["obs"], raw["motors"], raw["rewards"]
    initial, contexts, outputs = _features(obs, motors, rewards, levels)
    sensory = sum(tables[i][contexts, outputs[i]] for i in range(4))
    joint = sensory + tables[4][contexts, outputs[4]]
    metrics = {"fit_layout_overlap": float(np.mean(
        [h in prior_layouts for h in raw["layout_hash"]]))}
    for t in HORIZONS:
        for channel, evidence in (("sensory", sensory), ("joint", joint)):
            # At zero transitions the sole evidence is the starting view.
            for label, begin in (("decode", 0), ("recent", max(0, t - 4))):
                score = initial_log[initial] + evidence[:, :, begin:t].sum(axis=2)
                metrics[f"{label}_{channel}_{t}"] = _accuracy(score)
            aliases = []
            for i, j, pair in PAIRS:
                same = (obs[:, i, :t+1] == obs[:, j, :t+1]).all(axis=(1, 2))
                if channel == "joint":
                    same &= (rewards[:, i, :t] == rewards[:, j, :t]).all(axis=1)
                metrics[f"alias_{channel}_{pair}_{t}"] = float(same.mean())
                aliases.append(same)
            metrics[f"alias_{channel}_{t}"] = float(np.mean(aliases))
    return metrics, raw


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit", action="store_true", required=True)
    parser.parse_args()
    fit()
