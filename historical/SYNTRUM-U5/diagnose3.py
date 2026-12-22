from unified.study import *
from unified.diagnose import signals
def test(s):
 tr,te=setdata(s,.5,500);b=network(s);run(b,mix(s,cat(tr),0),True)
 features=[];sat=[];over=[]
 for t in (cat(tr),te):
  x=signals(t[2]);features.append(x)
  if t is te:
   for q in ids:
    u=pick(t,t[0]==q);l,m,z,w=run((b[0].copy(),b[1]),u,trace=True,support=True)
    p=z[:,:,36:40].max(2);sat.append((p[p>0]>.95).mean())
    over.append(w/np.linalg.norm(w))
 x,y=features;centers=np.stack([x[cat(tr)[0]==q].mean(0) for q in ids])
 def decode(x,q):
  lab=np.array(ids)[np.sum((x[:,None]-centers)**2,2).argmin(1)]
  return [(lab[q==i]==i).mean() for i in ids]
 return centers,decode(x,cat(tr)[0]),decode(y,te[0]),sat,np.array(over)@np.array(over).T,scores(te,run(b,te)[0])
if __name__=='__main__':
 r=list(zip(*[test(i) for i in range(308000,308006)]));np.savez('diagnosis.npz',*r)
 for v in r:print(np.round(np.mean(v,0),3))
