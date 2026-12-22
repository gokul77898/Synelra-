from peers3 import *
U=M+4096
def val(s):
 load3();tr,te=setdata(s,.5,600);mt=mix(s,cat(tr),0);d=[]
 for m in [0,4096,4096+R,U+P,U,U+TEMP]:
  b=network(s);act(b,mt,m,True);d.append([m,*scores(te,act(b,te,m)[0])])
 for a in [3,4]:
  w=start3(s,a);roll(w,mt,a,True);d.append([a,*scores(te,roll(w,te,a,False)[0])])
 return d
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:x=np.array(list(pool.map(val,range(309000,309008))))
 np.save('val3.npy',x)
 for row in x.mean(0):print(int(row[0]),np.round(row[1:],3))
