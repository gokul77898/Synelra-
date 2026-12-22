"""Preservation test on the historical delayed-cue benchmark.

As in retrieval_more, this is independent A/B training from scratch. One
response ends a trial. The next cue resets the previous transition before
the next decision, so this tests within-trial neural memory, with no
cross-trial outcome evidence for routing. The cue erasure control removes
sensory activity immediately before the blank motor decision.
"""

from copy import deepcopy

import numpy as np

from experiments.discovery_tasks import BLANK, design, response
from syntrum.diagnosis import check, frozen, guard
from syntrum.retrieval import Retrieval


EVENT = np.dtype([
    ("symbol", "u1"), ("gap", "u1"), ("action", "u1"), ("success", "u1"),
    ("pre", "f8", 12), ("routing", "f8", 2), ("potential", "f8", 4),
    ("latencies", "f8", 4), ("prediction", "f8"),
])


def _record(log, i, brain, symbol, gap, action, success):
    log[i] = (
        symbol, gap, action, success, brain.pre, brain.routing,
        brain.motor_potential, brain.latencies, brain.predicted_reward,
    )


def _erase_response(brain, cue, symbol, gap):
    # Same stimulation and blank delay as continual.response for gap > 0.
    outcome = brain.outcome_trace
    brain.reset_episode()
    brain.outcome_trace = outcome
    brain.sense(np.r_[cue, symbol // 2, symbol % 2], 5)
    brain.sense(BLANK, gap)
    brain.voltage.fill(0)
    brain.recurrent_current.fill(0)
    return brain.fire(BLANK)


def run_delay(seed, arms):
    """Return per-arm scores and raw training, frozen probes and hashes.

    Probe axes are [last trained skill, tested skill, trial]. The original
    matched motor-noise streams are retained for exact historical comparison.
    Independent route noise is identically seeded for every branch.
    """
    arms = (*arms, "cue_erased")
    if len(set(arms)) != len(arms):
        raise ValueError("Duplicated delayed-response arm")
    trained = Retrieval(seed, 2)
    rng = np.random.default_rng([seed, 900])
    cues, labels = design(seed)
    training = np.empty((2, 160), dtype=EVENT)
    probes = {arm: np.empty((2, 2, 32), dtype=EVENT) for arm in arms}
    hashes = {arm: [[None, None], [None, None]] for arm in arms}
    checkpoints = []
    for k in (0, 1):
        for t in range(160):
            symbol = int(rng.integers(4))
            gap = int(rng.choice([3, 5, 6]))
            action = response(trained, cues[k], symbol, gap)
            reward = int(action == labels[k, symbol])
            _record(training[k], t, trained, symbol, gap, action, reward)
            trained.sense(BLANK, 2)
            trained.trace *= .75**2
            trained.reinforce(reward)
        checkpoints.append(deepcopy(trained))

        for arm in arms:
            erase = arm == "cue_erased"
            respond = _erase_response if erase else response
            for j in (0, 1):
                brain = frozen(trained, "auto" if erase else arm, [seed, 902])
                # continual.response preserves this background state across
                # trial resets, including the first probe after acquisition.
                brain.outcome_trace = trained.outcome_trace
                brain.noise = np.random.default_rng([seed, 901, j])
                before = guard(brain)
                checks = 0
                for t in range(32):
                    symbol = t % 4
                    gap = 4 if t < 16 else 7
                    check(brain, before)
                    checks += 1
                    action = respond(brain, cues[j], symbol, gap)
                    check(brain, before)
                    checks += 1
                    success = int(action == labels[j, symbol])
                    _record(probes[arm][k, j], t, brain, symbol, gap, action, success)
                after = guard(brain)
                if before != after:
                    raise RuntimeError(f"Delayed probe changed learned state {seed, arm, k, j}")
                hashes[arm][k][j] = dict(before=before, after=after, checks=checks)

    metrics = {}
    for arm, events in probes.items():
        scores = events["success"].mean(axis=-1)
        metrics[arm] = dict(
            acquisition=float(np.diag(scores).mean()),
            retention=float(scores[1, 0]),
            a_after_a=float(scores[0, 0]), b_after_b=float(scores[1, 1]),
            b_after_a=float(scores[0, 1]),
            route0=float(events["routing"][..., 0].mean()),
            checks=sum(h["checks"] for row in hashes[arm] for h in row),
        )
    raw = dict(seed=seed, cues=cues[:2], labels=labels[:2], training=training,
               probes=probes, checkpoints=checkpoints, hashes=hashes)
    return metrics, raw
