"""Examiner-only, exploratory intervention on C, using recorded intensities."""
from trial51 import *
def locate(s):
 load51();path=Path(f'runs51/{s}.json')
 blob=path.with_suffix('.zst').read_bytes()
 assert digest(blob)==json.loads(path.read_bytes())['hash']
 r=np.load(io.BytesIO(zstd.decompress(blob)))
 t=pick(tuple(r['te'+h] for h in 'qrzx'),r['teq']==2)
 assert (t[1][:,0]==5).all()
 fn=core.lib().diagnostic51;fn.argtypes=[ct.c_void_p];fn.restype=None
 row={}
 for k,m in [('regulate',STREAM),('full',ALL)]:
  b=(r[k+'singleCw'],r['p']);l,z=trace4(b,t,A|m)
  assert np.array_equal(compact(t,l),r[k+'singleCheldlog'])
  g=z[:,:,79].astype(float).copy(order='C')
  def play(h):
   fn(h.ctypes.data)
   try:
    v=act((b[0].copy(),b[1]),t,A|m)[0]
    return scores(t,v,[2])[0],(v[:,:,1]!=l[:,:,1]).sum()
   finally:fn(None)
  row[k+'intact'],row[k+'diff']=play(g)
  row[k+'none']=play(g*0)[0]
  for j in range(5):
   tag=k+str(j);h=g.copy();h[:,j]=0
   row[tag+'intensity']=g[:,j].mean()
   row[tag+'alarm']=(g[:,j]>.5).mean()
   row[tag+'omit']=play(h)[0];row[tag+'only']=play(g-h)[0]
 return row
if __name__=='__main__':
 with ProcessPoolExecutor(3) as p:rows=list(p.map(locate,range(318000,318100)))
 with open('evidence/locate51.csv','w') as f:
  w=csv.writer(f);w.writerow(['seed',*rows[0]])
  for s,r in enumerate(rows,318000):w.writerow([s,*r.values()])
 for k in rows[0]:print(k,np.mean([r[k] for r in rows]))
