"""Native trial examiner. The controller receives receptors, command history and reward."""
from experiments.general import (np,ct,sys,Path,subprocess,hashlib,json,datetime,platform,time,
 resource,lru_cache,ProcessPoolExecutor,world,Retrieval,score,unpack,digest,latency,MAPPINGS,A,B,C,
 lock as oldlock)
ROOT=Path('experiments/expansion_data')
LIB=Path(__file__).with_suffix('.dylib' if sys.platform=='darwin' else '.so')
DEV=range(231000,231006)
FINAL=range(232000,232100)
WIDTHS=(2,3,4,6,8)
SEQUENCE=(0,1,2,0,3,1,4,2,0)
MODES={'adaptive':1,'random':2,'scheduled':3,'error':4,'unprotected':5,'noswap':6,'protected8':7,'instant':8}
MOTOR=472
MASK=856
PERSIST=1624

def build():
    flags=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off',*flags,
                    str(Path(__file__).with_suffix('.c')),'-o',str(LIB),'-lm'],check=True)
@lru_cache(None)
def kernel():
    dll=ct.CDLL(str(LIB.resolve()))
    assert dll.fields()==1634 and dll.persistent()==PERSIST
    f=dll.session
    f.argtypes=[ct.c_void_p]+[ct.c_int]*3+[ct.c_void_p]*8
    f.restype=ct.c_int
    return f

def init(seed,arm):
    n=int(arm[5:]) if arm.startswith('fixed') else (8 if arm=='protected8' else 2)
    ref=Retrieval(seed);s=np.zeros(1634);s[0]=n
    s[MOTOR:MASK].reshape(8,48)[:n]=ref.bank[0].ravel()
    s[MASK:1240].reshape(8,48)[:n]=ref.contacts.ravel()
    s[PERSIST]=.98;s[PERSIST+1:PERSIST+n]=.02/(n-1)
    # Break exact symmetry among spare untrained predictors, without mapping information.
    if n>2:
        rng=np.random.default_rng([seed,23051])
        s[56:MOTOR].reshape(8,4,13)[2:n]=rng.normal(0,.01,(6,4,13))[:n-2]
    return s

def rules(seed):
    rng=np.random.default_rng([seed,23001])
    random_set=MAPPINGS[rng.permutation(24)[:8]]
    others=np.array([p for p in MAPPINGS if not any(np.array_equal(p,x) for x in [A,B,C])])
    special=np.vstack((A,B,C,others[rng.permutation(len(others))[:2]]))
    return random_set,special

def streams(seed):
    def gen(group,i,held):
        w=world(seed,group,i,held)
        return np.r_[w.grid.ravel(),7*w.pos[0]+w.pos[1],w.rng.integers(18-int(held),size=24)].astype('u1')
    tr=np.stack([gen(0,i,False) for i in range(2160)])
    te=np.stack([gen(23002,i,True) for i in range(480)])
    c=Retrieval(seed).noise.standard_exponential((2160,24,4))
    t=np.random.default_rng([seed,23003]).standard_exponential((480,24,4))
    lottery=np.random.default_rng([seed,23004]).random((2160,24))
    return tr,te,c,t,lottery
CELLS=np.column_stack((np.arange(12),np.full(12,.72)))
def guard(s):return hashlib.sha256(s[:PERSIST].tobytes()+CELLS.tobytes()).hexdigest()

def run(s,arm,streams,rule,start,n,train=False,detail=False):
    tr,te,c,t,lottery=streams;sl=slice(start,start+n)
    env,clocks=(tr[sl],c[sl]) if train else (te[sl],t[sl])
    maps=np.ascontiguousarray(np.broadcast_to(rule,(n,24,4)),dtype='u1')
    log=np.empty((n,24,4),'u1')
    z=np.empty((n,24,24),'f4') if detail else None
    sums=np.zeros(10)
    assert env.shape==(n,74) and clocks.shape==(n,24,4) and s.shape==(1634,)
    assert maps.max()<4 and n>0
    args=(CELLS,env,maps,clocks,lottery[sl],log,z,sums)
    for x,typ in zip((s,*args),'ddBBddBfd'):
        if x is not None:assert x.dtype==np.dtype(typ) and x.flags.c_contiguous
    before=guard(s) if not train else None
    tic=time.process_time_ns()
    rc=kernel()(s.ctypes.data,n,train,MODES.get(arm,0),*[None if x is None else x.ctypes.data for x in args])
    cost=(time.process_time_ns()-tic)*1.e-9
    assert rc==0 and np.isfinite(s).all() and abs(s[PERSIST:PERSIST+8].sum()-1)<1.e-10
    assert before is None or guard(s)==before
    w=s[MOTOR:MASK];mask=s[MASK:1240]
    assert np.all(w[mask==0]==0) and mask.sum()==30*s[0]
    return log,z,sums,cost

def pilot(seed):
    ss=streams(seed);rs,_=rules(seed)
    results={}
    for name in ['fixed2','fixed3','fixed4','fixed6','fixed8','adaptive','error','random','scheduled','protected8']:
        s=init(seed,name);d=[]
        for i,r in enumerate(rs):
            l,z,work,cpu=run(s,name,ss,r,240*i,240,True,True)
            if i+1 in WIDTHS:
                vals=[score(run(s.copy(),name,ss,p,0,24)[0]).mean() for p in rs[:i+1]]
                d.append([np.mean(vals),min(vals)>0,s[0],s[3]])
        results[name]=d
    return results

FIXED=[f'fixed{k}' for k in range(2,9)]
CONTROL=['adaptive','random','scheduled','error','unprotected','noswap','instant','protected8','compute']
SEQUENCE_ARMS=['fixed2','fixed5','fixed8','adaptive','random','scheduled','error','instant','protected8','compute']

def study(seed):
    ss=streams(seed);perms,special=rules(seed)
    raw=dict(train=ss[0],test=ss[1],perms=perms,special=special)
    v={};audit={};cpus={};totals=[0,0];events=[];budget={}
    def call(tag,s,arm,rule,start,n,train=False,diag=False):
        before=guard(s)
        l,z,u,sec=run(s,arm,ss,rule,start,n,train,diag)
        assert tag not in cpus
        cpus[tag]=sec;totals[int(train)]+=l.shape[0]*24
        raw[tag+'_log']=l
        audit[tag]=[before,guard(s),*u.tolist()]
        if train:raw[tag+'_state']=s.copy()
        if diag:
            ix=np.flatnonzero(l[:,:,3].ravel()>=8)
            for j in ix:events.append([tag,int(j),*z.reshape(-1,24)[j].tolist()])
            if tag=='adaptive_t3' or tag=='seq_adaptive_t3':raw[tag+'_trace']=z
        return score(l).mean(),u,latency(l)
    for is_seq,order,keys,names in [(False,perms,range(8),FIXED+CONTROL),
                                    (True,special,SEQUENCE,SEQUENCE_ARMS)]:
        for name in names:
            arm=name if name!='compute' else 'fixed8'
            lab=('seq_' if is_seq else '')+name
            s=init(seed,arm);first={};best={};use=np.zeros(8);speed=[];work=0;num=0;seconds=0
            for i,idx in enumerate(keys):
                k=i+1;tag=f'{lab}_t{k}';rule=order[idx]
                # Same active-pathway evaluation count per block to within half an episode.
                count=240 if name!='compute' else int(np.clip(round(budget[is_seq,i]/(47*8)),1,240))
                _,u,lat=call(tag,s,arm,rule,240*i,count,True,arm in MODES and arm!='protected8')
                if name=='adaptive':budget[is_seq,i]=u[:2].sum()
                work+=u[:2].sum();num+=24*count;seconds+=cpus[tag]
                use+=u[2:]
                if idx not in first:speed.append(lat)
                jmax=len(first)+int(idx not in first)
                if not is_seq and k not in WIDTHS:
                    first[idx]=call(tag+'_initial',s.copy(),arm,rule,0,24)[0]
                    best[idx]=first[idx];continue
                probe=f'{lab}_k{k}'
                scores=[];routes=[]
                for j in range(jmax):
                    r,u,_=call(probe+f'r{j}',s.copy(),arm,order[j],0,24)
                    scores.append(r);routes.append(u[2:]/576)
                    if j not in first:first[j]=best[j]=r
                    best[j]=max(best[j],r)
                scores=np.array(scores)
                pref=np.argmax(routes,axis=1)
                d=dict(mean=scores.mean(),joint=(scores>0).all(),retained=(scores>0).sum(),
                       worst=scores.min(),loss=np.mean(list(first.values()))-scores.mean(),
                       peakloss=np.mean(list(best.values()))-scores.mean(),initial=np.mean(list(first.values())),
                       latency=np.mean(speed),active=s[0],births=s[2],swaps=s[3],
                       used=(use>num*.01).sum(),distinct=len(set(pref)),work=work,
                       interactions=num,seconds=seconds,contacts=30*s[0],params=16+82*s[0],
                       openings=30*s[2]+s[3],last=scores[idx],concentration=np.max(routes,axis=1).mean())
                for metric,val in d.items():v[probe+'_'+metric]=float(val)
                if name=='adaptive' and ((not is_seq and k in [3,8]) or (is_seq and k==9)):
                    for change in ['silence','remove_new']:
                        m=s.copy()
                        w=m[MOTOR:MASK].reshape(8,48)
                        if change=='silence':w[2:]=0
                        else:w[:,init(seed,'fixed2')[MASK:MASK+48]==0]=0
                        results=[]
                        for j in range(jmax):results.append(call(probe+change+str(j),m.copy(),arm,order[j],0,24)[0])
                        v[probe+'_'+change]=float(np.mean(results))
                if is_seq and k==9:
                    f=s.copy();seq_scores=[]
                    for h,j in enumerate(SEQUENCE):
                        seq_scores.append(call(lab+f'_stream{h}',f,arm,order[j],h*24,24)[0])
                    v[lab+'_stream']=np.mean(seq_scores)
                    v[lab+'_streamjoint']=float(min(seq_scores)>0)
                    assert guard(f)==guard(s)
    for k in WIDTHS:
        n=int(v[f'adaptive_k{k}_active'])
        for metric in ('mean','joint','retained','params','loss','seconds'):
            v[f'equal_k{k}_{metric}']=v[f'fixed{n}_k{k}_{metric}']
    # A/B specificity controls from the identical state before any perturbation.
    rng=np.random.default_rng([seed,23006]);idx=rng.random(5760)<.1
    transient=np.tile(B,(5760,1));transient[idx]=MAPPINGS[rng.integers(24,size=idx.sum())]
    isolated=np.tile(B,(5760,1));isolated[60]=A
    burst=transient.copy();burst[480:]=B
    raw['noise']=transient
    for name in ['fixed2','adaptive','fixed8','random','scheduled','instant','error']:
        parent=raw[f'seq_{name}_t2_state']
        f=parent.copy()
        for j,x in enumerate('AB'):
            v[name+'_frozen'+x]=call(name+'_frozen'+x,f,name,special[j],240*j,240)[0]
        if name=='fixed2' or name=='fixed8':continue
        for kind,rule in [('stable',B),('burst',burst.reshape(240,24,4)),('noise',transient.reshape(240,24,4)),('isolated',isolated.reshape(240,24,4)),('novel',C)]:
            m=parent.copy();key=name+'_'+kind
            call(key,m,name,rule,480,240,True,True)
            v[key+'_births']=m[2]-parent[2]
            v[key+'_trigger']=float(m[2]>parent[2])
            v[key+'_ret']=call(key+'_test',m.copy(),name,C if kind=='novel' else B,0,24)[0]
            if kind=='novel':assert np.array_equal(m,raw[f'seq_{name}_t3_state'])
    return raw,dict(seed=seed,values=v,audit=audit,events=events,cpu=cpus,totals=totals)

def job(seed):
    tic=time.process_time()
    raw,d=study(seed)
    p=ROOT/('final' if seed in FINAL else 'dev')/str(seed)
    import io
    from compression import zstd
    buf=io.BytesIO()
    np.savez(buf,**raw)
    with p.with_suffix('.zst').open('xb') as f:f.write(zstd.compress(buf.getvalue(),level=5))
    d.update(sha=digest(p.with_suffix('.zst')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             seconds=time.process_time()-tic)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['totals'],d['seconds']

def lock(register=False):
    oldlock()
    p=ROOT/'registration.json'
    if register:
        assert not any((ROOT/x).exists() for x in ['final','reference'])
        files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),
               *Path('experiments').glob('*.c'),Path('EXPANSION_PROTOCOL.md'),
               Path('experiments/general_data/registration.json')]
        d=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,
               platform=platform.platform(),numpy=np.__version__,files={str(f):digest(f) for f in sorted(files)})
        with p.open('x') as f:json.dump(d,f,indent=2)
    d=json.loads(p.read_bytes())
    assert all(digest(k)==v for k,v in d['files'].items())
    print('verified',d['utc'],digest(p),flush=True)

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True)
    phase=sys.argv[1]
    if phase in ('register','check'):lock(phase=='register')
    else:
        assert phase in ('dev','refdev','final','reference')
        if phase in ('final','reference'):lock()
        from experiments.expansion_ref import refjob
        (ROOT/phase).mkdir()
        if phase in ('dev','final'):build()
        start=time.monotonic()
        with ProcessPoolExecutor(5) as pool:
            for row in pool.map(job if phase in ('dev','final') else refjob,
                                DEV if phase in ('dev','refdev') else FINAL):print(*row,flush=True)
        print('wall',time.monotonic()-start,flush=True)
