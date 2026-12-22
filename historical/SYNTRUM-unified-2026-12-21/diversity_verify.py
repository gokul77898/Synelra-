"""Readback including independent environment scoring and restarts."""
from experiments.diversity import *
import csv

def read(phase,seed):
    p=OUT/phase/str(seed);d=json.loads(p.with_suffix('.json').read_bytes())
    assert d['seed']==seed and digest(p.with_suffix('.zst'))==d['sha']
    with np.load(io.BytesIO(zstd.decompress(p.with_suffix('.zst').read_bytes())),allow_pickle=False) as f:
        a={k:f[k] for k in f.files}
    return a,d

def rescore(x,record,q):
    # Environment-only readback. The examiner never returns these labels to the agent.
    n,l=record.shape[:2];a=record[:,:,1];y=np.zeros_like(a)
    assert (x[:,0]==l).all() and ((a>=0)&(a<4)).all()
    key=x[0,80:84]
    assert np.array_equal(np.sort(key),np.arange(4))
    if q==0:
        grid=x[:,1:50].copy();pos=x[:,50].astype(int)
        rng=np.arange(n);directions=np.array([-7,1,7,-1]);items=np.zeros(n,int)
        for i in range(l):
            near=grid[rng[:,None],pos[:,None]+directions]
            assert np.array_equal(near@np.array([1,3,9,27]),record[:,i,0])
            dest=pos+directions[key[a[:,i]]];tile=grid[rng,dest]
            y[:,i]-=3+20*(tile==1);pos=np.where(tile==1,pos,dest)
            if i<l-1:y[:,i+1]+=100*(tile==2)
            ix=rng[tile==2]
            if len(ix):
                grid[ix,pos[ix]]=0
                eligible=grid[ix]==0;eligible[np.arange(len(ix)),pos[ix]]=False
                rank=x[ix,51+items[ix]]
                chosen=np.argmax(eligible.cumsum(1)>rank[:,None],axis=1)
                assert (chosen>0).all()
                grid[ix,chosen]=2;items[ix]+=1
    elif q==1:y[:,-2:]=100*(a[:,-2:]==key[x[:,1:3]])
    elif q==2:y[:,-1]=100*(a[:,-1]==key[(x[:,2].astype(int)-x[:,1])%4])
    elif q==3:y[:,-1]=100*(a[:,0]==key[x[:,1]])
    elif q==4:y[:]=100*(a==key[(x[:,1:9]+2*x[:,30:38])%4])
    elif q==5:y[:]=100*(a==key[x[:,1:2]^(np.arange(l)%2)])
    elif q==6:
        bank=np.full(n,3)
        for j in range(l):
            choice=key[a[:,j]]
            debit=np.array([0,1,1,2])[choice];ok=debit<=bank
            bank[ok]-=debit[ok]
            y[:,j]=100*ok*((choice%2)*x[:,49+j]+(choice//2)*x[:,61+j])
    elif q==7:
        final=(x[:,1]+key[a[:,0]])%4
        y[:,-1]=100*((final<2)&(a[:,-1]==x[0,84+final]))
    assert np.array_equal(y,record[:,:,2]),q
    return y.sum()/100/n/(l if q in (4,5) else 3 if q==6 else 2 if q==1 else 1)

def examine(pair):
    phase,seed=pair
    a,d=read(phase,seed);v=d['values']
    r=dict(seed=seed,cpu=d['seconds'],rss=d['rss'],frozen=0,states=0,train_steps=0,
           frozen_steps=0,capped=0,max_over=0,restarted=0,scored=0)
    for tag,row in d['audit'].items():
        arm,q,train,h1,h2,cost,reward,dominance,gain,steps=row
        l=a[tag+'_log']
        assert l.size==3*steps and abs(l[:,:,2].sum()*.01/len(l)-reward)<1.e-9
        if train:
            s=a[tag+'_state'];assert guard(s)==h2 and np.isfinite(s).all()
            r['states']+=1;r['train_steps']+=int(steps)
            if arm in ('random','disabled'):assert h1==h2
            if tag in d['counts']:
                assert d['counts'][tag]==len(l)
                r['capped']+=len(l)==LIMIT
                r['max_over']=max(r['max_over'],cost-.00013*LENGTH[q])
        else:
            assert h1==h2 and abs(unit(q,l)-v[tag])<1.e-12
            r['frozen']+=1;r['frozen_steps']+=int(steps)
    for arm in NAMES:
        assert v[arm+'_train_steps']==sum(LENGTH[TASKS.index(ch)]*EXPOSURE for ch in ORDER)
        for i,ch in enumerate(ORDER):
            q=TASKS.index(ch);tag=arm+f'_learn{i}';l=a[tag+'_log']
            if arm in TARGETS:
                rescore(a[f'block{i}'][:EXPOSURE],l,q);r['scored']+=1
        for q,ch in enumerate(TASKS):
            for suf in ['ind','first','end']:
                tag=arm+('_s12_'+ch if suf=='end' else f'_s{q}_'+ch if suf=='first' else '_'+ch+'_ind')
                score=rescore(a[f'panel{ch}2'],a[tag+'_log'],q)
                assert abs(score-v[arm+'_'+ch+'_'+suf])<1e-10
                r['scored']+=1
    # Every arm resumes the final block, including exact saved counts for the wall-independent CPU rerun.
    q=7;tape=environment(seed,q,12,LIMIT,0);test=environment(seed,q,20,TEST,2)
    for arm in NAMES:
        for label in ['learn']+(['cpu'] if arm in LEARN else []):
            s=a[f'{arm}_{label}11_state'].copy();tag=f'{arm}_{label}12'
            log=play(s,arm,q,tape,d['counts'].get(tag,EXPOSURE),True)[0]
            assert np.array_equal(log,a[tag+'_log']) and np.array_equal(s,a[tag+'_state'])
            probe=play(s.copy(),arm,q,test,TEST)[0]
            suffix='_s12_H' if label=='learn' else '_H_budget'
            assert np.array_equal(probe,a[arm+suffix+'_log'])
            r['restarted']+=1
    for arm in TARGETS:
        for c in TASKS:
            tag=arm+'_s12_'+c
            trace=a[tag+'_activity'];l=a[tag+'_log']
            assert np.isfinite(trace).all() and np.allclose(trace[:,:,12:16].sum(2),1.)
            assert np.allclose(trace[:,:,16:32].reshape(-1,4).sum(1),1.)
            for cutname in CUTS:
                other=a[arm+'_'+c+'_'+cutname+'_log']
                r[arm+'_'+c+'_'+cutname]=float(np.mean(l[:,:,1]!=other[:,:,1]))
            r[arm+'_'+c+'_gain']=float(trace[:,:,34].mean())
            r[arm+'_'+c+'_repeat']=float((l[:,1:,0]==l[:,:-1,0]).mean())
    return r

if __name__=='__main__':
    registration()
    phase=sys.argv[1]
    with ProcessPoolExecutor(4) as pool:
        rows=list(pool.map(examine,[(phase,s) for s in (DEV if phase=='dev' else FINAL)]))
    with (OUT/f'{phase}-verify.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for key in list(rows[0])[1:]:
        a=np.array([r[key] for r in rows])
        print(key,'total',a.sum(),'mean',a.mean(),'max',a.max())
