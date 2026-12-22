"""Independent numerical checks of data provenance, restart and synaptic updates."""
from trial52 import *
def unpack(s):
 path=Path(f'runs52/{s}.json');v=json.loads(path.read_bytes())
 z=path.with_suffix('.zst').read_bytes();assert digest(z)==v['sha']
 return v,np.load(io.BytesIO(zstd.decompress(z)))
def attribution(log,events):
 fired=np.flatnonzero(events[:,4]>=0); ix=events[fired,4];target=events[fired,5]
 assert np.array_equal(log[fired,2],(log[ix,1]==target))
 # Only the source can alter this payoff. Test each possible alternate action.
 assert np.all(((np.arange(4)==target[:,None]).sum(1))==1)
 return fired-ix,log[fired,4],log[fired,5],log[ix,1],log[fired,2]
def synapses(r,k):
 z=r[k+'diag'][:126];l=r[k+'detailed'][:126]
 assert np.all(l[2::3,2]==r['oldDtrain'][2:126:3,2]) if k=='oldD' else True
 drive=z[:,:48];tag=z[:,48:96];used=z[:,96:144]
 pre=z[:,144:192];post=z[:,192:240]
 assert np.array_equal(pre[1:],post[:-1])
 assert np.allclose(z[:,252:256],l[:,12:16])
 old=pre[0];mask=old!=0
 credit=np.zeros(48);prev=np.zeros(48);e0=e1=0
 for i,x in enumerate(l):
  latent=prev*x[6]*(1-x[3] if k!='bothD' else 1)+drive[i]
  e0=max(e0,float(np.max(abs(latent-tag[i]))))
  age=int(x[4]);assert 0<=age<=i and l[i-age,1]==x[5]
  candidate=tag[i]+x[7]*(drive[i-age]-tag[i])
  assert np.allclose(candidate,used[i],atol=2e-7)
  w=np.clip(pre[i]+.043*mask*x[2]*used[i]/(1+300*credit),-4,4)
  e1=max(e1,float(np.max(abs(w-post[i]))))
  credit=.9999*credit+.0001*np.minimum(1,abs(drive[i]*pre[i]))
  prev=tag[i]
 assert e0<2e-7 and e1<1.e-12,(e0,e1)
 ii=np.flatnonzero(l[:,2]>0)
 # monitor the alignment with the actual causal motor-gradient vector
 h=drive[ii-2]*mask;dx=post[ii]-pre[ii]
 norm=np.linalg.norm(h,axis=1)
 assert len(ii)>0
 return [len(ii),e0,e1,float(np.mean(np.linalg.norm(dx,axis=1))),float(np.mean((dx*h).sum(1)/np.maximum(norm,1e-20))),float(np.mean(np.linalg.norm(tag[ii],axis=1))),float(np.mean(l[ii,4]==2))]
def check(s):
 load51();v,r=unpack(s);p=r['p'];assert np.array_equal(p,network(s)[1])
 n=0;count=0
 for key in r.files:
  if key.endswith('sha'):
   w=r[key[:-3]+'w'];assert frozen((w,p))==r[key].item() and np.isfinite(w).all();n+=1
 def data(k):
  return r[k+'q'],r[k+'r'],np.zeros((len(r[k+'q']),24,4),'B'),r[k+'c']
 t=data('test');mt=data('train');held=prepare(t,s,10)
 assert {x[:51].tobytes() for x in t[1][t[0]==0]}.isdisjoint(x[:51].tobytes() for x in mt[1][mt[0]==0])
 for k,mc in [('old',arms['old']),('both',arms['both'])]:
  w=r[k+'mixw'];l=play((w,p),held,*mc)[0]
  assert np.array_equal(l,r[k+'frozenlog']);count+=1
  for name,h in [('quiet','cleanD'),('distract','noisyD')]:
   a=delayed(s,False,h=='noisyD')[0]
   assert np.array_equal(a[4],r[h+'events'])
   w=r[k+'Dextendedw'];l=play((w,p),a,*mc)[0]
   assert np.array_equal(l,r[k+'D'+name+'log']);count+=1
   d,age,selected,source,success=attribution(l,a[4])
   assert (age==d).mean()==v[k+'D'+name+'event'] and (selected==source).mean()==v[k+'D'+name+'action']
   # Remove private labels and substitute the same payoffs in this examiner-only replay.
   blank=a[4].copy();blank[:,4:]=-1
   flat=(*a[:4],blank,l[:,2].astype(float))
   assert np.array_equal(l,play((r[k+'Dextendedw'],p),flat,*mc)[0]);count+=1
 # Verify exact U5.1 semantics on long mixed trajectories as well as independent C.
 if s in [320000,320049,320099,321000,321019]:
  a=spawn(s);l=act(a,mt,A|ALL,True)[0]
  assert np.array_equal(a[0][:16271],r['oldmixw'][:16271])
  assert np.array_equal(np.r_[a[0][:16271],a[0][16751:]],r['oldmixw'][:-480])
  assert np.array_equal(compact(mt,l)[:,1],r['oldmixtrain'][:,1])
  c=spawn(s);data=prepare(mt,s,9)
  num=len(mt[0])//2;mid=mt[1][:num,0].sum(dtype=int)
  for ix,jx in [(slice(0,num),slice(0,mid)),(slice(num,None),slice(mid,None))]:
   play(c,tuple([data[0][ix],data[1][ix],data[2][jx],data[3][jx],None,None]),*arms['both'],learn=True)
   c=tuple(np.frombuffer(w.tobytes(),dtype='d').reshape(w.shape).copy() for w in c)
  assert np.array_equal(c[0],r['bothmixw'])
 return [s,n,count,*[m for k in ['oldD','creditD','bothD'] for m in synapses(r,k)]]
if __name__=='__main__':
 cols=['nPaid','tagError','weightError','magnitude','aligned','traceNorm','event']
 print(','.join(['seed','hashes','checks']+[k+h for k in ['old','credit','both'] for h in cols]),flush=True)
 for s in [*ranges['final'],*ranges['rep']]:
  if 'follow' in sys.argv:
   while not Path(f'runs52/{s}.json').exists():
    for fn in ['final52.log','rep52.log']:
     if Path(fn).exists() and 'Traceback' in Path(fn).read_text():raise RuntimeError(fn)
    time.sleep(4)
  print(','.join(map(str,check(s))),flush=True)
