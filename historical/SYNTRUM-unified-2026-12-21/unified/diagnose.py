"""Post-lock diagnostics. No model or primary score changes."""
from unified.reload import *
def signals(stim):
    y=(stim[:,:,:,None]==np.arange(3)).mean(2)
    return np.column_stack([y.mean(1)]+[np.abs(y[:,k:]-y[:,:-k]).sum(2).mean(1) for k in range(1,13)])
def diagnostic(s):
    ds,solo=load('solo',s);d,m=load('main',s);v={};raw={}
    te=mix(s,cat([tape(s,q,96,405,2) for q in ids]),95)
    q,x,z,c=te;w=m['trainfull_state'];p=m['projection'];W=lib().state(2)
    u=signals(solo['train_stim']);a=solo['train_q']
    centers=np.stack([u[a==i].mean(0) for i in ids])
    def confusion(z,key):
        f=signals(z)
        out=np.argmin(((f[:,None,:]-centers)**2).sum(-1),axis=1)
        cf=np.stack([np.bincount(out[q==i],minlength=6) for i in ids])
        raw[key+'confusion']=cf;v[key+'decodable']=np.trace(cf)/cf.sum()
    confusion(z,'held')
    # Active test observations and clocks stay fixed. Independently sampled
    # observation-only streams now have the training horizon, or a random phase.
    alt=np.empty_like(z)
    for i in ids:alt[q==i]=tape(s,i,96,472,0)[2]
    confusion(alt,'trainlike')
    shift=np.random.default_rng([s,29255]).integers(24,size=(len(q),1))
    for k,stim in [('trainlike',alt),('phase',z[np.arange(len(q))[:,None],(np.arange(24)+shift)%24])]:
        l=run((w.copy(),p),(q,x,stim,c))[0]
        raw[k]=compact(te,l)
        for key,r in zip(TASKS,scores(te,l)):v[k+'_'+key]=r
    # Examiner-only transplants of one weight group at a time. No scores from
    # these altered networks count as autonomous retrieval.
    for i,key in enumerate(TASKS):
        t=pick(te,q==ids[i])
        src=solo['learn'+key+'_state']
        for name,lo,hi in [('sensory',0,12),('traces',12,36),('product',36,324),('feedback',324,524),('history',524,956),('additional',956,980),('allmotor',0,980),('predictor',0,0)]:
            wc=w.copy()
            if hi:
                for b in [0,W]:wc[b+4*lo:b+4*hi]=src[b+4*lo:b+4*hi]
                # Keep all contacts outside the transplant unchanged.
                # A mixed mask may alter the count, so run the read-only kernel
                # directly and record the count without compensating changes.
            else:wc[4*W:4*W+576]=src[4*W:4*W+576]
            log=np.zeros((len(t[0]),24,3),'h');met=np.zeros(5);h=guard(wc,p)
            assert lib().execute(*ptr(wc),len(log),0,0,.043,*ptr(*t,p,log,met,None,None))==len(log)
            assert guard(wc,p)==h
            v[name+'_'+key]=scores(t,log,[ids[i]])[0]
            v[name+'count_'+key]=wc[W:2*W].sum()
            raw[name+'_'+key]=compact(t,log)
        v['base_'+key]=d['v']['full_'+key]
    b=io.BytesIO();np.savez(b,**raw)
    (ROOT/'diagnose'/f'{s}.zst').write_bytes(zstd.compress(b.getvalue()))
    (ROOT/'diagnose'/f'{s}.json').write_text(json.dumps(v))
    return v
if __name__=='__main__':
    checklock();(ROOT/'diagnose').mkdir(exist_ok=True)
    rows=[]
    for s in range(292000,292100):
        deadline=time.monotonic()+300
        while not (ROOT/'main'/f'{s}.json').exists() and time.monotonic()<deadline:time.sleep(2)
        rows.append(diagnostic(s));print(s,flush=True)
    v={k:np.array([r[k] for r in rows]) for k in rows[0]}
    x={k+'_change':v[k]-v['base_'+k[-1]] for k in v if '_' in k and 'count' not in k and not k.startswith('base')}
    stats(v,x,'diagnose')
