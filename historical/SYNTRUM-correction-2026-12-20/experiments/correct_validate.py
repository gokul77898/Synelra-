"""Phase 4. Independent paired A-B-A-B-C-A controller evaluation and replay."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import pickle
import resource
import sys
import time
import zlib

import numpy as np
from experiments import motor_trial as trial, motor_verify as check
from experiments.diagnosis_trial import layouts, fingerprint, scores, probe, write
from experiments.diagnosis_verify import require, exact, verify_guard, verify_race
from experiments.diagnosis_world import world, SEQUENCE
from syntrum.diagnosis import frozen, guard
from syntrum.retrieval import Retrieval

ROOT = Path('experiments/correction/validation')
SEEDS = {'dev':range(171000,171003),'final':range(175000,175100)}
GROUP, HELD = 9200, 4
ARMS = ('baseline','importance','ewc','si','activity')
PRIMARY = ('importance','ewc')
OPTIONAL = ('adaptive','random')
RETURN = ((1,0),(2,1),(4,0))
PROBES = ([(i,k,m) for i,k in RETURN for m in ('auto','old')]
          + [(i,k,'auto') for i,k in ((0,0),(1,1),(4,2),(5,0))])


def collect(seed, arm):
    if arm in OPTIONAL:
        # Requires a separate successful prediction gate and locked extension.
        from experiments.correct_extension import collect as extra
        return extra(seed,arm)
    start = time.process_time()
    parents, training = trial.train(seed,arm)
    training_cpu = time.process_time()-start
    worlds = layouts(seed,GROUP,HELD)
    probes = {}
    for i,k,m in PROBES:
        b = trial.source(parents,i,k,m)
        probes[i,k,m] = probe(seed,b,worlds,GROUP,k,'auto',False)
    return dict(seed=seed, arm=arm, parents=parents, training=training,
                probes=probes, signatures=[fingerprint(w) for w in worlds],
                delay=trial.delayed(seed,arm), training_cpu=training_cpu)


def measure(d):
    raw = {key:scores(q) for key,q in d['probes'].items()}
    m = {f'{i}{"ABC"[k]}.{a}':float(raw[i,k,a].mean()) for i,k,a in PROBES}
    for key,mode in [('return','auto'),('historical','old')]:
        m[key] = float(np.mean([raw[i,k,mode] for i,k in RETURN]))
    m['deterioration'] = m['historical']-m['return']
    m['normal'],m['late_A'] = m['0A.auto'],m['5A.auto']
    acq = np.stack([raw[i,k,'auto'] for i,k in ((1,1),(4,2))])
    m['acquisition'] = float(acq.mean())
    m['acq_positive'] = float((acq>0).mean())
    for i,k in enumerate('BC'):
        m[k+'_positive'] = float((acq[i]>0).mean())
    switches = []
    for i in (1,2,3):
        v = d['training'][i]['reward'][:4].sum(-1)
        m[f'reversal_{i}'] = float(v.mean())
        switches.extend(v)
    m['reversal'] = float(np.mean(switches))
    q = d['delay']['probes']['success'].mean(-1)
    m['delay'],m['delay_acquisition'] = float(q[1,0]),float(q.diagonal().mean())
    m['extra_bytes'] = sum(v.nbytes for name,v in vars(d['parents'][-1]).items()
                           if name.startswith('protect_') and isinstance(v,np.ndarray))
    return m


def run(job):
    seed, arm, phase = job
    p = ROOT/phase/arm/str(seed)
    p.parent.mkdir(parents=True,exist_ok=True)
    if any(p.with_suffix(ext).exists() for ext in ('.json','.pklz')):
        raise FileExistsError(p)
    cpu, wall = time.process_time(),time.monotonic()
    d = collect(seed,arm)
    row = measure(d)
    model_cpu = time.process_time()-cpu
    data = zlib.compress(pickle.dumps(d,protocol=5),3)
    write(p.with_suffix('.pklz'),data)
    row.update(seed=seed,arm=arm,sha256=sha256(data).hexdigest(),
               training_cpu=d['training_cpu'],model_cpu=model_cpu,
               cpu=time.process_time()-cpu,elapsed=time.monotonic()-wall,size=len(data),
               rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(p.with_suffix('.json'),json.dumps(row,allow_nan=False).encode())
    return seed, arm, round(row['cpu'],3), len(data)


def verify_one(job):
    phase,seed,arms = job
    counts, manifest = Counter(),{}
    starts = [[world(seed,i,ep,False) for ep in range(24 if i==0 else 16)] for i in range(6)]
    held = layouts(seed,GROUP,HELD)
    tape = np.stack([np.random.default_rng([seed,GROUP,j,26]).standard_exponential((24,4))
                     for j in range(HELD)])
    rng = np.random.default_rng([seed,900])
    symbols,gaps = np.array([(rng.integers(4),rng.choice([3,5,6])) for _ in range(320)]).T.reshape(2,2,160)
    mask = Retrieval(seed,2).contacts
    require(mask.sum()==30 and mask.shape==(12,4),'initial motor budget')
    replay = seed%25==0
    for a in arms:
        p = ROOT/phase/a/str(seed)
        blob = p.with_suffix('.pklz').read_bytes()
        metadata = p.with_suffix('.json').read_bytes()
        row = json.loads(metadata)
        require(row['sha256']==sha256(blob).hexdigest() and row['size']==len(blob),'checksum')
        d = pickle.loads(zlib.decompress(blob))
        require(row['arm']==d['arm']==a and row['seed']==d['seed']==seed,'identity')
        require(d['signatures']==list(map(fingerprint,held)), 'held layouts')
        require(set(PROBES)==set(d['probes']), 'probe set')
        for b in d['parents']+d['delay']['checkpoints']:
            require(getattr(b,'protect_arm','baseline')==a,'training arm')
        require(row['training_cpu']==d['training_cpu'] and 0<row['training_cpu']<=row['model_cpu']<=row['cpu']
                and min(row['elapsed'],row['rss'])>0, 'costs')
        for name,value in measure(d).items():
            require(row[name]==value,name)
            counts['metrics'] += 1
        check.training(d,starts,mask,counts,False)
        traces = list(d['training'])
        for (i,k,m),q in d['probes'].items():
            b = trial.source(d['parents'],i,k,m)
            idx = i if m=='auto' else max(j for j in range(i) if SEQUENCE[j]==k)
            exact(b.bank,d['parents'][idx].bank,'motor source')
            for key in ('models','model_offset','model_loss','drive','routing','predictor'):
                exact(getattr(b,key),getattr(d['parents'][i],key),'source '+key)
            brain = frozen(b,'auto',[seed,GROUP,25])
            verify_guard(q,brain,25*HELD)
            log = q['log']
            check.check_world(log,held,k,replay)
            verify_race(log,brain,tape)
            check.check_gate(log,brain)
            exact(q['end_route'],log['route'][-1,-1],'terminal route')
            traces.append(log)
            counts['frozen_nav_decisions'] += log.size
            counts['reported_nav_checks'] += q['checks']
        check.check_sensory(np.concatenate(traces))
        check.delayed(d,mask,counts,symbols,gaps)
        if replay:
            rerun = collect(seed,a)
            for left,right in zip(d['training'],rerun['training'],strict=True):
                exact(left,right,'training replay')
            for b,c in zip(d['parents']+d['delay']['checkpoints'],
                           rerun['parents']+rerun['delay']['checkpoints'],strict=True):
                require(guard(b)==guard(c),'replay protected state')
                exact(b.routing,c.routing,'replay routing')
                exact(b.weight,c.weight,'replay mixture')
            for key in PROBES:
                exact(d['probes'][key]['log'],rerun['probes'][key]['log'],'probe replay')
            for key in ('training','probes'):
                exact(d['delay'][key],rerun['delay'][key],'delay replay')
            counts['full_trial_replays'] += 1
        manifest[a] = dict(pklz=row['sha256'],json=sha256(metadata).hexdigest())
        counts['archives'] += 1
    return counts,manifest,[fingerprint(w) for stage in starts for w in stage],list(map(fingerprint,held))


def verify(phase,arms,workers):
    start = time.monotonic()
    total,files,training,held = Counter(),{},[],[]
    seeds = SEEDS[phase]
    for a in arms:
        for ext in ('json','pklz'):
            require({p.stem for p in (ROOT/phase/a).glob('*.'+ext)}==set(map(str,seeds)),
                    'unexpected seed list')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s,(c,h,t,w) in zip(seeds,pool.map(verify_one,[(phase,s,arms) for s in seeds]),strict=True):
            total.update(c)
            files[str(s)] = h
            training.extend(t)
            held.extend(w)
    overlap = len(set(training)&set(held))
    require(overlap==0,'held layout seen in training')
    return dict(passed=True,arms=arms,phase=phase,seeds=list(seeds),counts=dict(total),
                sha256=files,workers=workers,wall_seconds=time.monotonic()-start,
                held_unique=len(set(held)),training_unique=len(set(training)),overlap=overlap,
                replay_seeds=[s for s in seeds if s%25==0])


def contrasts(data):
    tests = {}
    for a,x in data.items():
        tests[a+' positive'] = x['return']
        tests[a+' loss'] = x['deterioration']
    # Compare each method to the original, and the two primary comparators
    # head-to-head. The optional pair must be registered separately.
    pairs = [(a,'baseline') for a in ARMS[1:]]+[('importance','ewc')]
    if 'adaptive' in data:
        pairs += [('adaptive',b) for b in ('baseline',*PRIMARY,'random')]
    for a,b in pairs:
        x,y = data[a],data[b]
        prefix = a+' vs '+b+' '
        tests[prefix+'gain'] = x['return']-y['return']
        tests[prefix+'reduce'] = y['deterioration']-x['deterioration']
        tests[prefix+'halve'] = .5*y['deterioration']-x['deterioration']
        tests[prefix+'reversal'] = x['reversal']-y['reversal']
        for key in ('acq_positive','delay','delay_acquisition'):
            tests[prefix+key+'_ni'] = x[key]-y[key]+.02
    return tests,pairs


def analyze(phase,arms,verification,prefix):
    seeds = list(SEEDS[phase])
    require(verification['passed'] and list(verification['arms'])==list(arms)
            and verification['seeds']==seeds,'verification mismatch')
    data = {}
    sheet = io.StringIO()
    writer = None
    for a in arms:
        rows = []
        for s in seeds:
            raw = (ROOT/phase/a/f'{s}.json').read_bytes()
            require(sha256(raw).hexdigest()==verification['sha256'][str(s)][a]['json'],'changed metadata')
            row = json.loads(raw)
            if writer is None:
                writer = csv.DictWriter(sheet,list(row))
                writer.writeheader()
            writer.writerow(row)
            rows.append(row)
        data[a] = {k:np.array([r[k] for r in rows],float) for k in rows[0] if k not in ('arm','seed','sha256')}
    n = len(seeds)
    rng = np.random.default_rng(1758400)
    boot = rng.multinomial(n,np.full(n,1/n),size=20000)/n
    signs = 2.*rng.integers(2,size=(50000,n),dtype='i1')-1.
    def stats(d,test=False):
        x = np.stack(list(d.values()),axis=1)
        mu,sd = x.mean(0),x.std(0,ddof=1)
        lo,hi = np.quantile(boot@x,[.025,.975],axis=0)
        out = {k:dict(mean=float(m),lo=float(l),hi=float(h),sd=float(s))
               for k,m,l,h,s in zip(d,mu,lo,hi,sd,strict=True)}
        if test:
            p = (1+(abs(signs@x)>=abs(x.sum(0))-1.e-10).sum(0))/50001
            ceiling = 0.
            for j,i in enumerate(np.argsort(p)):
                ceiling = min(1.,max(ceiling,float((len(p)-j)*p[i])))
                out[list(d)[i]].update(p=float(p[i]),holm=ceiling,
                       dz=float(mu[i]/sd[i]) if sd[i]>1.e-12 else None,
                       passed=bool(ceiling<.05 and lo[i]>0.))
        return out
    values,pairs = contrasts(data)
    tests = stats(values,True)
    comparison = {}
    for a,b in pairs:
        reference = data[b]['deterioration']
        loss = data[a]['deterioration']
        denominator = boot@reference
        reduction = None
        if reference.mean()>0 and denominator.min()>0:
            lo,hi = np.quantile(1-boot@loss/denominator,[.025,.975])
            reduction = dict(mean=float(1-loss.mean()/reference.mean()),lo=float(lo),hi=float(hi))
        name = a+' vs '+b
        required = [a+' positive',b+' loss']+[k for k in tests if k.startswith(name+' ')]
        comparison[name] = dict(reduction=reduction,passed=all(tests[k]['passed'] for k in required),
                                 changes=stats({k:data[a][k]-data[b][k] for k in data[a]}))
    summary = {a:stats(x) for a,x in data.items()}
    write(ROOT/(prefix+'-seeds.csv'),sheet.getvalue().encode())
    return dict(seeds=seeds,arms=summary,tests=tests,comparisons=comparison,
                rss_peak_mib={a:float(x['rss'].max()) for a,x in data.items()})


def main():
    p = argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    p.add_argument('--workers',type=int,default=5)
    p.add_argument('--step',choices=('run','verify','analyze','all'),default='all')
    p.add_argument('--extra',action='store_true',help='Separate conditional extension after gate only')
    args = p.parse_args()
    phase = args.phase
    arms = ARMS+OPTIONAL if args.extra else ARMS
    prefix = phase+('-extended' if args.extra else '')
    start = time.monotonic()
    if args.step in ('all','run'):
        new = OPTIONAL if args.extra else ARMS
        jobs = [(s,a,phase) for s in SEEDS[phase]
                for a in np.random.default_rng([s,9412]).permutation(new).tolist()]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for i,result in enumerate(pool.map(run,jobs),1):
                print(i,*result,round(time.monotonic()-start,3),flush=True)
    path = ROOT/(prefix+'-verified.json')
    if args.step in ('all','verify'):
        v = verify(phase,arms,args.workers)
        write(path,json.dumps(v,indent=1,allow_nan=False).encode())
        print('Verified',v['counts'],flush=True)
    if args.step in ('all','analyze'):
        results = analyze(phase,arms,json.loads(path.read_bytes()),prefix)
        write(ROOT/(prefix+'-statistics.json'),json.dumps(results,indent=1,allow_nan=False).encode())
        print('Contrasts',len(results['tests']),'wall seconds',time.monotonic()-start)


if __name__=='__main__':
    main()
