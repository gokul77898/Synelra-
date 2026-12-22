from reference3 import *
from unified.diagnose import signals
def audit(s,f):
 load3();raw=get(s,f);p=raw['projection'];w=raw['thirdw']
 assert np.array_equal(p,network(s)[1])
 te=mix(s,cat([tape(s,i,96,711,2) for i in ids]),95)
 rows={};cost=time.process_time()
 for a,m in [('third',U),('orig',0),('second',4096),('static',U+1),('randomgate',R+4096),('positive',U+P),('regulated',U+TEMP),('thirdblock5',U),('thirdseq5',U),('thirdseq9',U)]:
  x=raw[a+'w'];rows[a]=guard(x,p)
  l,_,z,_=act((x,p),te,m)
  assert np.array_equal(compact(te,l),raw[a+'log'])
  assert np.array_equal(z,raw[a+'z'])
 for a,m in [('rnn',3),('gru',4)]:
  l=roll(raw[a+'w'],te,m,False)[0];assert np.array_equal(compact(te,l),raw[a+'log'])
 for i in ids:
  t=pick(te,np.where(te[0]==i)[0][:1])
  z=act((w.copy(),p),t,U)[2]
  t[1][:,80:84]=np.roll(t[1][:,80:84],1,1)
  diff=np.flatnonzero(z[0,0]!=act((w.copy(),p),t,U)[2][0,0]);assert set(diff)<=set([76,77]);rows["outcome"+str(i)]=diff.tolist()
 # chronological first-trial motor confidence from stored pre-action probabilities
 for a in ['third','orig','second','regulated']:
  z=raw[a+'z'][:,0,36:40]
  rows[a+'sat']=float((z.max(1)>.95).mean())
 # same contacts under the calibration contexts
 site=raw['cutindex'];gates0=raw['context'];g=gates0[:,:,(site//4-524)//36]
 rows['gateSD']=float(g.mean(1).std(0).mean())
 rows['opposite']=float(((g.mean(1).min(0)<0)&(g.mean(1).max(0)>0)).mean())
 rows['site']=int(site[0]);rows['g']=g[:,:,0].mean(1).tolist()
 if f==4:
  # Probe decodability with train-only centroids and frozen U3 gate responses.
  t=raw['stim'];q=raw['q'];held=te[2];y=te[0]
  def centroid(a,b):
   c=np.stack([a[q==i].mean(0) for i in ids])
   d=np.sum((b[:,None]-c)**2,2).argmin(1)
   return [(d[y==i]==j).mean().item() for j,i in enumerate(ids)]
  rows['passive']=centroid(signals(t),signals(held))
  # exact native gate extraction per 8 examples
  def extract(t):
   return np.vstack([act((w.copy(),p),pick(t,slice(i,i+8)),U)[2][:,0,64:76] for i in range(0,len(t[0]),8)])
  cal=cat([tape(s,i,24,713,1) for i in ids])
  q=cal[0]
  rows['gate_decode']=centroid(extract(cal),extract(te))
 rows['cpu']=time.process_time()-cost
 return rows
if __name__=='__main__':
 Path('checks').mkdir(exist_ok=True)
 for s in range(310000,310100):
  for f in [1,4]:
   path=Path(f'checks/{s}_{f}.json')
   if path.exists():continue
   while not Path(f'runs/{s}_{f}.json').exists():time.sleep(3)
   path.write_text(json.dumps(audit(s,f)));print(s,f,flush=True)
