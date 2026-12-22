"""Exploratory decomposition of aggregate intervention effects. No controller output."""
import io,csv,json
from pathlib import Path
import numpy as np
from experiments.correct_precision import read
from experiments.correct_trial import SEEDS,ARMS,ROOT,unpack,rules,write

def main():
    fit=set()
    for seed in SEEDS['fit']:
        d,_=read('fit',seed,'importance')
        for e in d['events']:
            fit.update(e['layouts'])
    rows=[]
    for seed in SEEDS['test']:
        for arm in ARMS:
            d,_=read('test',seed,arm)
            for e in d['events']:
                trace=unpack(e)
                shared=bool(fit.intersection(e['layouts']))
                for j,k in enumerate(rules(e)):
                    a=trace[j,...,1]
                    paid=(a>>3).sum(-1).mean((1,2))
                    walls=((a&4)>0).sum(-1).mean((1,2))
                    # Dose order = 0, .5, 1
                    rows.append(dict(seed=seed,arm=arm,event=e['event'],sample=e['sample'],rule=k,
                        side='previous' if j else 'current',shared=shared,weight_change=e['features']['x_step'],
                        step_size=e['features']['x_size'],delta=e['features']['x_delta'],
                        paid=paid[2]-paid[0],walls=walls[2]-walls[0],
                        effect=paid[2]-paid[0]-.2*(walls[2]-walls[0]),
                        half_paid=paid[1]-paid[0],half_walls=walls[1]-walls[0]))
    f=io.StringIO()
    writer=csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader(); writer.writerows(rows)
    write(ROOT/'breakdown.csv',f.getvalue().encode())
    summaries={}
    for a in ['all',*ARMS]:
        for stratum in ('all','surprise','uniform'):
            for side in ('current','previous'):
                grouped={}
                for r in rows:
                    if a not in ('all',r['arm']) or stratum not in ('all',r['sample']) or r['side']!=side: continue
                    grouped.setdefault((r['seed'],r['arm'],r['event']),[]).append(r)
                value={}
                for field in ('paid','walls','effect','half_paid','half_walls','step_size'):
                    value[field]=np.mean([np.mean([r[field] for r in group]) for group in grouped.values()])
                summaries[' '.join((a,stratum,side))]=value
    # Preserve the original result. Describe sensitivity only to accidental matching layouts.
    repeated={(r['seed'],r['arm'],r['event']) for r in rows if r['shared']}
    with (ROOT/'test/prediction/predictions.csv').open() as f:
        data=[r for r in csv.DictReader(f) if int(r['horizon'])==100 and
              (int(r['seed']),r['arm'],int(r['event'])) not in repeated]
    res={'n':len(data)}
    for name,field in [('current','current'),('previous','previous'),('joint','label')]:
        target=np.array([float(r[field]) for r in data])
        if name!='joint': target=np.where(target>0,1,np.where(target<0,2,0))
        k=4 if name=='joint' else 2
        choice=np.array([int(r[('joint' if name=='joint' else name+'_sign')+'_local']) for r in data])
        res[name]=float(np.mean([(choice[target==i]==i).mean() for i in range(1,k+1)]))
    summaries['sensitivity_no_layout_repeat']=res
    write(ROOT/'breakdown.json',json.dumps(summaries,indent=1).encode())
if __name__=='__main__': main()
