from unittest import TestCase
import numpy as np
from experiments.motor_audit import record, decompose, matrices, CELLS
from experiments.diagnosis_trial import train
from syntrum.diagnosis import guard


class MotorAuditTests(TestCase):
    def test_actual_training_identity_and_support(self):
        raw = record(161001)
        parents, logs = train(161001)
        z = decompose(raw)
        for i, (parent, log) in enumerate(zip(parents, logs)):
            self.assertEqual(guard(parent),guard(raw['parents'][i]))
            np.testing.assert_array_equal(log.ravel(),raw['logs'][i]['events'])
        for name in CELLS:
            _,sel = matrices(raw,z,name)
            for col in ('lesion','damage','shared'):
                np.testing.assert_array_equal(sel[col].sum(1),sel[col+'_random'].sum(1))
            self.assertEqual(sel['event_index'].shape,sel['control_index'].shape)
        # Direct softmax with and without a contact, independent of the
        # closed-form deletion effect used for all recorded successes.
        stage = raw['logs'][0]
        prior = np.concatenate((raw['start'][None],stage['weight'][:-1]))
        e = stage['events']
        x = np.rint(e['pre'].astype(float)*3)/3
        estimated = np.zeros((2,30))
        for t in np.flatnonzero(z[0]['success']):
            p = stage['prob'][t]
            a = e['action'][t]
            for bank in range(2):
                for edge,(i,j) in enumerate(raw['edges']):
                    u = np.log(p)
                    u[j] -= prior[t,bank,edge]*e['route'][t,bank]*x[t,i]
                    v = np.exp(u)
                    estimated[bank,edge] += np.log(p[a])-np.log(v[a]/v.sum())
        np.testing.assert_allclose(estimated/z[0]['success'].sum(),z[0]['support'],atol=1e-12)
