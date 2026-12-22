from stats4 import *
def read4(s):
 d=Path(f'data4/{s}.zst');b=d.read_bytes()
 assert hashlib.sha256(b).hexdigest()==json.loads(d.with_suffix('.json').read_text())['sha']
 return np.load(io.BytesIO(zstd.decompress(b)))
def decode(t,logs,z,depth,kind):
 start=np.r_[0,np.cumsum(t[1][:,0])[:-1]].astype(int)
 frames=logs[start[:,None]+np.arange(depth)]
 raw=np.concatenate([frames[:,:-1].reshape(len(z),-1),frames[:,-1,:1]],axis=1)
 if kind=='gates':return z[:,depth-1,64:76].astype(float),raw
 if kind=='rates':return z[:,depth-1,40:52].astype(float),raw
 x=np.eye(3)[(frames[:,:,0,None]//(3**np.arange(4)))%3].reshape(len(z),-1)
 y=np.eye(4)[frames[:,:-1,1]].reshape(len(z),-1)
 return np.column_stack([x,y,frames[:,:-1,2]*.01]),raw
def audit4(s):
 load4();r=read4(s);p=r['projection'];te=tuple(r['te'+k] for k in 'qxzc')
 iid=panel(s,841,1,48);h={};v={};tic=time.process_time()
 for a,m in [('u4',A),('u3',U),('silent',U+16),('fixedmean',A+8192),('ungated',A+268435456),('u4seq5',A),('u3seq5',U),('u4block5',A),('u3block5',U),('fixedmask',A+1)]:
  w=r[a+'w'];h[a]=guard(w,p)
  l,c,z,_=act((w,p),te,m)
  assert np.array_equal(compact(te,l),r[a+'log'])
  assert np.array_equal(z,r[a+'traces'][:8] if a in ('u4','u3') else r[a+'probe'])
 # identical prefix matched from one checkpoint across B C D F, no private world effects
 first=[]
 for q in (1,2,3,5):
  t=tape(s,q,1,865,2);t[1][0,1]=s%4;t[3][0]=te[3][0]
  first.append(act((r['u4w'],p),t,A)[2][0,0,:76])
 assert np.array_equal(first,np.repeat([first[0]],4,axis=0))
 for k in ('u4','u3'):
  for depth in (1,2,3):
   for kind in ('gates','raw','rates'):
    train,_=decode(iid,r[k+'iidlog'],r[k+'iidtraces'],depth,kind)
    test,obs=decode(te,r[k+'log'],r[k+'traces'],depth,kind)
    centers=np.stack([train[iid[0]==i].mean(0) for i in ids])
    d=((test[:,None]-centers)**2).sum(-1)
    y=np.array(ids)[np.argmin(d,axis=1)]
    key=k+kind+str(depth)
    v[key]=float((te[0]==y).mean())
    h[key]=[np.bincount(y[te[0]==i],minlength=7).tolist() for i in ids]
   _,inv=np.unique(obs,axis=0,return_inverse=True)
   counts=np.stack([np.bincount(inv[te[0]==i],minlength=inv.max()+1) for i in ids])
   v[k+'ambiguous'+str(depth)]=float(((counts[:,inv]>0).sum(0)>1).mean())
   v[k+'empirical'+str(depth)]=float(counts.max(0).sum()/len(inv))
  z=r[k+'traces'];prob=z[:,:,36:40]
  for i in ids:
   sel=te[0]==i
   a=prob[sel,:int(te[1][sel,0][0])].astype(float)
   v[k+'entropy'+dv.TASKS[i]]=float(-(a*np.log(a)).sum(-1).mean())
   v[k+'sat'+dv.TASKS[i]]=float((a.max(-1)>.95).mean())
 h['v']=v;h['cpu']=time.process_time()-tic
 return h
if __name__=='__main__':
 Path('verified4').mkdir(exist_ok=True);r=[]
 for s in range(314000,314100):
  path=Path(f'verified4/{s}.json')
  if not path.exists():
   while not Path(f'data4/{s}.json').exists():time.sleep(3)
   x=audit4(s);path.write_text(json.dumps(x))
  r.append(json.loads(path.read_text())['v']);print(s,flush=True)
 v={k:np.array([a[k] for a in r]) for k in r[0]}
 stats(v,{'advance':v['u4gates3']-v['u4gates1'],'above':v['u4gates3']-1/6},'context4')
