"""Offline causal readout of one realized write at a time on matched prior neural histories."""
from hashlib import sha256
import json
import pickle
import zlib
import numpy as np
from experiments.motor_audit import CELLS, decompose, matrices
from experiments.motor_trial import ROOT, FINAL, RULES, write


def softmax(logits):
    y = np.exp(logits)
    return y / y.sum(-1,keepdims=True)


def readout(log, bank):
    pre = np.rint(3*log['pre'].astype(float))/3
    return softmax(np.einsum('ti,tk,kij->tj', pre, log['route'],bank))


def event_effects(d, cell, z):
    first, last, rule = CELLS[cell]
    c = d['cells'][cell]
    # Reconstruct the earlier held race from raw firing, routing and frozen banks.
    prior = d['parents'][first]
    log = c['tests']['prior']['log'].ravel()
    probs = readout(log, prior.bank)
    np.testing.assert_allclose(probs,log['motor_p'],atol=2.e-7)
    x = np.rint(log['pre'].astype(float)*3)/3
    tiles = log['obs'][:,list(RULES[rule])]
    food = (tiles==2) & ((np.arange(len(log))%24)!=23)[:,None]
    walls = tiles==1
    delta = np.concatenate([v['change'] for v in z[first+1:last+1]])
    result = {}
    for group,field in [('target','event_index'),('control','control_index')]:
        t,k,e = c['selection'][field].T
        if not len(t):
            raise ValueError('No individual edits')
        i,j = d['edges'][e].T
        dw = delta[t,k,e]
        base = prior.bank[k,i,j]
        shift = (np.clip(base+dw,-5.,5.)-base)*x[:,i]*log['route'][:,k]
        inc = probs[:,j]*np.expm1(shift)
        # For any event mask m over actions, (E[m]+inc*m_j)/(1+inc) is
        # the probability of that event with only the j-th logit changed.
        for label,m in [('wall',walls),('food',food)]:
            before = (probs*m).sum(1,keepdims=True)
            change = (inc*(m[:,j]-before)/(1.+inc)).mean(0)
            result[group+'.'+label] = float(change.mean())
            result[group+'.'+label+'_up'] = float((change>1.e-12).mean())
        result[group+'.abs_change'] = float(np.abs(dw).mean())
    return result


def branch_effects(d,cell,z):
    first,_,_ = CELLS[cell]
    old = d['parents'][first]
    train = d['logs'][first]['events'][z[first]['success']]
    def success_log(bank):
        if len(train)==0:
            return 0.
        return float(np.log(readout(train,bank)[np.arange(len(train)),train['action']]).mean())
    before = success_log(old.bank)
    mats,_ = matrices(d,z,cell)
    result = {}
    for arm in ('later','damage','drop_weak','drop_cross','remove_writes','remove_control'):
        bank = old.bank.copy()
        bank[:,old.contacts] = mats[arm]
        log = d['cells'][cell]['tests'][arm]['log']
        dest = np.take_along_axis(log['obs'],log['move'][...,None],axis=2)[...,0]
        repeated = (dest[:,:-1]==1)&(log['action'][:,1:]==log['action'][:,:-1])
        stats = dict(weight_drift=np.linalg.norm(bank-old.bank),
                     log_gain=success_log(bank)-before,peak=log['motor_p'].max(-1).mean(),
                     paid=(dest[:,:-1]==2).sum(1).mean(),walls=(dest==1).sum(1).mean(),
                     repeats=repeated.sum(1).mean())
        result.update({arm+'.'+key:float(val) for key,val in stats.items()})
    return result


def main():
    audit = json.loads((ROOT/'audit'/'summary.json').read_text())
    rows = []
    for seed in FINAL:
        payload = (ROOT/'audit'/f'{seed}.pklz').read_bytes()
        if sha256(payload).hexdigest()!=audit['files'][str(seed)]:
            raise ValueError(seed)
        d = pickle.loads(zlib.decompress(payload))
        z = decompose(d)
        cells = [{**event_effects(d,cell,z),**branch_effects(d,cell,z)} for cell in CELLS]
        rows.append({key:float(np.mean([v[key] for v in cells])) for key in cells[0]})
    x = np.array([list(r.values()) for r in rows])
    w = np.random.default_rng(1628401).multinomial(100,np.ones(100)/100,20000)/100
    lo,hi = np.quantile(w@x,[.025,.975],axis=0)
    summary = {k:dict(mean=float(m),lo=float(l),hi=float(u))
               for k,m,l,u in zip(rows[0],x.mean(0),lo,hi)}
    write(ROOT/'write-diagnostic.json',json.dumps(dict(summary=summary,rows=dict(zip(FINAL,rows))),
          indent=1,allow_nan=False).encode())
    for k,v in summary.items():
        print(k,*(f'{n:.7f}' for n in v.values()))


if __name__=='__main__':
    main()
