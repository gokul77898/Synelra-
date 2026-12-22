"""Check the delayed preservation probe against the original evaluator."""
from copy import deepcopy
import unittest

import numpy as np

from experiments.diagnosis_delay import run_delay
from experiments.discovery_tasks import BLANK, design, response
from syntrum.diagnosis import ARMS
from syntrum.retrieval import Retrieval


class DelayTest(unittest.TestCase):
    def test_results_and_hashes(self):
        seed = 151000
        metrics, raw = run_delay(seed, ARMS)
        for arm, records in raw["probes"].items():
            self.assertEqual(metrics[arm]["checks"], 256)
            for row in raw["hashes"][arm]:
                for cell in row:
                    self.assertEqual(cell["before"], cell["after"])
                    self.assertEqual(cell["checks"], 64)
            np.testing.assert_array_equal(records["action"], records["latencies"].argmin(-1))
            for j in (0, 1):
                labels = raw["labels"][j, records[:, j]["symbol"]]
                np.testing.assert_array_equal(
                    records[:, j]["success"], records[:, j]["action"] == labels)
        self.assertFalse(raw["probes"]["cue_erased"]["pre"].any())
        self.assertTrue(raw["probes"]["auto"]["pre"].any())
        for checkpoint in raw["checkpoints"]:
            self.assertFalse(checkpoint.model_seen.any())
            np.testing.assert_array_equal(checkpoint.routing, [.98, .02])
        # Repeat retrieval_more.run's delay block independently and compare
        # every motor event, including evaluation on the unseen second skill.
        trained = Retrieval(seed, 2)
        cues, labels = design(seed)
        rng = np.random.default_rng([seed, 900])
        for k in (0, 1):
            for t in range(160):
                symbol = int(rng.integers(4))
                gap = int(rng.choice([3, 5, 6]))
                action = response(trained, cues[k], symbol, gap)
                trained.sense(BLANK, 2)
                trained.trace *= .75**2
                trained.reinforce(int(action == labels[k, symbol]))
                self.assertEqual(action, raw["training"][k, t]["action"])
            self.assertEqual(trained.digest(), raw["checkpoints"][k].digest())
            for j in (0, 1):
                probe = deepcopy(trained)
                probe.training = False
                probe.noise = np.random.default_rng([seed, 901, j])
                for t in range(32):
                    action = response(probe, cues[j], t % 4, 4 if t < 16 else 7)
                    self.assertEqual(action, raw["probes"]["auto"][k, j, t]["action"])


if __name__ == "__main__":
    unittest.main()
