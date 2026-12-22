"""Read-only audit of trusted local canonical-hash diagnosis archives.

The verifier replays training, worlds and random tapes. Frozen controller calls
are not repeated. A per-decision digest history is not archived. The auditable
evidence is the endpoint hashes, expected check counts, and logged activity.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import pickle
import time
import zlib

import numpy as np
from experiments.diagnosis_information import FIT, MODEL, run_information
from experiments.diagnosis_trial import (ROOT, CELLS, RETURNS, FINAL, FORCED,
                                         NCAL, NTEST, train)
from experiments.diagnosis_world import RULES, SEQUENCE, world
from experiments.discovery_tasks import BLANK, design, response
from syntrum.diagnosis import ARMS, CONTROLS, frozen, guard
from syntrum.retrieval import Retrieval


def require(value, name):
    if not value:
        raise ValueError(name)


def exact(actual, expected, name):
    require(np.array_equal(actual, expected), name)


def close(actual, expected, name, tol=1e-12):
    require(np.allclose(actual, expected, rtol=tol, atol=tol), name)


def fingerprint(grid, start):
    return sha256(np.asarray(grid, dtype='u1').tobytes() +
                  np.asarray(start, dtype='u1').tobytes()).hexdigest()


def verify_guard(probe, brain, count):
    require(not brain.training and probe["checks"] == count, "freeze check count")
    require(probe["before"] == guard(brain) == probe["after"], "parameter hash")


def verify_race(log, brain, clocks, delay=False):
    # Reconstruct exact firing fractions from the stored float32 three-tick
    # rates. Delayed probes store float64 already.
    route = log["routing" if delay else "route"]
    pre = log["pre"].astype(float)
    if not delay:
        pre = np.rint(3 * pre) / 3
        exact(pre.astype("f4"), log["pre"], "spike discretization")
    require(np.all((route >= 0) & (route <= 1)), "invalid pathway share")
    close(route.sum(axis=-1), 1, "route normalization")
    if brain.arm in ("path0", "path1", "equal"):
        require(np.all(route == brain.routing), "forced pathway")
    elif brain.arm == "random":
        draws = brain.route_noise.integers(2, size=route.shape[:-1])
        exact(route[..., 1], draws, "random routing tape")
    weights = np.einsum("...k,kij->...ij", route, brain.bank)
    potential = np.einsum("...i,...ij->...j", pre, weights) + brain.bias
    rates = np.exp(potential)
    clocks = clocks / rates
    # The archive stores single precision motor logs for navigation.
    tol = 1e-12 if delay else 2e-7
    close(log["potential"], potential, "motor mixture", tol)
    close(log["latencies"], clocks, "motor noise and rates", tol)
    exact(log["action"], clocks.argmin(axis=-1), "motor race winner")
    if not delay:
        close(log["motor_p"], rates / rates.sum(axis=-1, keepdims=True),
              "motor probabilities", tol)
    # A float32 tie can lose winner precision. Require the stored action
    # to have minimal recorded latency in addition to the clock replay.
    chosen = np.take_along_axis(log["latencies"], log["action"][..., None], axis=-1)
    exact(chosen[..., 0], log["latencies"].min(axis=-1), "latency minimum")


def verify_worlds(log, layouts, rule):
    require(log.shape == (len(layouts), 24), "episode dimensions")
    exact(log["move"], np.asarray(RULES[rule])[log["action"]], "examiner map")
    exact(log["next"][:, :-1], log["obs"][:, 1:], "observation continuity")
    # Reward is pending previous food, less time and current collision.
    tile = np.take_along_axis(log["obs"], log["move"][..., None], axis=-1)[..., 0]
    paid = np.zeros_like(log["reward"])
    paid[:, 1:] = tile[:, :-1] == 2
    exact(log["reward"], paid - .03 - .2*(tile == 1), "reward accounting")
    for ep, initial in zip(log, layouts):
        env = deepcopy(initial)
        exact(ep["obs"][0], env.obs(), "initial observation")
        replay = []
        for move in ep["move"]:
            position = env.pos
            nxt, reward, done = env.step(move)
            require(not done, "unexpected termination")
            replay.append((*position, *nxt, reward))
        exact(np.asarray(replay), np.column_stack([ep["pos"], ep["next"], ep["reward"]]),
              "layout and outcome replay")


def navigation(data, counts, layouts):
    seed = data["seed"]
    parents, training = train(seed)
    require(len(data["parents"]) == len(data["training"]) == 6, "training stages")
    for i, k in enumerate(SEQUENCE):
        expected = training[i]
        exact(data["training"][i], expected, "deterministic training replay")
        require(guard(parents[i]) == guard(data["parents"][i]), "training checkpoint")
        exact(parents[i].routing, data["parents"][i].routing, "parent routing")
        exact(parents[i].weight, data["parents"][i].weight, "parent mixture")
        starts = [world(seed, i, j, False) for j in range(24 if i == 0 else 16)]
        verify_worlds(data["training"][i], starts, k)
        layouts["training"].extend(fingerprint(w.grid, w.pos) for w in starts)
        counts["training_decisions"] += expected.size
    groups = {"cal": (7000, NCAL), "test": (7001, NTEST)}
    envs, tapes = {}, {}
    for name, (group, size) in groups.items():
        envs[name] = [world(seed, group, ep, True) for ep in range(size)]
        layouts[name] = [fingerprint(w.grid, w.pos) for w in envs[name]]
        tapes[name] = np.stack([np.random.default_rng([seed, group, ep, 26])
                                .standard_exponential((24, 4)) for ep in range(size)])
    signatures = layouts["cal"] + layouts["test"]
    require(data["signatures"] == signatures, "layout signature provenance")
    require([fingerprint(w.grid, w.pos) for w in data["layouts"]] == signatures,
            "stored layout fingerprint")
    require(set(data["cells"]) == set(CELLS), "missing checkpoint/rule pair")
    for i, k in CELLS:
        cell = data["cells"][i, k]
        require(set(cell) == set(groups), "probe groups")
        for name, (group, size) in groups.items():
            expected = FORCED if name == "cal" else (
                ARMS if (i, k) in RETURNS + FINAL else CONTROLS)
            require(set(cell[name]) == set(expected), "missing navigation arm")
            for arm, probe in cell[name].items():
                b = frozen(data["parents"][i], arm, [seed, group, 25])
                verify_guard(probe, b, 25 * size)
                log = probe["log"]
                verify_worlds(log, envs[name], k)
                verify_race(log, b, tapes[name])
                exact(probe["end_route"], log["route"][-1, -1], "ending route")
                if arm != "random":
                    exact(log["route"][0, 0], b.routing, "initial route")
                    exact(log["route"][1:, 0], log["route"][:-1, -1], "carried route")
                motor = np.eye(4)[log["action"]]
                previous = np.zeros_like(motor)
                previous[:, 1:] = motor[:, :-1]
                activity = np.rint(log["pre"].astype(float) * 3) / 3
                close(log["prediction"], np.concatenate([activity, previous], axis=-1)
                      @ b.predictor, "frozen reward prediction")
                counts["navigation_probes"] += 1
                counts["navigation_decisions"] += log.size
                counts["navigation_reported_checks"] += probe["checks"]


def delayed(data, counts):
    seed = data["seed"]
    raw = data["delay_raw"]
    cues, labels = design(seed)
    require(raw["seed"] == seed, "delay seed")
    exact(raw["labels"], labels[:2], "delay labels")
    exact(raw["cues"], cues[:2], "delay cues")
    require(raw["training"].shape == (2, 160), "delay training size")
    trained = Retrieval(seed, 2)
    rng = np.random.default_rng([seed, 900])
    for k in (0, 1):
        for event in raw["training"][k]:
            symbol, gap = int(rng.integers(4)), int(rng.choice([3, 5, 6]))
            action = response(trained, cues[k], symbol, gap)
            reward = int(action == labels[k, symbol])
            exact([event[x] for x in ("symbol", "gap", "action", "success")],
                  [symbol, gap, action, reward], "delay training response")
            for key, attr in (("pre", "pre"), ("routing", "routing"),
                              ("potential", "motor_potential"), ("latencies", "latencies"),
                              ("prediction", "predicted_reward")):
                exact(event[key], getattr(trained, attr), "delay training " + key)
            trained.sense(BLANK, 2)
            trained.trace *= .75**2
            trained.reinforce(reward)
        require(guard(trained) == guard(raw["checkpoints"][k]), "delay checkpoint")
    counts["delay_training_decisions"] += raw["training"].size
    required = {*ARMS, "cue_erased"}
    require(set(data["delay"]) == set(raw["probes"]) == set(raw["hashes"]) == required,
            "delay arms")
    for arm, events in raw["probes"].items():
        require(events.shape == (2, 2, 32), "delay probe size")
        for k, parent in enumerate(raw["checkpoints"]):
            for j in (0, 1):
                b = frozen(parent, "auto" if arm == "cue_erased" else arm, [seed, 902])
                b.outcome_trace = parent.outcome_trace
                pair = raw["hashes"][arm][k][j]
                verify_guard(pair, b, 64)
                log = events[k, j]
                verify_race(log, b, np.random.default_rng([seed, 901, j])
                            .standard_exponential((32, 4)), True)
                exact(log["symbol"], np.arange(32) % 4, "delayed symbols")
                exact(log["gap"], np.repeat([4, 7], 16), "delay lengths")
                exact(log["success"], labels[j, log["symbol"]] == log["action"],
                      "delay score")
                if arm == "cue_erased":
                    require(not log["pre"].any(), "cue erasure")
                counts["delay_probes"] += 1
                counts["delay_decisions"] += len(log)
                counts["delay_reported_checks"] += pair["checks"]
        s = events["success"].mean(axis=-1)
        summary = dict(acquisition=(s[0, 0]+s[1, 1])/2, retention=s[1, 0],
                       a_after_a=s[0, 0], b_after_b=s[1, 1], b_after_a=s[0, 1],
                       route0=events["routing"][..., 0].mean(), checks=256)
        require(data["delay"][arm] == summary, "delay summary")


def verify_one(path):
    seed = int(path.stem)
    meta = json.loads(path.with_suffix(".json").read_text())
    payload = path.read_bytes()
    require(meta["seed"] == seed and meta["size"] == len(payload) and
            sha256(payload).hexdigest() == meta["sha256"], "archive checksum")
    data = pickle.loads(zlib.decompress(payload))
    require(data["seed"] == seed, "checkpoint seed")
    counts = Counter()
    layouts = {"training": []}
    navigation(data, counts, layouts)
    delayed(data, counts)
    metrics, tape = run_information(seed)
    require(metrics == data["info"], "information scores")
    for name, values in tape.items():
        exact(data["info_raw"][name], values, "information tape " + name)
    layouts["decoder_eval"] = tape["layout_hash"].tolist()
    counts["information_decisions"] += tape["rewards"].size
    return counts, layouts, meta["sha256"]


def verify(phase, workers):
    base = ROOT / phase
    seeds = range(152000, 152100) if phase == "final" else range(151000, 151004)
    for ext in ("json", "pklz"):
        require({p.stem for p in base.glob("*." + ext) if p.stem.isdigit()}
                == {str(s) for s in seeds}, "archive completeness " + ext)
    require(not set(seeds).intersection(FIT), "decoder fit/evaluation seed overlap")
    counts, layouts, sums = Counter(), {}, {}
    with np.load(MODEL, allow_pickle=False) as decoder:
        layouts["decoder_fit"] = [fingerprint(g, p) for g, p in
                                  zip(decoder["grids"], decoder["starts"])]
        exact(layouts["decoder_fit"], decoder["layout_hash"], "decoder fit fingerprints")
        require(len(layouts["decoder_fit"]) == 8 * len(FIT), "decoder layout count")
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        paths = [base / f"{s}.pklz" for s in seeds]
        for seed, future in zip(seeds, [pool.submit(verify_one, p) for p in paths]):
            try:
                totals, fingerprints, checksum = future.result()
            except Exception as e:
                raise RuntimeError(f"seed {seed} failed verification") from e
            counts.update(totals)
            sums[seed] = checksum
            for name, values in fingerprints.items():
                layouts.setdefault(name, []).extend(values)
    unique = {name: set(values) for name, values in layouts.items()}
    overlaps = {a + "/" + b: len(unique[a] & unique[b]) for a, b in combinations(layouts, 2)}
    return dict(phase=phase, seeds=len(seeds), passed=True, counts=dict(counts),
                layout_totals={name: len(values) for name, values in layouts.items()},
                layout_unique={name: len(v) for name, v in unique.items()},
                shared_layouts=overlaps, sha256=sums,
                decoder_sha256=sha256(MODEL.read_bytes()).hexdigest(),
                workers=workers, wall_seconds=time.monotonic()-start,
                limitation="Intermediate hashes were asserted at runtime. The archive "
                           "retains endpoint hashes and expected counts, not each digest.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("dev", "final"))
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.output and args.output.exists():
        raise FileExistsError(args.output)
    text = json.dumps(verify(args.phase, args.workers), indent=2, allow_nan=False)
    if args.output:
        with args.output.open("x") as out:
            out.write(text + "\n")
    else:
        print(text)
