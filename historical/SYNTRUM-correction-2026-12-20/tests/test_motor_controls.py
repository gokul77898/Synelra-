"""Verify both adapted continual-learning controls on live navigation."""
import pickle
import unittest
import numpy as np

from experiments.diagnosis_world import world
from syntrum.diagnosis import check, frozen, guard
from syntrum.motor_controls import control_update, init_control
from syntrum.retrieval import Retrieval


class MotorControlsTest(unittest.TestCase):
    def check_control(self, name):
        seed = 161000
        b = Retrieval(seed)
        init_control(b, name)
        anchor = b.bank.copy()
        precision = np.zeros_like(anchor)
        coeff = np.zeros_like(anchor)
        samples = []
        changed_after_window = False
        for t in range(256):
            if t % 24 == 0:
                b.reset_episode()
                env = world(seed, 0, t//24, False)
            choice = b.fire(env.obs())
            reward = env.step(choice)[1]
            score = b.routing[:, None, None] * b.trace
            gradient = (reward-b.predicted_reward) * (.6*b.bank_tag + score)
            w = b.bank.copy()
            expected = w + .38 * (gradient + coeff * (anchor-w))
            proposal = control_update(b, name, gradient, score)
            np.testing.assert_array_equal(w, b.bank)
            np.testing.assert_allclose(proposal, expected, atol=1e-14)
            self.assertEqual(t, b.steps)
            # Keep the original network's prediction, eligibility and drive updates.
            b.reinforce(reward)
            realized = np.clip(proposal, -5., 5.) * b.contacts
            if t < 128:
                np.testing.assert_allclose(b.bank, realized, atol=1e-14)
            elif np.max(abs(b.bank-realized)) > 1e-7:
                changed_after_window = True
            samples.append(score**2 if name == 'ewc' else gradient*(realized-w))
            b.bank[:] = realized
            b.weight[:] = np.einsum('k,kij->ij', b.routing, b.bank)
            if (t+1) % 128 == 0:
                if name == 'ewc':
                    precision = .95*precision + np.mean(samples,axis=0)
                else:
                    precision += np.maximum(0.,np.sum(samples,axis=0))/((realized-anchor)**2+.10)
                mean = precision.sum() / (2*b.contacts.sum())
                coeff = np.minimum(.5, .04*precision/(mean+1e-12))
                anchor = realized.copy()
                samples.clear()
                np.testing.assert_allclose(b.protect_precision, precision, atol=1e-14)
                np.testing.assert_array_equal(b.protect_anchor, anchor)
                self.assertTrue((precision > 0).any())
                self.assertFalse(b.protect_window.any())
                self.assertFalse(precision[:,~b.contacts].any())
                b = pickle.loads(pickle.dumps(b))
        self.assertTrue(changed_after_window)
        f = frozen(b,'auto',[seed,899])
        h = guard(f)
        with self.assertRaises(ValueError):
            control_update(f, name, gradient, score)
        for _ in range(8):
            action = f.fire(env.obs())
            f.reinforce(env.step(action)[1])
            check(f,h)
        f.protect_scale += 1.
        self.assertNotEqual(h,guard(f))

    def test_online_ewc(self):
        self.check_control('ewc')

    def test_si(self):
        self.check_control('si')


if __name__ == '__main__':
    unittest.main()
