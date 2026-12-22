from temporal.two import *
def compile_context():
    subprocess.run(['clang++','-O3','-std=c++17','-ffp-contract=off','-fno-strict-aliasing','-Wall','-dynamiclib','temporal/context.cpp','-o','temporal/context.dylib'],check=True)
@lru_cache(None)
def ctx():
    l=ct.CDLL(str(Path('temporal/context.dylib').resolve()))
    l.prior.argtypes=[ct.c_void_p]*2+[ct.c_int]*3+[ct.c_void_p]*5
    return l
def tape(seed,q,n,stage,split):
    x,c,_=dv.environment(seed,q,stage,n,split)
    return np.full(n,q,'u1'),x,c
def present(w,h,t,train,mode):
    q,x,c=t;n=len(q);b=w.copy()
    l=np.zeros((n,24,3),'h');d=np.zeros((n,8),'f')
    assert w.shape==(5200,) and h.shape==(3,) and x.shape==(n,96) and c.shape==(n,24,4)
    assert ctx().prior(*ptr(w,h),n,train,mode,*ptr(q,x,c,l,d))==n
    assert np.isfinite(w).all() and (train or digest(w.tobytes())==digest(b.tobytes()))
    return l,d
def job3(pair):
    phase,seed=pair;r=root/phase
    if (r/f'{seed}.json').exists():return
    v={};raw={};tic=time.process_time()
    rng=np.random.default_rng([seed,27811]);o=rng.permutation([3,7])
    tr=[tape(seed,q,2400,121,0) for q in o]
    te=[tape(seed,q,128,122,2) for q in o]
    ids=np.repeat(np.arange(2),128);random=rng.permutation(256)
    for mode,a in enumerate(['constant','context']):
        w=np.random.default_rng([seed,27822]).normal(0,.02,5200)
        h=np.zeros(3)
        for i,t in enumerate(tr):
            l,d=present(w,h,t,True,mode)
            raw[a+str(i)+'train']=l[:,:,1].astype('u1');raw[a+str(i)+'weights']=w.copy()
            raw[a+str(i)+'memory']=h.copy()
            v[a+str(i)+'train']=l[-240:,:,2].sum()/24000
        for order,b in [(np.arange(256),'blocks'),(random,'interleaved')]:
            t=tuple(np.concatenate(z)[order] for z in zip(*te))
            for key,cut in ([(a,mode)] if mode==0 else [(a,mode),('clear',2)]):
                k=key+b;l,d=present(w,np.zeros(3),t,False,cut)
                raw[k+'log']=l[:,:5].copy();raw[k+'trace']=d
                y=l[:,:,2].sum(1)*.01;old=ids[order]==0
                v[k]=y.mean();v[k+'old']=y[old].mean();v[k+'new']=y[~old].mean()
                if b=='blocks':v[k+'onset']=y[[0,128]].mean();v[k+'rest']=np.delete(y,[0,128]).mean()
        raw['order']=o;raw['shuffle']=random
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,seed,v,raw);return seed
def compare(v,phase):
    x={}
    for b in ['blocks','interleaved']:
        for k in ['constant','clear']:x[b+k]=v['context'+b]-v[k+b]
        x[b+'target']=v['context'+b]-.70
        for a in ['constant','context','clear']:print(a,b,v[a+b].mean())
    x['orderbenefit']=v['contextblocks']-v['contextinterleaved']
    stats(v,x,phase)
if __name__=='__main__':
    if len(sys.argv)==1:
        compile_context();compare(batch('ctxdev',278000,job3,6),'ctxdev')
    else:
        lock();subprocess.run(['shasum','-a','256','-c','context.lock'],check=True)
        for phase,start in [('context',279000),('contextrep',280000)]:compare(batch(phase,start,job3),phase)
