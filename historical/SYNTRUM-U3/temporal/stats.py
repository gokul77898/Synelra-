from temporal.research import *
import csv
def tests(v,phase):
    x={}
    if phase=='history':
        for k in ['AB0','AB1','adaptive','reuse','nogrow']:x['test_'+k]=v[k]
        for k in ['uniform','nopool']:x['loss_'+k]=v['reuse']-v[k]
        # The two shared-circuit variants form a conjunction for the positive-return test.
        x['test_shared_min']=np.minimum(x.pop('test_reuse'),x.pop('test_nogrow'))
        return x
    for d in [1<<i for i in range(9)]:
        f='1d'+str(d)
        for j in ('0','1'):
            tag=j+'d'+str(d)
            x['threshold_'+tag]=v['dual'+tag]-.70
        for a in ('clean','randomized','erased','disabled','shuffle'):
            x['adv_'+a+f]=v['dual'+f]-v[a+f]
    for task in 'BCDFH':
        a=task+'dual'
        x['threshold_'+task]=v[a]-.7
        for arm in ['random','reuse','shuffled','noelig','nojoin','first','recent','plain']:
            x['adv_'+task+arm]=v[a]-v[task+arm]
        for key in ['erase','early','late','perm']:
            x['loss_'+task+key]=v[a]-v[a+key]
        if phase!='replication':
            for arm in ['disabled','expand','nogrow','reinforce','actorcritic','eligibility','pair',*peers.agents]:
                x['adv_'+task+arm]=v[a]-v[task+arm]
            if task in 'BCD':
                for arm in ['RNN','GRU','LSTM','ATTN','reuse']:x['time_adv_'+task+arm]=v['time'+a]-v['time'+task+arm]
    for j in ('0','1'):
        for c in ['early','late']:x['select_'+c+j]=v['Bdualread'+j]-v['Bdual'+c+'read'+j]
    for j in ['0','3','5','6']:
        k='predcontrast'+j+'held'
        x['navigation_'+j]=v[k]
        for m in ['original','slower','past','present']:x['navigation_'+j+m]=v[k]-v['pred'+m+j+'held']
    for m in predict.modes:x['repair_'+m]=v['pred'+m+'3repair']-v['pred'+m+'3held']
    return x
def stats(v,x,phase):
    rng=np.random.default_rng(264245)
    a=np.stack(list(x.values()),1);n,m=a.shape
    hits=np.zeros(m)
    for i in range(10):
        b=rng.integers(2,size=(10000-int(i==9),n),dtype='i1')*2.-1
        hits+=(np.abs(b@a)>=np.abs(a.sum(0))-1e-10).sum(0)
    p=(1+hits)/100000;order=p.argsort();q=np.empty(m)
    q[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(m,0,-1)))
    boot=rng.multinomial(n,np.full(n,1/n),size=10000)/n
    metrics={**x,**v};out={}
    assert len(metrics)==len(v)+m
    for i in range(0,len(metrics),100):
        keys=list(metrics)[i:i+100];data=np.stack([metrics[k] for k in keys],1)
        assert np.isfinite(data).all()
        low,high=np.quantile(boot@data,[.025,.975],axis=0)
        for j,k in enumerate(keys):
            mu=data[:,j].mean();sd=data[:,j].std(ddof=1)
            out[k]=dict(mean=mu,lo=low[j],hi=high[j],dz=mu/sd if sd>1e-12 else None)
            if i+j<m:out[k].update(p=p[i+j],holm=q[i+j])
    (root/(phase+'-stats.json')).write_text(json.dumps(out,indent=1,allow_nan=False))
    print(phase,n,m,flush=True)
    with (root/(phase+'-stats.csv')).open('w') as f:
        w=csv.writer(f);w.writerow(['contrast','mean','lo','hi','dz','p','holm'])
        for k,r in out.items():w.writerow([k,*r.values()])
    return out
def analyze(phase):
    if phase not in ('history','dev'):lock()
    start=dict(dev=261010,history=260000,final=262000,replication=263000)[phase];rows=[]
    for s in range(start,start+(3 if phase=='dev' else 100)):
        b=root/phase/str(s);r=json.loads(b.with_suffix('.json').read_bytes())
        assert s==r['seed']
        if phase!='history':assert r['raw_sha']==digest(b.with_suffix('.zst').read_bytes())
        rows.append(r.get('v',r))
    v={k:np.array([r[k] for r in rows]) for k,x in rows[0].items() if isinstance(x,(int,float))}
    stats(v,tests(v,phase),phase)
if __name__=='__main__':analyze(sys.argv[1])
