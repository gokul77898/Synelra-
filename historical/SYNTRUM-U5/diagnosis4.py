"""Supplementary diagnostic only. No registered main results or policies change."""
from verify4 import *
def diagnostic(s):
 load4();v={};raw={}
 r=read4(s);p=r['projection'];te=tuple(r['te'+k] for k in 'qxzc')
 mt=tuple(r['mt'+k] for k in 'qxzc')
 # Reconstruct ordered training blocks from seed, never the shifted probe.
 parts=[tape(s,i,int(2*n),830,0) for i,n in zip(ids,sizes) if i in (0,2)]
 for k,m in [('u3',U),('u4',A)]:
  start=r[k+'soloGw'];w=start.copy()
  def probe(name,x):
   l=act((x.copy(),p),te,m)[0]
   raw[k+name]=compact(te,l)
   for j,y in enumerate(scores(te,l)):v[k+name+TASKS[j]]=y
  probe('before',w)
  for name,t in zip('AC',parts):
   l=act((w,p),t,m,True)[0];raw[k+name+'train']=compact(t,l)
   probe('after'+name,w);raw[k+name+'w']=w.copy()
  for name,sl in [('motor',slice(0,2*W)),('avg',slice(16258,16270)),('pred',slice(4*W,4*W+576))]:
   x=w.copy();x[sl]=start[sl];probe(name,x)
 # Compare against initial gates before any sensory model and offset learning.
 iid=panel(s,841,1,48)
 for k,b in [('initial',network(s)),('unlearn',(r['u4w'],p))]:
  if k=='unlearn':b[0][4*W:4*W+576]=0;b[0][16258:16270]=0
  l,z=trace4(b,iid,A);ll,zz=trace4(b,te,A)
  raw[k+'iid']=z[:,:3,64:76];raw[k+'held']=zz[:,:3,64:76];raw[k+'log']=compact(te,ll)
  for j,y in enumerate(scores(te,ll)):v[k+TASKS[j]]=y
  for j in range(3):
   c=np.stack([z[iid[0]==q,j,64:76].astype(float).mean(0) for q in ids])
   y=np.array(ids)[np.argmin(((zz[:,None,j,64:76]-c)**2).sum(2),axis=1)]
   v[k+str(j+1)]=float((y==te[0]).mean())
 prefix=Path('extra4')/str(s)
 buf=io.BytesIO();np.savez(buf,**raw);prefix.with_suffix('.zst').write_bytes(zstd.compress(buf.getvalue(),level=1))
 prefix.with_suffix('.json').write_text(json.dumps(v))
 return v
if __name__=='__main__':
 Path('extra4').mkdir(exist_ok=True);rows=[];d=[]
 for s in range(314000,314100):
  path=Path(f'extra4/{s}.json');check=Path(f'verified4/{s}.json')
  while not check.exists():time.sleep(3)
  rows.append(json.loads(path.read_text()) if path.exists() else diagnostic(s))
  d.append(json.loads(check.read_text())['v']['u4gates3'])
  print(s,flush=True)
 v={k:np.array([r[k] for r in rows]) for k in rows[0]}
 x={k+'loss':v[k+'beforeG']-v[k+'afterCG'] for k in ['u3','u4']}
 for tag in ['motor','avg','pred']:x[tag+'gain']=v['u4'+tag+'G']-v['u4afterCG']
 for tag in ['initial','unlearn']:x[tag+'decode']=np.array(d)-v[tag+'3']
 stats(v,x,'extra4')
