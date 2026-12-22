"""Exploratory matched interventions on archived expansion checkpoints."""
import csv, os
from expansion_verify import read
from experiments.expansion import *
OUT=Path('experiments/reuse_data')
OLD=Path(os.getenv('EXPANSION_ARCHIVE','../SYNTRUM-expansion-2026-12-21'))/ROOT
def inspect(seed):
    raw,d=read(OLD/'final'/str(seed))
    ss=streams(seed)
    assert np.array_equal(raw['test'],ss[1])
    rows=[]
    for k in (4,6,8):
        parent=raw[f'adaptive_t{k}_state']
        for j,r in enumerate(raw['perms'][:k]):
            first=raw[f'adaptive_t{j+1}_state']
            def trial(s,arm='adaptive',offset=24):
                return score(run(s.copy(),arm,ss,r,offset,24)[0]).mean()
            def forced(s,b,offset):
                # Copy the bank across all outputs, preserving regulator & sensory inference.
                m=s.copy()
                for start in (MOTOR,MASK):
                    w=m[start:start+384].reshape(8,48); w[:int(m[0])]=w[b].copy()
                return trial(m,offset=offset)
            chosen=np.argmax([forced(parent,b,48) for b in range(int(parent[0]))])
            earlier=np.argmax([forced(first,b,48) for b in range(int(first[0]))])
            restored=parent.copy()
            for start in (MOTOR,MASK):
                end=start+48*int(first[0]);restored[start:end]=first[start:end]
            rows.append(dict(seed=seed,k=k,j=j,auto=trial(parent),first=trial(first),
              diagnostic=forced(parent,chosen,24),pastbank=forced(parent,earlier,24),
              restored=trial(restored),restored_bank=forced(restored,earlier,24),
              noswap=trial(raw[f'noswap_t{k}_state'],'noswap'),
              protected=trial(raw[f'protected8_t{k}_state'],'protected8'),
              error=trial(raw[f'error_t{k}_state'],'error')))
    return rows
if __name__=='__main__':
    lock();build();OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as p: rows=sum(p.map(inspect,FINAL),[])
    with (OUT/'history.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    for k in (4,6,8):
        group=[r for r in rows if r['k']==k]
        for name in list(rows[0])[3:]:
            print(k,name,round(np.mean([r[name] for r in group]),4),sum(r[name]>0 for r in group),sum(r[name]>0 and r['auto']<=0 for r in group))
