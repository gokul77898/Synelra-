from common5 import *
def job(s):
 load5();tr,te=setdata(s,2,920);mt=mix(s,cat(tr),0);b=network(s);act(b,mt,A,True)
 t=pair5(s);out=[]
 for m in [0,J,J+SLOW+T,J+SLOW+T+F,J+SLOW+E+T,J+SLOW+E+T+F,J+SLOW+E+C+T+F]:
  out.append(test(b,t,m)[0])
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:v=np.stack(list(p.map(job,range(315000,315008))))
 np.save('devb.npy',v);print(v.mean(0).round(3))
