"""Eight-world examiner. Trial schedules and scoring stay outside the policy."""
from experiments import reuse as prior
from experiments.reuse import (ct,np,sys,time,Path,resource,platform,subprocess,hashlib,
   datetime,json,lru_cache,ProcessPoolExecutor,world,digest,CELLS,zstd,io)
OUT=Path('experiments/diversity_data')
LIB=Path(__file__).with_suffix('.dylib' if sys.platform=='darwin' else '.so')
DEV=range(251000,251005)
FINAL=range(252000,252100)
NAMES=('expand','reuse','nogrow','rnn','gru','attention','reinforce','actorcritic',
       'disabled','random','rnn8','gru4','attention5','open100')
TASKS='ABCDEFGH'
ORDER='ABCDEFGHCAFBH'
LENGTH=[24,6,3,3,8,8,6,2]
HELD=[24,8,5,5,8,12,8,4]
# Each metric uses the native score unit. No reward rescaling in the learning loop.
UNITS=np.array([1,2,1,1,8,8,3,1])
PARS=[0,0,0,114,102,102,52,65,0,0,204,224,230,0]
CUTS={'uniform':3,'local':5,'pooled':6,'direct':7,'port0':10,'port1':11,'port2':12,'port3':13,
      'randomized':0,'predictor':0,'clear':0,'share0':0,'share1':0,'share2':0}
EXPOSURE=240
TEST=48
LIMIT=1536
def build():
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-ffp-contract=off','-fno-strict-aliasing',
        *(['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']),
        'experiments/diversity.cpp','-o',str(LIB)],check=True)
@lru_cache(None)
def lib():
    d=ct.CDLL(str(LIB.resolve()))
    d.batch.argtypes=[ct.c_void_p]+[ct.c_int]*6+[ct.c_double]+[ct.c_void_p]*7
    d.check_gradient.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]
    d.check_gradient.restype=ct.c_double
    for a,k in enumerate(PARS[:13]):
        if k:assert d.dims(a)==4*k+2,(a,d.dims(a),k)
    return d

def initial(seed,arm):
    if arm=='open100':return prior.fresh(seed,'open')
    if arm=='expand':return prior.fresh(seed,'adaptive')
    if arm in ['reuse','disabled','nogrow']:return prior.fresh(seed,'reuse')
    if arm=='random':return np.zeros(1)
    a=NAMES.index(arm);k=PARS[a];rng=np.random.default_rng([seed,2510,a])
    s=np.zeros(4*k+2);s[:k]=rng.normal(0,.23,k);s[3*k:4*k]=1
    if 3<=a<=5:
        # Count the trained scalar baseline as one. Remove individual input/recurrent edges.
        ix=rng.choice({3:90,4:90,5:36}[a],k-99,replace=False)
        s[ix]=0;s[3*k+ix]=0
    if a==6:
        j=int(rng.integers(12));s[j]=s[3*k+j]=0
    return s
def params(arm,s):
    if arm=='expand':return 16+82*int(s[0])
    if arm in ('reuse','nogrow','disabled','open100'):return 52+int(s[166:214].sum())
    if arm=='random':return 0
    k=PARS[NAMES.index(arm)]
    return int(s[3*k:4*k].sum())+int(arm!='actorcritic')
def guard(s):
    if s.size in [280,1634]:return prior.sha(s)
    return hashlib.sha256(s.tobytes()).hexdigest()
def cut(seed,s,what):
    s=s.copy()
    if what=='randomized':
        rng=np.random.default_rng([seed,25087])
        for j,mask in [(16,s[64:112]),(118,s[166:214])]:
            ix=j+np.flatnonzero(mask);s[ix]=rng.permutation(s[ix])
        s[115:118]=rng.permutation(s[115:118])
    if what.startswith('share'):s[115+int(what[-1])]=0
    if what=='predictor':s[112:115]=0
    if what=='clear':prior.neutral(s)
    return s
def environment(seed,q,stage,n,split):
    # Independent streams for noise clocks and exogenous variables. No state-dependent RNG consumption.
    rng=np.random.default_rng([seed,25001,q,stage,split])
    key=np.random.default_rng([seed,25002,q])
    label=key.permutation(4)
    held=split>=2
    length=(HELD if held else LENGTH)[q]
    x=np.zeros((n,96),'u1');x[:,0]=length;x[:,80:84]=label;x[:,84:88]=key.permutation(4)
    def draw(maximum,cols=1):return rng.integers(maximum,size=(n,cols),dtype='u1')
    if q==0:
        for i in range(n):
            w=world(seed,25000+stage+100*split,i,held)
            x[i,1:50]=w.grid.ravel();x[i,50]=7*w.pos[0]+w.pos[1]
            x[i,51:75]=w.rng.integers(18-int(held),size=24)
    elif q in (1,2):x[:,1:3]=draw(4,2)
    elif q in (3,5,7):x[:,1:2]=draw(4)
    elif q==4:
        x[:,1:9]=draw(4,8);x[:,30:38]=draw(2,8)
        x[:,60:68]=2 if held else draw(2,8)
    else:
        for j,b in enumerate((1,25)):
            quality=draw(3,length)
            x[:,b:b+length]=quality
            x[:,49+12*j:49+12*j+length]=rng.random((n,length))<np.array([.12,.48,.86])[quality]
    clocks=np.random.default_rng([seed,25003,q,stage,split]).standard_exponential((n,24,4))
    perm=np.zeros((n,24),'u1')
    perm[:,:length]=np.argsort(rng.random((n,length)),axis=1)
    return x,clocks,perm
def play(s,arm,q,tape,n,train=False,lesion='',shuf=False,budget=0,trace=False):
    rows,clocks,perm=tape
    assert 0<n<=len(rows) and rows.shape[1]==96 and clocks.shape==(len(rows),24,4) and perm.shape==(len(rows),24)
    a=NAMES.index('reuse' if arm=='open100' else arm);assert s.shape==(lib().dims(a),)
    rec=np.zeros((n,24,3),np.int16);z=np.zeros((n,24,36),'f4') if trace else None
    metrics=np.zeros(5)
    args=(CELLS,rows,clocks,perm,rec,metrics,z)
    for b,t in zip((s,*args),'ddBdBhd f'.replace(' ','')):
        if b is not None:assert b.dtype==np.dtype(t) and b.flags.c_contiguous
    pre=guard(s)
    m=lib().batch(s.ctypes.data,a,q,n,train,CUTS.get(lesion,0),shuf,budget,
        *[v.ctypes.data if v is not None else None for v in args])
    assert 0<m<=n and np.isfinite(s).all() and np.isfinite(metrics).all(),(arm,q,m)
    if not train or arm in ('disabled','random'):assert pre==guard(s)
    length=int(rows[0,0]);assert metrics[4]==m*length
    return rec[:m,:length].copy(),metrics,(z[:m,:length].copy() if trace else None)
def unit(q,log):
    if q in (4,5):return log[:,:,2].mean()*.01
    return log[:,:,2].sum(1).mean()*.01/UNITS[q]
LEARN=[a for a in NAMES if a not in ('disabled','random')]
TARGETS=('reuse','nogrow')
def study(seed,replay=None):
    panels={};blocks=[];raw={};audit={};v={};counts={};timings={}
    for j,name in enumerate(ORDER):
        q=TASKS.index(name)
        tape=environment(seed,q,j,LIMIT,0)
        blocks.append(tape)
        raw[f'block{j}']=tape[0]
    for q,name in enumerate(TASKS):
        for split in (1,2,3):
            panels[q,split]=environment(seed,q,20,TEST,split)
            raw[f'panel{name}{split}']=panels[q,split][0]
        if not q:
            train={r[:51].tobytes() for i,b in enumerate(blocks) if ORDER[i]=='A' for r in b[0]}
            held={r[:51].tobytes() for r in panels[q,2][0]}
            assert not train&held and len(held)==TEST and not held&{r[:51].tobytes() for r in panels[q,3][0]}
    def run(tag,s,arm,q,tape,n,train=False,lesion='',shuffle=False,cap=False,trace=False):
        before=guard(s)
        if cap and replay is not None:n=replay[tag]
        budget=.00013*LENGTH[q] if cap and replay is None else 0.
        log,c,z=play(s,arm,q,tape,n,train,lesion,shuffle,budget,trace)
        if cap:counts[tag]=len(log)
        assert tag not in audit
        audit[tag]=[arm,q,train,before,guard(s),*c.tolist()]
        raw[tag+'_log']=log
        if z is not None:raw[tag+'_activity']=z
        if train:raw[tag+'_state']=s.copy()
        return unit(q,log)
    def probe(tag,s,arm,q,split=2,lesion='',trace=False):
        m=cut(seed,s,lesion) if lesion else s.copy()
        v[tag]=float(run(tag,m,arm,q,panels[q,split],TEST,lesion=lesion,trace=trace))
    for arm in NAMES:
        start=time.process_time()
        base=initial(seed,arm);s=base.copy()
        v[arm+'_bytes']=s.nbytes
        for q,ch in enumerate(TASKS):
            key=arm+'_'+ch
            probe(key+'_cold',base,arm,q)
            m=base.copy()
            run(key+'_solo',m,arm,q,blocks[q],EXPOSURE,True)
            probe(key+'_ind',m,arm,q)
            probe(key+'_iid',m,arm,q,1)
            if arm in TARGETS+('rnn8','gru4','attention5'):
                long=m.copy()
                suffix=tuple(b[EXPOSURE:] for b in blocks[q])
                run(key+'_extend',long,arm,q,suffix,4*EXPOSURE,True)
                probe(key+'_long',long,arm,q)
                probe(key+'_long_iid',long,arm,q,1)
            if arm in TARGETS:
                for lesion in ('pooled','direct','local','uniform','predictor','randomized'):
                    probe(key+'_ind_'+lesion,m,arm,q,lesion=lesion)
        for i,ch in enumerate(ORDER):
            q=TASKS.index(ch);name=arm+'_'+ch
            if i<8:probe(name+'_pre',s,arm,q)
            else:probe(name+'_before_return',s,arm,q)
            train=arm+f'_learn{i}'
            run(train,s,arm,q,blocks[i],EXPOSURE,True,trace=arm in TARGETS and i<8)
            log=raw[train+'_log']
            v[train+'_early']=float(unit(q,log[:24]))
            v[train+'_late']=float(unit(q,log[-24:]))
            v[train+'_pars']=params(arm,s)
            if i<8:
                v[name+'_early_gain']=float(unit(q,log[:24])-unit(q,raw[name+'_solo_log'][:24]))
                probe(name+'_first_iid',s,arm,q,1)
            for j in range(min(i+1,8)):
                probe(arm+f'_s{i}_'+TASKS[j],s,arm,j,trace=arm in TARGETS and i==12)
        for j,ch in enumerate(TASKS):
            name=arm+'_'+ch
            first=v[arm+f'_s{j}_'+ch];end=v[arm+'_s12_'+ch]
            v[name+'_first']=first;v[name+'_end']=end
            v[name+'_fwd']=v[name+'_pre']-v[name+'_cold']
            v[name+'_back']=end-first
            v[name+'_forget']=max(v[arm+f'_s{i}_'+ch] for i in range(j,13))-end
            v[name+'_eff']=first-v[name+'_ind']
            v[name+'_prior_loss']=first-v[arm+'_s7_'+ch]
            if ch in ORDER[8:]:v[name+'_return_gain']=v[arm+f'_s{ORDER.index(ch,8)}_'+ch]-v[name+'_before_return']
            if arm in TARGETS:
                for lesion in CUTS:probe(name+'_'+lesion,s,arm,j,lesion=lesion)
            # Isolated adaptation arm. The held scoring panel is never used for updates.
            m=s.copy();run(name+'_extra',m,arm,j,panels[j,3],TEST,True)
            probe(name+'_adapted',m,arm,j)
            v[name+'_adapt_gain']=v[name+'_adapted']-end
        if arm in TARGETS:
            # Return to A at block 9. Restore protected subsets from that checkpoint into the last one.
            source=raw[arm+'_learn9_state']
            for part,ranges in [('sense',[(112,115)]),('actor',[(16,64),(115,166)]),
                       ('pooled',[(115,118)]),('both',[(16,64),(112,166)]),('route',[(262,280)])]:
                m=s.copy()
                for l,r in ranges:m[l:r]=source[l:r]
                probe(arm+'_restore_'+part,m,arm,0)
        v[arm+'_train_cpu']=sum(audit[arm+f'_learn{i}'][5] for i in range(13))
        v[arm+'_train_steps']=sum(audit[arm+f'_learn{i}'][9] for i in range(13))
        v[arm+'_test_cpu']=sum(audit[arm+'_s12_'+ch][5] for ch in TASKS)
        v[arm+'_end_pars']=params(arm,s)
        if arm in TARGETS:
            m=base.copy()
            for i,ch in enumerate(ORDER):
                run(arm+f'_shuf{i}',m,arm,TASKS.index(ch),blocks[i],EXPOSURE,True,shuffle=True)
            for j,ch in enumerate(TASKS):probe(arm+'_'+ch+'_shuffled',m,arm,j)
        if arm in LEARN:
            m=base.copy();cpu=steps=0
            for i,ch in enumerate(ORDER):
                tag=arm+f'_cpu{i}'
                run(tag,m,arm,TASKS.index(ch),blocks[i],LIMIT,True,cap=True)
                cpu+=audit[tag][5];steps+=audit[tag][9]
            v[arm+'_budget_time']=cpu;v[arm+'_budget_steps']=steps
            for j,ch in enumerate(TASKS):probe(arm+'_'+ch+'_budget',m,arm,j)
        timings[arm]=time.process_time()-start
    return raw,dict(seed=seed,audit=audit,values=v,counts=counts,timing=timings,stack=lib().stack_bytes())

def job(seed):
    tic=time.process_time()
    raw,d=study(seed)
    p=OUT/('dev' if seed in DEV else 'final')/str(seed)
    buf=io.BytesIO()
    np.savez(buf,**raw)
    with p.with_suffix('.zst').open('xb') as f:f.write(zstd.compress(buf.getvalue(),level=4))
    d.update(sha=digest(p.with_suffix('.zst')),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             seconds=time.process_time()-tic)
    with p.with_suffix('.json').open('x') as f:json.dump(d,f,allow_nan=False)
    return seed,d['seconds'],p.with_suffix('.zst').stat().st_size
def registration(write=False):
    prior.registration()
    p=OUT/'registration.json'
    if write:
        assert not (OUT/'final').exists()
        files=[*Path('experiments').glob('divers*.*'),Path('DIVERSITY_PROTOCOL.md'),Path('diversity_check.py'),prior.OUT/'registration.json']
        d=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,
               platform=platform.platform(),numpy=np.__version__,files={str(f):digest(f) for f in sorted(files) if f.suffix in ('.py','.cpp','.hpp','.md','.json')})
        with p.open('x') as f:json.dump(d,f,indent=2)
    d=json.loads(p.read_bytes())
    assert all(digest(k)==v for k,v in d['files'].items())
    print('verified',d['utc'],digest(p),flush=True)
if __name__=='__main__':
    phase=sys.argv[1]
    if phase in ('register','check'):registration(phase=='register')
    else:
        assert phase in ('dev','final')
        if phase=='final':registration()
        build()
        (OUT/phase).mkdir(parents=True)
        start=time.monotonic()
        with ProcessPoolExecutor(4) as pool:
            for r in pool.map(job,DEV if phase=='dev' else FINAL):print(r,flush=True)
        print('wall',time.monotonic()-start,flush=True)
