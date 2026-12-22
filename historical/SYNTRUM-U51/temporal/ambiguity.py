"""Counterbalance compatibility of two skills strictly on the environment side."""
from temporal.two import *
def tapes(seed,offset):
    tr={q:dv.environment(seed,q,110,2400,0) for q in [3,7]}
    te={q:dv.environment(seed,q,111,128,2) for q in [3,7]}
    for b in [tr,te]:
        d=b[3][0][0,80:84]
        target=(offset-np.argsort(d))%4
        b[7][0][:,80:84]=target
        assert np.all(((target[d]+np.arange(4))%4<2)==(offset<2))
    return tr,te
def examine(pair):
    phase,s=pair;r=root/phase
    if (r/f'{s}.json').exists():return
    tic=time.process_time();raw={};v={}
    off=int(np.random.default_rng([s,27513]).integers(2))
    for group,offset in [('aligned',off),('incompatible',off+2)]:
        tr,te=tapes(s,offset)
        raw[group+'map']=te[7][0][0,80:88].copy()
        for order in [[3,7],[7,3]]:
            w=init(s,'dual');k=group+dv.TASKS[order[0]]
            for j,q in enumerate(order):
                tag=k+str(j)
                l,sec,_=run(w,'dual',q,tr[q],True);raw[tag+'train']=l
                raw[tag+'w']=w.copy();v[tag+'cpu']=sec
                for t in order:
                    log,_,z=run(w,'dual',t,te[t],trace=True)
                    u=tag+dv.TASKS[t];raw[u]=log;v[u]=dv.unit(t,log)
                    raw[u+'p']=np.stack([z[te[t][0][:,1]==i,0,36:][0] for i in range(4)])
                assert np.array_equal(raw[tag+'Dp'],raw[tag+'Hp'])
            old,new=[dv.TASKS[q] for q in order]
            v[k+'old']=v[k+'1'+old];v[k+'fresh']=v[k+'0'+old]
            v[k+'new']=v[k+'1'+new];v[k+'both']=.5*(v[k+'old']+v[k+'new'])
        for m in ['old','new','fresh','both']:
            v[group+m]=(v[group+'D'+m]+v[group+'H'+m])*.5
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,s,v,raw);return s
def summarize(v,phase):
    x={'difference'+m:v['aligned'+m]-v['incompatible'+m] for m in ['old','new','fresh','both']}
    x['deficit']=v['alignedfresh']-v['alignedboth']
    for a in ['aligned','incompatible']:print(a,*[v[a+m].mean() for m in ['old','new','fresh','both']])
    stats(v,x,phase)
if __name__=='__main__':
    if len(sys.argv)==1:summarize(batch('ambiguitydev',275000,examine,4),'ambiguitydev')
    else:
        lock();subprocess.run(['shasum','-a','256','-c','ambiguity.lock'],check=True)
        for phase,n in [('ambiguity',276000),('ambiguityrep',277000)]:summarize(batch(phase,n,examine),phase)
