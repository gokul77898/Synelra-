from temporal.lab import *
modes=['original','contrast','slower','past','present']
def compile_pred():
    subprocess.run(['clang++','-O3','-Wall','-std=c++17','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/predict.cpp','-o','temporal/predict.dylib'],check=True)
@lru_cache(None)
def kernel():
    l=ct.CDLL(str(Path('temporal/predict.dylib').resolve()));p=ct.c_void_p
    l.predictor.argtypes=[p]+4*[ct.c_int]+6*[p]+[ct.c_int]
    return l
def pred(w,mode,q,tape,train=0,remap=0):
    x,c,_=tape;n=len(c)
    log=np.zeros((n,24,3),'h');z=np.zeros((n,24,28),'f');m=np.zeros(4)
    b=dv.guard(w);assert w.shape==(280,) and x.shape==(n,96) and c.shape==(n,24,4)
    assert kernel().predictor(*ptr(w),modes.index(mode),q,n,train,*ptr(dv.CELLS,x,c,log,m,z),remap)==n
    assert np.isfinite(m).all() and (train or dv.guard(w)==b)
    return log[:,:x[0,0]],m,z[:,:x[0,0]]
def study(seed,raw):
    sequence=[dv.environment(seed,q,i,240,0) for i,q in enumerate([0,5,1,7,4,6,0])]
    held=dv.environment(seed,0,20,96,2);v={}
    assert not {r[:51].tobytes() for b in (sequence[0],sequence[6]) for r in b[0]}&{r[:51].tobytes() for r in held[0]}
    for a in modes:
        w=init(seed,'reuse')
        for i,q in enumerate([0,5,1,7,4,6,0]):
            k=a+str(i);tape=sequence[i]
            if i==6:w=trained.copy()
            b=w.copy();l,m,z=pred(w,a,q,tape,1,i==6)
            if a=='original' and i<6:
                ll=dv.play(b,'reuse',q,tape,240,True)[0]
                assert np.array_equal(l,ll) and np.array_equal(b,w)
            raw[k+'weights']=w.copy();raw[k+'train']=l
            raw[k+'trace']=z[:2].copy()
            if not i:trained=w.copy()
            h,m2,z2=pred(w.copy(),a,0,held,0,i==6)
            raw[k+'probe']=h
            for name,num in zip(['cpu','reward','rate','mse','infer','held','weight','loss'],[*m,*m2]):v[k+name]=num
            if i==3:
                clone=w.copy();clone[112:115]=trained[112:115]
                log,stats,_=pred(clone,a,0,held)
                raw[k+'repair']=log;v[k+'repair']=stats[1]
    return v
if __name__=='__main__':
    compile_pred()
    vals=[study(s,{}) for s in range(261000,261006)]
    Path('predict_dev.json').write_text(json.dumps(vals))
    for a in modes:
        for metric in ['held','rate','loss']:print(a,metric,np.round([np.mean([v[a+str(i)+metric] for v in vals]) for i in range(7)],3))
