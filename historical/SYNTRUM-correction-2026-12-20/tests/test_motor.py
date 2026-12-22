import unittest
from copy import deepcopy
import numpy as np
from syntrum.motor import make, ARMS
from syntrum.retrieval import Retrieval
from syntrum.diagnosis import guard,check,frozen
from experiments.motor_trial import convert
from experiments.diagnosis_world import world


class MotorTests(unittest.TestCase):
    def test_exact_support(self):
        b = make(161003,'selective')
        w = world(161003,0,0,False)
        for _ in range(24):
            a = b.fire(w.obs())
            support = b.support()
            for k,i,j in np.argwhere(np.broadcast_to(b.contacts, b.bank.shape)):
                alternative = b.motor_potential.copy()
                alternative[j] -= b.routing[k]*b.pre[i]*b.bank[k,i,j]
                p = np.exp(alternative)
                self.assertAlmostEqual(support[k,i,j],np.log(b.probabilities[a]/(p[a]/p.sum())),places=12)
            b.reinforce(w.step(a)[1])

    def test_unmodified_when_no_importance(self):
        # Clear only the importance estimate before each update. The new
        # training implementation must reduce exactly to the reference.
        a = make(161001,'balanced')
        b = Retrieval(161001)
        for ep in range(3):
            a.reset_episode()
            b.reset_episode()
            w = world(161001,0,ep,False)
            for _ in range(24):
                command = b.fire(w.obs())
                self.assertEqual(a.fire(w.obs()),command)
                r = w.step(command)[1]
                a.protect_evidence.fill(0.)
                a.reinforce(r)
                b.reinforce(r)
                for k in ['routing','bank','bank_tag','models','model_offset','predictor','weight','drive']:
                    np.testing.assert_array_equal(getattr(a,k),getattr(b,k))

    def test_individual_switches(self):
        for arm in ARMS:
            b = make(161000,arm)
            w = world(161000,0,0,False)
            for _ in range(24):
                a = b.fire(w.obs())
                r = w.step(a)[1]
                old = deepcopy(b)
                b.reinforce(r)
                if arm=='inactive':
                    np.testing.assert_array_equal(b.bank[b.routing<.1],old.bank[b.routing<.1])
                if arm=='activity':
                    g = (r-old.predicted_reward)*(.6*old.bank_tag+old.routing[:,None,None]*old.trace)
                    np.testing.assert_allclose(b.bank,np.clip(old.bank+.38*old.routing[:,None,None]*g,-5,5))
                if arm=='trace':
                    ratio = np.minimum(1., b.routing / np.maximum(1.e-12,old.protect_prev))
                    np.testing.assert_allclose(b.bank_tag,.6*ratio[:,None,None]*old.bank_tag+b.routing[:,None,None]*old.trace)
            q = frozen(convert(b),'auto',[161000,88])
            h = guard(q)
            for _ in range(12):
                a = q.fire(w.obs())
                q.reinforce(w.step(a)[1])
                check(q,h)
            self.assertEqual(h,guard(q))
            self.assertEqual(q.contacts.sum(),30)
