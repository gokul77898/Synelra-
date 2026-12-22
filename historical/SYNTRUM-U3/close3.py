from analyse3 import *
from pathlib import Path
import csv
def metrics():
 print('Monitors')
 for a in ['resources3','check-resources','switch-resources','equal-resources']:
  r=np.loadtxt(a+'.log');print(a,'elapsed',round(r[-1,0]-r[0,0],2),'MiB',r[:,2].max()/1024,'GiB free',r[:,3].min()/1024**3)
 def directory(p):
  return sum(f.stat().st_size for f in Path(p).glob('*') if f.is_file())
 for a in ['runs','checks','equal']:print(a,directory(a))
 for f in [1,4]:
  v=collect(f)
  print('exposure',f,'worker CPU',v['worker'].sum(),'peak worker',v['rss'].max()/1024**2)
  print('swap',v['thirdgrowth'].mean())
  for q in TASKS:
   b=v['chance'+q] if q!='A' else 0
   print(q,round(np.mean(v['third'+q]-b),4),'switch gap',end=' ')
   with open('switches.csv') as fd:
    a=np.array([float(row['switch'])-float(row['repeat']) for row in csv.DictReader(fd) if row['task']==q and row['arm']=='third' and int(row['exposure'])==f])
   assert len(a)==100 and np.isfinite(a).all()
   print('%.4f'%a.mean())
  print('all margins individuals',sum(np.all([v['third'+q]-.9*v['thirdsolo'+q+q]-.1*(v['chance'+q] if q!='A' else 0)>0 for q in TASKS],axis=0)))
 rows=[json.loads(p.read_text()) for p in Path('equal').glob('*.json')];assert len(rows)==100
 for q in 'EH':
  for k in ['fresh','near','other','random']:
   x=np.array([r[q+k] for r in rows]);print(q,k,x.mean(),sum(x==481))
if __name__=='__main__':metrics()
