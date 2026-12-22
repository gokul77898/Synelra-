from cycle import *
R=65536;M=131072;P=262144;TEMP=67108864
def load3():
 l=ct.CDLL(str(Path('brain3.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
def act(b,t,m,learn=False,support=False):
 flags['third']=m
 return run(b,t,learn,'third',trace=True,support=support)
def pilot(s):
 load3();tr,te=setdata(s,.5,500);mt=mix(s,cat(tr),0);d=[]
 for m in [0,8388608,16777216,256,1048576,33554432,2097152,4096,134217728,TEMP,4194304,R,P,M]:
  b=network(s);l,c,z,_=act(b,mt,m,True)
  d.append([m,c[0],*scores(te,act(b,te,m)[0])])
 return d
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:x=np.array(list(pool.map(pilot,range(308000,308008))))
 np.save('pilot3.npy',x)
 for row in x.mean(0):print(int(row[0]),np.round(row[1:],3))
