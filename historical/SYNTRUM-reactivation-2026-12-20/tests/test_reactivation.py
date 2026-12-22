"""Intervention tests on live recorded development histories only."""
import unittest
from copy import deepcopy
import numpy as np
from syntrum.reactivation import Reactivation,OFFLINE,response_probs
from syntrum.diagnosis import check,guard,frozen
from experiments.diagnosis_trial import episode
from experiments.diagnosis_world import world,RULES
from experiments.motor_trial import convert
from syntrum.motor import make
from syntrum.rule_adaptation import RateController

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.seed=181002
        self.b=Reactivation(self.seed,'none')
        log=[episode(self.b,world(self.seed,0,j,False),RULES[0])[0] for j in range(10)]
        self.log=np.concatenate(log)

    def test_correct_history(self):
        b=self.b
        self.assertEqual(b.filled,192)
        self.assertEqual(len(set(b.memory[:,1]['id'])),192)
        for old,x in b.memory:
            target=self.log[x['id']-1]
            self.assertEqual(x['action'],target['action'])
            self.assertEqual(x['reward'],target['reward'])
            np.testing.assert_array_equal(x['prob'].astype('f4'),target['motor_p'])
            self.assertEqual(old['id'],0 if (x['id']-1)%24==0 else x['id']-1)
        clean=make(self.seed,'importance')
        log=np.concatenate([episode(clean,world(self.seed,0,j,False),RULES[0])[0] for j in range(10)])
        np.testing.assert_array_equal(self.log,log)
        np.testing.assert_array_equal(clean.bank,b.bank)

    def test_motor_causality(self):
        b=self.b
        b.mode='reactivation'
        no=deepcopy(b);no.mode='none'
        # Play the same new episode through both controllers up to the first write.
        w=world(self.seed,0,10,False)
        for q in (b,no): q.reset_episode()
        for t in range(6):
            a=b.fire(w.obs());self.assertEqual(a,no.fire(w.obs()))
            _,r,_=w.step(a)
            b.reinforce(r);no.reinforce(r)
        self.assertTrue(np.any(b.bank!=no.bank))
        np.testing.assert_array_equal(b.models,no.models)
        # Replace precisely these banks. Under common clocks the prior responses must return.
        restored=deepcopy(b);restored.bank[:]=no.bank
        observations=b.memory[:b.filled,1]
        p=response_probs(observations,b.bank)
        z=response_probs(observations,no.bank)
        self.assertGreater(float(np.abs(p-z).max()),0.)
        np.testing.assert_array_equal(z,response_probs(observations,restored.bank))
        for net in (b,no,restored): net.reset_episode()
        for obs in self.log['obs'][:20]:
            a=no.fire(obs);self.assertEqual(a,restored.fire(obs))
            np.testing.assert_array_equal(no.motor_potential,restored.motor_potential)
            b.fire(obs)

    def test_offline_frozen(self):
        b=self.b
        for mode in OFFLINE:
            x=deepcopy(b)
            for i in range(24): x.reactivate(mode,recent_index=i)
            self.assertEqual(x.steps,b.steps)
            self.assertEqual(x.noise.bit_generator.state,b.noise.bit_generator.state)
            np.testing.assert_array_equal(x.memory,b.memory)
            self.assertEqual(np.array_equal(x.bank,b.bank),mode=='sham')
        q=frozen(convert(b),'auto',[181002,5])
        h=guard(q)
        episode(q,world(181002,10100,0,True),RULES[1],h)
        check(q,h)
        q.memory=q.memory.copy();q.memory['reward'][0,1]+=.5
        with self.assertRaises(RuntimeError): check(q,h)
