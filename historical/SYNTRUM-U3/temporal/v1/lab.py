from experiments import diversity as dv
from experiments.diversity import np,ct,subprocess,sys,Path,lru_cache,time,json,hashlib,resource,zstd,io,ProcessPoolExecutor
names='plain adaptive compartment multi stp ei persist silent product hebb stdp homeo reservoir short eligibility pair edge query dual first recent nojoin'.split()
def build():
    subprocess.run(['clang++','-O3','-Wall','-std=c++17','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/cells.cpp','-o','temporal/cells.dylib'],check=True)
@lru_cache(None)
def lib():
    l=ct.CDLL(str(Path('temporal/cells.dylib').resolve()))
    p,i,d=ct.c_void_p,ct.c_int,ct.c_double
    l.pulse.argtypes=[p]+5*[i]+[d]+4*[p]
    l.testnet.argtypes=[p]+6*[i]+3*[d]+5*[p]
    return l
def ptr(*args):return [x.ctypes.data if x is not None else None for x in args]
def dim(a):return 36 if a=="nojoin" else 324 if names.index(a)>=17 else 168 if a in ('product','pair','edge') else 24
def init(seed,a):
    if a not in names:return dv.initial(seed,a)
    rng=np.random.default_rng([seed,26101])
    s=rng.normal(0,.02,4*(dim(a)+1))
    if a in ('hebb','stdp','reservoir'):s=np.r_[s,rng.normal(0,.075,144)]
    return s
def cues(seed,n,test=False,distract=False):
    rng=np.random.default_rng([seed,26102,int(test)])
    x=np.full((n,260),4,'u1')
    x[:,0]=np.repeat(np.arange(9),n//9) if test else rng.choice([0,2,4,6],n)
    x[:,3]=np.arange(n)%4 if test else rng.integers(4,size=n)
    x[:,2]=np.random.default_rng([seed,26103]).permutation(4)[x[:,3]]
    if distract:x[np.arange(n),4+(1<<x[:,0].astype(int))//2]=np.repeat(rng.integers(4,size=n//4),4)
    return x,rng.standard_exponential((n,4))
def pulse(w,a,tape,train=False,cut=0):
    x,c=tape;n=len(x);z=np.empty((n,66),'f');m=np.empty(1);before=w.copy()
    assert len(w)==len(init(0,a)) and x.shape==(n,260) and x[:,0].max()<=8
    assert lib().pulse(*ptr(w),names.index(a),dim(a),n,train,cut,.16,*ptr(x,c,z,m))==n
    assert np.isfinite(z).all() and (train or np.array_equal(w,before))
    return z,m[0]
def run(w,a,q,tape,train=False,cut=0,budget=0.,trace=False,eta=.055,lam=None):
    rows,c,_=tape;n=len(c)
    if a not in names:
        log,m,z=dv.play(w,a,q,tape,n,train,shuf=cut==2,budget=budget,trace=trace)
        return log,m[0],z
    assert rows.shape==(n,96) and c.shape==(n,24,4) and len(w)==len(init(0,a))
    log=np.empty((n,24,3),'h');m=np.zeros(4);z=np.empty((n,24,40),'f') if trace else None
    b=w.copy();length=rows[0,0]
    if lam is None:lam=.94 if a in ('eligibility','pair','edge',*names[17:]) else .0
    u=lib().testnet(*ptr(w),names.index(a),dim(a),q,n,train,cut,eta,lam,budget,*ptr(rows,c,log,m,z))
    assert 0<u<=n and np.isfinite(w).all() and (train or np.array_equal(b,w))
    return log[:u,:length].copy(),m[0],z[:u,:length].copy() if trace else None
def pilot(seed):
    tr=cues(seed,480);te=cues(seed,9*64,True);dis=cues(seed,9*64,True,True)
    for a in names:
        w=init(seed,a);pulse(w,a,tr,True)
        print(a,*[np.round(pulse(w,a,t)[0][:,1].reshape(9,-1).mean(1),2) for t in [te,dis]])
    for q in (1,2,3,5,7):
        tr=dv.environment(seed,q,0,2400,0);te=dv.environment(seed,q,20,512,2)
        for a in ['plain','eligibility','silent','product','pair','edge','reuse','gru4']:
            w=init(seed,a)
            run(w,a,q,tr,True)
            print(dv.TASKS[q],a,round(dv.unit(q,run(w,a,q,te)[0]),3))
if __name__=='__main__':build();pilot(261000)
