"""Locked seed-level analysis, no controller imports outside the evaluation tree."""
import argparse
import json
import numpy as np
from experiments.motor_trial import ROOT, ARMS, FINAL, DEV, write

# Positive contrasts favor the named method. NI margins are in episode-return
# units (half of a collision penalty) or in accuracy fractions.
TARGETS = ('positive','gain','halve','forced','normal_ni','B_ni','C_ni',
           'delay_ni','adapt','acquire_ni')
COMPARISONS = (('functional','permuted'),('selective','scrambled'),
               ('balanced','functional'),('selective','balanced'),
               ('selective','ewc'),('selective','si'))


def hypotheses(data):
    base = data['baseline']
    contrasts = {'baseline loss':base['deterioration'], 'baseline positive':base['return']}
    for arm,x in data.items():
        if arm=='baseline':
            continue
        dif = lambda key:x[key]-base[key]
        tests = [x['return'],dif('return'),.5*base['deterioration']-x['deterioration'],
                 -dif('forced_drop'),dif('normal')+.10,dif('1B.auto')+.10,dif('4C.auto')+.10,
                 dif('delay')+.02,dif('adaptation'),dif('acquisition')+.10]
        for key,t in zip(TARGETS,tests,strict=True):
            contrasts[arm+' '+key] = t
        contrasts[arm+' reduce'] = -dif('deterioration')
        contrasts[arm+' late_A_ni'] = dif('late_A')+.10
        contrasts[arm+' delay_acq_ni'] = dif('delay_acquisition')+.02
    for a,b in COMPARISONS:
        for metric,sign in [('return',1.),('deterioration',-1.)]:
            contrasts[f'{a} vs {b} {metric}'] = sign*(data[a][metric]-data[b][metric])
    return contrasts


def analyze(phase):
    seeds = list(FINAL if phase=='final' else DEV)
    n = len(seeds)
    rng = np.random.default_rng(1628400)
    boot = rng.multinomial(n,np.ones(n)/n,size=20000)/n
    flips = 2.*rng.integers(2,size=(50000,n),dtype='i1')-1.
    data = {}
    for arm in ARMS:
        r = [json.loads((ROOT/phase/arm/f'{s}.json').read_bytes()) for s in seeds]
        if any(row['arm']!=arm or row['seed']!=s for s,row in zip(seeds,r)):
            raise ValueError('seed or arm mismatch')
        data[arm] = {k:np.array([row[k] for row in r],dtype=float)
                     for k in r[0] if k not in ('seed','arm','sha256')}
    def summary(d,test=False):
        x = np.stack(list(d.values()),axis=1)
        mu = x.mean(0)
        lo,hi = np.quantile(boot@x,[.025,.975],axis=0)
        sd = x.std(0,ddof=1)
        out = {k:dict(mean=float(m),lo=float(l),hi=float(h),sd=float(s))
               for k,m,l,h,s in zip(d,mu,lo,hi,sd)}
        if test:
            p = (1+(abs(flips@x)>=abs(x.sum(0))-1.e-10).sum(0))/50001
            worst = 0.
            for j,i in enumerate(np.argsort(p)):
                worst = min(1.,max(worst,float((len(p)-j)*p[i])))
                row = out[list(d)[i]]
                row.update(p=float(p[i]),holm=worst,dz=float(mu[i]/sd[i]) if sd[i]>1.e-12 else None,
                           passed=bool(worst<.05 and lo[i]>0.))
        return out
    tests = summary(hypotheses(data),True)
    base = data['baseline']
    result = {}
    for arm,x in data.items():
        diffs = {k:x[k]-base[k] for k in x}
        denom = boot@base['deterioration']
        if base['deterioration'].mean()>0 and (denom>0).all():
            ratio = 1-boot@x['deterioration']/denom
            lo,hi = np.quantile(ratio,[.025,.975])
            reduction = dict(mean=float(1-x['deterioration'].mean()/base['deterioration'].mean()),
                             lo=float(lo),hi=float(hi))
        else:
            reduction = None
        met = [] if arm=='baseline' else [k for k in TARGETS if tests[arm+' '+k]['passed']]
        result[arm] = dict(summary=summary(x),vs_baseline=summary(diffs),reduction=reduction,
                           peak_rss=float(x['rss'].max()),met=met,
                           passed=bool(len(met)==len(TARGETS) and tests['baseline loss']['passed']
                                       and tests[arm+' late_A_ni']['passed'] and tests[arm+' delay_acq_ni']['passed']))
    write(ROOT/(phase+'-statistics.json'),json.dumps(dict(seeds=seeds,arms=result,tests=tests),
          allow_nan=False,indent=1).encode())
    print('Family size',len(tests))
    for arm,x in result.items():
        print(arm, *(round(x['summary'][k]['mean'],4) for k in
             ('return','historical','deterioration','forced_drop','normal','acquisition',
              'adaptation','delay','final','training_cpu','model_cpu','rss')),x['met'])
    for name,c in tests.items():
        if c['holm']<.05:
            print(name,*(round(c[k],5) for k in ['mean','lo','hi','holm']))


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('phase',choices=['dev','final'])
    analyze(p.parse_args().phase)
