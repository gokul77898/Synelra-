from execute3 import *
A=536870912+U
def load4():
 l=ct.CDLL(str(Path('brain4.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
def pilot4(s):
 load4();tr,te=setdata(s,.5,811);mt=mix(s,cat(tr),0);r=[]
 for m in [U,U+16,A,A+65536,A+16384,A+262144,A+8192,A+2048,A+268435456]:
  b=network(s);act(b,mt,m,True);r.append([m,*scores(te,act(b,te,m)[0])])
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:d=np.array(list(p.map(pilot4,range(312000,312008))))
 np.save('pilot4.npy',d)
 for x in d.mean(0):print(int(x[0]),np.round(x[1:],3))
