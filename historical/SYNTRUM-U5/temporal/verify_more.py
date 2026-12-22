from temporal.verify import *
from temporal import ambiguity as am,context as ctxmod
for phase,start in [('ambiguity',276000),('ambiguityrep',277000)]:
    count=0
    for s in range(start,start+100):
        d,v=load_data(phase,s);off=int(np.random.default_rng([s,27513]).integers(2))
        for name,b in [('aligned',off),('incompatible',off+2)]:
            tr,te=am.tapes(s,b)
            for order in 'DH':
                k=name+order+'1'
                for q in [3,7]:
                    l=run(d[k+'w'],'dual',q,te[q])[0]
                    assert np.array_equal(l,d[k+dv.TASKS[q]])
                    count+=1
        d.close()
    print(phase,count)
for phase,start in [('context',279000),('contextrep',280000)]:
    count=0
    for s in range(start,start+100):
        d,v=load_data(phase,s)
        for a,mode in [('constant',0),('context',1),('clear',2)]:
            w=d[('context' if mode else 'constant')+'1weights']
            te=[ctxmod.tape(s,q,128,122,2) for q in d['order']]
            for order,b in [(np.arange(256),'blocks'),(d['shuffle'],'interleaved')]:
                t=tuple(np.concatenate(z)[order] for z in zip(*te))
                log,z=ctxmod.present(w,np.zeros(3),t,False,mode)
                assert np.array_equal(d[a+b+'log'],log[:,:5]) and np.array_equal(d[a+b+'trace'],z)
                count+=1
        d.close()
    print(phase,count)
