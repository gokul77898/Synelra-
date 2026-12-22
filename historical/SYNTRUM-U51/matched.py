from cycle import *
setup();flags['v']=4096
def probe(s):
 raw=np.load(io.BytesIO(zstd.decompress(Path(f'results/{s}.zst').read_bytes())))
 w,p=network(s);W=lib().state(2);out=[]
 t=tape(s,2,1,482,2)
 def read():return run((raw['u2w'],p),t,trace=True)[2][0,int(t[1][0,0])-1]
 old=read();t[1][0,1]=(int(t[1][0,1])+1)%4;d=abs(read()-old)
 out.extend(d[i:j].sum() for i,j in [(0,12),(12,36),(36,40)])
 for q in [4,7]:
  tr=pick(tape(s,q,480,451,0),slice(0,80));te=tape(s,q,96,452,2)
  for gain in [1,.25,0]:
   u=raw['u2w'];u[:W]*=gain
   l,c,z,_=run((u,p),tr,True,'v',trace=True)
   y=z[:,0,36:40];out.extend([-(y*np.log(y)).sum(1).mean(),scores(te,run((u,p),te)[0],[q])[0]])
 return out
a=np.stack([probe(s) for s in range(297000,297100)])
np.savetxt('matched.csv',a,delimiter=',');print(a.mean(0))
