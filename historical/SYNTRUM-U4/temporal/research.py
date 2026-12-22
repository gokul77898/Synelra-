from temporal.lab import *
from temporal import predict,peers
import os,datetime,platform,shutil
root=Path('evidence')
def digest(b):return hashlib.sha256(b).hexdigest()
def lock(write=False):
    paths=['TEMPORAL_PROTOCOL.md','temporal/cells.cpp','temporal/predict.cpp','temporal/comparison.inc','temporal/generated.cpp',
           *[str(p) for p in Path('temporal').glob('*.py') if p.name in ['lab.py','research.py','predict.py','peers.py','stats.py']],
           *[str(p) for p in Path('experiments').glob('*') if p.suffix in ['.py','.cpp','.c','.hpp']],
           *[str(p) for p in Path('syntrum').glob('*.py')]]
    d={p:digest(Path(p).read_bytes()) for p in sorted(paths)}
    f=Path('temporal.lock')
    if write:
        with f.open('x') as g:json.dump(dict(time=str(datetime.datetime.now(datetime.timezone.utc)),sources=d,python=sys.version,numpy=np.__version__,os=platform.platform()),g,indent=1)
    assert json.loads(f.read_text())['sources']==d
def mixed(seed):
    x,c=cues(seed,640);i=np.arange(1,len(x),2)
    x[i,4+(1<<x[i,0].astype(int))//2]=np.random.default_rng([seed,26109]).integers(4,size=len(i))
    return x,c
def pulse_study(seed,v,raw,rep):
    te=[cues(seed,576,True,d) for d in (0,1)]
    tr=mixed(seed);raw['mixed']=tr[0]
    def check(key,w,a,cut=0):
        for j,t in enumerate(te):
            z,time_used=pulse(w,a,t,False,cut)
            tag=key+str(j);raw[tag+'choices']=z[:,:2].astype('u1')
            if key in ['dual','first','recent','plain','silent']:raw[tag+'state']=z.reshape(9,64,-1)[:,:4,:].copy()
            v[tag+'infer']=time_used
            # Matched four-cue sets, identical intervening signal.
            for i,b in enumerate(z.reshape(9,16,4,-1)):
                prefix=tag+'d'+str(2**i)
                v[prefix]=float(b[:,:,1].mean())
                for label,ix in [('motor',slice(2,6)),('input',slice(6,18)),('early',slice(18,30)),('late',slice(54,66))]:
                    v[prefix+label]=float(np.abs(b[:,:,ix]-np.roll(b[:,:,ix],1,1)).sum(2).mean()*.5)
    for a in (['dual','first','recent','plain'] if rep else names):
        w=init(seed,a);z,sec=pulse(w,a,tr,True)
        raw[a+'pulse']=w.copy();raw[a+'learning']=z[:,:2].astype('u1')
        v[a+'cpu']=sec;check(a,w,a)
    for k in ['clean','shuffle','disabled','erased','randomized']:
        a='dual';w=init(seed,a)
        if k in ('erased','randomized'):w=raw['dualpulse'].copy()
        elif k!='disabled':
            z,_=pulse(w,a,cues(seed,640) if k=='clean' else tr,True,2 if k=='shuffle' else 0)
            raw[k+'learning']=z[:,:2].astype('u1')
        if k=='randomized':np.random.default_rng([seed,26134]).shuffle(w)
        raw[k+'pulse']=w.copy();check(k,w,a,int(k=='erased'))
def independent(seed,v,raw,rep,replay=None):
    full=['dual','reuse','nogrow','expand','disabled','random','reinforce','actorcritic','gru4','attention5','plain','eligibility','pair','nojoin','first','recent','noelig','shuffled',*peers.agents]
    for q in ([1,2,3,5,7] if rep else range(8)):
        task=dv.TASKS[q];n=240 if q in [0,4,6] else 2400
        te=dv.environment(seed,q,41,128,2);tr=dv.environment(seed,q,40,n,0)
        raw[task+'test']=te[0];raw[task+'train']=tr[0]
        if not q:assert not {x[:51].tobytes() for x in te[0]}&{x[:51].tobytes() for x in tr[0]}
        def trial(a,t,tag,cap=0):
            alg='dual' if a in ('noelig','shuffled') else a
            peer=a in peers.agents;w=peers.start(seed,a) if peer else init(seed,alg)
            f=peers.evaluate if peer else run
            opt={'lam':0.} if a=='noelig' else {'cut':2} if a=='shuffled' else {}
            if cap and replay is not None:
                t=tuple(x[:int(replay[tag+'count'])] for x in t);cap=0.
            l,sec,_=f(w,alg,q,t,True,budget=cap,**opt)
            v[tag+'count']=len(l);v[tag+'cpu']=sec;v[tag+'bytes']=w.nbytes
            v[tag+'start']=dv.unit(q,l[:48]);v[tag+'last']=dv.unit(q,l[-48:])
            # Pack complete episodes, with observation and action in separate bytes, reward cents signed.
            assert l.min()>=-128 and l.max()<=255
            raw[tag+'actions']=l[:,:,1].astype('u1')
            if a=='dual' or q in [0,6]:raw[tag+'log']=l
            raw[tag+'w']=w.copy()
            orig=digest(w.tobytes())
            log,sec,_=f(w.copy(),alg,q,te)
            v[tag+'infer']=sec;v[tag]=dv.unit(q,log)
            raw[tag+'test']=log.astype('i2')
            if q==1:
                for j in (0,1):v[tag+'read'+str(j)]=log[:,j-2,2].mean()*.01
            if a=='dual' and not tag.startswith('time'):
                for key,cut in [('erase',1),('early',3),('late',4),('intact',0),('perm',0)]:
                    wc=w.copy()
                    if key=='perm':np.random.default_rng([seed,26122]).shuffle(wc)
                    log,_,z=run(wc,a,q,te,cut=cut,trace=True)
                    v[tag+key]=dv.unit(q,log)
                    raw[tag+key+'trace']=z[:4].copy();raw[tag+key+'probe']=log
                    if key=='intact':assert np.array_equal(log,raw[tag+'test'])
                    if q==1:
                        for j in (0,1):v[tag+key+'read'+str(j)]=log[:,j-2,2].mean()*.01
                assert digest(w.tobytes())==orig
        arms=['dual','reuse','noelig','shuffled','random','plain','first','recent','nojoin'] if rep else full
        if q in [0,4,6]:arms=['dual','reuse','nogrow','random','disabled','GRU','LSTM','ATTN','RNN']
        for a in arms:trial(a,tr,task+a)
        if not rep and q in [1,2,3]:
            pool=dv.environment(seed,q,40,4096,0)
            for a in ['dual','RNN','GRU','ATTN','LSTM','reuse']:
                trial(a,pool,'time'+task+a,.005)
def one(job):
    phase,seed=job;dest=root/phase/str(seed)
    if dest.with_suffix('.json').exists():return
    tic=time.process_time();raw={};v={};rep=phase=='replication'
    pulse_study(seed,v,raw,rep)
    v.update({'pred'+k:x for k,x in predict.study(seed,raw).items()})
    independent(seed,v,raw,rep)
    v['workspace']=lib().workspace();v['frames']=peers.dll().peer_frames()
    stream=io.BytesIO();np.savez(stream,**raw);b=zstd.compress(stream.getvalue(),level=3)
    assert shutil.disk_usage('.').free>300*2**20
    dest.with_suffix('.zst').write_bytes(b)
    v['rss']=resource.getrusage(0).ru_maxrss;v['cpu']=time.process_time()-tic
    dest.with_suffix('.json').write_text(json.dumps(dict(seed=seed,raw_sha=digest(b),v=v),allow_nan=False))
    return seed,round(v['cpu'],3),len(b),v['rss']
def main(phase):
    if phase=='build':
        build();predict.compile_pred();peers.compile_peers();dv.build();return
    if phase=='lock':lock(True);return
    if phase!='dev':lock()
    (root/phase).mkdir(exist_ok=True,parents=True)
    start=time.monotonic()
    with ProcessPoolExecutor(3) as pool:
        for item in pool.map(one,[(phase,s) for s in {'dev':range(261010,261013),'final':range(262000,262100),'replication':range(263000,263100)}[phase]]):print(item,flush=True)
    print('elapsed',time.monotonic()-start)
if __name__=='__main__':main(sys.argv[1])
