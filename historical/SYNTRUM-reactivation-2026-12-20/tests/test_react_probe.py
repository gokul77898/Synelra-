"""Run actual pre-update snapshots through the stored-activity and navigation assays."""
from copy import deepcopy
import unittest

import numpy as np
from experiments.react_probe import (analysis, build, collect, doses, memory, outcome, reactivate,
                                     rules, run_probe, unpack, verify_memory)
from syntrum.diagnosis import guard


class ReactProbeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from experiments.correct_kernel import LIB
        if not LIB.exists():
            build()
        cls.d=collect(181000)

    def test_actual_memory(self):
        hist=np.concatenate(self.d['training']).reshape(-1)
        for e in self.d['events']:
            b=e['before']
            verify_memory(b,hist)
            x,c,p=memory(b)
            q,kl=reactivate(b,b.bank)
            for j in (2,75,158):
                v=x[j]@(c[j,0]*b.bank[0]+c[j,1]*b.bank[1])
                target=np.exp(v)/np.exp(v).sum()
                np.testing.assert_allclose(target,q[j],rtol=1e-13)
                self.assertAlmostEqual((p[j]@np.log(p[j]/target)),kl[j],places=12)
        corrupt=deepcopy(b)
        corrupt.memory[0,1]['reward']+=1
        with self.assertRaises((RuntimeError,AssertionError,ValueError)):
            verify_memory(corrupt,hist)

    def test_whole_update(self):
        for e in self.d['events']:
            before=e['before']
            sha=guard(before)
            off,on=doses(e)
            np.testing.assert_array_equal(off.bank,before.bank)
            expected=deepcopy(before)
            expected.reinforce(e['reward'])
            np.testing.assert_array_equal(on.bank,expected.bank)
            self.assertFalse(np.shares_memory(off.bank,on.bank))
            np.testing.assert_array_equal(off.memory,on.memory)
            self.assertEqual(sha,guard(before))

    def test_matched_replay_and_endpoints(self):
        e=deepcopy(self.d['events'][8])
        e.update(run_probe(181000,e))
        tr=unpack(e)
        self.assertEqual(tr.shape,(len(rules(e['stage'])),2,8,16,100,2))
        np.testing.assert_array_equal(tr[:,0,:,:,0,0],tr[:,1,:,:,0,0])
        paid=tr[...,1]>>3
        walls=(tr[...,1]>>2)&1
        actual=(paid-.03-.2*walls).sum(-1).mean((2,3))
        measured=outcome(181000,e)
        self.assertAlmostEqual(measured['current'],actual[0,1]-actual[0,0])
        self.assertAlmostEqual(measured['previous'],(actual[1:,1]-actual[1:,0]).mean())
        self.assertAlmostEqual(measured['kl_change'],measured['kl_after']-measured['kl_before'])


if __name__=='__main__':
    unittest.main()
