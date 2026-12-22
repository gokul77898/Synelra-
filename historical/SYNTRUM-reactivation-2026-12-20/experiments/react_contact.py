"""Is response drift more informative than the local write direction for one contact?"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import numpy as np
import argparse,csv,json,time,io,zlib,pickle,resource,sys
from experiments import react_probe as P
from experiments.diagnosis_trial import write
from syntrum.diagnosis import guard

ROOT=Path('experiments/reactivation/contact')

def one(seed,e):
    pre=e['before']
    trial=P.doses(e)[1]
    full=trial.bank.copy()
    i=np.unravel_index(np.abs(full-pre.bank).argmax(),pre.bank.shape)
    original=full[i]
    reduced=full.copy()
    reduced[i]=pre.bank[i]
    trial.bank=reduced
    trial.weight=np.einsum('k,kij->ij',trial.routing,trial.bank)
    trial.bank.flags.writeable=trial.weight.flags.writeable=False
    check=guard(trial)
    prob,kl=P.reactivate(pre,trial.bank)
    delta=e['kl'][1]-kl
    keys=P.rules(e['stage'])
    full_trace=P.unpack(e)[:,1]
    suppressed=np.empty_like(full_trace)
    for j in range(P.BLOCKS):
        w,c,r=P.tape(seed,e['event'],j)
        for pos,rule in enumerate(keys):
            suppressed[pos,j]=P.evaluate(trial,w,c,r,P.RULES[rule])
    assert guard(trial)==check
    def score(y):
        obs=y[...,0]
        f=y[...,1]
        for j,k in enumerate(keys):
            tile=(obs[j]//(3**np.array(P.RULES[k],dtype='u1'))[f[j]&3])%3
            np.testing.assert_array_equal(tile==1,(f[j]&4)>0)
            paid=np.roll(tile==2,1,axis=-1)
            paid[...,::24]=False
            np.testing.assert_array_equal(paid,f[j]>>3)
        return (5*(f>>3).sum(-1,dtype='i4')-((f&4)>0).sum(-1,dtype='i4'))
    totals=score(full_trace)-score(suppressed)
    old=totals[1:].mean()/5; now=totals[0].mean()/5
    # Same sign classifier and seed clustering as the whole-bank diagnostic.
    row=dict(seed=seed,event=e['event'],stage=e['stage'],bank=int(i[0]),sensor=int(i[1]),motor=int(i[2]),
        before=pre.bank[i],after=original,kl_change=delta.mean(),norm_change=original**2-pre.bank[i]**2,
        step_norm=abs(original-pre.bank[i]),kl_before=kl.mean(),kl_after=e['kl'][1].mean(),
        kl_even=delta[::2].mean(),kl_odd=delta[1::2].mean(),current=now,previous=old,
        last_previous=totals[keys.index(P.SEQUENCE[e['stage']-1])].mean()/5,
        distribution_tv=np.abs(prob-e['policy'][1]).sum(1).mean()/2,
        current_divergence=((suppressed[0,...,1]&3)!=(full_trace[0,...,1]&3)).any(-1).mean(),
        previous_divergence=((suppressed[1:,...,1]&3)!=(full_trace[1:,...,1]&3)).any(-1).mean())
    return row,dict(suppressed_xor_full=suppressed^full_trace,guard=check,prob=prob,kl=kl,motor_index=i)

def run(job):
    phase,meta=job
    cpu=time.process_time()
    s=meta['seed']
    packed=(P.ROOT/phase/f'{s}.pklz').read_bytes()
    assert sha256(packed).hexdigest()==meta['sha256']
    d=pickle.loads(zlib.decompress(packed))
    rows,log=zip(*(one(s,e) for e in d['events']))
    blob=zlib.compress(pickle.dumps(log,protocol=5),2)
    write(ROOT/phase/f'{s}.pklz',blob)
    cost=dict(seed=s,sha256=sha256(blob).hexdigest(),cpu=time.process_time()-cpu,
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024))
    return rows,cost

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=P.SEEDS)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    metadata=json.loads((P.ROOT/args.phase/'summary.json').read_bytes())
    assert metadata['seeds']==list(P.SEEDS[args.phase])
    base=ROOT/args.phase
    base.mkdir(exist_ok=False,parents=True)
    stats=[]; rows=[]
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for records,cost in pool.map(run,[(args.phase,q) for q in metadata['archives']]):
            rows.extend(records);stats.append(cost)
    f=io.StringIO()
    writer=csv.DictWriter(f,list(rows[0]))
    writer.writeheader();writer.writerows(rows)
    write(base/'events.csv',f.getvalue().encode())
    out=P.analysis(rows)
    out.update(archives=stats,seconds=time.monotonic()-start,
               frozen_decisions=metadata['frozen_decisions']//2)
    write(base/'summary.json',json.dumps(out,allow_nan=False,indent=1).encode())
    print(len(rows),out['passed'],out['seconds'])
