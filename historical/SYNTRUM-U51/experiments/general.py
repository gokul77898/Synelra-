"""Read-only evaluation in the native simulator. Every rule and phase stays in this examiner."""
from experiments.lockin import (ct,np,Path,sys,subprocess,hashlib,json,datetime,platform,time,
 resource,lru_cache,ProcessPoolExecutor,world,Retrieval,RULES,H,score,unpack,digest,fresh,clone,
 guard,latency,check as historical)
from itertools import permutations
ROOT=Path('experiments/general_data')
DEV=range(221000,221003)
FINAL=range(222000,222100)
WIDTHS=(2,3,4,6,8)
LIB=Path(__file__).with_suffix('.dylib' if sys.platform=='darwin' else '.so')
MAPPINGS=np.array(list(permutations(range(4))),dtype='u1')
A,B,C=np.array(RULES,dtype='u1')
ARMS=('frozen','disabled','random','shuffled','fixed0','fixed1')

def build():
    flags=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off',*flags,
                    str(Path(__file__).with_suffix('.c')),'-o',str(LIB),'-lm'],check=True)

@lru_cache(None)
def kernel():
    dll=ct.CDLL(str(LIB.resolve()))
    assert dll.header_size()==H
    f=dll.examine
    f.argtypes=[ct.c_int]*6+[ct.c_void_p]*9
    f.restype=ct.c_int
    return f

def structure(seed):
    rng=np.random.default_rng([seed,22001])
    order=rng.permutation(24)[:8]
    durations=rng.integers(192,289,8)
    return MAPPINGS[order],durations

def streams(seed):
    perms,durations=structure(seed)
    def gen(group,i,held):
        w=world(seed,group,i,held)
        return np.r_[w.grid.ravel(),7*w.pos[0]+w.pos[1],w.rng.integers(18-int(held),size=24)].astype('u1')
    count=int(durations.sum())
    tr=np.stack([gen(0,i,False) for i in range(count)])
    te=np.stack([gen(22002,i,True) for i in range(480)])
    # Obstacles in held and training grids differ in count. Verify disjointness directly.
    assert {x[:50].tobytes() for x in tr}.isdisjoint({x[:50].tobytes() for x in te})
    c=Retrieval(seed).noise.standard_exponential((count,24,4))
    t=np.random.default_rng([seed,22003]).standard_exponential((480,24,4))
    rng=np.random.default_rng([seed,22004])
    aux=np.zeros((count,24,8),dtype='u1')
    aux[:,:,:4]=(rng.random((count,24,4))<.1)*rng.integers(1,3,(count,24,4))
    aux[:,1:,4]=np.argsort(rng.random((count,23)),axis=1)
    aux[:,:,5]=rng.integers(2,size=(count,24))
    aux[:,:,6:]=rng.integers(49,size=(count,24,2))
    return tr,te,c,t,aux,perms,durations

def run(model,env,clock,aux,rule,train=False,mode=257,arm=0,stress=0,local=False):
    state,cells,mask=model
    n=len(env)
    rules=np.ascontiguousarray(np.broadcast_to(rule,(n,24,4)),dtype='u1')
    log=np.empty((n,24,4),'u1');z=np.empty((n,24,8))
    assert state.shape==(H+107,) and cells.shape==(12,2) and mask.shape==(12,4)
    assert env.shape==(n,74) and clock.shape==(n,24,4) and aux.shape==(n,24,8)
    assert rules.max()<=3 and aux[:,1:,4].max()<23
    args=(state,cells,mask,env,rules,clock,aux,log,z)
    for a,typ in zip(args,'dddBBdBBd'):assert a.dtype==np.dtype(typ) and a.flags.c_contiguous
    before=guard(model) if not train else None
    start=time.process_time_ns()
    rc=kernel()(n,train,mode,arm,stress,local,*(a.ctypes.data for a in args))
    cpu=(time.process_time_ns()-start)*1e-9
    assert rc==0 and np.isfinite(state).all() and np.isfinite(z).all()
    assert np.allclose(z[:,:,:4].sum(2),1.)
    if not train:assert guard(model)==before
    return log,z,cpu

def study(seed):
    tr,te,c,t,aux,perms,durations=streams(seed)
    raw=dict(train=tr,test=te,perms=perms,durations=durations,aux=aux)
    steps=[0,0];cpu={};digests={};values={}
    def go(key,m,rule,start=0,n=24,train=False,mode=257,arm=0,stress=0,local=False,detail=False):
        sl=slice(start,start+n)
        env,clock=(tr,c) if train else (te,t)
        if not train:digests[key]=guard(m)
        l,z,sec=run(m,env[sl],clock[sl],aux[sl],rule,train,mode,arm,stress,local)
        steps[int(train)]+=n*24
        assert key not in cpu
        cpu[key]=sec
        if train:raw[key+'_state']=m[0].copy()
        if detail:raw[key+'_trace']=z.astype('f4')
        raw[key+'_log']=l
        raw[key+'_route']=z[:,:,4].astype('f2')
        r=score(l);values[key]=r.mean()
        return r,z[:,:,4],l
    def acquire(name,mode=257,local=False):
        m=fresh(seed,16)
        for j,rule in enumerate((A,B)):
            go(name+'_learn'+str(j),m,rule,j*240,240,True,mode,local=local)
            if j==0:go(name+'_singleA',clone(m),A,0,48,mode=mode,local=local)
        b=fresh(seed,16)
        go(name+'_freshB',b,B,240,240,True,mode,local=local)
        go(name+'_singleB',clone(b),B,240,48,mode=mode,local=local)
        return m
    def returning(key,parent,mode=257,arm=0,local=False,live=False):
        m=clone(parent)
        if live:
            # Relearn on training-distribution worlds, then test in frozen clones.
            for j,rule in enumerate((A,B)):
                go(key+'_relearn'+str(j),m,rule,480+240*j,240,True,mode,local=local)
                go(key+'_post'+'AB'[j],clone(m),rule,240*j,240,mode=mode,local=local)
            return
        for j,rule in enumerate((A,B)):
            tag=key+'_'+'AB'[j]
            r,route,l=go(tag,m,rule,240*j,240,False,mode,arm,local=local,detail=key=='frozen')
            values[tag+'_first']=r[:20].mean()
            values[tag+'_latency']=latency(l)
            values[tag+'_wall']=(unpack(l[:20])[1]==1).mean()
            values[tag+'_share0']=route.mean()
            values[tag+'_tail']=r[-220:].mean()
            assert guard(m)==guard(parent)
    base=acquire('original',0)
    returning('original',base,0)
    main=acquire('lock')
    for i,name in enumerate(ARMS):returning(name,main,arm=i)
    returning('live',main,live=True)
    returning('base_live',base,0,live=True)
    # Same world and clock stream as continued training. No persistent writes.
    sealed=clone(main)
    for i,rule in enumerate((A,B)):
        tag='sealed_'+str(i)
        l,z,sec=run(sealed,tr[480+i*240:720+i*240],c[480+i*240:720+i*240],
                    aux[480+i*240:720+i*240],rule)
        assert guard(sealed)==guard(main)
        raw[tag+'_log']=l;digests[tag]=guard(sealed);cpu[tag]=sec;steps[0]+=len(l)*24
        values[tag]=score(l).mean()
        go('sealed_post'+'AB'[i],clone(sealed),rule,240*i,240)
    local=acquire('local',257,True)
    returning('local',local,local=True)
    # Frozen test immediately on either mapping from the identical AB checkpoint.
    for key,m in [('lock',main),('local',local)]:
        for label,rule in zip('AB',(A,B)):
            go(key+'_probe'+label,clone(m),rule,0,48,local=key=='local')
    # Same unexpected within-episode schedule on each matched stress branch.
    rng=np.random.default_rng([seed,22005])
    seq=[];k=int(rng.integers(2))
    while len(seq)<24*96:
        seq.extend([k]*int(rng.integers(35,146)));k=1-k
    seq=np.array(seq[:24*96]).reshape(96,24)
    switches=np.stack((A,B))[seq]
    raw['switches']=switches
    for tag,model,local_flag in [('lock',main,False),('local',local,True)]:
        for x,rule in zip('AB',(A,B)):
            for arm in (4,5):
                go(tag+f'_cal{arm}'+x,clone(model),rule,384,48,arm=arm,local=local_flag)
    for j,label in enumerate(('clean','moving','noisy','delayed')):
        for tag,model,local_flag in [('lock',main,False),('local',local,True)]:
            key=tag+'_'+label
            r,route,l=go(key,clone(model),switches,96,96,stress=j,local=local_flag)
            values[key+'_wall']=(unpack(l)[1]==1).mean()
            values[key+'_paid']=unpack(l)[2].sum()/96
            # Sign chosen from independent frozen fixed-bank return calibration only.
            cal=[int(values[tag+'_cal5'+x]>values[tag+'_cal4'+x]) for x in 'AB']
            values[key+'_alignment']=np.where(np.take(cal,seq),1-route,route).mean()
    go('partial_untrained',clone(main),C,192,48)
    ac=fresh(seed,16)
    go('ac_trainA',ac,A,0,240,True)
    go('ac_trainC',ac,C,240,240,True)
    for x,rule in zip('AC',(A,C)):go('partial_'+x,clone(ac),rule,192,48)
    # Randomized matched prefixes. No stage label enters the circuit.
    m=fresh(seed,16);off=0
    for i,(rule,n) in enumerate(zip(perms,durations)):
        n=int(n);k=i+1
        go(f'train{k}',m,rule,off,n,True)
        go(f'first{k}',clone(m),rule,0,24)
        solo=fresh(seed,16)
        go(f'solo_train{k}',solo,rule,off,n,True)
        go(f'solo{k}',clone(solo),rule,0,24)
        off+=n
        if k not in WIDTHS:continue
        results=[];bank=[];routes=[];starts=[];solo_scores=[];match=[]
        for j,p in enumerate(perms[:k]):
            key=f'k{k}_r{j}'
            # Independent calibration and held test for both forced pathways.
            forced=[];cal=[]
            for h in range(2):
                cal.append(go(key+f'_cal{h}',clone(m),p,24,12,arm=h+4)[0].mean())
                forced.append(go(key+f'_path{h}',clone(m),p,0,24,arm=h+4)[0].mean())
            preferred=int(cal[1]>cal[0])
            r,v,l=go(key,clone(m),p,0,24)
            results.append(r.mean());bank.append(forced[preferred])
            routes.append(v.mean());match.append((1-v if preferred else v).mean())
            starts.append(values[f'first{j+1}']);solo_scores.append(values[f'solo{j+1}'])
        results=np.array(results);bank=np.array(bank)
        for name,val in dict(mean=results.mean(),worst=results.min(),joint=(results>0).all(),
                fraction=(results>0).mean(),earliest=results[0],last=results[-1],
                immediate=np.mean(starts),alone=np.mean(solo_scores),loss=np.mean(starts)-results.mean(),
                forced=bank.mean(),alignment=np.mean(match),spread=np.ptp(routes),
                forcedpositive=(bank>0).mean(),routinggap=(bank-results).mean(),
                separation=np.mean([np.sum(x!=y) for ix,x in enumerate(perms[:k]) for y in perms[:ix]])).items():
            values[f'k{k}_{name}']=float(val)
    return raw,dict(seed=seed,values=values,steps=steps,hashes=digests,cpu=cpu)

def job(seed):
    start=time.process_time();raw,d=study(seed)
    p=ROOT/('final' if seed in FINAL else 'dev')/str(seed)
    with p.with_suffix('.npz').open('xb') as f:np.savez_compressed(f,**raw)
    d.update(sha=digest(p.with_suffix('.npz')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             seconds=time.process_time()-start)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['steps'],d['seconds']

def lock(register=False):
    historical()
    f=ROOT/'registration.json'
    if register:
        assert not any((ROOT/x).exists() for x in ('reference','final'))
        files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),
               *Path('experiments').glob('*.c'),Path('GENERAL_PROTOCOL.md'),
               Path('experiments/lockin_data/registration.json')]
        d=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               python=sys.version,numpy=np.__version__,platform=platform.platform(),
               files={str(p):digest(p) for p in sorted(files)})
        with f.open('x') as h:json.dump(d,h,indent=1)
    d=json.loads(f.read_bytes())
    assert all(digest(p)==v for p,v in d['files'].items())
    print('verified',d['time'],digest(f),flush=True)

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True)
    phase=sys.argv[1]
    if phase in ('check','register'):lock(phase=='register')
    else:
        assert phase in ('final','dev','reference','refdev')
        if phase in ('final','reference'):lock()
        from experiments.general_reference import refjob
        (ROOT/phase).mkdir()
        if phase in ('dev','final'):build()
        tic=time.monotonic()
        with ProcessPoolExecutor(5) as pool:
            for row in pool.map(job if phase in ('dev','final') else refjob,
                                FINAL if phase in ('final','reference') else DEV):print(*row,flush=True)
        print('wall',time.monotonic()-tic,flush=True)
