"""Exploratory held replays after the registered run. Leave final data untouched."""
from analyze51 import *
def audit(s):
 load51();path=Path(f'runs51/{s}.json');blob=path.with_suffix('.zst').read_bytes()
 assert digest(blob)==json.loads(path.read_bytes())['hash']
 r=np.load(io.BytesIO(zstd.decompress(blob)));q=r['mtq'];lens=r['mtr'][:,0].astype(int)
 start=np.cumsum(lens)-lens
 out={}
 for k in ['mixed','full']:
  log=r[k+'train']
  positive=np.flatnonzero(log[:,2]>0)
  chosen=np.arange(64)
  for n in range(65,len(positive)+1):
   h=n*2654435761&0xffffffff;h=(h^(h>>16))*2246822519&0xffffffff;h^=h>>13
   j=h%n
   if j<64:chosen[j]=n-1
  slots=positive[chosen]
  w=r[k+'w'];idx=core.lib().state(1)-2112-1
  assert w[idx]==len(positive)
  a=w[idx-256:idx].reshape(64,4).argmax(1)
  assert np.array_equal(log[slots,1],a)
  for group,ii in [('bank',slots),('paid',positive)]:
   ep=np.searchsorted(start,ii,side='right')-1;ix=q[ep]==3
   assert np.all(ii[ix]==start[ep[ix]]+lens[ep[ix]]-1)
   out[k+group+'D']=int(sum(ix))
   out[k+group+'same']=int(sum(log[start[ep[ix]],1]==log[ii[ix],1]))
 te=tuple(r['te'+h] for h in 'qrzx')
 for c in [2,3]:
  h=dv.TASKS[c];t=pick(te,te[0]==c)
  for k,m in STREAMS.items():
   tag=k+'single'+h
   for name,mode in [('orig',m),('swap',m^REG^CLEAR)]:
    l,z=trace4((r[tag+'w'],r['p']),t,A|mode)
    if name=='orig':assert np.array_equal(compact(t,l),r[tag+'heldlog'])
    label=h+k+name
    out[label]=scores(t,l,[c])[0]
    for pos in [0,1,4]:
     out[label+'alarm'+str(pos)]=(z[:,pos,79]>.5).mean()
     out[label+'inten'+str(pos)]=z[:,pos,79].mean()
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as p:rows=list(p.map(audit,range(318000,318100)))
 with open('evidence/audit51.csv','w') as f:
  w=csv.writer(f);w.writerow(['seed',*rows[0]])
  for s,r in enumerate(rows,318000):w.writerow([s,*r.values()])
 for k in rows[0]:print(k,np.mean([r[k] for r in rows]))
