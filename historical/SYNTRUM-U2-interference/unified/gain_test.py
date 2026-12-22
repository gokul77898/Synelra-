from unified.gain import *
def job(s):
    r=ROOT/'gain'/str(s)
    if r.with_suffix('.json').exists():return s
    t=time.process_time()
    v,b=assess(s)
    for flag,name in [(0,'standard'),(256,'limited')]:
        prior=network(s)
        mt=mix(s,cat([tape(s,q,2*n,404,0) for q,n in zip(ids,sizes)]),0)
        u=unrelated(s,mt)
        l,sec=act(prior,u,True,flag)
        b[name+'otherw']=prior[0].copy();b[name+'otherlog']=compact(u,l)
        if not flag:
            ref=network(s);lref=run(ref,mt,True)[0]
            assert np.array_equal(ref[0],b[name+'w']) and np.array_equal(compact(mt,lref),b[name+'experience'])
        for q in [4,7]:
            tr=tape(s,q,1200,420,0);te=tape(s,q,128,421,2)
            a=dv.TASKS[q];net=(prior[0].copy(),prior[1])
            y=[]
            for lo,hi in [(0,48),(48,240),(240,1200)]:
                part=pick(tr,slice(lo,hi));l,_=act(net,part,True,flag)
                k=name+'other'+str(hi)+a
                b[k+'train']=compact(part,l);b[k+'w']=net[0].copy()
                log,_=act((net[0].copy(),net[1]),te,False,flag)
                b[k+'probe']=compact(te,log)
                y.append(scores(te,log,[q])[0]);v[k+a]=y[-1]
            v[name+'other'+a]=np.mean(y[:2])
            for role,w in [('prior',b[name+'w']),('fresh',network(s)[0])]:
                z=run((w.copy(),net[1]),te,trace=True)[2]
                # At the first decision of each of eight probes. The governor
                # acts on centered logits, recoverable from probabilities here.
                pp=z[:,0,36:40].astype(float)
                assert np.all(pp>0)
                if flag:
                    h=np.log(pp);h-=h.mean(axis=1,keepdims=True)
                    pp=np.exp(h/np.sqrt(1.+np.mean(h*h,axis=1,keepdims=True)/4))
                    pp/=pp.sum(axis=1,keepdims=True)
                v[name+role+a+'entropy']=(-pp*np.log(pp)).sum(1).mean()
    bts=io.BytesIO();np.savez(bts,**b)
    raw=zstd.compress(bts.getvalue(),level=2);r.with_suffix('.zst').write_bytes(raw)
    v['cpu']=time.process_time()-t;v['rss']=resource.getrusage(0).ru_maxrss
    r.with_suffix('.json').write_text(json.dumps(dict(seed=s,raw_sha=digest(raw),v=v)))
    return s
def analyze_gain():
    rows=[]
    for s in range(294000,294100):
        d,b=load('gain',s);b.close();rows.append(d['v'])
    v={k:np.array([r[k] for r in rows]) for k in rows[0]}
    x={'change_'+k:v['limited'+k]-v['standard'+k] for k in TASKS}
    for t in 'EH':
        for a in ['standard','limited']:
            for c in ['fresh','other']:
                x[a+'vs'+c+t]=v[a+'prior'+t]-v[a+c+t]
            x[a+'entropy'+t]=v[a+'prior'+t+'entropy']-v[a+'fresh'+t+'entropy']
        x['changed'+t]=v['limitedprior'+t]-v['standardprior'+t]
        x['onset'+t]=v['standardonset'+t]-v['standardprior'+t]
    stats(v,x,'gain')
if __name__=='__main__':
    checklock();subprocess.run('shasum -a 256 -c gain.lock'.split(),check=True)
    (ROOT/'gain').mkdir(exist_ok=True)
    start=time.monotonic()
    with ProcessPoolExecutor(4) as pool:
        for s in pool.map(job,range(294000,294100)):print(s,flush=True)
    print('elapsed',time.monotonic()-start)
    analyze_gain()
