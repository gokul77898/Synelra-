"""First attempted move in each new layout. Paired frozen counterfactual on collision."""
from temporal.stats import *
from syntrum.mistakes import MistakeController,Config
from syntrum.world import World
def experiment(seed):
    cfg=Config(sensory='adaptive',credit='trace')
    data=[]
    for j in range(64):
        w=World([seed,2689,j])
        net=MistakeController(seed+j*1000,cfg)
        o=w.obs();a=net.fire(o);before=net.weight.copy()
        p=net.probabilities.copy();pre=net.pre.copy();z=net.trace.copy()
        _,r,_=w.step(a)
        net.reinforce(r)
        assert np.allclose(net.weight,np.clip(before+.38*r*z,-5,5)*net.contacts)
        net.reset_episode();net.fire(o)
        assert np.array_equal(pre,net.pre)
        data.append(np.r_[o,a,r,p,net.probabilities,pre,z.ravel(),before.ravel(),net.weight.ravel()])
    d=np.array(data);np.savez_compressed(root/'correction'/str(seed),trials=d)
    ix=np.where(d[:,5]<-.2)[0];a=d[ix,4].astype(int)
    return [d[ix,6+a].mean(),d[ix,10+a].mean(),len(ix)]
if __name__=='__main__':
    (root/'correction').mkdir(exist_ok=True)
    if 'final' not in sys.argv:print(experiment(261015))
    else:
        rows=np.array([experiment(i) for i in range(265000,265100)])
        stats(dict(before=rows[:,0],after=rows[:,1],collisions=rows[:,2]),dict(reduction=rows[:,0]-rows[:,1]),'correction')
