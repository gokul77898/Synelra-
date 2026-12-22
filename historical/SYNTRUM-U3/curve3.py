from analyse3 import *
import csv
with open('acquisition.csv','w') as file:
 out=csv.writer(file);out.writerow(['exposure','arm','task','fraction','mean','lo','hi'])
 for f in [1,4]:
  cells={}
  for s in range(310000,310100):
   raw=np.load(io.BytesIO(zstd.decompress(Path(f'runs/{s}_{f}.zst').read_bytes())))
   rows=raw['rows'];q=raw['q'];start=np.r_[0,np.cumsum(rows[:,0])[:-1]]
   for arm in ['third','second','orig','rnn','gru']:
    a=raw[arm+'train'];total=np.add.reduceat(a[:,2],start.astype(int))*.01
    for i in ids:
     val=total[q==i]/units[i]
     cells.setdefault((arm,dv.TASKS[i]),[]).append([x.mean() for x in np.array_split(val,10)])
  rng=np.random.default_rng(750);bs=rng.multinomial(100,np.full(100,.01),size=10000)/100
  for k,r in cells.items():
   for i,(m,l,h) in enumerate(zip(np.mean(r,0),*np.quantile(bs@r,[.025,.975],axis=0))):
    out.writerow([f,*k,(i+1)/10,m,l,h])
