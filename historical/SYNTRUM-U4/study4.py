from lab4 import *
import shutil
L=16271
def windows(t,s,mode,seed):
 q,x,z,c=t
 if mode=='noise':z=np.random.default_rng([s,seed]).integers(3,size=z.shape,dtype='u1')
 if mode=='same':z=np.repeat(np.random.default_rng([s,809]).integers(3,size=(1,24,4),dtype='u1'),len(q),axis=0)
 return q,x,z,c
def pairs(s):
 data=[tape(s,i,60,842,2) for i in ids];k=cat(data)
 order=[(i,j) for i in range(6) for j in range(6) if i!=j]*6
 np.random.default_rng([s,822]).shuffle(order)
 n=np.arange(6)*60;ix=[]
 for pair in order:
  for q in pair:ix.append(n[q]);n[q]+=1
 return pick(k,ix)
def panel(s,stage,split,n):
 return mix(s,cat([tape(s,i,n,stage,split) for i in ids]),stage)
def trace4(b,t,m):
 x=(b[0].copy(),b[1]);zs=[];ls=[]
 for j in range(0,len(t[0]),8):
  l,_,z,_=act(x,pick(t,slice(j,j+8)),m);ls.append(l);zs.append(z)
 return np.vstack(ls),np.vstack(zs)
def trial4(s):
 load4();root=Path('data4')/str(s)
 if root.with_suffix('.json').exists():return s
 assert shutil.disk_usage('.').free>5e9
 tic=time.process_time();v={};raw={}
 tr,te=setdata(s,2,830);mt=mix(s,cat(tr),0);iid=panel(s,841,1,48);comb=pairs(s)
 order=np.random.default_rng([s,833]).permutation(6)
 for prefix,t in [('mt',mt),('te',te)]:
  for k,x in zip('qxzc',t):raw[prefix+k]=x
 raw['order']=order;raw['projection']=network(s)[1]
 def record(k,l,t,qs=ids):
  raw[k+'log']=compact(t,l)
  for q,y in zip(qs,scores(t,l,qs)):v[k+dv.TASKS[q]]=y
 def test(k,b,m,t=te,qs=ids):
  l,c,z,_=act((b[0].copy(),b[1]),t,m);record(k,l,t,qs);raw[k+'probe']=z
 def fit(k,b,m,t):
  l,c,z,_=act(b,t,m,True);raw[k+'w']=b[0].copy();raw[k+'train']=compact(t,l);raw[k+'z']=z;v[k+'cpu']=c[0]
 test('random',network(s),128)
 test('naive',network(s),A)
 for k,m in [('u3',U),('u4',A)]:
  for i,q in enumerate(ids):
   tag=k+'solo'+TASKS[i];b=network(s);fit(tag,b,m,tr[i]);test(tag,b,m,pick(te,te[0]==q),[q])
  for mode,seq in [('seq',range(6)),('block',order)]:
   b=network(s);damage=[];benefit=[]
   for j,i in enumerate(seq):
    tag=k+mode+str(j);old=b[0].copy();fit(tag,b,m,tr[i]);test(tag,b,m)
    if mode=='seq' and j:
     x=b[0].copy();x[:2*W]=old[:2*W];test(tag+'prev',(x,b[1]),m)
     delta=np.array([v[tag+h]-v[tag+'prev'+h] for h in TASKS])/[4,1,1,1,1,1]
     damage.extend(np.maximum(0,-delta[:j]));benefit.append(delta[i])
   if mode=='seq':
    v[k+'damage']=np.mean(damage);v[k+'benefit']=np.mean(benefit)
    for q in 'ACG':
     src=raw[k+'seq'+str(TASKS.index(q))+'w']
     for label,sl in [('motor',slice(0,2*W)),('mean',slice(16258,16270)),('predictor',slice(4*W,4*W+576)),('activity',slice(L,None))]:
      x=b[0].copy();x[sl]=src[sl];test(k+'restore'+label+q,(x,b[1]),m)
  b=network(s);fit(k,b,m,mt)
  l,z=trace4(b,te,m);raw[k+'traces']=z;record(k,l,te)
  l,z=trace4(b,iid,m);raw[k+'iidtraces']=z;record(k+'iid',l,iid)
  v[k+'growth']=b[0][4*W+577]
  for key,flag in [('joined',4194304),('separated',0)]:
   l=act((b[0].copy(),b[1]),comb,m+flag)[0]
   record(k+key,l[1::2],pick(comb,slice(1,None,2)))
  for mode in ['noise','same']:
   test(k+mode,b,m,windows(te,s,mode,832))
  test(k+'soft',b,m+1073741824)
  if k=='u3':test('u3silent',b,U+16)
  else:
   main=b
   for name,mask in [('history',256),('error',512),('reward',1024),('recurrent',2048),('gate',268435456),('forecast',4),('memory',2),('loop',8)]:
    test('cut'+name,b,A+mask)
   x=b[0].copy();x[L:]=0;test('zero',(x,b[1]),A)
   assert np.array_equal(raw[k+'log'],raw[k+'noiselog']) and np.array_equal(raw[k+'log'],raw[k+'samelog'])
 for k,m in [('silent',U+16),('noise',U),('same',U),('ungated',A+268435456),('fixedmean',A+8192),('fixedmask',A+1)]:
  b=network(s);fit(k,b,m,windows(mt,s,k,834));test(k,b,m,windows(te,s,k,832))
 for q in [4,7]:
  h=dv.TASKS[q];target=tape(s,q,480,850,0);held=tape(s,q,96,851,2)
  src=tape(s,q,480,852,0);swap=np.random.default_rng([s,q,853]).choice(4,2,False)+80
  src[1][:,swap]=src[1][:,swap[::-1]]
  for label in ['fresh','near','other','uniform','mixed']:
   tag=h+label;b=(main[0].copy(),main[1]) if label=='mixed' else network(s)
   if label in ['near','other','uniform']:
    t=unrelated(s,src) if label=='other' else src
    fit(tag+'prior',b,A+(32768 if label=='uniform' else 0),t)
   test(tag+'0',b,A,held,[q]);hit=481
   for j in range(80,481,80):
    key=tag+str(j);chunk=pick(target,slice(j-80,j))
    fit(key,b,A,chunk);test(key,b,A,held,[q])
    if j==80:
     n=int(chunk[1][0,0]);v[tag+'first']=raw[key+'train'][:n,2].sum()*.01/(n if q==4 else 1)
    if v[key+h]>=.5:hit=min(hit,j)
   v[tag+'hit']=hit;v[tag+'steps']=int(target[1][0,0])*min(480,hit)
 buf=io.BytesIO();np.savez(buf,**raw);out=zstd.compress(buf.getvalue(),level=1)
 root.with_suffix('.zst').write_bytes(out);v['sha']=hashlib.sha256(out).hexdigest()
 v['worker']=time.process_time()-tic;v['rss']=resource.getrusage(0).ru_maxrss
 root.with_suffix('.tmp').write_text(json.dumps(v));root.with_suffix('.tmp').replace(root.with_suffix('.json'))
 return s
if __name__=='__main__':
 Path('data4').mkdir(exist_ok=True)
 with ProcessPoolExecutor(5) as pool:
  for s in pool.map(trial4,range(314000,314100) if len(sys.argv)>1 else [313050]):print(s,flush=True)
