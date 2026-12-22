"""Examiner only. Same mappings and seed streams as rule_adaptation_trial.world."""
import numpy as np
from experiments.connectivity_trial import obstacle_world

RULES = ((0, 1, 2, 3), (2, 3, 0, 1), (1, 0, 2, 3))
SEQUENCE = (0, 1, 0, 1, 2, 0)


def world(seed, stage, episode, held):
    stream = int(np.random.SeedSequence([seed, 400, stage, episode, int(held)]).generate_state(1, dtype=np.uint64)[0])
    return obstacle_world(stream, held)
