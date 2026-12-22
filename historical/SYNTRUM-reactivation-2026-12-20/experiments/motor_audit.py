"""Post-training synapse examiner. No intervention or diagnostic reaches the learner."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse
import json
import pickle
import resource
import sys
import time
import zlib
import numpy as np

from experiments.diagnosis_trial import EVENT, fingerprint, layouts, probe, scores, write
from experiments.diagnosis_verify import verify_guard, verify_race, verify_worlds
from experiments.diagnosis_world import RULES, SEQUENCE, world
from syntrum.diagnosis import frozen
from syntrum.retrieval import Retrieval

GROUP = 8300
EPISODES = 2
CELLS = {'1A': (0, 1, 0), '2B': (1, 2, 1), '4A': (2, 4, 0)}
ARMS = ('prior', 'lesion', 'lesion_random', 'later', 'damage', 'damage_random',
        'opposite_bank', 'shared', 'shared_random', 'drop_weak', 'drop_cross',
        'remove_writes', 'remove_control')
CONTRASTS = (('prior','lesion'), ('lesion_random','lesion'), ('damage','later'),
             ('damage','damage_random'), ('damage','opposite_bank'), ('shared','later'),
             ('shared','shared_random'), ('drop_weak','later'), ('drop_cross','later'),
             ('remove_writes','later'), ('remove_writes','remove_control'))


def record(seed):
    """Actual unmodified training calls. Arrays index time, pathway, occupied edge."""
    b = Retrieval(seed, 2)
    mask = b.contacts.copy()
    start = b.bank[:,mask].copy()
    logs, parents = [], []
    for stage, k in enumerate(SEQUENCE):
        size = (24 if stage == 0 else 16)*24
        events = np.empty(size, dtype=EVENT)
        weight = np.empty((size,2,30))
        tag = np.empty_like(weight)
        base = np.empty((size,30))
        prob = np.empty((size,4))
        for ep in range(size//24):
            w = world(seed, stage, ep, False)
            b.reset_episode()
            if b.bank_tag.any():
                raise ValueError('Eligibility crossed episode')
            for t in range(24):
                i = 24*ep+t
                x, pos = w.obs(), w.pos
                a = b.fire(x)
                move = RULES[k][a]
                nxt, r, _ = w.step(move)
                events[i] = (x, pos, a, move, nxt, r, b.pre, b.routing, b.motor_potential,
                             b.latencies, b.predicted_reward, b.probabilities)
                prob[i] = b.probabilities
                base[i] = b.trace[mask]
                b.reinforce(r)
                weight[i] = b.bank[:,mask]
                tag[i] = b.bank_tag[:,mask]
        if not np.array_equal(mask,b.contacts):
            raise ValueError('Topology changed')
        logs.append(dict(events=events, weight=weight, tag=tag, score=base, prob=prob))
        parents.append(deepcopy(b))
    return dict(seed=seed, edges=np.argwhere(mask), start=start, logs=logs, parents=parents)


def decompose(d):
    """Exact tag attribution and single-coefficient deletion on experienced actions."""
    src, dst = d['edges'].T
    prev = d['start']
    z = []
    for stage, raw in enumerate(d['logs']):
        e, w, h = raw['events'], raw['weight'], raw['tag']
        before = np.concatenate((prev[None],w[:-1]))
        route = e['route']
        chosen = e['action'][:,None] == dst
        pre = np.rint(e['pre'].astype(float)*3)/3
        prob = raw['prob'][:,dst]
        x = pre[:,src]
        score = x*(chosen-prob)
        np.testing.assert_array_equal(raw['score'],score)
        local = route[:,:,None]*score[:,None,:]
        # Partition the accumulated tag by which bank dominated AT SOURCE.
        # Pathway-specific tags are never copied between banks by Retrieval.
        winner = route.argmax(1)
        parts = np.zeros((2,2,30))
        cross = np.empty_like(h)
        for t,k in enumerate(winner):
            if t%24 == 0:
                parts.fill(0)
            parts *= .6
            parts[k] += local[t]
            cross[t] = parts[1-k]
        lag = np.roll(h,1,axis=0)
        lag[::24] = 0
        np.testing.assert_array_equal(.6*lag+local,h)
        eta = .38*(e['reward']-e['prediction'])[:,None,None]
        np.testing.assert_array_equal(np.clip(before+eta*h,-5,5),w)
        np.testing.assert_array_equal(w[-1],d['parents'][stage].bank[:,d['parents'][stage].contacts])
        # Reward on t+1 credits food on t. Last steps cannot receive this payment.
        success = np.roll(e['reward']>0,-1)
        success[23::24] = False
        v = before*route[:,:,None]*x[:,None,:]
        deleted = v*chosen[:,None,:] + np.log1p(prob[:,None,:]*np.expm1(-v))
        denom = max(1,int(success.sum()))
        support = deleted[success].sum(axis=0)/denom
        g = local[success].sum(axis=0)/denom
        z.append(dict(change=w-before, weak=route<=.1, cross=eta*cross, q=eta*h,
                      support=support, g=g, success=success, used=(local!=0).any(axis=0),
                      win=winner, exposure=np.abs(local).sum(axis=0)))
        prev = w[-1]
    return z


def select(value,used,rng):
    """At most five positive scores, same count in each bank in controls."""
    eligible = used & (value>0)
    n = min(5,int(eligible.sum()))
    target = np.zeros_like(eligible)
    target.flat[np.argsort(-np.where(eligible,value,-np.inf).ravel(),kind='stable')[:n]] = True
    control = np.zeros_like(target)
    for k in range(2):
        indices = np.flatnonzero(used[k])
        control[k,rng.choice(indices,int(target[k].sum()),replace=False)] = True
    return target,control


def destructive_writes(score, writes, rng):
    """One percent of nonzero applied writes. Match random controls within
    pathway and empirical decile of absolute applied change (overlap allowed).
    """
    proj = -writes*score
    n = min(int((proj>0).sum()),int(np.count_nonzero(writes)//100))
    sel = np.zeros_like(writes,dtype=bool)
    sel.flat[np.argsort(-proj.ravel(),kind='stable')[:n]] = True
    ctrl = np.zeros_like(sel)
    for k in range(2):
        x = np.abs(writes[:,k]).ravel()
        nonzero = np.flatnonzero(x>0)
        ranked = nonzero[np.argsort(x[nonzero],kind='stable')]
        for block in np.array_split(ranked,10):
            count = int(sel[:,k].ravel()[block].sum())
            if count:
                ctrl[:,k].flat[rng.choice(block,count,replace=False)] = True
    if sel.sum()!=ctrl.sum():
        raise ValueError('Write count mismatch')
    return sel,ctrl


def matrices(d,z,name):
    first,last,_ = CELLS[name]
    old = d['logs'][first]['weight'][-1]
    new = d['logs'][last]['weight'][-1]
    o = z[first]
    intervening = z[first+1:last+1]
    rng = np.random.default_rng([d['seed'],GROUP,last,64])
    used = o['used'] & np.any([v['used'] for v in intervening],axis=0)
    # Negative projected movement on old success likelihood across the conflict.
    damage = -o['g']*(new-old)
    # Co-use of exactly the same physical bank and contact by successful actions.
    # Opposing signs mean the action likelihood gradients disagree.
    shared = np.mean([np.maximum(0.,-o['g']*v['g']) for v in intervening],axis=0)
    lm,lr = select(o['support'],o['used'],rng)
    dm,dr = select(damage,used,rng)
    sm,sr = select(shared,used,rng)
    # Replay motor increments on the original action/reward tape with selected
    # components absent. Keep clipping sequential, not a linear end-point proxy.
    actual = np.concatenate([v['change'] for v in intervening])
    events,control = destructive_writes(o['g'],actual,rng)
    replay = np.stack([old]*5)
    offset = 0
    for v in intervening:
        at = slice(offset,offset+len(v['q']))
        increments = np.stack([v['q'],v['q']*(~v['weak'])[:,:,None],v['q']-v['cross'],
                               v['q']*(~events[at]), v['q']*(~control[at])],axis=1)
        offset = at.stop
        for delta in increments:
            replay += delta
            np.clip(replay,-5,5,out=replay)
    np.testing.assert_array_equal(replay[0],new)
    mats = dict(prior=old,lesion=np.where(lm,0.,old),lesion_random=np.where(lr,0.,old),
                later=new,damage=np.where(dm,old,new),damage_random=np.where(dr,old,new),
                opposite_bank=np.where(dm[::-1],old,new),shared=np.where(sm,old,new),
                shared_random=np.where(sr,old,new),drop_weak=replay[1],drop_cross=replay[2],
                remove_writes=replay[3],remove_control=replay[4])
    selection = dict(lesion=lm,lesion_random=lr,damage=dm,damage_random=dr,shared=sm,
                     shared_random=sr,damage_score=damage,shared_score=shared,
                     event_index=np.argwhere(events),control_index=np.argwhere(control))
    return mats,selection


def apply(d,name,arm,weight):
    i,j,_ = CELLS[name]
    b = deepcopy(d['parents'][i if arm in ARMS[:3] else j])
    b.bank[:,b.contacts] = weight
    return b


def collect(seed):
    d = record(seed)
    z = decompose(d)
    held = layouts(seed,GROUP,EPISODES)
    d['layouts'] = [fingerprint(w) for w in held]
    d['success_stats'] = [{k:v[k] for k in ('success','support','g','exposure')} for v in z]
    d['cells'] = {}
    for name,(_,_,rule) in CELLS.items():
        mats,selection = matrices(d,z,name)
        tests = {arm:probe(seed,apply(d,name,arm,w),held,GROUP,rule,'auto',False) for arm,w in mats.items()}
        d['cells'][name] = dict(selection=selection,tests=tests)
    return d


def describe(d,z):
    total = sum(abs(v['change']).sum() for v in z)
    weak = sum(abs(v['change'])[v['weak']].sum() for v in z)
    cross = sum(abs(v['cross']).sum() for v in z)
    gross = sum(abs(v['q']).sum() for v in z)
    weak_events = sum(v['weak'].sum() for v in z)
    n = sum(len(v['q']) for v in z)
    switches = np.concatenate([(v['win'].reshape(-1,24)[:,1:] !=
                                v['win'].reshape(-1,24)[:,:-1]).ravel() for v in z])
    m = dict(weak_write_share=weak/total, cross_gross_share=cross/gross,
             weak_bank_fraction=weak_events/(2*n),switch_rate=switches.mean(),
             weak_nonzero_fraction=sum((np.abs(v['change']).sum(2)[v['weak']]>0).sum()
                                       for v in z)/max(1,weak_events),
             weak_cross_gross=sum(abs(v['cross'])[v['weak']].sum() for v in z)/gross,
             paid_actions=sum(v['success'].sum() for v in z),
             positive_support=np.mean([(v['support']>0).sum() for v in z]))
    for name,(i,j,_) in CELLS.items():
        s = d['cells'][name]['selection']
        step = np.concatenate([-z[i]['g']*v['change'] for v in z[i+1:j+1]])
        m[name+'.damaging_positive_mass'] = float(np.maximum(0., step).sum())
        m[name+'.damaging_net'] = float(step.sum())
        m[name+'.projected_damage_fraction'] = float((step.sum((1,2))>0).mean())
        m[name+'.opposed_success_count'] = int((s['shared_score']>0).sum())
        m[name+'.n_events'] = len(s['event_index'])
        for key in ('lesion','damage','shared'):
            m[name+'.n_'+key] = int(s[key].sum())
        for arm in ARMS:
            m[name+'.'+arm] = scores(d['cells'][name]['tests'][arm]).mean()
    for arm in ARMS:
        m[arm] = np.mean([m[name+'.'+arm] for name in CELLS])
    return {k:float(v) for k,v in m.items()}


def run_audit(seed,root):
    start,wall = time.process_time(),time.monotonic()
    p = Path(root)/str(seed)
    p.parent.mkdir(parents=True,exist_ok=True)
    d = collect(seed)
    elapsed_train_probe = time.process_time()-start
    payload = zlib.compress(pickle.dumps(d,protocol=5),2)
    write(p.with_suffix('.pklz'),payload)
    m = describe(d,decompose(d))
    result = dict(seed=seed,metrics=m,sha256=sha256(payload).hexdigest(),size=len(payload),
                  run_cpu=elapsed_train_probe,cpu=time.process_time()-start,wall=time.monotonic()-wall,
                  rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    write(p.with_suffix('.json'),json.dumps(result,allow_nan=False,indent=1).encode())
    print('audit',seed,round(result['cpu'],3),result['size'],flush=True)
    return result


def verify_one(seed, root):
    p = Path(root)/str(seed)
    payload = p.with_suffix('.pklz').read_bytes()
    m = json.loads(p.with_suffix('.json').read_text())
    if m['seed']!=seed or sha256(payload).hexdigest()!=m['sha256']:
        raise ValueError('File mismatch')
    d = pickle.loads(zlib.decompress(payload))
    if d['seed']!=seed:
        raise ValueError('Wrong training seed')
    z = decompose(d)
    if m['metrics']!=describe(d,z):
        raise ValueError('Metrics mismatch')
    for i,v in enumerate(z):
        for k,a in d['success_stats'][i].items():
            np.testing.assert_array_equal(a,v[k])
        e = d['logs'][i]['events'].reshape(-1,24)
        verify_worlds(e,[world(seed,i,j,False) for j in range(len(e))],SEQUENCE[i])
    held = layouts(seed,GROUP,EPISODES)
    if d['layouts']!=[fingerprint(w) for w in held]:
        raise ValueError('Layout mismatch')
    clocks = np.stack([np.random.default_rng([seed,GROUP,i,26]).standard_exponential((24,4))
                       for i in range(EPISODES)])
    checks = 0
    rows = []
    for name,(i,j,k) in CELLS.items():
        mats,sel = matrices(d,z,name)
        cell = d['cells'][name]
        for key,a in sel.items():
            np.testing.assert_array_equal(a,cell['selection'][key])
        for arm in ARMS:
            q = cell['tests'][arm]
            b = frozen(apply(d,name,arm,mats[arm]),'auto',[seed,GROUP,25])
            verify_guard(q,b,25*EPISODES)
            verify_worlds(q['log'],held,k)
            verify_race(q['log'],b,clocks)
            checks += q['checks']
        for bank in range(2):
            for edge,(a,b) in enumerate(d['edges']):
                idx = bank,edge
                rows.append((seed,name,bank,int(a),int(b),z[i]['support'][idx],z[i]['g'][idx],
                             mats['prior'][idx],mats['later'][idx],sel['damage_score'][idx],
                             sel['shared_score'][idx],*(int(sel[t][idx]) for t in ('lesion','damage','shared'))))
    return m,checks,d['layouts'],rows


def analyze(root,seeds):
    import csv
    import io
    start = time.process_time()
    table = io.StringIO()
    csv_out = csv.writer(table)
    csv_out.writerow(('seed','cell','bank','sensor','motor','support','slope','prior','later',
                      'damage_score','shared_score','lesion','restore_damage','restore_shared'))
    data, layouts_seen, checks = [], set(), 0
    for s in seeds:
        rec,count,ids,rows = verify_one(s,root)
        checks += count
        layouts_seen.update(ids)
        csv_out.writerows(rows)
        data.append(rec)
    n = len(data)
    rng = np.random.default_rng(1628300)
    boot = rng.multinomial(n,np.ones(n)/n,size=20000)/n
    signs = 2.*rng.integers(2,size=(50000,n),dtype='i1')-1.
    keys = list(data[0]['metrics'])
    x = np.array([[r['metrics'][k] for k in keys] for r in data])
    def summarize(x,names):
        lo,hi = np.quantile(boot@x,[.025,.975],axis=0)
        return {k:dict(mean=float(m),lo=float(l),hi=float(h),sd=float(s)) for k,m,l,h,s in
                zip(names,x.mean(0),lo,hi,x.std(0,ddof=1))}
    summary = summarize(x,keys)
    names = [a+' minus '+b for a,b in CONTRASTS]
    y = np.stack([x[:,keys.index(a)]-x[:,keys.index(b)] for a,b in CONTRASTS],axis=1)
    contrasts = summarize(y,names)
    p = ((np.abs(signs@y)>=np.abs(y.sum(0))-1.e-10).sum(0)+1)/50001
    worst = 0.
    for rank,i in enumerate(np.argsort(p)):
        worst = min(1.,max(worst,(len(names)-rank)*p[i]))
        r = contrasts[names[i]]
        r.update(p=float(p[i]),holm=float(worst),dz=r['mean']/r['sd'] if r['sd'] else None)
    out = dict(n=n,seed_min=min(seeds),seed_max=max(seeds),summary=summary,contrasts=contrasts,
               checks=checks,verified_branches=n*len(CELLS)*len(ARMS),unique_layouts=len(layouts_seen),
               training_steps=n*2496,frozen_steps=n*len(CELLS)*len(ARMS)*EPISODES*24,
               cpu=sum(r['cpu'] for r in data),peak_worker_rss_mib=max(r['rss'] for r in data),
               archive_bytes=sum(r['size'] for r in data),analysis_cpu=time.process_time()-start,
               files={r['seed']:r['sha256'] for r in data})
    write(root/'contacts.csv',table.getvalue().encode())
    write(root/'summary.json',json.dumps(out,allow_nan=False,indent=1).encode())
    print('verified',n,'seeds',checks,'checks')
    for k,r in contrasts.items():
        print(k,*(round(r[t],5) for t in ('mean','lo','hi','holm')))
    return out


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode',choices=('run','analyze'))
    p.add_argument('root',type=Path)
    p.add_argument('--workers',type=int,default=3)
    p.add_argument('--dev',action='store_true')
    args = p.parse_args()
    seeds = range(161000,161004) if args.dev else range(162000,162100)
    if args.mode=='run':
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(run_audit,seeds,[args.root]*len(seeds)))
    else:
        analyze(args.root,seeds)
