from trial5 import *
HARD,ACC,PULSE,OPEN,STORE,RECALL,SHUFFLED=256,512,1024,2048,8192,16384,32768
FLEX,BOOST,CLEAR,STRONG=16777216,33554432,67108864,134217728
LONG=4;STABLE=8;SAFE=16;TRACK=268435456;ASSOC=1073741824
def load51():
 l=ct.CDLL(str(Path('brain51.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
def fit(s,t,m=0,b=None):
 if b is None:b=network(s)
 act(b,t,A+m,True)
 return b
def pilot(s):
 load51()
 tr,te=setdata(s,2,950);mt=mix(s,cat(tr),0);t=pair5(s)
 b=fit(s,mt,STORE)
 rows=[]
 for m in [0,ASSOC,ASSOC+SAFE,ASSOC+SAFE+HARD,ASSOC+SAFE+RECALL,SAFE]:
  rows.append(test(b,t,J+BRAIN+m)[0])
 base=fit(s,tr[0],TRACK+STORE+LONG);r=[]
 for m in [0,PROT,STABLE,STABLE+STRONG,STABLE+RECALL]:
  net=fit(s,tr[2],m+LONG,(base[0].copy(),base[1]));r.append(scores(te,act(net,te,A)[0])[[0,2]])
 return rows,r
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:x,y=map(np.array,zip(*p.map(pilot,range(317000,317008))))
 np.savez('pilotD51.npz',temporal=x,motor=y);print(x.mean(0).round(3),y.mean(0).round(3))
