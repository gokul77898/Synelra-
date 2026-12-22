from temporal.verify import load_data
from temporal.context import *
for phase,start in [('switches',282000),('switchesrep',283000)]:
    count=0
    for s in range(start,start+100):
        d,v=load_data(phase,s)
        test=[tape(s,q,256,156,2) for q in d['order']]
        for key in v:
            if not key.startswith(('context','constant')):continue
            t=tuple(np.stack(z)[d[key+'schedule'],np.arange(256)] for z in zip(*test))
            mode=int(key.startswith('context'))
            w=d[('context' if mode else 'constant')+'state']
            l,z=present(w,np.zeros(3),t,False,mode)
            assert np.array_equal(l[:,:5],d[key+'test']) and np.array_equal(z,d[key+'trace'])
            assert v[key]==l[:,:,2].sum()/25600
            count+=1
        d.close()
    print(phase,count)
