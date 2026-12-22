"""S5 development only. Estimate transitions of observable endpoint signatures."""
from temporal.context import *
def sample(s):
    rng=np.random.default_rng([s,28599]);order=rng.permutation([3,7])
    w=rng.normal(0,.02,5200);h=np.zeros(3)
    for q in order:present(w,h,tape(s,q,2400,170,0),True,1)
    te=[tape(s,q,512,171,2) for q in order]
    v={};raw={'w':w,'order':order}
    for p in [.1,.5,.9]:
        r=np.random.default_rng([s,28598]);ids=(r.integers(2)+np.r_[0,np.cumsum(r.random(511)<p)])%2
        q,x,c=tuple(np.stack(z)[ids,np.arange(512)] for z in zip(*te))
        # Training of this external diagnostic readout ends after 256 episodes.
        # It receives only the three actually observed terminal receptor values.
        k=str(p);raw[k+'schedule']=ids
        h=np.zeros(3);R=np.zeros((3,4))
        outcomes=[]
        for i in range(512):
            prev=h.copy()
            z=np.r_[1,prev]
            predicted=np.clip(R@z,-1.,1.)
            packet=(q[i:i+1],x[i:i+1],c[i:i+1])
            observed,_=present(w,h,packet,False,1)
            if i<256:
                R+=.045*np.outer(h-predicted,z)
                if i==255:raw[k+'R']=R.copy()
            else:
                # The probe prediction was computed before that episode.
                proposed,_=present(w,predicted.copy(),packet,False,1)
                assert np.array_equal(R,raw[k+'R'])
                outcomes.append([*prev,*predicted,*h,observed[:,:,2].sum(),proposed[:,:,2].sum()])
        raw[k+'test']=np.array(outcomes);v[k]=list(np.mean(outcomes,axis=0)[-2:]/100)
    return v,raw
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--count',type=int,default=6)
    args=parser.parse_args()
    assert 1<=args.count<=12
    r=root/'forecastdev';r.mkdir(exist_ok=True)
    for s in range(285000,285000+args.count):
        if not (r/f'{s}.json').exists():
            v,b=sample(s);save(r,s,v,b);print(s,v)
