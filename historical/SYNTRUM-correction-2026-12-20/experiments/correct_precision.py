"""A predeclared, secondary repeat on fresh worlds and 16 times as many draws."""
import io, csv, pickle, zlib, time, json, resource, sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import numpy as np
from experiments.correct_trial import (ROOT,SEEDS,ARMS,HORIZONS,branches,unpack,metrics,
    world,rules,RULES,evaluate,label,guard,write,fingerprint)

class ArchiveReader(pickle.Unpickler):
    # multiprocessing records the launching module for the local observer.
    def find_class(self, module, name):
        if module in ('__main__','__mp_main__') and name=='Local':
            from experiments.correct_trial import Local
            return Local
        return super().find_class(module,name)

def read(phase,seed,arm):
    path=ROOT/phase/arm/f'{seed}.pklz'
    meta=json.loads(path.with_suffix('.json').read_bytes())
    payload=path.read_bytes()
    assert sha256(payload).hexdigest()==meta['sha256'] and len(payload)==meta['size']
    return ArchiveReader(io.BytesIO(zlib.decompress(payload))).load(),meta

def measure(job):
    seed,arm=job
    tic=time.process_time()
    d,_=read('test',seed,arm)
    i=2*(seed%5)+1
    e=d['events'][i]
    assert e['event']==i and e['sample']=='surprise'
    copies=branches(e)[::2]
    keys=rules(e)
    hashes=list(map(guard,copies))
    scores=np.empty((len(keys),2,64,32,3),dtype='<i2')
    starts=[]
    for block in range(64):
        g=12000+block
        rng=np.random.default_rng([seed,g,81])
        worlds=[world(seed,g,j,True) for j in range(5)]
        starts.extend(map(fingerprint,worlds))
        clocks=rng.standard_exponential((32,100,4))
        ranks=rng.integers(17,size=(32,100),dtype='u1')
        for j,k in enumerate(keys):
            for u,b in enumerate(copies):
                raw=evaluate(b,worlds,clocks,ranks,RULES[k])[...,1].astype('i2')
                pay=5*(raw>>3)-((raw>>2)&1)
                scores[j,u,block]=np.cumsum(pay,axis=1)[:,[9,49,99]]
    assert hashes==list(map(guard,copies))==e['checks'][::2]
    effect=scores[:,1]-scores[:,0]
    now=effect[0,...,-1].mean()/5
    old=effect[1:,...,-1].mean()/5
    row=list(metrics(seed,arm,e))[-1]
    return dict(seed=seed,arm=arm,event=i,hashes=hashes,rules=keys,scores=scores,layouts=starts,
                current=now,previous=old,label=label(now,old),original=row['label'],
                first_current=row['current'],first_previous=row['previous'],cpu=time.process_time()-tic,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))

def summarize(records):
    lookup={}
    with (ROOT/'test/prediction/predictions.csv').open() as f:
        for row in csv.DictReader(f):
            if row['horizon']=='100':
                lookup[int(row['seed']),row['arm'],int(row['event'])]=row
    keys=[(r['seed'],r['arm'],r['event']) for r in records]
    pred=[lookup[k] for k in keys]
    assert all(r['original']==int(p['label']) for r,p in zip(records,pred))
    flag=lambda k:np.array([r[k] for r in records])
    old,new=flag('original'),flag('label')
    counts=np.random.default_rng(1748123).multinomial(100,[.01]*100,size=20000)
    def totals(v):
        v=np.asarray(v,dtype=float).reshape(100,2,-1).sum(1)
        return np.vstack([v.sum(0),counts@v])
    def stats(x):
        y=x[1:][np.isfinite(x[1:])]
        return dict(mean=float(x[0]) if np.isfinite(x[0]) else None,
                    ci=np.quantile(y,[.025,.975]).tolist() if len(y) else None,draws=len(y))
    def frac(v,base=True):
        base=np.broadcast_to(base,v.shape)
        with np.errstate(invalid='ignore'):
            return stats((totals(v&base)/totals(base))[:,0])
    out=dict(old_counts=np.bincount(old,minlength=6)[1:].tolist(),
             new_counts=np.bincount(new,minlength=6)[1:].tolist(),
             joint_agree=frac(old==new,(old!=5)&(new!=5)),joint_repeat=frac(old==new,old!=5),
             initial_tie=frac(old==5),repeat_tie=frac(new==5),
             choices=keys,worker_cpu=sum(flag('cpu')),rss_peak=float(max(flag('rss'))))
    for key in ('current','previous'):
        a=flag('first_'+key); b=flag(key)
        out[key]=dict(agree=frac(np.sign(a)==np.sign(b),(a!=0)&(b!=0)),
                      abs_first=stats(totals(abs(a))[:,0]/200),
                      abs_repeat=stats(totals(abs(b))[:,0]/200),
                      mean=stats(totals(b)[:,0]/200))
    for name in ('local','simple'):
        guess=np.array([int(p['joint_'+name]) for p in pred])
        m=new[:,None]==np.arange(1,5)
        with np.errstate(invalid='ignore'):
            out[name]=stats((totals(m&(guess==new)[:,None])/totals(m)).mean(1))
    return out

if __name__=='__main__':
    tic=time.monotonic()
    jobs=[(s,a) for s in SEEDS['test'] for a in ARMS]
    with ProcessPoolExecutor(max_workers=5) as pool:
        records=[]
        for i,r in enumerate(pool.map(measure,jobs),1):
            records.append(r)
            if i%10==0: print(i,round(time.monotonic()-tic,2),flush=True)
    blob=zlib.compress(pickle.dumps(records,protocol=5),2)
    write(ROOT/'precision.pklz',blob)
    out=summarize(records)
    out['sha256']=sha256(blob).hexdigest()
    write(ROOT/'precision.json',json.dumps(out,indent=1).encode())
    print('OK',out['sha256'])
