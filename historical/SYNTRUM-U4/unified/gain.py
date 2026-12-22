"""Separate U2 intervention. All U1 networks, figures and code are frozen."""
from unified.study import *
from unified.reload import load
def build_gain():
    s=Path('unified/brain.cpp').read_text()
    spec='''   if(flags&256){
      // Limit extreme drive differences equally at every motor competition.
      double mean=(y[0]+y[1]+y[2]+y[3])*.25;
      double var=0;
      for(double a:y)var+=(a-mean)*(a-mean)*.25;
      double alpha=1/std::sqrt(1+var/4.);
      for(double &a:y)a=(a-mean)*alpha;
   }
'''
    s=s.replace('   for(int a=0;a<4;a++){\n      p[a]=flags',spec+'   for(int a=0;a<4;a++){\n      p[a]=flags')
    assert s.count('flags&256')==1
    Path('unified/gain.cpp').write_text(s)
    subprocess.run('clang++ -std=c++17 -Wall -O3 -ffp-contract=off -fno-strict-aliasing -dynamiclib unified/gain.cpp -o unified/gain.dylib'.split(),check=True)
@lru_cache(None)
def kernel():
    l=ct.CDLL(str(Path('unified/gain.dylib').resolve()))
    l.execute.argtypes=lib().execute.argtypes
    return l
def act(net,t,train,mode):
    w,p=net;n=len(t[0]);l=np.zeros((n,24,3),'h');m=np.zeros(5)
    before=guard(w,p)
    assert kernel().execute(*ptr(w),n,train,mode,.043,*ptr(*t,p,l,m,None,None))==n
    if not train:assert before==guard(w,p)
    assert np.isfinite(w).all()
    return l,m[0]
def assess(seed,baseline=None):
    tr,te=data(seed);mt=mix(seed,cat(tr),0)
    v={};raw={}
    for mode,name in [(0,'standard'),(256,'limited')]:
        net=network(seed)
        l,sec=act(net,mt,True,mode)
        if baseline is not None and mode==0:assert np.array_equal(baseline,net[0])
        v[name+'cpu']=sec;raw[name+'experience']=compact(mt,l);raw[name+'w']=net[0].copy()
        def probe(k,t,net,mode,tasks):
            l,_=act((net[0].copy(),net[1]),t,False,mode)
            raw[k+'probe']=compact(t,l)
            for q,y in zip(tasks,scores(t,l,tasks)):v[k+dv.TASKS[q]]=y
        probe(name,te,net,mode,ids)
        for q in [4,7]:
            x=tape(seed,q,1200,420,0);y=tape(seed,q,128,421,2);a=dv.TASKS[q]
            for cond,start,flag in [('prior',net,mode),('fresh',network(seed),mode)]+([('onset',net,256)] if mode==0 else []):
                b=(start[0].copy(),start[1])
                for lo,hi in [(0,48),(48,240),(240,1200)]:
                    part=pick(x,slice(lo,hi));l,sec=act(b,part,True,flag)
                    k=name+cond+str(hi)+a
                    raw[k+'train']=compact(part,l)
                    raw[k+'w']=b[0].copy()
                    probe(k,y,b,flag,[q])
                v[name+cond+a]=np.mean([v[name+cond+str(n)+a+a] for n in (48,240)])
    return v,raw
if __name__=='__main__':
    build_gain()
    rows=[]
    for seed in range(291030,291036):
        v,d=assess(seed);rows.append(v)
        (ROOT/'gaindev').mkdir(exist_ok=True)
        np.savez_compressed(ROOT/'gaindev'/str(seed),**d)
    (ROOT/'gaindev'/'dev.json').write_text(json.dumps(rows))
    for k in rows[0]:
        if not any(c.isdigit() for c in k):print(k,round(np.mean([r[k] for r in rows]),4))
