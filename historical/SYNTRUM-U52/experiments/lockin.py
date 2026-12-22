"""The examiner handles task conditions, exogenous streams and all diagnostic interventions."""
from experiments.capacity import (ct,np,Path,sys,subprocess,hashlib,json,datetime,platform,time,
 resource,lru_cache,ProcessPoolExecutor,world,Retrieval,RULES,H,initial,protect,score,unpack,digest)
ROOT=Path('experiments/lockin_data')
LIB=Path(__file__).with_suffix('.dylib' if sys.platform=='darwin' else '.so')
DEV=range(211000,211010)
FINAL=range(212000,212100)
ACTIONS=np.array(RULES[:2],dtype='u1')
CLAMP,MATCH,FAST=128,256,512
SINGLES=dict(weak=1,threshold=2,explore=4,suppress=8,rate=16,reset=32,norm=64)

def build():
    flags=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off',*flags,
                    str(Path(__file__).with_suffix('.c')),'-o',str(LIB),'-lm'],check=True)

@lru_cache(None)
def kernel():
    dll=ct.CDLL(str(LIB.resolve()))
    assert dll.header_size()==H and dll.state_length()==11
    f=dll.trials
    f.argtypes=[ct.c_int]*4+[ct.c_void_p]*8
    f.restype=ct.c_int
    return f

def fresh(seed,size):
    s,c,m=initial(seed,size)
    return np.r_[s,np.zeros(11)],c,m

def clone(model):return model[0].copy(),*model[1:]
def guard(model):return protect((model[0][:-11],*model[1:]))

def streams(seed):
    def layout(stage,i,held):
        w=world(seed,stage,i,held)
        ranks=w.rng.integers(18-int(held),size=24)
        return np.r_[w.grid.ravel(),7*w.pos[0]+w.pos[1],ranks].astype('u1')
    tr=np.stack([layout(0,i,False) for i in range(960)])
    te=np.stack([layout(11111,i,True) for i in range(12)])
    assert len({x[:50].tobytes() for x in te})==12
    assert not {x[:50].tobytes() for x in tr}&{x[:50].tobytes() for x in te}
    c=Retrieval(seed).noise.standard_exponential((960,24,4))
    t=np.random.default_rng([seed,11115]).standard_exponential((12,24,4))
    return tr,te,c,t

def run(model,env,clocks,rule,mode,train=True):
    state,cells,mask=model
    n=len(cells);m=len(env)
    rules=np.tile(ACTIONS[rule],(m,24,1)) if isinstance(rule,int) else rule
    log=np.empty((m,24,3),'u1');z=np.empty((m,24,19))
    assert (state.shape==(H+8*n+11,) and cells.shape==(n,2) and mask.shape==(n,4)
            and env.shape==(m,74) and rules.shape==(m,24,4) and clocks.shape==(m,24,4) and m>0)
    args=(state,cells,mask,env,rules,clocks,log,z)
    for a,typ in zip(args,'dddBBdBd'):assert a.dtype==np.dtype(typ) and a.flags.c_contiguous
    before=guard(model) if not train else None
    tick=time.process_time_ns()
    rc=kernel()(n,m,train,mode,*(a.ctypes.data for a in args))
    cpu=(time.process_time_ns()-tick)*1e-9
    assert rc==0 and np.isfinite(state).all() and np.isfinite(z).all()
    if not train:assert guard(model)==before
    return log,z,cpu

def evaluate(seed):
    tr,te,c,t=streams(seed)
    out={}
    for mode in [0,1,2,4,8,16,32,64,256,257,260,272,273,1280]:
        m=fresh(seed,16); row=[]
        for i in range(4):
            sl=slice(i*240,(i+1)*240)
            l,z,_=run(m,tr[sl],c[sl],i%2,mode)
            vals=[score(run(clone(m),te,t,k,mode,False)[0]).mean() for k in [0,1]]
            row.extend([vals[i%2],vals[1-i%2],(unpack(l)[1][:20]==1).mean(),z[:20,:,7].mean(),z[:,:,6].mean()])
        out[mode]=row
    return out

ARMS={'base':0,**SINGLES,'route':MATCH,'primary':MATCH+1,'instant':MATCH+FAST+1,
      'nohistory':MATCH+2048+1}
def stats(log,z,n=12):
    a,tile,paid=unpack(log);wall=tile==1
    past=wall[:,:-1]
    p=z[:,:,:4]
    def cond(x,m):return float(x[m].mean()) if m.any() else None
    return dict(wall=wall.mean(),wall4=wall[:4].mean(),pmax=p.max(2).mean(),
        dominant=np.mean([np.bincount(x,minlength=4).max()/24 for x in a]),
        repeat=cond(a[:,1:]==a[:,:-1],past),alternative=(a!=p.argmax(2)).mean(),
        entropy=-(p*np.log(p)).sum(2).mean(),coverage=np.mean([len(set(x)) for x in log[:,:,2]]),
        alarm=z[:,:,7].mean(),negative=np.maximum(0,-z[:,:,5]).sum(),
        net_error=z[:,:,5].sum(),surprise=z[:,:,9].mean(),
        delta_wall=cond(z[:,:,5],wall),sat=z[:,:,14].mean()/(n*5),
        score2=z[:,:,10].mean(),trace=np.sqrt(z[:,:,11]).mean(),write=np.sqrt(z[:,:,12]).mean(),
        correct=cond(z[:,:,13]<0,wall),wall_write=cond(np.sqrt(z[:,:,12]),wall),
        projection=cond(z[:,:,13],wall),return20=score(log).mean(),
        route0=z[:,:,6].mean(),p95=(p.max(2)>.95).mean())

def latency(l):
    r=score(l)
    hits=np.flatnonzero(np.convolve(r,np.ones(5),mode='valid')>1e-9)
    return int(hits[0]+5 if len(hits) else 241)

def collect(seed):
    tic=time.process_time();tr,te,c,t=streams(seed)
    raw=dict(train=tr,test=te);measures={};diag={};hashes={};cpu={};steps=[0,0]
    def trial(name,m,sl,k,mode,train=True,detail=False):
        l,z,sec=run(m,tr[sl],c[sl],k,mode,train)
        cpu[name]=sec;steps[int(train)]+=l.shape[0]*24
        raw[name+'_log']=l
        raw[name+'_state']=m[0].copy()
        if detail:
            raw[name+'_z']=z[:20].astype('f4')
            diag[name]=stats(l[:20],z[:20],len(m[1]))
        return l,z
    def test(name,m,k,mode):
        l,z,sec=run(clone(m),te,t,k,mode,False)
        steps[0]+=len(te)*24;cpu[name]=sec;hashes[name]=guard(m)
        raw[name+'_probe']=l
        measures[name]=float(score(l).mean())
    for size in [16,32]:
        prefix='' if size==16 else 'wide_'
        raw[prefix+'cells'],raw[prefix+'mask']=fresh(seed,size)[1:]
        for arm,mode in ARMS.items():
            if size==32 and arm not in ['base','primary','route']:continue
            a=prefix+arm
            m=fresh(seed,size)
            for stage in range(4):
                sl=slice(240*stage,240*(stage+1))
                key=f'{a}_{stage}'
                l,z=trial(key,m,sl,stage%2,mode,detail=stage==1 or arm in ('base','primary','route'))
                measures[key+'_latency']=latency(l)
                measures[key+'_early']=float(score(l[:20]).mean())
                measures[key+'_wall']=(unpack(l[:20])[1]==1).mean()
                for j in (0,1):test(key+'AB'[j],m,j,mode)
                if stage==1 and arm in ('primary','route'):
                    for j in (0,1):test(key+'bare'+'AB'[j],m,j,MATCH)
                    # Clamp a single pathway by equalizing the two motor banks.
                    for bank in (0,1):
                        f=clone(m)
                        w=f[0][H:-11].reshape(2,-1);w[1-bank]=w[bank]
                        for j in (0,1):test(key+str(bank)+'AB'[j],f,j,mode)
                if stage!=0:continue
                if arm in ('base','primary','route'):
                    b=fresh(seed,size)
                    trial(a+'_fresh',b,slice(240,480),1,mode,detail=True)
                    test(a+'_indB',b,1,mode)
                    f=clone(m)
                    trial(a+'_frozen',f,slice(240,480),1,mode,False,True)
                    assert guard(f)==guard(m)
                    for j in (0,1):test(a+'_freeze'+'AB'[j],f,j,mode)
                if size==16 and arm=='base':
                    for single,bit in SINGLES.items():
                        f=clone(m)
                        trial('clamp_'+single,f,slice(240,260),1,bit|CLAMP,detail=True)
                        trial('released_'+single,f,slice(260,480),1,0)
                        for j in (0,1):test('clamp_'+single+'AB'[j],f,j,0)
                if size==16 and arm in ('base','primary','instant','route','nohistory'):
                    rng=np.random.default_rng([seed,41001])
                    slips=rng.random(480)<.10
                    indices=np.arange(480)==12
                    perturb=np.array([rng.permutation(4) for _ in range(480)],dtype='u1')
                    for kind,where in [('stable',np.zeros(480,bool)),('isolated',indices),('noise',slips),
                                       ('changed',np.ones(480,bool))]:
                        rules=np.tile(ACTIONS[0],(480,1))
                        if kind in ('isolated','changed'):rules[where]=ACTIONS[1]
                        else:rules[where]=perturb[where]
                        raw[kind+'_commands']=rules
                        f=clone(m)
                        tag=a+'_'+kind
                        l,z=trial(tag,f,slice(240,260),rules.reshape(20,24,4),mode,detail=True)
                        origin=m[0][H-2]
                        measures[tag+'_shift']=float(np.abs(z[:,:,6]-origin).mean())
                        measures[tag+'_alarm']=float(z[:,:,7].mean())
                        measures[tag+'_wall']=float((unpack(l)[1]==1).mean())
                        if kind=='changed':
                            raw[a+'_changed_copy']=l
            if size==16 and arm in ('base','primary','instant','route','nohistory'):
                assert np.array_equal(raw[a+'_changed_copy'],raw[a+'_1_log'][:20])
    return raw,dict(seed=seed,measures=measures,diag=diag,hashes=hashes,cpu=cpu,steps=steps,
                    process=time.process_time()-tic)

def job(seed):
    path=ROOT/('final' if seed in FINAL else 'dev')/str(seed)
    tic=time.process_time()
    raw,d=collect(seed)
    with path.with_suffix('.npz').open('xb') as f:np.savez_compressed(f,**raw)
    d['sha']=digest(path.with_suffix('.npz'))
    d['rss']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    d['total']=time.process_time()-tic
    with path.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['steps'],round(d['total'],3)

def check(register=False):
    path=ROOT/'registration.json'
    if register:
        assert not (ROOT/'final').exists() and not (ROOT/'original').exists()
        files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),
               *Path('experiments').glob('*.c'),Path('LOCKIN_PROTOCOL.md')]
        d=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               files={str(p):digest(p) for p in sorted(files)},numpy=np.__version__,
               python=platform.python_version(),platform=platform.platform())
        with path.open('x') as f:json.dump(d,f,indent=2)
    d=json.loads(path.read_bytes())
    assert all(digest(p)==sha for p,sha in d['files'].items())
    print('verified',d['utc'],digest(path),flush=True)

if __name__=='__main__':
    phase=sys.argv[1]
    ROOT.mkdir(exist_ok=True)
    if phase in ('register','check'):check(phase=='register')
    else:
        assert phase in ('original','dev','final','refdev')
        if phase in ('original','final'):check()
        (ROOT/phase).mkdir()
        build()
        tic=time.monotonic()
        seeds=DEV if phase in ('dev','refdev') else FINAL
        from experiments.lockin_reference import reference
        with ProcessPoolExecutor(5) as pool:
            if phase in ('original','refdev'):
                jobs=[(s,a,phase,4) for s in seeds for a in ('base','primary')]
                it=pool.map(reference,jobs)
            else:it=pool.map(job,seeds)
            for x in it:print(*x[:2],flush=True)
        print('wall',time.monotonic()-tic,flush=True)
