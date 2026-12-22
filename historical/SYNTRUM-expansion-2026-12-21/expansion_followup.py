"""Descriptive decomposition of under-recruitment and reuse. No additional tests."""
from expansion_verify import *
from collections import Counter
def inspect(d):
    v=d['values'];out={'seed':d['seed']}
    for k in WIDTHS:
        key=f'adaptive_k{k}_'
        n=int(v[key+'active'])
        out[f'paths{k}']=n;out[f'all{k}']=v[key+'joint'];out[f'less{k}']=int(n<k)
    for name in ['adaptive','error','scheduled','random']:
        hits=[];previous=[];total=0
        for j,rule in enumerate(SEQUENCE):
            tag=f'seq_{name}_t{j+1}'
            n=int(v[f'seq_{name}_k{j+1}_births'])
            new=n-total;total=n
            if rule in SEQUENCE[:j]:previous.append(new)
            elif j>=2:hits.append(new)
        out[name+'_repeat_births']=sum(previous)
        out[name+'_new_births']=sum(hits)
    used=set();returns=0
    for e in d['events']:
        if not e[0].startswith('adaptive_t') or e[23]<0:continue
        path,drop,grow=map(int,e[23:26])
        used.add((path,drop))
        returns+=int((path,grow) in used)
    out['reused']=returns
    return out
if __name__=='__main__':
    lock()
    rows=[inspect(json.loads((ROOT/'final'/f'{i}.json').read_bytes())) for i in FINAL]
    with (ROOT/'exploratory.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for k in WIDTHS:
        print(k,Counter(r[f'paths{k}'] for r in rows))
        for label,fn in [('below',lambda x:x<k),('enough',lambda x:x>=k)]:
            sel=[r[f'all{k}'] for r in rows if fn(r[f'paths{k}'])]
            print(label,sum(sel),len(sel))
    for key in list(rows[0])[16:]:print(key,np.mean([r[key] for r in rows]))
