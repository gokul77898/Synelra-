from execute3 import *
def probe(s):
 load3();d=Path('../SYNTRUM-U3/runs')/f'{s}_4.zst'
 assert hashlib.sha256(d.read_bytes()).hexdigest()+'  runs/'+d.name in Path('../SYNTRUM-U3/U3_SHA256SUMS.txt').read_text()
 r=np.load(io.BytesIO(zstd.decompress(d.read_bytes())))
 te=mix(s,cat([tape(s,i,96,711,2) for i in ids]),95)
 p=r['projection'];w=r['thirdw'];out=[]
 def score(t=te,m=U,x=w):
  l=act((x.copy(),p),t,m)[0];out.append(scores(t,l));return l
 assert np.array_equal(compact(te,score()),r['thirdlog'])
 score(m=U+16)
 z=np.random.default_rng(s).integers(3,size=te[2].shape,dtype='u1');score(t=(te[0],te[1],z,te[3]))
 score(t=(te[0],te[1],np.repeat(te[2][:1],len(z),0),te[3]))
 x=w.copy();x[:W]*=.5;score(x=x)
 for q in TASKS:
  x=w.copy();x[:2*W]=r['thirdsolo'+q+'w'][:2*W];score(x=x)
  x=w.copy();x[16258:16270]=r['thirdsolo'+q+'w'][16258:16270];score(x=x)
 # identical prior state, initial cue and noise across four different worlds
 traces=[]
 for q in (1,2,3,5):
  t=tape(s,q,1,766,2);t[1][0,1]=s%4;t[3][0]=te[3][0]
  traces.append(act((w.copy(),p),t,U+16)[2][0,0,:76])
 assert np.array_equal(traces,np.repeat([traces[0]],4,axis=0))
 return out
if __name__=='__main__':
 z=np.array([probe(i) for i in range(310000,310008)])
 np.save('before4.npy',z);v=z.mean(0);print(v[:5],np.diag(v[5::2]),np.diag(v[6::2]))
