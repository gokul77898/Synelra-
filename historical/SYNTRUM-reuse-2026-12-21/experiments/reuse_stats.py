"""Paired effects and Holm adjustment. Final rules locked with the simulator."""
from experiments.reuse import *
import csv
def load_values(phase):
    seeds=DEV if phase=='dev' else FINAL
    v={}
    for folder,prefix in [(phase,''),('reference' if phase=='final' else 'refdev','py_')]:
        rows=[json.loads((OUT/folder/f'{i}.json').read_bytes()) for i in seeds]
        assert [r['seed'] for r in rows]==list(seeds)
        keys=set.intersection(*(set(row['values']) for row in rows))
        for key in sorted(keys):v[prefix+key]=np.array([row['values'][key] for row in rows],float)
        for key in ['rss','seconds']:v[prefix+key]=np.array([row[key] for row in rows])
    return seeds,v
def tests(v):
    t={}
    for k in STAGES:
        a=f'reuse_{k}_'
        t[a+'positive']=v[a+'mean']
        t[a+'majority']=v[a+'joint']-.5
        for arm in ('adaptive','protected8','noswap','open','equal','fixed4'):
            for metric in ('mean','joint'):
                t[a+metric+'_vs_'+arm]=v[a+metric]-v[f'{arm}_{k}_{metric}']
        if k<=4:
            for metric,margin in [('mean',.2),('joint',.1)]:
                t[a+metric+'_margin']=t[a+metric+'_vs_adaptive']+margin
        if k in (6,8):
            t[f'py_{k}_majority']=v['py_'+a+'joint']-.5
            t[f'py_{k}_positive']=v['py_'+a+'mean']
        if k in (4,6,8):
            for b in ('noswap','forced','error','protected8'):
                t[f'diagnosis_{k}_{b}']=v[f'{b}_{k}_mean']-v[f'adaptive_{k}_mean']
            for b in ('adaptive','reuse'):
                t[f'{b}_{k}_single_gain']=v[f'{b}_{k}_alone']-v[f'{b}_{k}_last']
        if k in (8,24):
            for arm in ('uniform','nopool','nolocal','reset','zeropred','zeroactor'):
                t[a+'cut_'+arm]=v[a+'mean']-v[a+arm+'_mean']
            for arm in ('untied','nogrow'):
                t[a+'vs_'+arm]=v[a+'mean']-v[f'{arm}_{k}_mean']
            for metric in ['links','storage','params']:
                # Positive if reuse retains more skills per budget. No division by zero successes.
                t[a+metric+'_density']=v[a+'retained']/v[a+metric]-v[f'adaptive_{k}_retained']/v[f'adaptive_{k}_{metric}']
    for arm in ('adaptive','reuse'):
        for metric in ('old','new'):
            t[f'{arm}_similarity_{metric}']=v[f'{arm}_similar_{metric}']-v[f'{arm}_distant_{metric}']
        for vs in ('fresh','novel'):
            for metric in ('zero','early','time'):
                t[f'{arm}_related_{metric}_vs_{vs}']=(v[f'{arm}_related_{metric}']-v[f'{arm}_{vs}_{metric}'])*(-1 if metric=='time' else 1)
    t['novel_vs_fresh']=v['reuse_novel_zero']-v['reuse_fresh_zero']
    t['shared_transfer']=v['reuse_related_zero']-v['reuse_related_cut']
    t['delay_margin']=v['py_reuse_old']-v['py_adaptive_old']+.02
    return t
def analyze(phase):
    seeds,v=load_values(phase);t=tests(v)
    n=len(seeds);m=len(t);rng=np.random.default_rng(242111)
    print('tested',m,n)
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
    for start in range(0,len(metrics),80):
        keys=list(metrics)[start:start+80]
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
