from cycle import *
def job(s):
 setup();v={};raw={};start=time.process_time()
 tr,te=setdata(s,.5);mt=mix(s,cat(tr),0)
 def fit(k,b,t,m):
  flags['v']=m;l,c,z,_=run(b,t,True,'v',trace=True)
  raw[k+'train']=compact(t,l);raw[k+'w']=b[0].copy();raw[k+'z']=z;v[k+'cpu']=c[0]
 def test(k,b,m,t=te,qs=ids):
  flags['v']=m;l,c,z,_=run((b[0].copy(),b[1]),t,False,'v',trace=True)
  raw[k+'log']=compact(t,l);raw[k+'ztest']=z
  for q,r in zip(qs,scores(t,l,qs)):v[k+dv.TASKS[q]]=r
  v[k+'entropy']=float((-z[:,0,36:40]*np.log(z[:,0,36:40])).sum(1).mean())
 test('random',network(s),128)
 for a,m in [('u1',0),('u2',4096)]:
  for q,t in zip(ids,tr):
   b=network(s);k=a+'solo'+dv.TASKS[q];fit(k,b,t,m);test(k,b,m,pick(te,te[0]==q),[q])
  for style,o in [('block',np.random.default_rng(s).permutation(6)),('seq',range(6))]:
   b=network(s)
   for j,i in enumerate(o):
    k=a+style+str(j);fit(k,b,tr[i],m);test(k,b,m)
  b=network(s);fit(a+'fix',b,mt,m+1);test(a+'fix',b,m+1)
  b=network(s);fit(a,b,mt,m);test(a,b,m)
  test(a+'blind',b,m+16)
  prior=network(s);fit(a+'unrelated',prior,unrelated(s,mt),m)
  rand=network(s)
  # Uniform exploration with intact synaptic learning.
  fit(a+'rand',rand,mt,m+32768)
  for q in [4,7]:
   train=tape(s,q,480,451,0);probe=tape(s,q,96,452,2)
   for name,n in [('fresh',network(s)),('prior',b),('other',prior),('random',rand)]:
    br=(n[0].copy(),n[1]);hit=481
    for j in range(0,480,80):
     k=a+name+str(j+80)+dv.TASKS[q];fit(k,br,pick(train,slice(j,j+80)),m)
     test(k,br,m,probe,[q])
     if v[k+dv.TASKS[q]]>=.5:hit=min(hit,j+80)
    v[a+name+'time'+dv.TASKS[q]]=hit
 v['cpu']=time.process_time()-start;v['rss']=resource.getrusage(0).ru_maxrss
 out=Path('results')/str(s);buf=io.BytesIO();np.savez(buf,**raw);out.with_suffix('.zst').write_bytes(zstd.compress(buf.getvalue()))
 out.with_suffix('.json').write_text(json.dumps(v));return s
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 with ProcessPoolExecutor(4) as p:
  for s in p.map(job,range(297000,297100) if len(sys.argv)>1 else [296020]):print(s,flush=True)
