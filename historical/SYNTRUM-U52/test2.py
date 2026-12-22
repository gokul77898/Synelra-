from lab3 import *
def trial(s):
 load3();tr,te=setdata(s,.5,500);mt=mix(s,cat(tr),0);d=[]
 for m in [0,R,P,M,M+4096,M+8388608,M+TEMP]:
  b=network(s);act(b,mt,m,True)
  d.append([m,*scores(te,act(b,te,m)[0])])
 return d
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:x=np.array(list(pool.map(trial,range(308000,308008))))
 np.save('refine2.npy',x)
 for row in x.mean(0):print(int(row[0]),np.round(row[1:],3))
