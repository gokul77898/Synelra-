"""Next development assay. Matched switch rates, no prediction labels sent to the policy."""
from temporal.context import *
def assay(s):
    rng=np.random.default_rng([s,28141])
    order=rng.permutation([3,7]);train=[tape(s,q,2400,155,0) for q in order]
    probes=[tape(s,q,256,156,2) for q in order]
    raw={'order':order};v={}
    base=np.random.default_rng([s,27822]).normal(0,.02,5200)
    for mode,a in enumerate(['constant','context']):
        w=base.copy();h=np.zeros(3)
        for i,t in enumerate(train):
            l,_=present(w,h,t,True,mode)
            raw[a+str(i)+'actions']=l[:,:,1].astype('u1')
        raw[a+'state']=w
        for p in [.0,.05,.1,.2,.35,.5,.75,1.]:
            r=np.random.default_rng([s,28142])
            index=(r.integers(2)+np.r_[0,np.cumsum(r.random(255)<p)])%2
            j=np.arange(256)
            t=tuple(np.stack(z)[index,j] for z in zip(*probes))
            l,d=present(w,np.zeros(3),t,False,mode)
            k=a+str(p);v[k]=float(l[:,:,2].sum()/25600)
            raw[k+'test']=l[:,:5];raw[k+'trace']=d;raw[k+'schedule']=index.astype('u1')
    return v,raw
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,default=281000)
    parser.add_argument('--count',type=int,default=6)
    arg=parser.parse_args()
    assert 281000<=arg.start<arg.start+arg.count<=281100
    r=root/'hazard_dev';r.mkdir(exist_ok=True)
    for seed in range(arg.start,arg.start+arg.count):
        if (r/f'{seed}.json').exists():continue
        v,raw=assay(seed);save(r,seed,v,raw);print(seed,v)
