"""Post-hoc C-only diagnostic, paired cue identities, training-length vs shifted delay."""
from trial51 import *
def lengthcheck(s):
 load51()
 path=Path(f'runs51/{s}.json');blob=path.with_suffix('.zst').read_bytes()
 assert digest(blob)==json.loads(path.read_bytes())['hash']
 raw=np.load(io.BytesIO(zstd.decompress(blob)))
 t=pick(tuple(raw['te'+h] for h in 'qrzx'),raw['teq']==2)
 train=raw['fullsingleCtrain'][:,0]
 def triples(x):return int((np.convolve((x==0).astype(int),np.ones(3),'valid')==3).sum())
 assert len(train)==7200 and triples(train)==0
 row={'training_triples':triples(train)}
 for n in (3,4,5,6):
  seq=tuple(x.copy() for x in t)
  seq[1][:,0]=n
  # Keep the race clocks at the final decision identical across lengths.
  if n!=5:
   seq[3][:,n-1]=t[3][:,4]
   if n>5:seq[3][:,4]=t[3][:,5]
  for k,m in [('intact',ALL),('cut',ALL^REG^CLEAR)]:
   l,z=trace4((raw['fullsingleCw'],raw['p']),seq,A|m)
   if n==5 and k=='intact':assert np.array_equal(compact(seq,l),raw['fullsingleCheldlog'])
   row[k+str(n)]=scores(seq,l,[2])[0]
   if k=='intact':
    row['triples'+str(n)]=triples(compact(seq,l)[:,0])
    row['any_alarm'+str(n)]=(z[:,:n,79]>.5).any(1).mean()
    row['fourth_alarm'+str(n)]=(z[:,3,79]>.5).mean() if n>=4 else None
 return row
if __name__=='__main__':
 with ProcessPoolExecutor(3) as p:rows=list(p.map(lengthcheck,range(318000,318100)))
 with open('evidence/duration51.csv','w') as f:
  w=csv.writer(f);w.writerow(['seed',*rows[0]])
  for s,r in enumerate(rows,318000):w.writerow([s,*r.values()])
 for k in rows[0]:
  if rows[0][k]!=None:print(k,np.mean([r[k] for r in rows]))
