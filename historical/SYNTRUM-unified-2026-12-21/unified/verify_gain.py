from unified.gain import *
from unified.reload import load
def verify():
    checklock()
    count=0
    for s in range(294000,294100):
        d,b=load('gain',s)
        t=mix(s,cat([tape(s,k,96,405,2) for k in ids]),95)
        p=network(s)[1]
        for mode,key in [(0,'standard'),(256,'limited')]:
            log,_=act((b[key+'w'],p),t,False,mode)
            assert np.array_equal(compact(t,log),b[key+'probe'])
            count+=1
            for q in (4,7):
                a=dv.TASKS[q];te=tape(s,q,128,421,2)
                for arm in ['prior','other','fresh']+(['onset'] if mode==0 else []):
                    k=key+arm+'1200'+a
                    log,_=act((b[k+'w'],p),te,False,256 if arm=='onset' else mode)
                    assert np.array_equal(compact(te,log),b[k+'probe'])
                    assert d['v'][k+a]==scores(te,log,[q])[0]
                    count+=1
        b.close()
    print(count,'gain probes matched')
if __name__=='__main__':verify()
