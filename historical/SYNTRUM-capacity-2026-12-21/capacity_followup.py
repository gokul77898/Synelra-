"""Post hoc description only. Replay original experiments, no new optimization or tests."""
from experiments.capacity import *
from collections import Counter
import csv

def describe(seed):
    prefix=ROOT/'final'/str(seed)
    d=json.loads(prefix.with_suffix('.json').read_bytes())
    with np.load(prefix.with_suffix('.npz'),allow_pickle=False) as a:
        tr,te,c,t,r=streams(seed)
        out=dict(seed=seed,mapping=''.join(map(str,r[3])),cpu=d['cpu'],rss=d['rss'])
        for h in [24,240]:
            for k,label in enumerate('AB'):
                key=f'block{h}{label}{"BA"[k]}'
                for group,base in [('switch',key+'_'+str(h)),('fresh',None)]:
                    m=initial(seed,16)
                    if base:m[0][:]=a[base+'_state']
                    log,z,_,_=run(m,tr[h:2*h],c[h:2*h],r[[1-k]*h],detail=True)
                    name=key if base else 'scratch'+str(h)+'BA'[k]
                    assert np.array_equal(log,a[name+'_live'][-h:])
                    assert np.array_equal(m[0],a[name+'_'+str(2*h if base else h)+'_state'])
                    for block,sl in [('first',slice(0,4)),('last',slice(-4,None))]:
                        x=log[sl]
                        _,tile,paid=unpack(x)
                        p=z[sl,:,12:16]
                        pre=f'{group}_{label}_{h}_{block}_'
                        for metric,val in dict(walls=np.mean(tile==1),paid=paid.sum()/4,
                            entropy=-np.sum(p*np.log(p),2).mean(),p95=np.mean(p.max(2)>.95),
                            coverage=np.mean([len(np.unique(e)) for e in x[:,:,2]]),
                            d2=np.mean(z[sl,:,21]),ret=score(x).mean()).items():out[pre+metric]=val
                for task in 'AB':
                    x=a[f'{key}_{2*h}{task}_test'][:HELD]
                    _,tile,paid=unpack(x)
                    out[f'{key}_{task}_walls']=np.mean(tile==1)
                    out[f'{key}_{task}_paid']=paid.sum()/HELD
        for size in SIZES:
            cnt=np.vstack([a[f'n{size}{k}_480_counts'] for k in 'ABCR'])
            out[f'dead{size}']=np.mean(cnt[:,0]==480*24)
            out[f'saturated{size}']=np.mean(cnt[:,3]>.95*480*24)
        for k in 'ABCR':
            for h in BUDGET:out[f'{k}{h}']=d['rows'][f'n16{k}_{h}']
        return out

if __name__=='__main__':
    lock()
    with ProcessPoolExecutor(4) as pool:rows=list(pool.map(describe,FINAL))
    with (ROOT/'exploratory.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    print(Counter(d['mapping'] for d in rows))
    print('cpu',sum(d['cpu'] for d in rows),'peak_worker_MiB',max(d['rss'] for d in rows)/2**20)
    for field in list(rows[0])[4:]:
        x=np.array([d[field] for d in rows])
        print(field,round(x.mean(),5),np.sum(x>0))
