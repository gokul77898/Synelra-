from unified.core import *
import csv
from temporal.stats import stats
from temporal.research import digest
ROOT=Path('evidence')
PHASES={'solo':292000,'main':292000,'devsolo':291020,'devmain':291020}
def sources():
    return {str(p):digest(p.read_bytes()) for p in sorted([Path('UNIFIED_PROTOCOL.md'),*[Path('unified')/x for x in ['brain.cpp','core.py','study.py','comparisons.py']],*[p for group in ['temporal','experiments','syntrum'] for p in Path(group).iterdir() if p.suffix in ['.py','.cpp','.c','.hpp','.inc']]])}
def checklock():
    assert sources()==json.loads(Path('unified.lock').read_bytes())['files']
def network(s):
    w,p=init(s);p[:,:15]*=.4
    return w,p
def data(s):
    tr,te=setdata(s,2,404)
    return tr,te
def unrelated(seed,t):
    qs,x,st,c=t;rng=np.random.default_rng([seed,292044]);rows=np.zeros_like(x)
    rows[:,0]=x[:,0];rows[:,1:25]=rng.integers(81,size=(len(x),24),dtype='u1')
    rows[:,80:84]=rng.permutation(4)
    return np.full_like(qs,8),rows,rng.integers(3,size=st.shape,dtype='u1'),c
def compact(t,l):
    return l[np.arange(24)[None,:]<t[1][:,:1]].astype('i2')
def task(pair):
    phase,s=pair;prefix=ROOT/phase/str(s)
    if prefix.with_suffix('.json').exists():return
    tic=time.process_time()
    tr,te=data(s);mixtr=mix(s,cat(tr),0)
    net=network(s);W=lib().state(2);idx=lib().state(1)
    raw={'projection':net[1],'initial':net[0].copy(),'test_q':te[0],'test_rows':te[1],'test_stim':te[2]}
    v={};audit={};rng=np.random.default_rng([s,292041])
    def attach(k,r,labels=TASKS):
        for a,b in zip(labels,r):v[k+'_'+a]=float(b)
    def go(k,net,t,train=False,arm='full',tasks=ids,trace=False,use=False):
        w,p=net;before=guard(w,p);l,m,z,support=run(net,t,train,arm,trace=trace,support=use)
        after=guard(w,p);assert k not in audit
        audit[k]=[before,after,*m.tolist()]
        raw[k+'_log']=compact(t,l)
        if z is not None:raw[k+'_neural']=z
        if train:
            raw[k+'_state']=w.copy()
            v[k+'_exchanges']=w[idx-1]
        v[k+'_cpu']=m[0];v[k+'_sensory_mse']=m[3]/max(1,m[4])
        if tasks:attach(k,scores(t,l,tasks),[dv.TASKS[q] for q in tasks])
        return support
    def probe(k,net,arm='full',t=te,trace=False):
        return go(k,(net[0].copy(),net[1]),t,False,arm,trace=trace)
    if phase.endswith('solo'):
        for i,q in enumerate(ids):
            single=network(s);k=TASKS[i]
            go('learn'+k,single,tr[i],True,tasks=[q],trace=True)
            z=pick(te,te[0]==q)
            go('solo'+k,single,z,tasks=[q])
            v['solo_'+k]=v['solo'+k+'_'+k]
        for a in ['disabled','random']:
            ref=network(s);go(a+'train',ref,mixtr,True,a)
            probe(a,ref,a)
        raw['train_rows']=mixtr[1];raw['train_stim']=mixtr[2];raw['train_q']=mixtr[0]
    else:
        order=rng.permutation(len(tr));raw['order']=order
        # One continuous instance throughout the blocked curriculum.
        for j,i in enumerate(order):
            go(f'block{j}',net,tr[i],True,tasks=[ids[i]])
            probe(f'after{j}',net)
            a=TASKS[i];v['arrival_'+a]=v[f'after{j}_'+a]
        probe('blocked',net,trace=True)
        for a in ['fixed','no_time','no_prediction','no_recurrence','blind','lagged','full']:
            net=network(s)
            go('train'+a,net,mixtr,True,a,trace=(a=='full'))
            probe(a,net,a if a!='lagged' else 'full',trace=a=='full')
        w,p=net
        for a in ['no_time','no_prediction','no_recurrence','blind']:probe('cut'+a,net,a)
        # Cross-context interventions keep the exact current trial and clocks.
        q,x,z,c=te
        shuf=rng.permutation(len(q));raw['shuf']=shuf
        probe('mismatched',net,t=(q,x,z[shuf],c))
        probe('within',net,t=(q,x,z[:,rng.permutation(24)].copy(),c))
        iid=mix(s,cat([tape(s,qid,96,406,1) for qid in ids]),84)
        probe('iid',net,t=iid)
        cal=[tape(s,qid,32,408,1) for qid in ids]
        # No labels or test rewards for selecting synapses. Equal per-task normalized use.
        acts=[]
        for j,t in enumerate(cal):
            u=go('cal'+str(j),(w.copy(),p),t,tasks=[ids[j]],use=True)
            acts.append(u/(u.sum()+1.e-20))
        raw['motor_use']=np.array(acts)
        ranks=np.sort(np.array(acts),axis=0)[-2]
        common=np.argsort(-ranks)[:32];assert ranks[common[-1]]>0
        active=np.flatnonzero(w[W:2*W]);naive=network(s)[0]
        born=active[naive[W+active]==0];raw['born']=born
        raw['common']=common;v['born_n']=len(born)
        # Match magnitude as well as lesion size via rank-nearest contact.
        pool=set(active)-set(common)
        match=[]
        for contact in common:
            a=min(pool,key=lambda i:(abs(abs(w[i])-abs(w[contact])),int(i)))
            pool.remove(a);match.append(a)
        raw['match']=np.array(match)
        for k,lesion in [('top',common[:1]),('top32',common),('match',match[:1]),('match32',match),
                         ('births',born),('sizecontrol',rng.choice(active,len(born),False))]:
            wc=w.copy();wc[lesion]=0;probe(k,(wc,p))
        wc=w.copy();wc[active]=rng.permutation(wc[active]);probe('permuted',(wc,p))
        prior=network(s);un=unrelated(s,mixtr);go('unrelated',prior,un,True,tasks=[])
        # New family E or H with independent maps. Each starts from an untouched clone.
        for qid in [4,7]:
            trn=tape(s,qid,1200,420,0);test=tape(s,qid,128,421,2);a=dv.TASKS[qid]
            for name,start in [('prior',net),('other',prior),('fresh',network(s))]:
                branch=(start[0].copy(),p)
                for lo,hi in [(0,0),(0,48),(48,240),(240,1200)]:
                    k=name+str(hi)
                    if hi:go(k+'train'+a,branch,pick(trn,slice(lo,hi)),True,tasks=[qid])
                    go(k+a,(branch[0].copy(),p),test,tasks=[qid])
                v[name+'auc_'+a]=float(np.mean([v[name+str(n)+a+'_'+a] for n in (48,240)]))
    elapsed=time.process_time()-tic
    b=io.BytesIO();np.savez(b,**raw);body=zstd.compress(b.getvalue(),level=2)
    assert shutil.disk_usage('.').free>2**30
    prefix.with_suffix('.zst').write_bytes(body)
    v['cpu']=time.process_time()-tic;v['rss']=resource.getrusage(0).ru_maxrss
    prefix.with_suffix('.json').write_text(json.dumps(dict(seed=s,raw_sha=digest(body),v=v,audit=audit),allow_nan=False))
    return s,round(elapsed,3),len(body)
def launcher(phase):
    if phase=='lock':
        with open('unified.lock','x') as f:json.dump(dict(files=sources(),utc=str(datetime.datetime.now(datetime.timezone.utc)),os=platform.platform(),python=sys.version,numpy=np.__version__),f,indent=1)
        return
    if phase=='build':build();return
    if 'dev' not in phase:checklock()
    if phase=='main':assert json.loads((ROOT/'solo-gate.json').read_bytes())['acquired']
    t=time.monotonic();(ROOT/phase).mkdir(parents=True,exist_ok=True)
    n=3 if 'dev' in phase else 100
    with ProcessPoolExecutor(4) as workers:
        for x in workers.map(task,[(phase,i) for i in range(PHASES[phase],PHASES[phase]+n)]):print(x,flush=True)
    print('elapsed',time.monotonic()-t)
if __name__=='__main__':launcher(sys.argv[1])
