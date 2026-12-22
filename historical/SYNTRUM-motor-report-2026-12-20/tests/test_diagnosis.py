from copy import deepcopy
import pickle
import unittest
import numpy as np
from experiments.diagnosis_world import RULES, world
from experiments.diagnosis_trial import episode, selected
from syntrum.diagnosis import ARMS, Retrieval, check, frozen, guard


class DiagnosisTest(unittest.TestCase):
    def setUp(self):
        self.b = Retrieval(151001)
        for i in range(6):
            episode(self.b, world(151001, i, 0, False), RULES[i%3])

    def test_reference_auto(self):
        ref = deepcopy(self.b)
        ref.training = False
        b = frozen(self.b, 'auto', [22])
        h = guard(b)
        for ep in range(3):
            w = world(151001, 7001, ep, True)
            for x,y in zip(episode(ref,deepcopy(w),RULES[ep])[0], episode(b,w,RULES[ep],h)[0]):
                self.assertEqual(x.tobytes(),y.tobytes())
            for name in ('routing','bank','models','predictor','contacts','model_loss','weight'):
                np.testing.assert_array_equal(getattr(ref,name),getattr(b,name))

    def test_protection(self):
        for arm in ARMS:
            b = frozen(self.b,arm,[22])
            h = guard(b)
            for field in ('contacts','bank','bank_predictor','model_offset','models','slow','predictor','importance','model_loss'):
                with self.assertRaises(ValueError):
                    getattr(b,field).flat[0] = 0
            for ep in range(2):
                episode(b,world(151001,7001,ep,True),RULES[ep],h)
            self.assertEqual(h,guard(frozen(pickle.loads(pickle.dumps(self.b)),arm,[22])))
            for key in ('drive','steps','new_hidden_parameter'):
                old = getattr(b,key,None)
                setattr(b,key,42)
                with self.assertRaises(RuntimeError):
                    check(b,h)
                if old is not None:
                    setattr(b,key,old)
                else:
                    delattr(b,key)
            b.weight[0,0] += 1.
            with self.assertRaises(RuntimeError):
                check(b,h)

    def test_matched_noise_and_interventions(self):
        w = world(151001,7001,0,True)
        logs = {}
        for arm in ARMS:
            b = frozen(self.b,arm,[22])
            logs[arm] = episode(b,deepcopy(w),RULES[0],guard(b))[0]
        for arm,z in logs.items():
            np.testing.assert_allclose(z['latencies']*np.exp(z['potential']),
                                       logs['auto']['latencies']*np.exp(logs['auto']['potential']),rtol=1.e-6)
            if arm in ('path0','path1','equal'):
                self.assertTrue(np.all(z['route'][:,0]==dict(path0=1,path1=0,equal=.5)[arm]))
            if arm in ('random','competition'):
                self.assertTrue(np.all(np.isin(z['route'][1:,0], [0,.5,1.])))
        self.assertTrue(np.any(logs['auto']['route'][:,0] != logs['auto']['route'][0,0]))
        for arm in ('reward_history','temporal','competition','accumulator','inhibition','sensory'):
            self.assertFalse(np.array_equal(logs[arm]['route'], logs['step']['route']))
        # The diagnostic selector works from calibration alone, with no test outcomes.
        self.assertIn(selected(dict(cal={a:dict(log=logs[a][None]) for a in ['path0','path1']})), ['path0','path1'])
