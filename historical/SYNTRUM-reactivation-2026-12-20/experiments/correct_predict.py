"""Offline classification. Does not import the simulator or provide outputs to it."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path("experiments/correction")
PROTOCOL = Path("CORRECTION_PREDICTION.md")
HORIZONS = (10,50,100)
B = 20000
MIN_SEEDS = 20
GROUPS = {
    "error": ("delta","absdelta","errfast","errslow"),
    "importance": ("importance",),
    "eligibility": ("tag","oldtag"),
    "coactivity": ("correlation","pre","post","probability"),
    "reward": ("fastreward","slowreward"),
    "responsibility": ("route",),
    "direction": ("previous","alignment"),
    "stability": ("stability",),
    "motor": ("weight","step","size")
}
NAMES = tuple("x_"+name for names in GROUPS.values() for name in names)
SIMPLE = ("x_delta","x_absdelta","x_step","x_size")
SPECS = {"local": NAMES, "simple": SIMPLE}
for group, names in GROUPS.items():
    SPECS["omit_"+group] = tuple(k for k in NAMES if k[2:] not in names)
K = {"current_sign":2,"previous_sign":2,"joint":4,"five":5,"strict":5}
PRIMARY = ("current_sign","previous_sign","joint")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,obj):
    payload=json.dumps(obj, allow_nan=False, indent=1)
    with path.open('x') as out:
        out.write(payload+"\n")


def load(phase):
    with (ROOT/phase/'events.csv').open() as f:
        r=csv.DictReader(f)
        if {k for k in r.fieldnames if k.startswith('x_')}!=set(NAMES):
            raise ValueError("Unexpected feature list")
        rows=list(r)
    seeds=sorted(set(int(r["seed"]) for r in rows))
    if phase!="dev":
        start={"fit":172000,"test":173000}[phase]
        if seeds!=list(range(start,start+100)):
            raise ValueError("Wrong seed range")
    elif not seeds or not set(seeds)<=set(range(171000,171004)):
        raise ValueError("Not dev")
    ids={(int(r['seed']),r['arm'],int(r['event']),int(r['horizon'])) for r in rows}
    expected={(s,a,j,h) for s in seeds for a in ("importance","ewc") for j in range(10) for h in HORIZONS}
    if ids!=expected or len(rows)!=len(ids):
        raise ValueError("Missing or repeated opportunities")
    aligned={}
    for r in rows:
        key=(r['seed'],r['arm'],r['event'])
        values=(r['sample'],*(float(r[k]) for k in NAMES))
        if values!=aligned.setdefault(key,values):
            raise ValueError("Local inputs changed across horizons")
        c,p=float(r['current']),float(r['previous'])
        if not np.isfinite([c,p,*values[1:]]).all():
            raise ValueError("Nonfinite input")
        expected=5 if c*p==0 else 1+2*(c<0)+(p<0)
        if int(r['label'])!=expected or int(r['strict_label']) not in {expected,5}:
            raise ValueError("Inconsistent labels")
    return sorted(rows,key=lambda r:(int(r['seed']),r['arm'],int(r['event']),int(r['horizon'])))


def targets(rows):
    d=np.array([[float(r[k]) for k in ("current","previous")] for r in rows])
    labels=np.array([int(r['label']) for r in rows])
    y={k:np.sign(d[:,j]).astype(int) for j,k in enumerate(PRIMARY[:2])}
    for v in y.values():
        v[v==-1]=2
    y['joint']=np.where(labels==5,0,labels)
    y['five']=labels
    y['strict']=np.array([int(r['strict_label']) for r in rows])
    return y,d


def design(rows,model):
    x=np.array([[float(r[k]) for k in model['features']] for r in rows])
    if 'mu' not in model:
        model.update(mu=x.mean(0).tolist(),sd=np.maximum(1.e-8,x.std(0)).tolist())
    return np.column_stack([np.ones(len(rows)),(x-model['mu'])/model['sd']])


def ridge(x,y,w):
    # Normalized, weighted square loss. Intercept is unpenalized.
    if len(x)==0:
        return None
    q=x.T*(w/w.sum())
    penalty=np.eye(x.shape[1])*.1
    penalty[0,0]=0.
    return np.linalg.solve(q@x+penalty,q@y).tolist()


def fit_one(rows):
    y,d=targets(rows)
    seeds=np.array([int(r['seed']) for r in rows])
    result={'majority':{}, 'support':{}, 'reg_mean':d.mean(0).tolist()}
    for name,k in K.items():
        v=y[name]
        freq=np.bincount(v,minlength=k+1)[1:]
        result['majority'][name]=int(freq.argmax())+1 if freq.sum() else None
        result['support'][name]=[len(np.unique(seeds[v==j])) for j in range(1,k+1)]
    for spec,features in SPECS.items():
        model={'features':features}
        x=design(rows,model)
        for name,k in K.items():
            if spec not in ('local','simple') and name not in PRIMARY:
                continue
            mask=y[name]>0
            c=y[name][mask]-1
            w=1./np.bincount(c,minlength=k)[c] if name in PRIMARY else np.ones(len(c))
            model[name]=ridge(x[mask],np.eye(k)[c],w)
        if spec in ('local','simple'):
            model['continuous']=ridge(x,d,np.ones(len(rows)))
        result[spec]=model
    return result


def fit(rows,dest,mode):
    obj={"mode":mode,"seeds":sorted({int(r['seed']) for r in rows})}
    for h in HORIZONS:
        obj[str(h)]=fit_one([r for r in rows if int(r['horizon'])==h])
    save(dest/'model.json',obj)
    save(dest/'lock.json',{'source':sha(Path(__file__)),'protocol':sha(PROTOCOL),
                           'data':sha(ROOT/mode/'events.csv'),'model':sha(dest/'model.json')})


def read_model(mode):
    dest=ROOT/mode/'prediction'
    lock=json.loads((dest/'lock.json').read_bytes())
    if lock!={'source':sha(Path(__file__)),'protocol':sha(PROTOCOL),
              'data':sha(ROOT/mode/'events.csv'),'model':sha(dest/'model.json')}:
        raise ValueError("Model lock failed")
    return json.loads((dest/'model.json').read_bytes()),lock


def predict(rows,model):
    pred={k:{'majority':np.full(len(rows),model['majority'][k] or 0)} for k in K}
    reg={'mean':np.tile(model['reg_mean'],(len(rows),1))}
    for method in SPECS:
        m=model[method]
        x=design(rows,m)
        for name in K:
            if name in m:
                pred[name][method]=((x@np.asarray(m[name])).argmax(1)+1 if m[name] is not None
                                    else np.zeros(len(rows),dtype=int))
        if 'continuous' in m:
            reg[method]=x@np.asarray(m['continuous'])
    return pred,reg


def summary(y,pred,mask):
    out={}
    for name,k in K.items():
        v=y[name][mask]
        use=v>0
        v=v[use]-1
        counts=np.bincount(v,minlength=k)
        record={'n':len(v),'counts':counts.tolist()}
        for method,choices in pred[name].items():
            guesses=choices[mask][use]-1
            if not len(v) or (guesses<0).any():
                record[method]=None
                continue
            matrix=np.bincount(k*v+guesses,minlength=k*k).reshape(k,k)
            macro=float((matrix.diagonal()/counts).mean()) if counts.min() else None
            record[method]={'accuracy':float(np.mean(v==guesses)),'macro_recall':macro}
            if method in ('simple','local'):
                record[method]['confusion']=matrix.tolist()
        out[name]=record
    return out


def continuous(d,reg):
    results={}
    for j,name in enumerate(('current','previous')):
        obs=d[:,j]
        record={'mean_effect':float(obs.mean()),'mean_abs_effect':float(np.abs(obs).mean())}
        for method,estimate in reg.items():
            estimate=estimate[:,j]
            corr=None
            if np.ptp(estimate)>0 and np.ptp(obs)>0:
                corr=float(np.corrcoef(obs,estimate)[0,1])
            record[method]={'rmse':float(np.mean((obs-estimate)**2)**.5),'r':corr}
        results[name]=record
    return results


def limits(samples):
    return np.quantile(samples,[.025,.975]).tolist()


def infer(y,pred,fit_support,seed_ids,draws,k):
    # Counts within independent seed, resp. full and simple true positives.
    grouped=np.zeros((draws.shape[1],3,k))
    for i in range(k):
        m=y==i+1
        for j,win in enumerate((m,m&(pred['local']==y),m&(pred['simple']==y))):
            grouped[:,j,i]=np.bincount(seed_ids[win],minlength=len(grouped))
    support=(grouped[:,0,:]>0).sum(axis=0)
    eligible=min(min(fit_support),support.min())>=MIN_SEEDS
    meta={'fit_seeds':fit_support,'test_seeds':support.tolist(),'supported':bool(eligible)}
    tests={}
    if not eligible:
        return meta,{what:{'p':1.,'ci':None,'effect':None} for what in ('chance','simple')}
    sums=grouped.sum(0)
    point=(sums[1:]/sums[0]).mean(1)
    b=(draws@grouped.reshape(len(grouped),-1)).reshape(len(draws),3,k)
    if (b[:,0]==0).any():
        raise ArithmeticError("Missing class in a supported bootstrap")
    boot=(b[:,1:]/b[:,:1]).mean(2)
    for j,method in enumerate(('local','simple')):
        meta[method]={'macro_recall':float(point[j]),'ci':limits(boot[:,j])}
    for what,ref,bref in [('chance',1./k,1./k),('simple',point[1],boot[:,1])]:
        diff=point[0]-ref
        samples=boot[:,0]-bref
        p=(1+np.count_nonzero(np.abs(samples-diff)>=abs(diff)-1e-12))/(1+len(draws))
        tests[what]={'effect':float(diff),'ci':limits(samples),'p':float(p)}
    return meta,tests


def holm(tests):
    running=0.
    for i,t in enumerate(sorted(tests.values(),key=lambda t:t['p'])):
        running=max(running,min(1.,(len(tests)-i)*t['p']))
        t['holm']=running
        t['passed']=bool(running<.05 and t['ci'] and t['ci'][0]>0)


def evaluate(rows,model,lock,dest,mode):
    seeds=sorted({int(r['seed']) for r in rows})
    if set(seeds)&set(model['seeds']):
        raise ValueError("Repeated training seed")
    n=len(seeds)
    counts=np.random.default_rng(170218).multinomial(n,np.ones(n)/n,size=B).astype(float)
    records,report,tests=[],{},{}
    for h in HORIZONS:
        subset=[r for r in rows if int(r['horizon'])==h]
        sid=np.unique([int(r['seed']) for r in subset],return_inverse=True)[1]
        y,d=targets(subset)
        pred,reg=predict(subset,model[str(h)])
        for i,r in enumerate(subset):
            entry={col:r[col] for col in ['seed','arm','event','sample','horizon','current','previous','label','strict_label']}
            entry.update({name+'_'+key:int(v[i]) for name,q in pred.items() for key,v in q.items()
                          if key in ('local','simple','majority')})
            entry.update({name+'_'+key:float(v[i,j]) for key,v in reg.items()
                          for j,name in enumerate(('current','previous'))})
            records.append(entry)
        total=summary(y,pred,np.ones(len(subset),bool))
        section={'overall':total,'continuous':continuous(d,reg),'inference':{},'groups':{}}
        for key in ['sample','arm']:
            for group in sorted({r[key] for r in subset}):
                selection=np.array([r[key]==group for r in subset])
                section['groups'][key+'_'+group]=summary(y,pred,selection)
        for name in PRIMARY:
            meta,cs=infer(y[name],pred[name],model[str(h)]['support'][name],sid,counts,K[name])
            section['inference'][name]=meta
            for contrast,t in cs.items():
                tests[f'{h}_{name}_{contrast}']=t
        for name in ('five','strict'):
            for method in ('majority','simple','local'):
                correct=(y[name]==pred[name][method])
                byseed=np.bincount(sid,weights=correct)/np.bincount(sid)
                total[name][method]['accuracy_ci']=limits(counts@byseed/n)
        report[str(h)]=section
    holm(tests)
    gate={'passed':mode=='test' and all(t['passed'] for k,t in tests.items() if k.startswith('100_')),
          'mode':mode,'test_seeds':seeds,'fit_lock':lock,'test_sha256':sha(ROOT/mode/'events.csv'),
          'contrasts':tests}
    with (dest/'predictions.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    save(dest/'report.json',report)
    save(dest/'gate.json',gate)
    print(mode,len(rows),'rows',len(seeds),'seeds. Gate passed:',gate['passed'])


def main(mode):
    dest=ROOT/mode/'prediction'
    dest.mkdir(exist_ok=False)
    if mode in ('fit','dev'):
        data=load(mode)
        if mode=='dev':
            last=max(int(r['seed']) for r in data)
            train=[r for r in data if int(r['seed'])<last]
            if not train:
                raise ValueError('Need at least two dev seeds')
            data=[r for r in data if int(r['seed'])==last]
        else:
            train=data
        fit(train,dest,mode)
        print(mode,'locked',sha(dest/'model.json'))
        if mode=='fit':
            return
    model,lock=read_model('dev' if mode=='dev' else 'fit')
    if mode=='test':
        data=load(mode)
    evaluate(data,model,lock,dest,mode)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['dev','fit','test'])
    main(parser.parse_args().mode)
