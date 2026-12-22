"""First changed action on a common trajectory. Intervention on transmitting motor banks only."""
import argparse,csv,io,pickle,zlib,time,json
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import numpy as np
from experiments.react_trial import ROOT,SEEDS,MODES,write,world,SEQUENCE,RULES
from syntrum.reactivation import Reactivation
from experiments.diagnosis_verify import exact,require

def load(phase,arm,seed):
    p=ROOT/phase/arm/str(seed)
    raw=p.with_suffix('.pklz').read_bytes()
    require(sha256(raw).hexdigest()==json.loads(p.with_suffix('.json').read_bytes())['sha256'],'digest')
    d=pickle.loads(zlib.decompress(raw))
    return np.concatenate(d['training']).reshape(-1),d['records']

def intervene(seed,arm,idx,x,y):
    no=Reactivation(seed,'none')
    yes=Reactivation(seed,arm)
    for phase,k in enumerate(SEQUENCE):
        for ep in range(24 if phase==0 else 16):
            w=world(seed,phase,ep,False)
            no.reset_episode();yes.reset_episode()
            for t in range(24):
                s=no.steps
                obs=w.obs()
                exact(obs,x['obs'][s],'recorded receptors')
                if s==idx:
                    # Single transplantation in the actual functional pathway.
                    swap=deepcopy(yes)
                    swap.bank[:]=no.bank
                    a=swap.fire(obs)
                u=no.fire(obs);v=yes.fire(obs)
                require(u==x['action'][s] and v==y['action'][s],'action replay')
                if s==idx:
                    require(u!=v and a==u,'restoration')
                    exact(no.pre,yes.pre,'same firing')
                    exact(no.routing,yes.routing,'same routing')
                    exact(no.latencies,swap.latencies,'identical restored clocks')
                    exact(no.motor_potential,swap.motor_potential,'restored motor potentials')
                    np.testing.assert_allclose(no.latencies*np.exp(no.motor_potential),
                          yes.latencies*np.exp(yes.motor_potential),rtol=1.e-13,atol=1.e-14)
                    change=np.linalg.norm(no.bank-yes.bank)
                    dv=np.linalg.norm(no.motor_potential-yes.motor_potential)
                    assert change>0 and dv>0
                    return dict(decision=int(s+1),before=u,after=v,restored=a,bank_l2=float(change),
                                potential_l2=float(dv),route0=float(no.routing[0]))
                assert u==v
                _,r,_=w.step(RULES[k][u])
                no.reinforce(r);yes.reinforce(r)
    raise ValueError('missing action')

def case(job):
    phase,seed=job
    x,_=load(phase,'none',seed)
    results=[]
    for arm in MODES[1:]:
        y,records=load(phase,arm,seed)
        ds=np.flatnonzero(x['action']!=y['action'])
        if len(ds):
            end=int(ds[0])
            exact(x['obs'][:end+1],y['obs'][:end+1],'pre-divergence inputs')
            r=intervene(seed,arm,end,x,y)
        else:
            r=dict(decision=None,before=None,after=None,restored=None,bank_l2=None,potential_l2=None,route0=None)
        results.append(dict(seed=seed,arm=arm,**r,writes=int((records['l1']>0).sum()),
            changed_readouts=int((records['change']>1e-12).sum()),
            mean_tv=float(records['change'].mean()),positive_sample=float((records['reward']>0).mean()),
            mean_age=float((records['step']-records['id']).mean())))
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    p.add_argument('--workers',type=int,default=4)
    args=p.parse_args()
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows=[r for values in pool.map(case,[(args.phase,s) for s in SEEDS[args.phase]]) for r in values]
    f=io.StringIO()
    writer=csv.DictWriter(f,list(rows[0]))
    writer.writeheader();writer.writerows(rows)
    write(ROOT/(args.phase+'-causal.csv'),f.getvalue().encode())
    print('verified interventions',sum(r['decision'] is not None for r in rows),'of',len(rows),time.monotonic()-start)
if __name__=='__main__': main()
