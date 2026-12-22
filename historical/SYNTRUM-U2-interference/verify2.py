from cycle import *
from unified.diagnose import signals
def verify(s):
 file=Path(f'results/{s}.zst')
 while not file.with_suffix('.json').exists(): time.sleep(1)
 raw=np.load(io.BytesIO(zstd.decompress(file.read_bytes())))
 tr,te=setdata(s,.5);net=network(s);p=net[1];W=lib().state(2)
 if s==297000:
  run(net,mix(s,cat(tr),0),True)
  assert np.array_equal(net[0],raw['u1w'])
  setup()
 centers=np.stack([signals(t[2]).mean(0) for t in tr])
 label=((signals(te[2])[:,None]-centers)**2).sum(2).argmin(1)
 row=[(np.array(ids)[label]==te[0]).mean()]
 for k in ['u1','u2','u1fix','u2fix','u1seq5','u2seq5','u1block5','u2block5']:
  flags['v']=4096*int('2' in k)+int('fix' in k)
  l=run((raw[k+'w'],p),te,False,'v')[0]
  assert np.array_equal(compact(te,l),raw[k+'log'])
 for i,q in enumerate(TASKS):
  w=raw['u2w'];w[:2*W]=raw['u2solo'+q+'w'][:2*W]
  t=pick(te,te[0]==ids[i]);row.append(scores(t,run((w,p),t)[0],[ids[i]])[0])
 for q in 'EH':
  for a in ['fresh','prior','other','random']:
   y=raw['u2'+a+'80'+q+'z'][:,0,36:40]
   row.append(-(y*np.log(y)).sum(1).mean())
 t=pick(te,np.where(te[0]==1)[0][:1])
 def read():return run((raw['u2w'],p),t,trace=True)[2][0]
 z=read();t[1][0,1]=(int(t[1][0,1])+1)%4
 d=abs(z-read())
 row.extend(d[t[1][0,0]-1,i:j].sum() for i,j in [(0,12),(12,36),(36,40)])
 return row
if __name__=='__main__':
 a=np.array([verify(s) for s in range(297000,297100)])
 np.savetxt('checks.csv',a,delimiter=',');print(a.mean(0))
