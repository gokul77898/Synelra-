"""One family of paired sign randomization tests. Unit of replication is seed."""
from experiments.diversity import *
import csv
def read_values(phase):
    seeds=DEV if phase=='dev' else FINAL
    rows=[json.loads((OUT/phase/f'{s}.json').read_bytes()) for s in seeds]
    assert [r['seed'] for r in rows]==list(seeds)
    keys=list(rows[0]['values'])
    v={name:np.array([r['values'][name] for r in rows],float) for name in keys}
    for key in ['seconds','rss']:v[key]=np.array([r[key] for r in rows])
    for arm in NAMES:v[arm+'_total']=np.array([r['timing'][arm] for r in rows])
    return seeds,v

def contrasts(v):
    t={}
    for ch in TASKS:
        def val(a,key):return v[a+'_'+ch+'_'+key]
        for a in LEARN:
            for key in ('ind','end'):
                t[f'{a}_{ch}_{key}_vs_random']=val(a,key)-val('random',key)
        for a in TARGETS:
            prefix=a+'_'+ch+'_'
            threshold=dict(A=0.,B=.25,C=.25,D=.25,E=.5,F=.25,G=(.12+.48+.86)/3,H=.5)[ch]
            for key in ('ind','end','long'):
                t[prefix+key+'_threshold']=val(a,key)-threshold
            for key in ['ind','first','end','iid']:
                t[prefix+key+'_vs_disabled']=val(a,key)-val('disabled',key)
            for key in ('fwd','early_gain','eff','back','adapt_gain'):
                if ch=='A' and key in ('fwd','early_gain','eff'):continue
                t[prefix+'effect_'+key]=val(a,key)
            for cut in (*CUTS,'shuffled'):
                if a=='nogrow' and cut=='local':continue
                t[prefix+'loss_'+cut]=val(a,'end')-val(a,cut)
            for cut in ('pooled','direct','uniform'):
                t[prefix+'solo_loss_'+cut]=val(a,'ind')-val(a,'ind_'+cut)
            for b in ('expand','rnn','gru','attention','reinforce','actorcritic','open100'):
                for key in ('end','budget'):
                    t[prefix+key+'_vs_'+b]=val(a,key)-val(b,key)
            if ch in ORDER[8:]:t[prefix+'effect_return']=val(a,'return_gain')
        for a in TARGETS+('rnn8','gru4','attention5'):
            t[a+'_'+ch+'_long_vs_random']=val(a,'long')-val('random','ind')
            t[a+'_'+ch+'_extension']=val(a,'long')-val(a,'ind')
        t['growth_'+ch]=val('reuse','end')-val('nogrow','end')
    for a in TARGETS:
        for part in ('sense','actor','pooled','both','route'):
            t[a+'_restore_gain_'+part]=v[a+'_restore_'+part]-v[a+'_A_end']
        t[a+'_loss_after_A_return']=v[a+'_s9_A']-v[a+'_A_end']
    return t

def analyze(phase):
    seeds,v=read_values(phase);t=contrasts(v)
    n=len(seeds);m=len(t);rng=np.random.default_rng(252121)
    print('tested',m,n,flush=True)
    x=np.column_stack(list(t.values()))
    hits=np.zeros(m)
    for _ in range(10):
        signs=rng.integers(2,size=(10000,n),dtype='i1')*2.-1
        hits+=(np.abs(signs@x)>=np.abs(x.sum(0))-1.e-10).sum(0)
    p=(hits+1)/100001;idx=p.argsort();q=np.empty_like(p)
    q[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(m,0,-1)))
    boot=rng.multinomial(n,np.full(n,1/n),size=20000)/n
    metrics={**t,**v};out={}
    assert len(metrics)==len(t)+len(v)
    for start in range(0,len(metrics),64):
        keys=list(metrics)[start:start+64]
        a=np.column_stack([metrics[k] for k in keys]);assert np.isfinite(a).all()
        lo,hi=np.quantile(boot@a,[.025,.975],axis=0)
        for j,k in enumerate(keys):
            z=dict(mean=a[:,j].mean(),lo=lo[j],hi=hi[j])
            if start+j<m:z.update(p=p[start+j],holm=q[start+j])
            out[k]=z
    buf=io.StringIO();w=csv.writer(buf,lineterminator='\n')
    w.writerow(['seed',*metrics])
    for i,s in enumerate(seeds):w.writerow([s,*[x[i] for x in metrics.values()]])
    for ext,txt in [('json',json.dumps(out,allow_nan=False,indent=1)),('csv',buf.getvalue())]:
        path=OUT/f'{phase}-statistics.{ext}'
        if path.exists():assert path.read_text()==txt
        else:
            with path.open('x') as f:f.write(txt)
if __name__=='__main__':
    if sys.argv[1]=='final':registration()
    analyze(sys.argv[1])
