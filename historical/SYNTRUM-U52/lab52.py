from trial51 import *
OLD,OFF,REV,ACCUM,UNCERT,SELECTIVE,TIMES,CONTRA,CONT,RANDOM=range(10)
NOW,FAST,DUAL,STOREONLY,UPDATEONLY,RETRO,LOTTERY=range(7)
DELAYS=[1,2,4,8,16,32,64,128,256]
arms=dict(old=(OLD,NOW),off=(OFF,NOW),memory=(CONT,NOW),credit=(OLD,RETRO),both=(CONT,RETRO),chance=(RANDOM,LOTTERY))
@lru_cache(None)
def native():
 l=ct.CDLL(str(Path('brain52.dylib').resolve()))
 l.run52.argtypes=[ct.c_void_p]*2+[ct.c_int]*4+[ct.c_void_p]*10+[ct.c_int]
 return l
def spawn(s):
 load51();return network(s)
def clone(b):return b[0].copy(),b[1]
def frozen(b):return digest(b[0][:25632].tobytes()+b[1].tobytes())
def prepare(t,s,stage):
 q,r,_,c=t;mask=np.arange(24)<r[:,:1];cl=c[mask].copy()
 return q,r,cl,np.random.default_rng([s,stage,52]).random((len(cl),2)),None,None
def play(b,data,m=OLD,cr=NOW,learn=False,detail=False,forced=None,lag=False):
 w,p=b;q,r,c,coins,ev,ext=data;n=len(q);total=len(c)
 assert len(w)==30181 and w.dtype==np.float64 and c.shape==(total,4)
 for a,d in zip([q,r,c,coins,ev,ext,forced],'BBddidd'):
  if a is not None:assert a.flags.c_contiguous and a.dtype==np.dtype(d)
 assert (n==total if ev is not None else r[:,0].sum()==total)
 log=np.empty((total,16),'f');v=np.zeros(5);z=np.zeros((total,264)) if detail else None
 h=frozen(b)
 if forced is not None:assert len(forced)==total and not learn
 assert native().run52(*ptr(w,p),int(learn),m,cr,n,*ptr(q,r,c,coins,ev,ext,log,v,z,forced),int(lag))==total
 if not learn:assert h==frozen(b)
 assert np.isfinite(w).all() and np.isfinite(log).all() and w[W:2*W].sum()==3606
 return log,v,z
def split(t):
 n=t[1][:,0].astype(int);end=n.cumsum()-1;return end+1-n,end
def scores52(t,l):
 out=np.zeros((len(t[0]),24,3),'h');out[np.arange(24)<t[1][:,:1],2]=np.rint(l[:,2]*100)
 return scores(t,out)
def temporal(te,n=5):
 t=pick(te,te[0]==2);t[1][:,0]=n
 if n!=5:
  t[3][:,[4,n-1]]=t[3][:,[n-1,4]]
 return t
def special(s,t,kind):
 # Evaluation-only perturbations of C. Final reward still depends on the original relation.
 a=t[1];n=len(a);ev=np.zeros((n,5,6),'i');ev[:,:,4:]=-1
 x=np.arange(n);ev[x,0,a[:,1]]=1;ev[x,4,a[:,2]]=1
 ev[:,4,4]=5*x+4;ev[:,4,5]=a[x,80+((4+a[:,2].astype(int)-a[:,1])%4)]
 if kind=='missing':ev[:,2,:4]=3
 if kind=='noise':ev[:,2,:4]=np.random.default_rng([s,116]).integers(3,size=(n,4))
 if kind=='contradict':ev[x,2,(a[:,1]+2)%4]=1
 return custom(ev.reshape(-1,6),np.zeros(n*5),t[3][:,:5].copy().reshape(-1,4),s,117)
def custom(ev,ext,c,s,k):
 n=len(ev);return np.zeros(n,'B'),np.zeros((n,96),'B'),c,np.random.default_rng([s,k,978]).random((n,2)),ev,ext
def delayed(s,train=False,distract=False):
 # Examiner generates only cues, clocks, and external outcomes. No source index is sent to Brain.
 k=1001+int(train);rng=np.random.default_rng([s,k])
 d=np.repeat(DELAYS,12 if train else 8);rng.shuffle(d)
 end=np.cumsum(d+1)-1;start=end-d;n=end[-1]+1
 ev=np.zeros((n,6),'i');ev[:,4:]=-1
 cues=rng.integers(4,size=len(d));ev[start,cues]=1
 key=np.random.default_rng([s,25002,3]).permutation(4)
 ev[end,4]=start;ev[end,5]=key[cues]
 c=rng.standard_exponential((n,4))
 ext=np.zeros(n)
 if distract:
  ix=start+(d//2);valid=d>=2
  ev[ix[valid],(cues[valid]+rng.integers(1,4,size=valid.sum()))%4]=1
  ext[ix[valid]]=rng.choice([.25,-.25],size=valid.sum())
 return custom(ev,ext,c,s,k),d,start,end
def metrics(l,d,start,end):
 age=l[end,4];hit=l[start,1]==l[end,5];paid=l[end,2]>0
 return np.column_stack([d,paid,hit,age==d,age,l[start,1],l[end,5],l[end,6],l[end,7]])
def pilot(s):
 b=spawn(s);tr,te=setdata(s,2,1005);tc=temporal(te)
 a=prepare(tr[2],s,2);l=play(b,a,learn=True)[0]
 ref=spawn(s);u=act(ref,tr[2],A|ALL,True)[0]
 assert np.array_equal(l[:,1],compact(tr[2],u)[:,1])
 assert np.array_equal(b[0][:-480],np.r_[ref[0][:16271],ref[0][16751:]])
 d=prepare(tc,s,4);ys=[]
 for m in range(10):
  l=play(clone(b),d,m)[0];ys.append([l[4::5,2].mean(),l[3::5,3].mean()])
 out=[]
 for cr in range(7):
  b=spawn(s);play(b,prepare(tr[3],s,3),OLD,cr,True)
  data,d,st,en=delayed(s)
  l=play(clone(b),data,OLD,cr)[0];out.append(metrics(l,d,st,en)[:,1:4].mean(0))
 return ys,out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:x,y=map(np.array,zip(*pool.map(pilot,range(319000,319004))))
 np.savez('pilot52.npz',mem=x,credit=y);print(x.mean(0),y.mean(0))
