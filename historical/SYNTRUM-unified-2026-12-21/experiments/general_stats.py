"""Seed-paired analysis. A single family controls all confirmatory contrasts."""
from experiments.general import *
import io,csv

def load(phase):
    seeds=FINAL if phase=='final' else DEV
    x={}
    for folder,prefix in [(phase,''),('reference' if phase=='final' else 'refdev','python_')]:
        records=[json.loads((ROOT/folder/f'{i}.json').read_bytes()) for i in seeds]
        assert [r['seed'] for r in records]==list(seeds)
        for k in records[0]['values']:
            if not k.startswith('k3_') or not prefix:
                x[prefix+k]=np.array([r['values'][k] for r in records],float)
        for k in ('rss','seconds'):x[prefix+k]=np.array([r[k] for r in records],float)
        if not prefix:
            for key in ('lock','local','original'):
                x[key+'_time']=np.array([sum(r['cpu'][f'{key}_learn{i}'] for i in range(2)) for r in records])
    return seeds,x

def contrasts(v):
    tests={}
    for a in [*ARMS,'original','local']:
        v[a+'_macro']=(v[a+'_A']+v[a+'_B'])/2
        v[a+'_joint']=((v[a+'_A']>0)&(v[a+'_B']>0)).astype(float)
    for k in 'AB':
        for a in ('frozen_','python_','local_'):tests[a+k]=v[a+k]
        tests['fast_'+k]=10-v['frozen_'+k+'_latency']
        tests['local_fast_'+k]=10-v['local_'+k+'_latency']
        tests['local_hold_'+k]=v['local_'+k]-v['frozen_'+k]+.2
        tests['live_advantage_'+k]=v['live_post'+k]-v['sealed_post'+k]
        tests['fixed_contrast_'+k]=v['fixed0_'+k]-v['fixed1_'+k]
        for a in ('lock','local'):
            tests[a+'_independent_'+k]=v[a+'_single'+k]-v['original_single'+k]+.2
    for a in ('original','disabled','random','shuffled','fixed0','fixed1'):
        tests['gain_'+a]=v['frozen_macro']-v[a+'_macro']
    for n in WIDTHS:
        a=f'k{n}_'
        tests[a+'mean']=v[a+'mean']
        tests[a+'majority']=v[a+'joint']-.5
        tests[a+'loss']=v[a+'loss']
        tests[a+'gap']=v[a+'routinggap']
        tests[a+'solo_cost']=v[a+'alone']-v[a+'mean']
        tests[a+'alignment_gain']=v[a+'alignment']-.5
        if n>2:tests[a+'vs2']=v[a+'mean']-v['k2_mean']
    for label in ('clean','moving','noisy','delayed'):
        k='lock_'+label
        tests[k]=v[k]
        tests['local_'+label]=v['local_'+label]
        tests[k+'_better_than_chance']=v[k+'_alignment']-.5
        if label!='clean':tests[k+'_cost']=v['lock_clean']-v[k]
    for key in ['partial_A','partial_C','partial_untrained']:tests[key]=v[key]
    for metric in ('acquire','retain','new'):
        for name in ('local','off','noroute','norec','base'):
            tests[name+'_minus_lock_'+metric]=v['python_'+name+'_'+metric]-v['python_lock_'+metric]
        for name in ('lock','local'):
            tests[name+'_margin_'+metric]=v['python_'+name+'_'+metric]-v['python_base_'+metric]+.02
    return tests

def analyze(phase):
    seeds,v=load(phase)
    tests=contrasts(v);total=len(tests);n=len(seeds)
    metrics={**tests,**v}
    print(n,total,len(metrics))
    rng=np.random.default_rng(222123)
    mat=np.column_stack(list(tests.values()))
    assert np.isfinite(mat).all()
    hits=np.zeros(total)
    for _ in range(10):
        signs=rng.integers(2,size=(10000,n),dtype='i1')*2.-1
        hits+=(np.abs(signs@mat)>=np.abs(mat.sum(0))-1e-10).sum(0)
    p=(1+hits)/100001
    order=p.argsort()
    q=np.empty_like(p)
    q[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(total,0,-1)))
    boot=rng.multinomial(n,np.full(n,1/n),size=20000)/n
    out={}
    for start in range(0,len(metrics),64):
        keys=list(metrics)[start:start+64]
        a=np.column_stack([metrics[k] for k in keys])
        assert np.isfinite(a).all()
        lo,hi=np.quantile(boot@a,[.025,.975],axis=0)
        for j,k in enumerate(keys):
            rec=dict(mean=a[:,j].mean(),lo=lo[j],hi=hi[j])
            if start+j<total:rec.update(p=p[start+j],holm=q[start+j])
            out[k]=rec
    buf=io.StringIO();w=csv.writer(buf,lineterminator='\n')
    w.writerow(['seed',*metrics])
    for i,seed in enumerate(seeds):w.writerow([seed,*[x[i] for x in metrics.values()]])
    for ext,data in [('json',json.dumps(out,indent=1,allow_nan=False)),('csv',buf.getvalue())]:
        path=ROOT/f'{phase}-statistics.{ext}'
        if path.exists():assert path.read_text()==data
        else:
            with path.open('x') as f:f.write(data)
if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='final':lock()
    analyze(phase)
