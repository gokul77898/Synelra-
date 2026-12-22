from peers3 import *
def evala(s):
 tr,te=setdata(s,.5,600);mt=mix(s,cat(tr),0);out=[]
 for a in [3,4]:
  w=start3(s,a);c=roll(w,mt,a,True)[2];out.append([c,*scores(te,roll(w,te,a,False)[0])])
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:x=np.array(list(pool.map(evala,range(309000,309008))))
 np.save('peercheck.npy',x);print(x.mean(0))
