from temporal.lab import *
from experiments.diversity import platform,datetime
import shutil,os
TASKS='ABCDFG';ids=[0,1,2,3,5,6]
units=np.array([1,2,1,1,8,8,3,1])
sizes=[240,1200,1200,1200,1200,480]
flags={'full':0,'fixed':1,'no_time':2,'no_prediction':4,'no_recurrence':8,'blind':16,'disabled':32,'lagged':64,'random':128}
def build():
    subprocess.run('clang++ -std=c++17 -Wall -O3 -ffp-contract=off -fno-strict-aliasing -dynamiclib unified/brain.cpp -o unified/brain.dylib'.split(),check=True)
@lru_cache(None)
def lib():
    l=ct.CDLL(str(Path('unified/brain.dylib').resolve()));p=ct.c_void_p;i=ct.c_int
    l.execute.argtypes=[p,i,i,i,ct.c_double]+9*[p]
    l.window.argtypes=[i]+4*[p]
    return l
def init(seed):
    rng=np.random.default_rng([seed,291001]);L=lib();W=L.state(2)
    w=np.zeros(L.state(0));w[:W]=rng.normal(0,.02,W)
    w[W+rng.choice(W,round(.92*W),False)]=1
    w[:W]*=w[W:2*W]
    proj=rng.normal(0,1.5,(12,16));proj[:,15]=rng.uniform(0,2*np.pi,12)
    return w,proj
def guard(w,p):return hashlib.sha256(w[:lib().state(1)].tobytes()+p.tobytes()).hexdigest()
def tape(seed,q,n,stage,split):
    rows,c,_=dv.environment(seed,q,stage,n,split)
    rng=np.random.default_rng([seed,q,stage,split,291002])
    # 24 observation-only frames from independent realizations. No observed
    # demonstration actions or feedback. Same private mapping as the active world.
    src=np.zeros((n,12,96),'u1');L=rows[0,0];k=int(np.ceil(24/L))
    x=dv.environment(seed,q,stage+6000,n*k,split)[0]
    if q==0:
        seen=set()
        for j,row in enumerate(list(rows)+list(x)):
            attempt=0
            while row[:51].tobytes() in seen:
                attempt+=1
                row[:]=dv.environment(seed,q,1000000+1000*j+attempt+stage*10000000,1,split)[0][0]
            seen.add(row[:51].tobytes())
    src[:,:k]=x.reshape(n,k,96)
    a=rng.integers(4,size=(n,24),dtype='u1')
    qs=np.full(n,q,'u1');stim=np.zeros((n,24,4),'u1')
    assert lib().window(n,*ptr(qs,src,a,stim))==n
    assert stim.max()<=2
    if q==0:assert not set(r[:51].tobytes() for r in x)&set(r[:51].tobytes() for r in rows)
    return qs,rows,stim,c
def cat(ts):return tuple(np.concatenate(x) for x in zip(*ts))
def pick(t,i):return tuple(np.ascontiguousarray(x[i]) for x in t)
def mix(seed,t,k):return pick(t,np.random.default_rng([seed,291006,k]).permutation(len(t[0])))
def run(net,t,train=False,a='full',eta=.043,trace=False,support=False):
    w,p=net;q,x,stim,c=t;n=len(q);L=lib()
    assert w.shape==(L.state(0),) and p.shape==(12,16) and x.shape==(n,96) and stim.shape==(n,24,4) and c.shape==(n,24,4)
    for arr,dt in zip((w,p,q,x,stim,c),'ddBBBd'):assert arr.dtype==np.dtype(dt) and arr.flags.c_contiguous
    log=np.zeros((n,24,3),'h');m=np.zeros(5)
    z=np.zeros((min(n,8),24,80),'f') if trace else None
    u=np.zeros(L.state(2)) if support else None
    before=guard(w,p)
    assert L.execute(*ptr(w),n,train,flags[a],eta,*ptr(*t,p,log,m,z,u))==n
    if not train or a in ('disabled','random'):assert before==guard(w,p)
    W=L.state(2);assert np.isfinite(w).all() and not (w[:W]*(1-w[W:2*W])).any()
    assert w[W:2*W].sum()==round(.92*W) and m[2]==x[:,0].sum()
    return log,m,z,u
def scores(t,l,idx=ids):
    q=t[0];return np.array([l[q==i,:,2].sum()*.01/(t[1][q==i,0].sum() if i in [4,5] else (q==i).sum()*units[i]) for i in idx])
def setdata(seed,factor=1,stage=310):
    tr=[tape(seed,q,int(n*factor),stage,0) for q,n in zip(ids,sizes)]
    te=mix(seed,cat([tape(seed,q,96,stage+1,2) for q in ids]),95)
    assert {x[:51].tobytes() for x in tr[0][1]}.isdisjoint(x[:51].tobytes() for x in te[1][te[0]==0])
    return tr,te
def check(seed):
    tr,te=setdata(seed);v={}
    for a in ['full','blind','fixed','no_time','random']:
        net=init(seed);t=mix(seed,cat(tr),0)
        m=run(net,t,True,a)[1];l=run(net,te,False,a)[0]
        v[a]=scores(te,l).tolist()
        if seed==291000:print(a,m[0],net[0][lib().state(1)-1],flush=True)
    for style in ['ind','blocked']:
        s=[];net=init(seed)
        for q,t in zip(ids,tr):
            if style=='ind':net=init(seed)
            run(net,t,True)
            s.append(scores(te,run((net[0].copy(),net[1]),te)[0],[q])[0])
        v[style]=s
        if style=='blocked':v['end']=scores(te,run(net,te)[0]).tolist()
    return v
if __name__=='__main__':
    build()
    with ProcessPoolExecutor(3) as p:vs=list(p.map(check,range(291000,291006)))
    Path('pilot.json').write_text(json.dumps(vs))
    for k in vs[0]:print(k,np.mean([v[k] for v in vs],0).round(3))
