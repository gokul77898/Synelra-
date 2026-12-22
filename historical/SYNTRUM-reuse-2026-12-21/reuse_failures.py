"""Descriptive frozen lesions. Cycle donors in seed order, never select them by outcome."""
from reuse_verify import *
def examine(seed):
    a,d=read(seed,'final')
    donor=FINAL[(seed-FINAL.start+1)%len(FINAL)]
    p=OUT/'final'/f'{donor}.zst'
    assert digest(p)==json.loads(p.with_suffix('.json').read_bytes())['sha']
    with np.load(io.BytesIO(zstd.decompress(p.read_bytes())),allow_pickle=False) as data:
        other=data['reuse_t24_state']
    ss=replay(a,seed)
    v=d['values'];r=dict(seed=seed,donor=donor,joint=v['reuse_24_joint'],alignment=v['reuse_24_alignment'])
    s=a['reuse_t24_state']
    raw={}
    for i in range(6):r[f'coefficient{i}']=s[112+i]
    for name,start,end in [('original',112,112),('predictor',112,115),('policy',115,118),('both',112,118)]:
        base=s.copy();base[start:end]=other[start:end];neutral(base)
        logs=np.stack([play(base.copy(),'reuse',ss,m,48,24)[0] for m in a['perms']])
        raw[name]=logs
        r[name]=np.mean([ret(l) for l in logs])
    buf=io.BytesIO();np.savez(buf,**raw)
    p=OUT/'transfer'/f'{seed}.zst'
    with p.open('xb') as f:f.write(zstd.compress(buf.getvalue(),level=5))
    r['sha']=digest(p)
    return r
if __name__=='__main__':
    registration()
    (OUT/'transfer').mkdir()
    with ProcessPoolExecutor(2) as pool:rows=list(pool.map(examine,FINAL))
    with (OUT/'failures.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for flag in [0,1]:
        group=[r for r in rows if r['joint']==flag]
        print(flag,len(group))
        for key in list(group[0])[3:-1]:
            print(key,np.mean([r[key] for r in group]))
