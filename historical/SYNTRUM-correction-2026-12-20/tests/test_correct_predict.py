"""Prediction checks on the real recorded development cohort only."""
import unittest
import numpy as np
from experiments import correct_predict as cp


@unittest.skipUnless((cp.ROOT/'dev/events.csv').exists(),'collect development traces first')
class PredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=[r for r in cp.load('dev') if int(r['horizon'])==100]
        cls.train=[r for r in cls.rows if int(r['seed'])<171002]
        cls.test=[r for r in cls.rows if int(r['seed'])==171002]
        cls.model=cp.fit_one(cls.train)

    def test_model_only_local(self):
        self.assertEqual(len(cp.NAMES),20)
        self.assertTrue(all(k.startswith('x_') for k in cp.NAMES))
        local=[{k:r[k] for k in cp.NAMES} for r in self.test]
        actual,reg=cp.predict(local,self.model)
        expected,ref=cp.predict(self.test,self.model)
        for k,m in expected.items():
            for name in m:
                np.testing.assert_array_equal(m[name],actual[k][name])
        for k,v in ref.items():
            np.testing.assert_array_equal(v,reg[k])
        np.testing.assert_allclose(cp.design(self.train,self.model['local'])[:,1:].mean(0),0,atol=1.e-12)

    def test_measured_scores(self):
        y,_=cp.targets(self.rows)
        pred,_=cp.predict(self.rows,self.model)
        summary=cp.summary(y,pred,np.ones(len(self.rows),bool))
        seeds=np.unique([r['seed'] for r in self.rows],return_inverse=True)[1]
        draws=np.random.default_rng(170218).multinomial(3,np.ones(3)/3,size=100)
        for name in cp.PRIMARY:
            k=cp.K[name]
            v=y[name]
            self.assertEqual(summary[name]['n'],np.count_nonzero(v))
            for method in ['local','simple']:
                score=np.mean([(pred[name][method][v==i]==i).mean() for i in range(1,k+1)])
                self.assertAlmostEqual(score,summary[name][method]['macro_recall'])
            m,tests=cp.infer(v,pred[name],self.model['support'][name],seeds,draws,k)
            self.assertFalse(m['supported'])
            self.assertEqual(tests['chance']['p'],1.)

    def test_intercept_and_penalty(self):
        x=cp.design(self.train,self.model['local'])
        y,d=cp.targets(self.train)
        z=np.array(self.model['local']['continuous'])
        penalty=z.copy()
        penalty[0,:]=0
        derivative=x.T@(x@z-d)/len(x)+.1*penalty
        np.testing.assert_allclose(derivative,0,atol=1e-12)
        self.assertTrue(np.all((y['strict']==5)|(y['strict']==y['five'])))

if __name__=='__main__':
    unittest.main()
