"""Exploratory switch cost, actual shifted task order never exposed to the agent."""
from reference3 import *
import csv
def work(s,f):
 raw=get(s,f)
 t=mix(s,cat([tape(s,i,96,711,2) for i in ids]),95)
 q=t[0];change=np.r_[False,q[1:]!=q[:-1]]
 start=np.r_[0,np.cumsum(t[1][:,0])[:-1]].astype(int)
 result=[]
 for a in ['third','orig','second','blind']:
  r=.01*np.add.reduceat(raw[a+'log'][:,2],start)
  for i in ids:
   x=r/(t[1][:,0] if i==5 else units[i]);mask=(q==i)&(np.arange(len(q))!=0)
   result.append([s,f,a,dv.TASKS[i],int((mask&change).sum()),int((mask&~change).sum()),x[mask&change].mean(),x[mask&~change].mean()])
 return result
if __name__=='__main__':
 with open('switches.csv','w') as file:
  out=csv.writer(file);out.writerow(['seed','exposure','arm','task','switch_n','repeat_n','switch','repeat'])
  for s in range(310000,310100):
   for f in [1,4]:
    while not Path(f'runs/{s}_{f}.json').exists():time.sleep(5)
    out.writerows(work(s,f));file.flush()
