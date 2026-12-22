"""One independent unit per seed. Control multiplicity in one joint family."""
from experiments.expansion import *
import csv,io

def get(phase):
    seeds=DEV if phase=='dev' else FINAL
    values={}
    for folder,prefix in [(phase,''),('reference' if phase=='final' else 'refdev','py_')]:
        rows=[json.loads((ROOT/folder/f'{i}.json').read_bytes()) for i in seeds]
        assert [r['seed'] for r in rows]==list(seeds)
        for name in rows[0]['values']:
            if name.startswith('end'):continue
            values[prefix+name]=np.array([r['values'][name] for r in rows])
        for name in ('seconds','rss'):values[prefix+name]=np.array([r[name] for r in rows])
    return seeds,values

def contrasts(v):
    t={}
    for k in WIDTHS:
        name=f'adaptive_k{k}_'
        for a in ('adaptive',*[f'fixed{j}' for j in WIDTHS]):
            prefix=f'{a}_k{k}_'
            t[prefix+'mean']=v[prefix+'mean']
            t[prefix+'majority']=v[prefix+'joint']-.5
        for a in ('fixed2','fixed8','protected8','equal','compute','scheduled','random','error'):
            key=f'{a}_k{k}_'
            for metric in ('mean','joint'):
                t[name+metric+'_vs_'+a]=v[name+metric]-v[key+metric]
        if k in (3,8):
            for a in ('instant','noswap','unprotected'):
                t[name+'vs_'+a]=v[name+'mean']-v[f'{a}_k{k}_mean']
            for a in ('silence','remove_new'):
                t[name+'effect_'+a]=v[name+'mean']-v[name+a]
    for k in (2,3):
        for a in ('adaptive','fixed2','fixed8'):
            t[f'py_{a}_{k}mean']=v[f'py_{a}_{k}mean']
            t[f'py_{a}_{k}majority']=v[f'py_{a}_{k}joint']-.5
        for a in ('fixed2','fixed8'):
            t[f'py_adv_{k}_{a}']=v[f'py_adaptive_{k}mean']-v[f'py_{a}_{k}mean']
    for k in 'AB':
        t['adaptive_frozen'+k]=v['adaptive_frozen'+k]
        t['ab_margin_'+k]=v['adaptive_frozen'+k]-v['fixed2_frozen'+k]+.20
    for k in ['delay','acq','new']:
        t['delay_margin_'+k]=v['py_adaptive_'+k]-v['py_fixed2_'+k]+.02
    for key in ('stable','isolated','burst','noise'):
        t['specificity_'+key]=v['adaptive_novel_trigger']-v['adaptive_'+key+'_trigger']
        t['limit_'+key]=.10-v['adaptive_'+key+'_trigger']
    t['sensitivity']=v['adaptive_novel_trigger']-.7
    for key in ('mean','joint','loss'):
        for a in ['fixed2','fixed5','fixed8','protected8','compute','random','scheduled','error']:
            t['sequence_'+key+'_vs_'+a]=v['seq_adaptive_k9_'+key]-v['seq_'+a+'_k9_'+key]
    t['sequence_positive']=v['seq_adaptive_k9_mean']
    t['sequence_majority']=v['seq_adaptive_k9_joint']-.5
    t['sequence_continuous']=v['seq_adaptive_stream']
    return t

def analyze(phase):
    seeds,v=get(phase);tests=contrasts(v)
    n=len(seeds);m=len(tests);rng=np.random.default_rng(232123)
    print('tests',m,'n',n,flush=True)
    mat=np.column_stack(list(tests.values()))
    hits=np.zeros(m)
    for _ in range(10):
        signs=rng.integers(2,size=(10000,n),dtype='i1')*2.-1
        hits+=(np.abs(signs@mat)>=np.abs(mat.sum(0))-1.e-10).sum(0)
    p=(hits+1)/100001
    idx=p.argsort();q=np.empty_like(p)
    q[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(m,0,-1)))
    boot=rng.multinomial(n,np.full(n,1/n),size=20000)/n
    metrics={**tests,**v};out={}
    for start in range(0,len(metrics),80):
        keys=list(metrics)[start:start+80]
        a=np.column_stack([metrics[k] for k in keys])
        assert np.isfinite(a).all()
        lo,hi=np.quantile(boot@a,[.025,.975],axis=0)
        for j,k in enumerate(keys):
            z=dict(mean=a[:,j].mean(),lo=lo[j],hi=hi[j])
            if start+j<m:z.update(p=p[start+j],holm=q[start+j])
            out[k]=z
    buf=io.StringIO();w=csv.writer(buf,lineterminator='\n')
    w.writerow(['seed',*metrics])
    for i,s in enumerate(seeds):w.writerow([s,*[x[i] for x in metrics.values()]])
    for ext,txt in [('json',json.dumps(out,allow_nan=False,indent=1)),('csv',buf.getvalue())]:
        p=ROOT/f'{phase}-statistics.{ext}'
        if p.exists():assert p.read_text()==txt
        else:
            with p.open('x') as f:f.write(txt)
if __name__=='__main__':
    if sys.argv[1]=='final':lock()
    analyze(sys.argv[1])
