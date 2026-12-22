"""Fixed-rule acquisition, conflict and population-width experiments."""
import ctypes as ct, sys, time, json, resource, hashlib, platform, datetime, subprocess
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from experiments.diagnosis_world import world,RULES
from syntrum.retrieval import Retrieval

ROOT=Path('experiments/capacity_data')
LIB=Path(__file__).with_suffix('.dylib' if sys.platform=='darwin' else '.so')
SIZES=(16,32,64,128,256)
BUDGET=(24,48,120,240,480)
DEV=range(201000,201003)
FINAL=range(202000,202100)
H=2*4*12*13+2*4*13+4+16+5+2
HELD=12
IID=6

def build():
    flags=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off',*flags,
                    str(Path(__file__).with_suffix('.c')),'-o',str(LIB),'-lm'],check=True)

@lru_cache(None)
def kernel():
    dll=ct.CDLL(str(LIB.resolve()))
    assert dll.header_size()==H
    f=dll.episodes
    f.argtypes=[ct.c_int]*4+[ct.c_void_p]*9
    f.restype=ct.c_int
    return f

def initial(seed,size):
    b=Retrieval(seed)
    n=size-4
    cells=np.column_stack([np.arange(n)%12,np.full(n,.72)])
    bank=b.bank[0]
    mask=b.contacts
    if n>12:
        rng=np.random.default_rng([seed,11090,size])
        # Balance receptor counts, randomize the remainder, no motor information.
        cells[12:,0]=np.concatenate([rng.permutation(12) for _ in range((n-1)//12)])[:n-12]
        cells[12:,1]=rng.uniform(.60,.84,n-12)
        extra=np.zeros((n-12,4),bool)
        extra.flat[rng.choice(extra.size,extra.size*5//8,replace=False)]=True
        mask=np.vstack([mask,extra])
        bank=np.vstack([bank,rng.normal(0,.08,extra.shape)*extra])*np.sqrt(12/n)
    state=np.r_[b.models.ravel(),b.model_offset.ravel(),b.model_loss,b.model_seen,b.predictor,
                0.,0.,0.,0.,0.,b.routing,bank.ravel(),bank.ravel()]
    assert len(state)==H+8*n and mask.sum()==n*4*5//8
    return state,cells,mask.astype('d')

def environments(seed):
    def layout(stage,i,held):
        w=world(seed,stage,i,held)
        ranks=w.rng.integers(18-int(held),size=24)
        return np.r_[w.grid.ravel(),7*w.pos[0]+w.pos[1],ranks].astype('u1')
    training=np.stack([layout(0,i,False) for i in range(480)])
    used={x[:50].tobytes() for x in training}
    tests=[]
    for held,count in [(True,HELD),(False,IID)]:
        i=0
        while count:
            x=layout(11110+int(held),i,held);i+=1
            if x[:50].tobytes() in used:continue
            used.add(x[:50].tobytes());tests.append(x);count-=1
    return training,np.stack(tests)

def streams(seed):
    tr,te=environments(seed)
    clocks=Retrieval(seed).noise.standard_exponential((480,24,4))
    test=np.random.default_rng([seed,11115]).standard_exponential((len(te),24,4))
    random_rule=np.random.default_rng([seed,11118]).permutation(4)
    return tr,te,clocks,test,np.array([*RULES,random_rule],dtype='u1')

def run(model,env,clocks,rules,train=True,mode=0,detail=False):
    state,cells,mask=model
    n=len(cells)
    log=np.empty((len(env),24,4),'u1')
    counts=np.zeros((n,4),'u4')
    z=np.empty((len(env),24,22)) if detail else None
    assert (state.shape==(H+8*n,) and cells.shape==(n,2) and mask.shape==(n,4)
            and env.shape==(len(env),74) and rules.shape==(len(env),4)
            and clocks.shape==(len(env),24,4) and len(env)>0)
    args=(state,cells,mask,env,rules,clocks,log,z,counts)
    for a,typ in zip(args,'dddBBdBdI'):
        if a is not None:assert a.dtype==np.dtype(typ) and a.flags.c_contiguous
    before=protect(model) if not train else None
    start=time.process_time_ns()
    rc=kernel()(n,len(env),train,mode,*(a.ctypes.data if a is not None else None for a in args))
    cpu=(time.process_time_ns()-start)*1e-9
    assert rc==0 and np.isfinite(state).all() and np.all(counts.sum(1)==len(env)*24)
    if not train:assert protect(model)==before
    return log,z,counts,cpu

def protect(model):
    s,c,m=model
    return hashlib.sha256(s[:H-2].tobytes()+s[H:].tobytes()+c.tobytes()+m.tobytes()).hexdigest()

def unpack(log):
    packed=log[...,1]
    return packed%4,(packed//4)%4,packed//16

def score(log):
    _,tile,paid=unpack(log)
    return (paid-.03-.2*(tile==1)).sum(-1)

def diagnostics(log,z,mask):
    # A first-order score projection is not a counterfactual return.
    a,tile,paid=unpack(log)
    f=z.reshape(-1,22)
    p=f[:,12:16]; pred=f[:,16]; r=(paid-.03-.2*(tile==1)).ravel()
    pre=np.rint(f[:,:12]*3).astype('i8')
    obs=log[...,0].ravel()
    code=pre@(4**np.arange(12))
    far=log[...,3].ravel()
    ports=(obs[:,None]//(3**np.arange(4)))%3
    food=ports==2
    single=food.sum(1)==1
    unseen=(food.sum(1)==0)&np.isin(far,[1,2,4,8])
    def ambiguity(x,y,select):
        # Empirical Bayes error for an exact lookup, descriptive only.
        _,idx=np.unique(x[select],return_inverse=True)
        if not len(idx):return np.nan
        counts=np.bincount(idx*81+y[select],minlength=81*(idx.max()+1)).reshape(-1,81)
        return 1-counts.max(1).sum()/len(idx)
    def frac(select,x):
        return float(np.mean(x[select])) if select.any() else np.nan
    prev=f[:,18];now=f[:,19]
    pay=paid.ravel()==1
    wall=tile.ravel()==1
    visible=food.any(1)
    return dict(representations=len(np.unique(code)),observations=len(np.unique(obs)),
        sensory_alias=ambiguity(code,obs,np.ones(len(obs),bool)),
        adjacent_alias=ambiguity(code,np.argmax(food,axis=1),single),
        distant_alias=ambiguity(obs,far,unseen),distant_neural=ambiguity(code,far,unseen),
        wall_alias=ambiguity(code*4+a.ravel(),wall.astype(int),np.ones(len(obs),bool)),
        payment_alias=ambiguity(obs,paid.ravel(),np.ones(len(obs),bool)),
        reward_mse=np.mean((r-pred)**2),reward_var=np.var(r),
        r2=1-np.mean((r-pred)**2)/np.var(r) if np.var(r)>0 else np.nan,
        entropy=-np.sum(p*np.log(p),1).mean(),dominance=np.bincount(a.ravel(),minlength=4).max()/len(r),
        near_deterministic=np.mean(p.max(1)>.95),max_motor_support=np.mean(p.max(0)),
        argmax_motors=len(np.unique(p.argmax(1))),minimum_action_share=np.bincount(a.ravel(),minlength=4).min()/len(r),
        coverage=np.mean([len(np.unique(x)) for x in log[:,:,2]]),
        food_if_visible=frac(visible,tile.ravel()==2),visible=visible.mean(),wall=wall.mean(),
        payments=pay.sum()/len(log),last_unpaid=np.mean(tile[:,-1]==2),
        strengthening_collector=frac(pay,prev>0),strengthening_paid_step=frac(pay,now>0),
        suppress_wall_unpaid=frac(wall&~pay,now<0),suppress_wall_paid=frac(wall&pay,now<0),
        paid_wall_fraction=frac(pay,wall),collector_projection=frac(pay,prev),
        present_projection=frac(pay,now),route_max=np.maximum(f[:,17],1-f[:,17]).mean(),
        output_rank=np.linalg.matrix_rank((pre@mask).astype(float)),activity_rank=np.linalg.matrix_rank(pre.astype(float)))

def calibrate():
    tr,_,c,_,r=streams(DEV[0])
    trials={s:[] for s in SIZES}
    for _ in range(5):
        for s in SIZES:
            trials[s].append(run(initial(DEV[0],s),tr,c,r[[0]*480])[3])
    times={s:np.median(x[1:]) for s,x in trials.items()}
    budget={s:min(480,round(480*times[16]/times[s])) for s in SIZES}
    with (ROOT/'calibrate.json').open('x') as f:json.dump(dict(trials=trials,budget=budget),f,indent=2)
    print(times,budget)

def compute():
    return {int(k):v for k,v in json.loads((ROOT/'calibrate.json').read_bytes())['budget'].items()}

def finite(x):
    if isinstance(x,dict):return {k:finite(v) for k,v in x.items()}
    if isinstance(x,np.generic):x=x.item()
    return None if isinstance(x,float) and not np.isfinite(x) else x

def seed_run(seed,save=True):
    cpu0=time.process_time();tic=time.monotonic()
    tr,te,c,t,r=streams(seed)
    budget=compute()
    raw=dict(train=tr,tests=te,rules=r)
    rows={};diag={};hashes={};times={};ops=0;probes=0
    def store(name,v):
        assert name not in raw
        raw[name]=v
    def test(key,model,k,audit=False):
        nonlocal probes
        s,cells,mask=model
        base=s.copy()
        hashes[key]=protect(model)
        logs=[];zs=[]
        for sl in (slice(0,HELD),slice(HELD,None)):
            clone=(s.copy(),cells,mask)
            log,z,counts,elapsed=run(clone,te[sl],t[sl],r[[k]*len(te[sl])],False,detail=audit)
            logs.append(log)
            if audit:zs.append(z)
            probes+=log.shape[0]*24
        assert np.array_equal(s,base)
        log=np.concatenate(logs)
        store(key+'_test',log)
        held=score(log[:HELD])
        rows[key]=float(held.mean())
        rows[key+'_iid']=float(score(log[HELD:]).mean())
        rows[key+'_positive']=float((held>0).mean())
        if audit:
            store(key+'_neural',zs[0].astype('f4'))
            a,tile,paid=unpack(log[:HELD])
            p=zs[0][:,:,12:16]
            ports=(log[:HELD,:,0,None]//(3**np.arange(4)))%3
            visible=(ports==2).any(-1)
            diag[key]=dict(wall=np.mean(tile==1),paid=paid.sum()/HELD,visible=visible.mean(),
                take=np.mean(tile[visible]==2) if visible.any() else np.nan,
                entropy=-np.sum(p*np.log(p),axis=2).mean(),
                coverage=np.mean([len(np.unique(x)) for x in log[:HELD,:,2]]),
                output_motors=len(np.unique(p.argmax(2))),response_rank=np.linalg.matrix_rank(
                    np.log(p[:,:,:3]/p[:,:,3:]).reshape(-1,3)),
                winner95=(p.max(2)>.95).mean())
    def train(key,size,seq,ends,mode=0,inspect=False,start=0,both=False):
        nonlocal ops
        model=initial(seed,size)
        mirror=initial(seed,size) if inspect else None
        s,cells,mask=model
        prev=0;total=0;logs=[];zs=[];cnt=np.zeros((size-4,4),dtype='u4')
        for ep in ends:
            sl=slice(start+prev,start+ep)
            log,z,count,elapsed=run(model,tr[sl],c[sl],r[seq[prev:ep]],True,mode,False)
            if inspect:
                log2,z,_,_=run(mirror,tr[sl],c[sl],r[seq[prev:ep]],True,mode,True)
                assert np.array_equal(log,log2) and np.array_equal(s,mirror[0])
            ops+=log.shape[0]*24
            total+=elapsed
            cnt+=count
            logs.append(log)
            if inspect:
                zs.append(z)
                if prev==0:store(key+'_trace',z[:2])
            tag=f'{key}_{ep}'
            times[tag]=total
            store(tag+'_state',s.copy())
            store(tag+'_counts',cnt.copy())
            if both:
                for k in [0,1]:test(tag+'AB'[k],model,k)
            else:test(tag,model,seq[-1],inspect and ep in BUDGET)
            prev=ep
        store(key+'_live',np.concatenate(logs))
        active=cnt[:,1:].sum(1)
        diag[key+'_cells']=dict(dead=np.mean(active==0),saturated=np.mean(cnt[:,3]>.95*cnt.sum(1)),
            max_burst=np.mean(cnt[:,3]/cnt.sum(1)),motor_bound=np.mean(abs(s[H:][np.tile(mask.ravel()>0,2)])>=5),
            contact=np.mean(mask[3*np.arange(4)+2,np.argsort(r[seq[-1]])]))
        if inspect:
            full=np.concatenate(zs); allog=raw[key+'_live']
            for name,sl in [('early',slice(0,24)),('late',slice(-24,None)),('all',slice(None))]:
                diag[key+'_'+name]=diagnostics(allog[sl],full[sl],mask)
            # Playback excerpt from late training too
            store(key+'_late',full[-2:])
        return model

    for k,label in enumerate('ABCR'):
        test('zero'+label,initial(seed,16),k)
    for size in np.random.default_rng([seed,11116]).permutation(SIZES).tolist():
        _,cells,mask=initial(seed,size)
        store(f'cells{size}',cells);store(f'mask{size}',mask.astype('u1'))
        for k,label in enumerate('ABCR'):
            ends=sorted(set(BUDGET)|{budget[size],round(480*12/(size-4))})
            key=f'n{size}{label}'
            if size!=16:test('zero'+key,initial(seed,size),k)
            model=train(key,size,[k]*480,ends,inspect=size==16)
            if size==16:
                # Conditional randomization control, only shuffle active weights in each bank.
                s,_,mask=model
                rng=np.random.default_rng([seed,11141])
                for w in s[H:].reshape(2,-1):
                    use=mask.ravel()>0
                    w[use]=rng.permutation(w[use])
                store('permuted'+label+'_state',s)
                test('permuted'+label,model,k)
                for i,variant in enumerate(['immediate','long','lag','explore'],1):
                    train(variant+label,16,[k]*480,BUDGET,mode=i)
    for h in (24,240):
        for k,label in enumerate('AB'):
            train('scratch'+str(h)+label,16,[k]*h,[h],start=h)
            switch=label+'BA'[k]
            post=train('block'+str(h)+switch,16,[k]*h+[1-k]*h,[h,2*h],both=True)
            restore=post[0].copy()
            restore[H:]=raw[f'n16{label}_{h}_state'][H:]
            test(f'restore{h}{label}',(restore,*post[1:]),k)
            # Check fresh branch identity through first acquisition.
            assert np.array_equal(raw[f'block{h}{switch}_{h}_state'],raw[f'n16{label}_{h}_state'])
    for k,label in enumerate('AB'):
        train('alt'+label,16,[k,1-k]*240,[1,2,24,48,240,480],both=True)
    out=dict(seed=seed,rows=rows,diag=diag,times=times,hashes=hashes,steps=ops,probes=probes)
    if save:
        path=ROOT/('final' if seed in FINAL else 'dev')/str(seed)
        with path.with_suffix('.npz').open('xb') as f:np.savez_compressed(f,**raw)
        out.update(sha=digest(path.with_suffix('.npz')),wall=time.monotonic()-tic,
                   cpu=time.process_time()-cpu0,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        with path.with_suffix('.json').open('x') as f:
            json.dump(finite(out),f,allow_nan=False)
    return out,raw

def job(seed):
    out,_=seed_run(seed)
    return seed,round(out['wall'],3),round(out['cpu'],3),out['steps'],out['probes']

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def lock(register=False):
    path=ROOT/'registration.json'
    if register:
        assert not (ROOT/'final').exists()
        files=[*Path('experiments').glob('*.py'),*Path('syntrum').glob('*.py'),
               Path('experiments/capacity.c'),ROOT/'calibrate.json',Path('CAPACITY_PROTOCOL.md')]
        info=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=platform.python_version(),
                  numpy=np.__version__,platform=platform.platform(),files={str(x):digest(x) for x in sorted(files)})
        with path.open('x') as f:json.dump(info,f,indent=2)
    info=json.loads(path.read_bytes())
    assert all(digest(x)==v for x,v in info['files'].items())
    print('registration',info['time'],digest(path),flush=True)

if __name__=='__main__':
    phase=sys.argv[1]
    ROOT.mkdir(exist_ok=True)
    if phase=='register':lock(True)
    elif phase=='check':lock()
    elif phase=='calibrate':build();calibrate()
    elif phase in ('dev','final'):
        if phase=='final':lock()
        build()
        (ROOT/phase).mkdir()
        tic=time.monotonic()
        with ProcessPoolExecutor(5) as pool:
            for row in pool.map(job,DEV if phase=='dev' else FINAL):print(*row,flush=True)
        print('wall',time.monotonic()-tic,flush=True)
