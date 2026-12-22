"""Independent comparisons with historical Python simulation on real dev runs."""
from copy import deepcopy
import unittest
import numpy as np
from experiments.correct_trial import sample, branches, rollout, metrics, tapes, unpack, label
from experiments.correct_kernel import build, evaluate
from experiments.diagnosis_world import RULES
from experiments.motor_trial import convert
from syntrum.diagnosis import frozen, guard, check

def reference(b,worlds,seed,mapping):
    """Get actual random draws via matching generator and observed food replacement."""
    clocks=np.random.default_rng(seed).standard_exponential((1,100,4))
    ranks=np.zeros((1,100),dtype='u1')
    trace=[]; activity=[]
    probe=frozen(convert(b),'auto',seed)
    probe.noise=np.random.default_rng(seed)
    h=guard(probe)
    for t in range(100):
        if t%24==0:
            w=deepcopy(worlds[t//24])
            probe.reset_episode()
        x=w.obs()
        a=probe.fire(x)
        activity.append(np.r_[probe.pre,probe.routing,probe.motor_potential])
        tile=x[mapping[a]]
        trace.append([sum(z*3**i for i,z in enumerate(x)),a+4*(tile==1)+8*w.pending])
        grid=w.grid.copy()
        _,r,_=w.step(mapping[a])
        if tile==2:
            # Before collection the destination held food. The old empty cells
            # are exactly the candidates, including the player's old position.
            cells=np.flatnonzero(grid.ravel()==0)
            assert len(cells)==17
            rank=np.flatnonzero(w.grid.ravel()[cells]==2)
            assert len(rank)==1
            ranks[0,t]=rank.item()
        probe.reinforce(r)
        check(probe,h)
    oracle,detail=evaluate(b,worlds,clocks,ranks,mapping,diagnostic=True)
    np.testing.assert_array_equal(trace,oracle[0])
    np.testing.assert_array_equal(np.asarray(activity)[:,:12],detail[0,:,:12])
    np.testing.assert_allclose(activity,detail[0],atol=1.e-11,rtol=0)
    return float(np.abs(activity-detail[0]).max())

class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.runs=[sample(171001,a) for a in ('importance','ewc')]
    def test_original_simulator(self):
        worst=0.
        for d in self.runs:
            for i in (0,5,9):
                e=d['events'][i]
                worlds=tapes(d['seed'],i,0)[0]
                for j,b in enumerate(branches(e)):
                    for k,m in enumerate(RULES):
                        worst=max(worst,reference(b,worlds,[171001,i,j,k,313],m))
        print('Matched 5400 decisions and all firing fractions. Max route/potential discrepancy',worst)
    def test_branches(self):
        for d in self.runs:
            for e in d['events']:
                b=e['pre']
                raw,mid,full=branches(e)
                ix=e['index']
                self.assertEqual(raw.bank[ix],b.bank[ix])
                self.assertEqual(full.bank[ix]-b.bank[ix],e['features']['x_step'])
                self.assertAlmostEqual(mid.bank[ix],.5*(raw.bank[ix]+full.bank[ix]))
                self.assertTrue(b.training)
                self.assertEqual(len({guard(v) for v in (raw,mid,full)}),3)
                for v in (raw,mid,full):
                    self.assertFalse(v.bank.flags.writeable)
                    self.assertFalse(v.training)
                for name in ('models','drive','predictor','bank_tag','routing','model_loss'):
                    np.testing.assert_array_equal(getattr(raw,name),getattr(full,name))
    def test_outcomes(self):
        e=self.runs[0]['events'][9]
        rollout(171001,e)
        trace=unpack(e)
        for j,m in enumerate(metrics(171001,'importance',e)):
            v=trace[...,:m['horizon'],1]
            score=((v>>3)-.03-.2*((v>>2)&1)).sum(-1).mean((2,3))
            self.assertAlmostEqual(m['current'],score[0,2]-score[0,0])
            self.assertAlmostEqual(m['previous'],(score[1:,2]-score[1:,0]).mean())
            self.assertAlmostEqual(m['half_previous'],(score[1:,1]-score[1:,0]).mean())
            self.assertEqual(m['label'],label(m['current'],m['previous']))
        self.assertEqual([label(a,b) for a,b in [(1,1),(1,-1),(-1,1),(-1,-1),(0,1)]],[1,2,3,4,5])
if __name__=='__main__': unittest.main()
