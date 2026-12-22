"""Descriptive study diagnostics and cross-file consistency checks."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import pickle
import zlib
import numpy as np
from experiments.motor_trial import ROOT, ARMS, FINAL, RETURNS, write
from experiments.motor_audit import CELLS, decompose
from syntrum.diagnosis import guard


def read(p):
    data = p.with_suffix('.pklz').read_bytes()
    r = json.loads(p.with_suffix('.json').read_bytes())
    if r['sha256']!=sha256(data).hexdigest():
        raise ValueError(p)
    return pickle.loads(zlib.decompress(data)),r


def behavior(d,r):
    bank = d['parents'][-1]
    weights = np.abs(bank.bank[:,bank.contacts])
    mx = np.concatenate([log['motor_p'].max(-1).ravel() for log in d['training']])
    log = np.concatenate([d['probes'][i,k,'auto']['log'] for i,k in RETURNS])
    tiles = np.take_along_axis(log['obs'],log['move'][...,None],2)[...,0]
    gap = [r[f'{i}{"ABC"[k]}.gap'] for i,k in RETURNS]
    paid = (tiles[:,:-1]==2).sum(1).mean()
    walls = (tiles==1).sum(1).mean()
    np.testing.assert_allclose(paid-.72-.2*walls,r['return'],atol=1.e-12)
    return dict(mean_abs_weight=weights.mean(), saturation=(weights==5).mean(),max_probability=mx.mean(),
                clipped_loss=np.maximum(0.,gap).mean(),positive=float(r['return']>1.e-10),paid=paid,walls=walls)


def crosscheck(earlier, baseline, table):
    n = 0
    for t,parent in enumerate(baseline['parents']):
        raw = earlier['logs'][t]
        np.testing.assert_array_equal(raw['events'],baseline['training'][t].ravel())
        if guard(parent)!=guard(earlier['parents'][t]):
            raise ValueError('checkpoint disagreement')
        np.testing.assert_array_equal(parent.routing,earlier['parents'][t].routing)
        n += len(raw['events'])
    z = decompose(earlier)
    for cell,(first,last,_) in CELLS.items():
        selection = earlier['cells'][cell]['selection']
        for group in ('event_index','control_index'):
            for idx,bank,edge in selection[group]:
                t = first+1
                j = int(idx)
                while j>=len(z[t]['change']):
                    j -= len(z[t]['change'])
                    t += 1
                if t>last:
                    raise IndexError(t)
                src,dst = earlier['edges'][edge]
                event = earlier['logs'][t]['events'][j]
                change = z[t]['change'][j,bank,edge]
                table.writerow((earlier['seed'],cell,group,t,j//24,j%24,bank,src,dst,event['route'][bank],
                                event['reward']-event['prediction'],change,-z[first]['g'][bank,edge]*change))
    return n


def main():
    event_rows = io.StringIO()
    events = csv.writer(event_rows)
    events.writerow('seed cell group stage episode decision path sensory motor route rpe delta_weight projected_damage'.split())
    training_steps = 0
    audit_layouts, trial_layouts = set(),set()
    by_arm = {arm:[] for arm in ARMS}
    for seed in FINAL:
        audit,_ = read(ROOT/'audit'/str(seed))
        audit_layouts.update(audit['layouts'])
        for arm in ARMS:
            d,m = read(ROOT/'final'/arm/str(seed))
            trial_layouts.update(d['signatures'])
            by_arm[arm].append(behavior(d,m))
            if arm=='baseline':
                training_steps += crosscheck(audit,d,events)
    data = {a:{k:float(np.mean([r[k] for r in values])) for k in values[0]} for a,values in by_arm.items()}
    write(ROOT/'events.csv',event_rows.getvalue().encode())
    write(ROOT/'supplement.json',json.dumps(dict(arms=data,training_steps_matched=training_steps,
          shared_layouts=len(trial_layouts&audit_layouts),n_trial_layouts=len(trial_layouts),
          n_audit_layouts=len(audit_layouts)),indent=2,allow_nan=False).encode())


if __name__=='__main__':
    main()
