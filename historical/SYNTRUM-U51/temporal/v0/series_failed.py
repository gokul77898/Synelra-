from temporal.two import *
def compile_series():
    subprocess.run(['clang++','-O3','-std=c++17','-ffp-contract=off','-fno-strict-aliasing','-Wall','-dynamiclib','temporal/sequence.cpp','-o','temporal/sequence.dylib'],check=True)
@lru_cache(None)
def seqdll():
    l=ct.CDLL(str(Path('temporal/sequence.dylib').resolve()));p=ct.c_void_p
    l.stream.argtypes=[p]+[ct.c_int]*3+[p]*4;l.stream.restype=ct.c_double
    return l
def game(pair):
    phase,seed=pair;r=root/phase
    if (r/f'{seed}.json').exists():return
    v={};raw={};tic=time.process_time()
    order=np.random.default_rng([seed,26915]).permutation([1,2,3,7])
    raw['order']=order
    te={q:dv.environment(seed,q,69,128,2) for q in order}
    tr={q:dv.environment(seed,q,68,2400,0) for q in order}
    for a,mode in enumerate(['base','ewc','replay']):
        m=seqdll().state_size()
        def fresh():
            b=np.zeros(m);b[:1300]=init(seed,'dual');return b
        def train(b,q,tag):
            x,c,_=tr[q];l=np.zeros((2400,24,3),'h')
            g=np.random.default_rng([seed,26916,q]).random((2400,24,2))
            sec=0.
            for lo,hi in [(0,240),(240,2400)]:
                sec+=seqdll().stream(*ptr(b),a,int(q),hi-lo,*ptr(x[lo:],c[lo:],g[lo:],l[lo:]))
                if not lo:v[tag+'early']=probe(b,q)
            v[tag+'cpu']=sec
            assert np.isfinite(b).all()
            raw[tag+'actions']=l[:,:x[0,0],1].astype('u1');raw[tag+'w']=b[:1300].copy()
            if a==0 and phase=='seqdev':
                w=init(seed,'dual')
                if 'ind' in tag:
                    ref=run(w,'dual',q,tr[q],True)[0]
                    assert np.array_equal(ref,l[:,:x[0,0]]) and np.array_equal(w,b[:1300])
        def probe(b,q,tag=None):
            original=digest(b.tobytes())
            l,_,_=run(b[:1300],'dual',q,te[q])
            assert original==digest(b.tobytes())
            if tag is not None:raw[tag+'probe']=l
            return dv.unit(q,l)
        b=fresh();acq=[];cold=[];fwd=[];end=[];times=[]
        for j,q in enumerate(order):
            task=dv.TASKS[q];k=mode+task;ind=k+'ind'
            c=fresh();train(c,q,ind);v[ind]=probe(c,q,ind)
            train(b,q,k);times.append(v[k+'cpu'])
            for t in order[:j+1]:
                h=k+'on'+dv.TASKS[t];v[h]=probe(b,t,h)
            v[k]=v[k+'on'+task]
            if not j:assert v[k]==v[ind] and np.array_equal(c,b)
            else:fwd.append(v[k+'early']-v[ind+'early'])
            acq.append(v[k]);cold.append(v[ind])
        for q in order:end.append(v[k+'on'+dv.TASKS[q]])
        raw[mode+'state']=b
        v[mode+'first']=np.mean(acq);v[mode+'cold']=np.mean(cold);v[mode+'end']=np.mean(end)
        v[mode+'back']=np.mean(np.subtract(end[:-1],acq[:-1]))
        v[mode+'forward']=np.mean(fwd);v[mode+'train']=sum(times)
        v[mode+'all']=int(min(end)>.7)
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,seed,v,raw);return seed
def analyze_sequence(v,phase):
    x={}
    for a in ['base','ewc','replay']:
        for key in ['back','forward']:x['effect'+a+key]=v[a+key]
        x['retained'+a]=v[a+'end']-.70
        x['acquisition'+a]=v[a+'first']-v[a+'cold']
        if a!='base':
            for k in ['back','end','first']:x['gain'+a+k]=v[a+k]-v['base'+k]+(.02 if k=='first' else 0)
    stats(v,x,phase)
    for a in ['base','ewc','replay']:print(a,*[round(v[a+k].mean(),4) for k in ['cold','first','end','back','forward','all','train']])
if __name__=='__main__':
    if len(sys.argv)==1:
        compile_series();v=batch('seqdev',269000,game,4);analyze_sequence(v,'seqdev')
    else:
        lock();subprocess.run(['shasum','-a','256','-c','series.lock'],check=True)
        for phase,start in [('series',270000),('seriesrep',271000)]:
            analyze_sequence(batch(phase,start,game),phase)
