"""Collect the preregistered lag control fields omitted from the isolated-task loop."""
from trial52 import *
def extra(s):
 path=Path('lag52')/f'{s}.json'
 if path.exists():
  assert digest(path.with_suffix('.zst').read_bytes())==json.loads(path.read_bytes())['shaLag']
  return
 tic=time.process_time();load51();mc=arms['both'];v={};raw={}
 def fit(k,seq,b):
  l,_,_=play(b,seq,*mc,learn=True,lag=True)
  raw[k+'w']=b[0].copy();raw[k+'hash']=frozen(b);raw[k+'train']=l
 def probe(k,seq,b):
  l=play(clone(b),seq,*mc)[0];raw[k+'log']=l
  return l
 b=spawn(s);raw['p']=b[1]
 fit('lagC',prepare(tape(s,2,2400,1005,0),s,2),b)
 tc=tape(s,2,96,1006,2)
 # Reproduce the exact individual held order used by setdata.
 ids2=np.random.default_rng([s,291006,95]).permutation(6*96)
 def ordered(t,i):return pick(t,ids2[ids2//96==i]%96)
 l=probe('lagC',prepare(ordered(tc,2),s,4),b)
 v['lagCsolo']=l[4::5,2].mean().item();v['lagCfalse']=(l[3::5,3]>.5).mean()
 b=spawn(s);fit('lagD',prepare(tape(s,3,2400,1005,0),s,3),b)
 l=probe('lagD',prepare(ordered(tape(s,3,96,1006,2),3),s,7),b);v['lagDheld']=l[4::5,2].mean().item()
 fit('extended',delayed(s,True)[0],b)
 for h,noisy in [('quiet',False),('distract',True)]:
  data,d,st,en=delayed(s,False,noisy);l=probe(h,data,b)
  a=metrics(l,d,st,en);v['lagD'+h+'acc']=a[:,1].mean();v['lagD'+h+'event']=a[:,3].mean()
 buf=io.BytesIO();np.savez(buf,**raw);out=zstd.compress(buf.getvalue(),level=1)
 path.with_suffix('.zst').write_bytes(out)
 v['shaLag']=digest(out);v['lagExtraCPU']=time.process_time()-tic
 path.with_suffix('.tmp').write_text(json.dumps(v));path.with_suffix('.tmp').replace(path)
if __name__=='__main__':
 for s in [*ranges['final'],*ranges['rep']]:
  extra(s);print(s,flush=True)
