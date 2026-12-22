from study4 import *
J=4194304;T=524288;F=1048576;C=65536;E=262144;PROT=2097152;SLOW=8388608
def load5():
 l=ct.CDLL(str(Path('brain5.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
def pair5(s):
 a=cat([tape(s,i,60,900,2) for i in ids])
 pairs=[(i,j) for i in range(6) for j in range(6) if i!=j]*6
 np.random.default_rng([s,922]).shuffle(pairs)
 n=np.arange(6)*60;idx=[]
 for pair in pairs:
  for q in pair:idx.append(n[q]);n[q]+=1
 return pick(a,idx)
def test(b,t,m):
 l,z=trace4(b,t,A+m)
 sec=pick(t,slice(1,None,2))
 y=scores(sec,l[1::2])
 first=pick(t,slice(0,None,2));x=scores(first,l[::2])
 mask=np.arange(24)[None,:]<t[1][:,:1]
 fire=z[:,:,79]>.5
 fa=fire[mask&(np.arange(24)>0)].mean();tp=fire[1::2,0].mean()
 return np.r_[y,x,tp,fa],l,z
def dev(s):
 load5()
 file=Path('../SYNTRUM-U4/data4')/f'{s}.zst'
 data=file.read_bytes();assert hashlib.sha256(data).hexdigest()==json.loads(file.with_suffix('.json').read_text())['sha']
 r=np.load(io.BytesIO(zstd.decompress(data)));b=(r['u4w'],r['projection']);t=pair5(s)
 modes=[0,J,J+T,J+T+F,J+C+T,J+C+T+F,J+E+T,J+E+F+T]
 d=[test(b,t,m)[0] for m in modes]
 return d
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:d=np.array(list(pool.map(dev,range(314000,314008))))
 np.save('dev5.npy',d);print(np.round(d.mean(0),3))
