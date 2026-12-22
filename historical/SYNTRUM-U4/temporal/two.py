from temporal.credit import *
from temporal.stats import stats
def save(r,seed,v,raw):
    b=io.BytesIO();np.savez(b,**raw);z=zstd.compress(b.getvalue(),level=3)
    assert shutil.disk_usage('.').free>300*2**20
    (r/f'{seed}.zst').write_bytes(z)
    (r/f'{seed}.json').write_text(json.dumps(dict(seed=seed,v=v,raw_sha=digest(z)),allow_nan=False))
def job(pair):
    phase,s=pair;r=root/phase
    if (r/f'{s}.json').exists():return
    tic=time.process_time()
    v,raw=study(s,phase=='repeat')
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,s,v,raw);return s
def values(r,seeds):
    records=[]
    for s in seeds:
        d=json.loads((r/f'{s}.json').read_text())
        assert d['seed']==s and d['raw_sha']==digest((r/f'{s}.zst').read_bytes())
        records.append(d['v'])
    return {k:np.array([d[k] for d in records]) for k in records[0]}
def batch(phase,start,fn,count=100):
    tic=time.monotonic();r=root/phase;r.mkdir(exist_ok=True)
    seeds=range(start,start+count)
    with ProcessPoolExecutor(3) as p:
        for i in p.map(fn,[(phase,s) for s in seeds]):print(i,flush=True)
    print('elapsed',time.monotonic()-tic)
    return values(r,seeds)
if __name__=='__main__':
    lock()
    subprocess.run(['shasum','-a','256','-c','credit.lock'],check=True)
    for phase,start in [('credit',267000),('repeat',268000)]:
        v=batch(phase,start,job);x={}
        for t in 'BCDFH':
            x['gate'+t]=v[t+'dynamic']-.70
            for a in ['dual','fixed','instant','shuffled','dynamic5','dynamic6']:
                x[t+'vs'+a]=v[t+'dynamic']-v[t+a]
        for a in ['command','context','reset','short']:
            if 'F'+a in v:x['Fvs'+a]=v['Fdynamic']-v['F'+a]
        stats(v,x,phase)
