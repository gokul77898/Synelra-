"""Additional read-only diagnostic archive checks after a completed experiment."""
import argparse,json,io,csv,zlib,pickle
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from experiments import react_probe as P,react_contact as C
from experiments.react_trial import ROOT,GROUP,HELD,layouts,fingerprint
from experiments.diagnosis_trial import write

def load(root,phase,meta):
    raw=(root/phase/f"{meta['seed']}.pklz").read_bytes()
    assert sha256(raw).hexdigest()==meta['sha256']
    return pickle.loads(zlib.decompress(raw))

def verify_single(job):
    phase,p,c=job
    seed=p['seed']
    assert seed==c['seed']
    data=load(P.ROOT,phase,p)
    edits=load(C.ROOT,phase,c)
    out,train,held,n=P.verify_case(seed,data)
    other=[]
    for e,z in zip(data['events'],edits,strict=True):
        tr=P.unpack(e)[:,1]
        sup=tr^z['suppressed_xor_full']
        ix=z['motor_index']
        b=P.doses(e)[1]
        bank=b.bank.copy()
        assert np.unravel_index(np.abs(bank-e['before'].bank).argmax(),bank.shape)==ix
        bank[ix]=e['before'].bank[ix]
        b.bank=bank
        assert P.guard(b)==z['guard']
        prob,kl=P.reactivate(e['before'],bank)
        np.testing.assert_array_equal(prob,z['prob'])
        np.testing.assert_array_equal(kl,z['kl'])
        y=[]
        for tape in (tr,sup):
            raw=tape[...,1]
            paid=(raw>>3).astype('i2')
            wall=((raw>>2)&1).astype('i2')
            y.append((5*paid-wall).sum(-1))
        diff=y[0]-y[1]
        other.append((diff[0].mean()/5,diff[1:].mean()/5,(e['kl'][1]-kl).mean()))
        if seed%25==0:
            row,replay=C.one(seed,e)
            np.testing.assert_array_equal(z['suppressed_xor_full'],replay['suppressed_xor_full'])
    return other,held,train,[fingerprint(w) for w in layouts(seed,GROUP,HELD)]

def verify(phase):
    s=[json.loads((r/phase/'summary.json').read_bytes()) for r in [P.ROOT,C.ROOT]]
    results=[];held=set();train=set();main=set()
    with ProcessPoolExecutor(max_workers=3) as pool:
        for rows,hs,ts,ms in pool.map(verify_single,[(phase,a,b) for a,b in zip(s[0]['archives'],s[1]['archives'],strict=True)]):
            results.extend(rows);held.update(hs);train.update(ts);main.update(ms)
    with (C.ROOT/phase/'events.csv').open() as f:
        rows=list(csv.DictReader(f))
    written=[[float(row[k]) for k in ('current','previous','kl_change')] for row in rows]
    np.testing.assert_array_equal(results,written)
    assert len(rows)==len(P.SEEDS[phase])*10 and not(held&train) and not(main&train)
    result=dict(contact_scores=len(rows),diagnostic_layouts=len(held),main_layouts=len(main),
                held_overlap=len(held&main),training_overlap=len((held|main)&train),passed=True)
    dest=ROOT/(phase+'-integrity.json')
    return result,dest

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=P.SEEDS)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    result,dest=verify(args.phase)
    if args.check:
        assert result==json.loads(dest.read_bytes())
    else:
        write(dest,json.dumps(result,indent=1).encode())
    print(result)
