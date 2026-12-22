"""Descriptive readouts of stored replay and outcomes. No changes to protocol or agents."""
from pathlib import Path
from hashlib import sha256
import csv,pickle,zlib,json,argparse,io
import numpy as np
from experiments.react_trial import SEEDS,ROOT,ARMS,RETURN,OFFLINE,write
from syntrum.reactivation import drift

def count(log):
    tile=np.take_along_axis(log['obs'],log['move'][...,None],axis=-1)[...,0]
    walls=(tile==1).sum(-1).mean()
    paid=(tile[:,:-1]==2).sum(-1).mean()
    score=paid-.03*24-.2*walls
    assert abs(score-log['reward'].sum(-1).mean())<1.e-10
    return paid,walls,score

def load(phase,a,s):
    p=ROOT/phase/a/str(s)
    raw=p.with_suffix('.pklz').read_bytes()
    if sha256(raw).hexdigest()!=json.loads(p.with_suffix('.json').read_bytes())['sha256']:
        raise ValueError(p)
    return pickle.loads(zlib.decompress(raw))

def summary(phase):
    report={}; offline=[]; allrows=[]
    seeds=SEEDS[phase]
    weight=np.random.default_rng(1828403).multinomial(len(seeds),np.ones(len(seeds))/len(seeds),size=20000)/len(seeds)
    def avg(data):
        x=np.asarray(data,dtype=float)
        return {'mean':float(x.mean()),'ci':np.quantile(weight@x,[.025,.975]).tolist()}
    with (ROOT/(phase+'-causal.csv')).open() as f: cause=list(csv.DictReader(f))
    assert len(cause)==len(seeds)*6
    for a in ARMS:
        rows=[]
        for seed in seeds:
            d=load(phase,a,seed)
            kpis=np.array([count(d['probes'][i,k,'auto']['log']) for i,k in RETURN])
            paid,walls,ret=kpis.mean(0)
            row=dict(arm=a,seed=seed,paid=paid,walls=walls,returned=ret,positive=int(ret>0))
            if len(d['records']):
                row.update(remembered_kl=float(np.mean([drift(d['parents'][i].memory[:,1],d['parents'][i].bank).mean()
                                                        for i,k in RETURN])),
                           mean_record_age=float(np.mean(d['records']['step']-d['records']['id'])),
                           positive_reward_fraction=float((d['records']['reward']>0).mean()),
                           readout_changes=int((d['records']['change']>1e-12).sum()))
            rows.append(row)
            if a=='none':
                for mode in OFFLINE:
                    for i,k in RETURN:
                        entry=d['offline'][i,mode]
                        off_food,off_walls,off_ret=count(entry['old']['log'])
                        start=count(d['probes'][i,k,'auto']['log'])
                        offline.append(dict(seed=seed,stage=i,mode=mode,
                            paid=off_food-start[0],walls=off_walls-start[1],old=off_ret-start[2],
                            kl=entry['kl'],before=start[2],after=off_ret))
        allrows.extend(rows)
        report[a]={k:avg([r[k] for r in rows]) for k in rows[0] if k not in ('seed','arm')}
        changes=[r for r in cause if r['arm']==a and r['decision']]
        if changes:
            assert all(r['before']==r['restored'] and r['before']!=r['after'] for r in changes)
            report[a].update(changed_seeds=len(changes),median_first=float(np.median([int(r['decision']) for r in changes])))
    report['offline']={}
    for m in OFFLINE:
        rs=[r for r in offline if r['mode']==m]
        vals={k:np.array([r[k] for r in rs]).reshape(len(seeds),3) for k in ('paid','walls','old','kl')}
        out={k:avg(y.mean(1)) for k,y in vals.items()}
        out.update(lower_kl=int((vals['kl']<0).sum()),better_performance=int((vals['old']>1.e-10).sum()),
                   lower_kl_worse_performance=int(((vals['kl']<0)&(vals['old']< -1.e-10)).sum()),
                   higher_kl_better_performance=int(((vals['kl']>0)&(vals['old']>1.e-10)).sum()))
        report['offline'][m]=out
    for label,rows in [('frozen',allrows),('offline-detail',offline)]:
        f=io.StringIO()
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader();w.writerows(rows)
        write(ROOT/(phase+'-'+label+'.csv'),f.getvalue().encode())
    write(ROOT/(phase+'-descriptive.json'),json.dumps(report,indent=1,allow_nan=False).encode())

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    summary(p.parse_args().phase)
