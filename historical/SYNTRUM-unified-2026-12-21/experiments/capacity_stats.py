"""Predefined contrasts. The independent sampling unit is the complete seed."""
from experiments.capacity import *
import csv
RULE='ABCR'
def analyze(phase):
    seeds=DEV if phase=='dev' else FINAL
    data=[json.loads((ROOT/phase/f'{i}.json').read_bytes()) for i in seeds]
    assert [d['seed'] for d in data]==list(seeds)
    values={};test={}
    def row(name):return np.array([d['rows'][name] for d in data])
    def avg(keys):return np.mean([row(k) for k in keys],axis=0)
    def panel(ep,size=16,suffix=''):
        return avg([f'n{size}{k}_{ep}{suffix}' for k in RULE])
    for k in RULE:
        values['zero'+k]=row('zero'+k)
        for h in BUDGET:
            key=f'n16{k}_{h}'
            test['positive_'+key]=row(key)
            test['learned_'+key]=row(key)-row('zero'+k)
            values[key+'_iid']=row(key+'_iid')
            values[key+'_positive']=row(key+'_positive')
        for a,b in zip(BUDGET,BUDGET[1:]):
            test[f'gain_{k}_{b}v{a}']=row(f'n16{k}_{b}')-row(f'n16{k}_{a}')
        test[f'permutation_{k}']=row(f'n16{k}_480')-row('permuted'+k)
        test[f'total_gain_{k}']=row(f'n16{k}_480')-row(f'n16{k}_24')
    for h in BUDGET:
        test[f'BminusA_{h}']=row(f'n16B_{h}')-row(f'n16A_{h}')
        for s in SIZES:
            values[f'width{s}_{h}']=panel(h,s)
            values[f'width{s}_{h}_iid']=panel(h,s,'_iid')
            if s!=16:
                test[f'width_gain{s}_{h}']=panel(h,s)-panel(h)
    for s in SIZES:
        for b,h in [('cpu',compute()[s]),('ticks',round(480*12/(s-4)))]:
            values[f'{b}_{s}']=panel(h,s)
            if s!=16:test[f'{b}_gain{s}']=panel(h,s)-panel(480)
        if s!=16:
            test[f'width_gain{s}_480_iid']=panel(480,s,'_iid')-panel(480,16,'_iid')
            test[f'width_learn{s}']=panel(480,s)-avg([f'zeron{s}{k}' for k in RULE])
    for arm in ('immediate','lag','long','explore'):
        for h in BUDGET:
            values[f'{arm}_{h}']=avg([f'{arm}{k}_{h}' for k in RULE])
            if h in (24,480):test[f'{arm}_gain_{h}']=values[f'{arm}_{h}']-panel(h)
    for h in (24,240):
        for k,other in ('AB','BA'):
            name=f'{k}{other}_{h}'
            base=f'block{h}{k}{other}_'
            old=row(f'n16{k}_{h}');new=row(base+str(2*h)+other)
            after=row(base+str(2*h)+k)
            scratch=row(f'scratch{h}{other}_{h}')
            for label,x in [('before',old),('after',after),('new',new),('scratch',scratch),
                            ('new_before',row(base+str(h)+other)),('restore',row(f'restore{h}{k}')),
                            ('continuous',row(f'n16{k}_{2*h}'))]:
                values[label+'_'+name]=x
            test['loss_'+name]=old-after
            test['vs_continued_'+name]=row(f'n16{k}_{2*h}')-after
            test['restore_gain_'+name]=row(f'restore{h}{k}')-after
            test['second_cost_'+name]=scratch-new
            test['second_positive_'+name]=new
            alt=avg([f'alt{j}_{2*h}{k}' for j in 'AB'])
            values[f'alt_{k}_{h}']=alt
            test[f'alt_cost_{k}_{h}']=old-alt
            values[f'alt_initial_{k}_{h}']=avg([f'alt{j}_{h}{k}' for j in 'AB'])
    for tag in ('early','late','all','cells',*[str(h) for h in BUDGET]):
        for metric in data[0]['diag']['n16A_'+tag]:
            x=np.array([[d['diag'][f'n16{k}_{tag}'][metric] for k in RULE] for d in data],float)
            n=np.isfinite(x).sum(1)
            values[f'diag_{tag}_{metric}']=np.nansum(x,1)/np.where(n,n,np.nan)
    for s in SIZES:
        for tag,h in [('20x',480),('cpu',compute()[s]),('ticks',round(480*12/(s-4)))]:
            values[f'time_{s}_{tag}']=np.array([np.mean([d['times'][f'n{s}{k}_{h}'] for k in RULE]) for d in data])
    assert all(np.isfinite(x).all() for x in test.values())
    allmetrics={**test,**values}
    assert len(allmetrics)==len(test)+len(values)
    mat=np.column_stack(list(allmetrics.values()))
    rng=np.random.default_rng(202111)
    boot=rng.multinomial(len(data),np.full(len(data),1/len(data)),size=20000)
    with np.errstate(invalid='ignore'):
        sims=(boot@np.nan_to_num(mat))/(boot@np.isfinite(mat).astype(float))
    lo,hi=np.nanquantile(sims,[.025,.975],axis=0)
    mu=np.nanmean(mat,axis=0)
    differences=mat[:,:len(test)]
    hits=np.zeros(len(test))
    for _ in range(10):
        signs=rng.integers(2,size=(10000,len(data)),dtype='i1')*2.-1.
        hits+=(np.abs(signs@differences)>=np.abs(differences.sum(0))-1e-10).sum(0)
    p=(hits+1)/100001
    rank=np.argsort(p)
    adj=np.empty_like(p);adj[rank]=np.minimum(1,np.maximum.accumulate(p[rank]*np.arange(len(p),0,-1)))
    out={}
    for i,(name,x) in enumerate(allmetrics.items()):
        z=dict(mean=mu[i],low=lo[i],high=hi[i],n=int(np.isfinite(x).sum()))
        if i<len(test):z.update(p=p[i],holm=adj[i])
        out[name]=finite(z)
    print('seeds',len(seeds),'contrasts',len(test),'metrics',len(out))
    return out,allmetrics,seeds

if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='final':lock()
    out,vals,seeds=analyze(phase)
    for ext in ('json','csv'):
        p=ROOT/f'{phase}-statistics.{ext}'
        if ext=='json':text=json.dumps(out,indent=1,allow_nan=False)+'\n'
        else:
            import io
            buf=io.StringIO()
            w=csv.writer(buf,lineterminator='\n')
            w.writerow(['seed',*vals])
            for i,seed in enumerate(seeds):w.writerow([seed,*[finite(x[i]) for x in vals.values()]])
            text=buf.getvalue()
        if p.exists():assert p.read_text()==text
        else:
            with p.open('x') as f:f.write(text)
