from trial51 import *
def check(s):
 path=Path(f'../SYNTRUM-U51/runs51/{s}.json')
 x=path.with_suffix('.zst').read_bytes();assert digest(x)==json.loads(path.read_bytes())['hash']
 r=np.load(io.BytesIO(zstd.decompress(x)));l=r['fulltrain']
 paid=np.flatnonzero(l[:,2]>0)
 pick=np.arange(64)
 for n in range(65,len(paid)+1):
  h=n*2654435761&0xffffffff;h=(h^(h>>16))*2246822519&0xffffffff;h^=h>>13
  if h%n<64:pick[h%n]=n-1
 ii=paid[pick];end=r['mtr'][:,0].cumsum(dtype=int)
 a=r['fullw'][23743:23999].reshape(64,4).argmax(1)
 assert np.array_equal(l[ii,1],a)
 ep=end.searchsorted(ii,side='right')
 sel=r['mtq'][ep]==3
 assert np.array_equal(end[ep[sel]]-1,ii[sel])
 return [s,sum(sel),sum(l[ii[sel]-2,1]==a[sel]),sum(ii[sel]-2==ii[sel])]
if __name__=='__main__':
 a=np.array([check(s) for s in range(318000,318100)]);np.savetxt('history52.csv',a,fmt='%d',delimiter=',');print(a.sum(0))
