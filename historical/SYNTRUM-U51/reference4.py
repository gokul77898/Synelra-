"""Offline NumPy U4 check, with original Python navigation world."""
from verify4 import *
def python_probe(s,f,n=96):
 raw=read4(s);w=raw['u4w'];motor=w[:W].reshape(980,4);model=w[4*W:4*W+576].reshape(4,12,12)
 avg=w[16258:16270];p=raw['projection']
 t=w[16271:];v,adapt,loop,on,a,b=t[:72].reshape(6,12)
 prevact=t[72:76];prev=t[76:88];pool,r=t[112:114];novel=t[115+W]
 density=t[114];context=t[116+W:128+W].copy()
 axis=np.arange(980);sel=(axis*7+axis//13)%12
 def sense(o):
  nonlocal v,adapt,loop
  i=np.where(np.repeat(o,3)==np.arange(12)%3,.81,-.74);sp=np.zeros(12)
  for tick in range(3):
   v=np.clip(.62*v+i+(.48*loop-.28*adapt),0,2)
   fired=(v>=1);sp+=fired;v-=fired
   loop=.66*loop+.34*fired;adapt=.96*adapt+.04*fired
  return sp/3
 te=mix(s,cat([tape(s,q,96,831,2) for q in ids]),95)
 log=raw['u4log'];k=0;nav=0;err=0
 for e,(task,row,stim,c) in enumerate(zip(*te)):
  if e>=n:break
  prev*=.0005;density*=.0005
  a*=.0005;b*=.0005;prevact*=.0005;r*=.0005;pool=1-.0005*(1-pool)
  if task==0:
   index=np.count_nonzero((te[1][te[0]==0,:51]==row[:51]).all(1))
   assert index==1
   # Reconstruct identical grid and original RNG state from the shuffled split.
   if not nav:
    grids={x[:51].tobytes():i for i,x in enumerate(dv.environment(s,0,831,96,2)[0])}
   env=dv.world(s,25000+831+200,grids[row[:51].tobytes()],True);nav+=1
  for j in range(row[0]):
   code,action,payment=map(int,log[k]);k+=1
   o=code//(3**np.arange(4))%3
   if task==0:assert tuple(o)==env.obs()
   rate=sense(o);u=(rate>0).astype(float);x=u-np.tile(u.reshape(4,3).mean(0),4)
   pred=np.zeros(12);mse=0
   if prevact.max()>.5:
    pred=model[np.argmax(prevact)]@prev;mse=np.mean((rate-pred)**2)
   novel=.88*novel+.12*mse
   feats=np.r_[u.reshape(4,3).mean(0),(prev>.01).reshape(4,3).mean(0),prev.sum()/4,
               np.abs(rate-prev).sum()/8,np.abs(a-b).sum()/4,pool,
               np.abs(np.clip(rate-pred,-1,1)).sum()/8,novel,r,density,loop@adapt/4]
   xgate=np.tanh(1.55*(np.cos(1.5*(p[:,:15]@feats)+p[:,15])-.6*avg))
   g=.86*xgate+.14*context;context=.78*context+.22*xgate
   assert np.max(abs(g-raw['u4traces'][e,j,64:76]))<1e-5
   h=np.r_[a,b];ff=np.r_[prevact,np.outer(.6*prevact,h).ravel()]
   z=np.r_[x,h,np.outer(h,.62*(u-1/3)+.70*x).ravel(),ff,ff*r,np.zeros(432),.48*np.clip(pred,-1,1),.55*(loop-adapt)]
   z[12:524]/=1+1.9*novel;z*=.89+.15*g[sel]
   z[524:956]=.56*np.outer(g,z[:36]).ravel()
   drive=np.exp(np.clip(z@motor,-20,20));choice=int(np.argmin(c[j]/drive))
   assert choice==action,(s,f,e,j,choice,action)
   if e<n:err=max(err,np.max(abs(drive/drive.sum()-raw['u4traces'][e,j,36:40])))
   if task==0:assert round(100*env.step(int(row[80+choice]))[1])==payment
   alpha=(x@x)/(.12+x@x);a=np.clip(.998*a+pool*z[:12],-1,1);b=.998*(1-alpha)*b+alpha*z[:12]
   pool=.002+.998*(1-alpha)*pool;prev=rate;prevact=np.eye(4)[choice];r=np.clip(payment*.01,-1,1);density=max(.9*density,abs(r))
 return s,f,k,nav,err
if __name__=='__main__':
 for s in range(314000,314003):
  print(*python_probe(s,4,576),flush=True)
  load3();r=read4(s);b=network(s)
  tr=tuple(r['mt'+j] for j in 'qxzc')
  l=act(b,tr,U,True)[0]
  assert np.array_equal(compact(tr,l),r['u3train']) and np.array_equal(b[0],r['u3w'])
  print('original U3 training passed',s,flush=True)
