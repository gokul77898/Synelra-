"""Supplementary same-sign nearest-size event controls from immutable past tapes."""
from bisect import bisect_left
from collections import defaultdict, deque
from hashlib import sha256
import json
import pickle
import zlib
import time
import resource
import sys
import numpy as np
from experiments.motor_audit import GROUP, CELLS, EPISODES, decompose, apply, layouts, probe, scores
from experiments.diagnosis_verify import verify_guard, verify_worlds, verify_race
from experiments.motor_trial import ROOT, FINAL, write
from syntrum.diagnosis import frozen


def match(writes, indices):
    target = np.zeros(writes.shape,dtype=bool)
    target[tuple(indices.T)] = True
    paired = np.zeros_like(target)
    difference = []
    for k in range(2):
        values = writes[:,k].ravel()
        ids = target[:,k].ravel()
        for s in (1,-1):
            available = defaultdict(deque)
            size = s*values
            for i in np.flatnonzero((size>0)&~ids):
                available[size[i]].append(i)
            keys = sorted(available)
            requested = np.flatnonzero((size>0)&ids)
            for i in requested[np.argsort(-size[requested],kind='stable')]:
                loc = bisect_left(keys,size[i])
                candidates = keys[max(0,loc-1):loc+1]
                mag = min(candidates,key=lambda v:(abs(size[i]-v),available[v][0]))
                j = available[mag].popleft()
                if not available[mag]:
                    keys.remove(mag)
                paired[:,k].flat[j] = True
                difference.append(abs(size[i]-size[j]))
    if (target & paired).any() or paired.sum()!=target.sum():
        raise ValueError('Duplicate or wrong count')
    return paired,np.mean(np.abs(writes[target])),np.mean(np.abs(writes[paired])),np.mean(difference)


def one(seed, digests):
    buf = (ROOT/'audit'/f'{seed}.pklz').read_bytes()
    if sha256(buf).hexdigest()!=digests[str(seed)]:
        raise ValueError(seed)
    d = pickle.loads(zlib.decompress(buf))
    z = decompose(d)
    held = layouts(seed,GROUP,EPISODES)
    clocks = np.stack([np.random.default_rng([seed,GROUP,i,26]).standard_exponential((24,4))
                       for i in range(EPISODES)])
    raw = {}
    rows = []
    for name,(i,j,rule) in CELLS.items():
        cell = d['cells'][name]
        w = np.concatenate([r['change'] for r in z[i+1:j+1]])
        remove,st,sc,err = match(w,cell['selection']['event_index'])
        mat = d['logs'][i]['weight'][-1].copy()
        for change in np.concatenate([r['q'] for r in z[i+1:j+1]])*(~remove):
            np.clip(mat+change,-5,5,out=mat)
        b = apply(d,name,'later',mat)
        q = probe(seed,b,held,GROUP,rule,'auto',False)
        verify_guard(q,frozen(b,'auto',[seed,GROUP,25]),25*EPISODES)
        verify_worlds(q['log'],held,rule)
        verify_race(q['log'],frozen(b,'auto',[seed,GROUP,25]),clocks)
        raw[name] = dict(index=np.argwhere(remove),probe=q,bank=mat)
        ref = scores(cell['tests']['remove_writes']).mean()
        control = scores(q).mean()
        rows.append((st,sc,err,ref,control,ref-control))
    return raw,np.mean(rows,axis=0)


if __name__=='__main__':
    start = time.process_time()
    digests = json.loads((ROOT/'audit'/'summary.json').read_text())['files']
    raw = {}
    results = []
    for s in FINAL:
        raw[s],row = one(s,digests)
        results.append(row)
    values = np.stack(results)
    boot = np.random.default_rng(1628402).multinomial(100,np.ones(100)/100,size=20000)/100
    lo,hi = np.quantile(boot@values,[.025,.975],axis=0)
    keys = ['target_size','matched_size','size_mismatch','target_return','matched_return','difference']
    summary = {k:dict(mean=float(m),lo=float(l),hi=float(u)) for k,m,l,u in zip(keys,values.mean(0),lo,hi)}
    payload = zlib.compress(pickle.dumps(raw,protocol=5),2)
    write(ROOT/'matched.pklz',payload)
    cost = dict(cpu=time.process_time()-start,peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/
                (1048576 if sys.platform=='darwin' else 1024))
    write(ROOT/'matched.json',json.dumps(dict(summary=summary,keys=keys,rows=values.tolist(),cost=cost,
          sha256=sha256(payload).hexdigest()),allow_nan=False,indent=1).encode())
    print(summary,cost)
