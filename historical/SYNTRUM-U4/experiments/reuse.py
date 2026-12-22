"""Randomized paired examiner. No training or probe mapping is input to a controller."""
from experiments.expansion import *
from experiments import expansion as old
from compression import zstd
import io
OUT=Path('experiments/reuse_data')
DLL=Path(__file__).with_suffix(LIB.suffix)
DEV=range(241000,241006)
FINAL=range(242000,242100)
STAGES=(2,3,4,6,8,12,16,24)
OPTIONS=('reuse','open','untied','uniform','nogrow','nolocal','nopool','nobase')
def build_all():
    old.build()
    subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off',
                    *(['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']),
                    str(Path(__file__).with_suffix('.c')),'-o',str(DLL),'-lm'],check=True)
@lru_cache(None)
def lib():
    d=ct.CDLL(str(DLL.resolve()))
    assert d.length()==280 and d.held()==262
    f=d.trial
    f.argtypes=[ct.c_void_p]+[ct.c_int]*3+[ct.c_void_p]*7
    f.restype=ct.c_int
    return f
def fresh(seed,arm):
    if arm not in OPTIONS:return old.init(seed,arm)
    b=Retrieval(seed)
    s=np.zeros(280)
    s[16:64]=b.bank[0].ravel();s[64:112]=b.contacts.ravel()
    s[262:278]=.25
    if arm=='open':s[166:214]=1
    return s
def sha(s):
    if len(s)==1634:return guard(s)
    return hashlib.sha256(s[:262].tobytes()+CELLS.tobytes()).hexdigest()
def play(s,arm,ss,r,start,n,train=False,detail=False):
    if arm not in OPTIONS:return old.run(s,arm,ss,r,start,n,train,detail)
    tr,te,c,t,_=ss;sl=slice(start,start+n)
    worlds,noise=(tr[sl],c[sl]) if train else (te[sl],t[sl])
    rules=np.ascontiguousarray(np.broadcast_to(r,(n,24,4)),dtype='u1')
    log=np.empty((n,24,4),'u1')
    z=np.empty((n,24,24),'f4') if detail else None
    mass=np.zeros(16)
    assert s.shape==(280,) and worlds.shape==(n,74) and noise.shape==(n,24,4) and rules.max()<4
    args=CELLS,worlds,rules,noise,log,z,mass
    for arr,typ in zip((s,*args),'ddBBdBfd'):
        if arr is not None:assert arr.dtype==np.dtype(typ) and arr.flags.c_contiguous
    h=sha(s)
    tic=time.process_time_ns()
    rc=lib()(s.ctypes.data,n,train,OPTIONS.index(arm),*[x.ctypes.data if x is not None else None for x in args])
    sec=(time.process_time_ns()-tic)*1.e-9
    assert rc==0 and np.isfinite(s).all() and (train or sha(s)==h)
    assert np.allclose(s[262:278].reshape(4,4).sum(1),1)
    assert np.all(s[118:166][s[166:214]==0]==0)
    return log,z,mass,sec
def layouts(seed):
    def gen(group,i,held):
        w=world(seed,group,i,held)
        return np.r_[w.grid.ravel(),7*w.pos[0]+w.pos[1],w.rng.integers(18-int(held),size=24)].astype('u1')
    tr=np.stack([gen(0,i,False) for i in range(5760)])
    te=np.stack([gen(24002,i,True) for i in range(96)])
    assert {x[:50].tobytes() for x in tr}.isdisjoint(x[:50].tobytes() for x in te)
    c=Retrieval(seed).noise.standard_exponential((5760,24,4))
    t=np.random.default_rng([seed,24003]).standard_exponential((96,24,4))
    lottery=np.random.default_rng([seed,24004]).random((5760,24))
    return tr,te,c,t,lottery
def order(seed):return MAPPINGS[np.random.default_rng([seed,24001]).permutation(24)]

ARMS=('fixed2','adaptive','protected8','noswap','error','reuse','open','untied','nogrow','fixed4')
def components(seed):
    """Two disjoint predecessor pairs per target. Actuator to direction pairs appear once or never."""
    rng=np.random.default_rng([seed,24021])
    a=order(seed)[0]
    x,y,z,w=rng.permutation(4)
    b=a.copy();b[[x,y]]=a[[y,x]]
    c=a.copy();c[[z,w]]=a[[w,z]]
    u=a.copy();u[[x,y,z,w]]=a[[z,w,x,y]]
    v=a.copy();v[[x,y,z,w]]=a[[w,z,y,x]]
    assert (b!=c).all() and (u!=v).all() and (u!=a).all() and (v!=a).all()
    assert ((a==b)|(a==c)).all()
    return np.stack([a,b,c,u,v])
def neutral(s):
    if len(s)==280:s[262:278]=.25
    else:
        n=int(s[0]);s[PERSIST:PERSIST+n]=1/n
    s[-2:]=0
def onset(l):
    r=score(l)
    hits=np.flatnonzero(np.convolve(r,np.ones(10),mode='valid')>1.e-8)
    return int(hits[0]+10 if len(hits) else len(r)+1)

def study(seed):
    ss=layouts(seed);rs=order(seed);comp=components(seed)
    raw=dict(train=ss[0],test=ss[1],perms=rs,components=comp)
    v={};audit={};total=[0,0];cpus={};traj={}
    def go(tag,s,arm,r,start=0,n=24,train=False,detail=False):
        h=sha(s)
        l,z,u,sec=play(s,arm,ss,r,start,n,train,detail)
        assert tag not in audit
        audit[tag]=[h,sha(s),*u.tolist()]
        total[int(train)]+=24*n;cpus[tag]=sec
        raw[tag+'_log']=l
        if train:raw[tag+'_state']=s.copy()
        if detail:raw[tag+'_trace']=z
        return float(score(l).mean()),l,u
    def fit(tag,s,arm,i,r,detail=False):
        return go(tag,s,arm,r,i*240,240,True,detail)
    def probe(tag,s,arm,k):
        vals=[];pat=[]
        for j in range(k):
            val,_,mass=go(tag+f'r{j}',s.copy(),arm,rs[j])
            vals.append(val)
            if len(s)==280:
                a=mass.reshape(4,4)/576
                pat.append(a.argmax(1))
        vals=np.array(vals)
        for metric,x in dict(mean=vals.mean(),joint=min(vals)>0,retained=(vals>0).sum(),
                             fraction=(vals>0).mean(),worst=min(vals)).items():v[tag+'_'+metric]=float(x)
        if pat:
            # Descriptive agreement with actual actuator consequences outside the policy.
            v[tag+'_alignment']=float((np.array(pat)==rs[:k]).mean())
            v[tag+'_distinct']=len(set(map(tuple,pat)))
            v[tag+'_reused']=sum(np.sum(np.array(pat)[:,i]==j)>1 for i in range(4) for j in range(4)).item()
        return vals
    for arm in ARMS:
        s=fresh(seed,arm);first=[];cpu=0;speed=[];forward=[];work=0
        for i,r in enumerate(rs):
            k=i+1;tag=f'{arm}_{k}';train=f'{arm}_t{k}'
            pre=go(train+'pre',s.copy(),arm,r)[0]
            new=go(train+'cold',fresh(seed,arm),arm,r)[0]
            forward.append(pre-new)
            _,l,u=fit(train,s,arm,i,r,arm=='reuse' and k in (1,8))
            cpu+=cpus[train];speed.append(onset(l))
            work+=240*23*4 if arm in OPTIONS else u[0]
            if k not in STAGES:
                first.append(go(train+'first',s.copy(),arm,r)[0]);continue
            vals=probe(tag,s,arm,k)
            first.append(vals[-1])
            local=int(s[166:214].sum()) if arm in OPTIONS else 0
            # Transmitting weighted edges count replicated tied motor synapses individually.
            params=52+local if arm in OPTIONS else 16+int(s[0])*82
            links=78+local if arm in OPTIONS else int(s[0])*30
            acquired=int(np.sum(np.array(first)>0))
            met=dict(acquired=acquired,first=np.mean(first),forward=np.mean(forward[1:]),
                backward=np.mean(vals[:-1]-np.array(first[:-1])),latency=np.mean(speed),
                local=local,params=params,links=links,storage=s.nbytes,seconds=cpu,work=work,
                growth=local if arm in OPTIONS else s[2],swaps=0 if arm in OPTIONS else s[3])
            for name,value in met.items():v[tag+'_'+name]=float(value)
            if arm=='reuse' and k in (2,4,6,8,24):
                for mode in ['uniform','nopool','nolocal','nobase','reset','zeropred','zeroactor']:
                    m=s.copy()
                    if mode=='reset':neutral(m)
                    if mode=='zeropred':m[112:115]=0
                    if mode=='zeroactor':m[16:64]=0;m[115:166]=0
                    probe(f'{tag}_{mode}',m,mode if mode in OPTIONS else 'reuse',k)
    # Fixed dormant mask randomized once per seed. Replay fixed models until corresponding matched stages.
    perm=np.random.default_rng([seed,24011]).permutation(48)
    for nlocal in sorted(set(int(v[f'reuse_{k}_local']) for k in STAGES)):
        targets=[k for k in STAGES if v[f'reuse_{k}_local']==nlocal]
        s=fresh(seed,'nogrow');s[166+perm[:nlocal]]=1
        cpu=0;first=[];fwd=[];lat=[]
        for i in range(max(targets)):
            k=i+1;tag=f'eq{nlocal}_t{k}'
            fwd.append(go(tag+'pre',s.copy(),'nogrow',rs[i])[0]-score(raw[f'reuse_t{k}cold_log']).mean())
            _,l,_=fit(tag,s,'nogrow',i,rs[i]);cpu+=cpus[tag];lat.append(onset(l))
            if k not in targets:
                first.append(go(tag+'first',s.copy(),'nogrow',rs[i])[0]);continue
            lab=f'equal_{k}'
            vals=probe(lab,s,'nogrow',k);first.append(vals[-1])
            for name,value in dict(params=52+nlocal,links=78+nlocal,storage=s.nbytes,seconds=cpu,
                acquired=sum(x>0 for x in first),forward=np.mean(fwd[1:]),first=np.mean(first),
                backward=np.mean(vals[:-1]-np.array(first[:-1])),latency=np.mean(lat),
                work=k*240*23*4,growth=0,swaps=0).items():v[lab+'_'+name]=float(value)
    # Training prefix and target layout indices are identical even in fresh branches.
    for arm in ('adaptive','reuse','noswap','protected8'):
        for prefix,ids in [('related',[1,2]),('novel',[3,4]),('fresh',[])]:
            lab=arm+'_'+prefix
            s=fresh(seed,arm)
            for i,j in enumerate(ids):fit(lab+str(i),s,arm,i,comp[j])
            neutral(s)
            v[lab+'_zero']=go(lab+'zero',s.copy(),arm,comp[0])[0]
            if arm=='reuse' and ids:
                v[lab+'_cut']=go(lab+'cut',s.copy(),'nopool',comp[0])[0]
            _,l,_=fit(lab+'train',s,arm,2,comp[0])
            v[lab+'_time']=onset(l);v[lab+'_early']=float(score(l)[:10].mean())
            v[lab+'_end']=go(lab+'end',s.copy(),arm,comp[0])[0]
            if ids:
                v[lab+'_past']=np.mean([go(lab+'past'+str(j),s.copy(),arm,comp[j])[0] for j in ids])
        # Extra stable exposure after one skill. Recruitment incidence without new requirements.
        m=raw[f'{arm}_t1_state'].copy()
        def count(m):return m[166:214].sum() if len(m)==280 else m[2]
        n0=count(m);fit(arm+'_stable',m,arm,1,rs[0]);v[arm+'_stable_growth']=float(count(m)-n0)
        v[arm+'_change_growth']=float(count(raw[arm+'_t2_state'])-n0)
    # Historical baseline interventions. Similar and dissimilar second skills, same initial state.
    for arm in ('adaptive','reuse'):
        for prefix,idx in [('similar',1),('distant',3)]:
            s=raw[arm+'_t1_state'].copy()
            fit(arm+prefix,s,arm,1,comp[idx])
            for label,j in [('old',0),('new',idx)]:
                v[f'{arm}_{prefix}_{label}']=go(arm+prefix+label,s.copy(),arm,comp[j])[0]
    for k in (4,6,8):
        # Independent single-rule training on identical streams to the kth sequential block.
        for arm in ('adaptive','reuse'):
            s=fresh(seed,arm)
            fit(arm+f'ind{k}',s,arm,k-1,rs[k-1])
            v[f'{arm}_{k}_alone']=go(arm+f'alone{k}',s,arm,rs[k-1])[0]
            v[f'{arm}_{k}_last']=score(raw[f'{arm}_{k}r{k-1}_log']).mean()
        # One forced extra recruitment at a known examiner boundary, diagnostic upper intervention.
        s=raw[f'adaptive_t{k-1}_state'].copy()
        n=int(s[0])
        if n<8:
            s[PERSIST:PERSIST+n]*=.02;s[PERSIST+n]=.98;s[32:40]=0
            s[MASK+n*48:MASK+(n+1)*48]=s[MASK:MASK+48];s[0]+=1;s[2]+=1
        fit(f'forced_t{k}',s,'adaptive',k-1,rs[k-1])
        probe(f'forced_{k}',s,'adaptive',k)
    return raw,dict(values=v,audit=audit,cpu=cpus,totals=total,seed=seed)

def job(seed):
    tic=time.process_time();raw,d=study(seed)
    p=OUT/('final' if seed in FINAL else 'dev')/str(seed)
    buf=io.BytesIO()
    np.savez(buf,**raw)
    with p.with_suffix('.zst').open('xb') as f:f.write(zstd.compress(buf.getvalue(),level=5))
    d.update(sha=digest(p.with_suffix('.zst')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             seconds=time.process_time()-tic)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['totals'],d['seconds']
def registration(write=False):
    old.lock()
    p=OUT/'registration.json'
    if write:
        assert not (OUT/'final').exists() and not (OUT/'reference').exists()
        files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),*Path('experiments').glob('*.c'),
               Path('REUSE_PROTOCOL.md'),ROOT/'registration.json']
        d=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,
               platform=platform.platform(),numpy=np.__version__,files={str(f):digest(f) for f in sorted(files)})
        with p.open('x') as f:json.dump(d,f,indent=2)
    d=json.loads(p.read_bytes())
    assert all(digest(k)==v for k,v in d['files'].items())
    print('verified',d['utc'],digest(p),flush=True)
if __name__=='__main__':
    phase=sys.argv[1]
    if phase in ('register','check'):registration(phase=='register')
    else:
        from experiments.reuse_ref import refjob
        assert phase in ('dev','refdev','reference','final')
        if phase in ('reference','final'):registration()
        native=phase in ('dev','final')
        if native:build_all()
        (OUT/phase).mkdir(parents=True)
        start=time.monotonic()
        with ProcessPoolExecutor(4 if native else 5) as pool:
            for r in pool.map(job if native else refjob,DEV if 'dev' in phase else FINAL):print(r,flush=True)
        print('wall',time.monotonic()-start,flush=True)
