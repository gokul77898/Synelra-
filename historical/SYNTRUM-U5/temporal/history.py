from experiments import reuse as r
from experiments.connectivity_event import equivalence
from experiments.reuse import np,Path,time,json,io,zstd,resource,ProcessPoolExecutor,sys
def one(seed):
    dest=Path(f'evidence/history/{seed}')
    if dest.with_suffix('.json').exists():return
    tic=time.process_time()
    v=equivalence(seed);d={};ss=r.layouts(seed)
    for arm,rules in [('fixed2',[r.A,r.B]),('adaptive',r.rules(seed)[0][:3]),('reuse',r.order(seed)),('nogrow',r.order(seed))]:
        s=r.fresh(seed,arm)
        d[arm+'rules']=np.array(rules)
        for i,p in enumerate(rules):
            l,_,_,_=r.play(s,arm,ss,p,i*240,240,True)
            d[f'{arm}{i}']=s.copy()
            if i==0 or i==len(rules)-1:d[f'{arm}experience{i}']=l
        v[arm+'hash']=r.sha(s)
        if len(s)==1634:v[arm+'paths']=s[0]
        scores=[]
        for mode in ([arm,'uniform','nopool'] if arm=='reuse' else [arm]):
            scores=[]
            for i,p in enumerate(rules):
                l,z,u,_=r.play(s.copy(),mode,ss,p,0,24,False,i==0)
                if i==0:d[mode+'trace']=z
                d[f'{mode}test{i}']=l
                scores.append(r.score(l).mean())
            v[mode]=float(np.mean(scores));v[mode+'joint']=float(min(scores)>0)
        if arm=='fixed2':
            for j in (0,1):v['AB'+str(j)]=scores[j]
    b=io.BytesIO();np.savez(b,**d)
    dest.with_suffix('.zst').write_bytes(zstd.compress(b.getvalue(),level=2))
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    dest.with_suffix('.json').write_text(json.dumps(v))
    return seed
if __name__=='__main__':
    Path('evidence/history').mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(3) as pool:
        for x in pool.map(one,range(260000,260100) if 'final' in sys.argv else [261000]):print(x,flush=True)
