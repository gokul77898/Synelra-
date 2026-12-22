from val3 import *
from shutil import disk_usage
W=3920
def job(pair):
 s,f=pair
 dest=Path('runs')/f'{s}_{f}'
 if dest.with_suffix('.json').exists():return 'resumed '+dest.name
 assert disk_usage('.').free>5e9
 load3();tic=time.process_time();v={};raw={}
 tr,te=setdata(s,f/2,710);mt=mix(s,cat(tr),0)
 rng=np.random.default_rng([s,719]);cap=.06*f
 def attach(k,t,l,qs=ids):
  for q,y in zip(qs,scores(t,l,qs)):v[k+dv.TASKS[q]]=float(y)
  raw[k+'log']=compact(t,l)
 def test(k,b,m=U,t=te,qs=ids):
  l,c,z,_=act((b[0].copy(),b[1]),t,m)
  attach(k,t,l,qs);raw[k+'z']=z
 def fit(k,b,t,m=U):
  l,c,z,_=act(b,t,m,True)
  raw[k+'train']=compact(t,l);raw[k+'w']=b[0].copy();raw[k+'activity']=z
  v[k+'cpu']=float(c[0])
 def restore(w,old):
  x=w.copy();x[:2*W]=old[:2*W];return x
 test('chance',network(s),128);test('blank',network(s),32)
 for a,m in [('third',U),('orig',0),('second',4096)]:
  for i,q in enumerate(ids):
   b=network(s);k=a+'solo'+TASKS[i]
   fit(k,b,tr[i],m);test(k,b,m,pick(te,te[0]==q),[q])
  b=network(s);cpu=0;logs=[];hits=False
  for j in range(0,len(mt[0]),60):
   t=pick(mt,slice(j,j+60));l,c,z,_=act(b,t,m,True);cpu+=c[0];logs.append(compact(t,l))
   if not hits and cpu>=cap:
    test(a+'cap',b,m);v[a+'capcpu']=cpu;v[a+'capn']=j+60;hits=True;raw[a+'capw']=b[0].copy()
   if (j+60)%(len(mt[0])//2)==0:test(a+str(j+60),b,m)
  assert hits
  raw[a+'train']=np.vstack(logs);raw[a+'w']=b[0].copy();test(a,b,m);v[a+'cpu']=cpu;v[a+'growth']=b[0][4*W+577]
  if a=='third':main=b
  if a=='orig':continue
  for schedule,order in [('seq',list(range(6))+[2,0,4,1]),('block',rng.permutation(6) if a=='third' else raw['order'])]:
   if schedule=='block':raw['order']=order
   b=network(s);damage=[];gain=[]
   for j,i in enumerate(order):
    k=a+schedule+str(j);old=b[0].copy()
    t=tr[i] if j<6 else tape(s,ids[i],len(tr[i][0])//4,730+j,0)
    fit(k,b,t,m);test(k,b,m)
    if schedule=='seq' and 0<j<6:
     test(k+'prev',(restore(b[0],old),b[1]),m)
     effects=np.array([v[k+q]-v[k+'prev'+q] for q in TASKS])
     damage.extend(np.maximum(0,-effects[:j])/np.array([4,1,1,1,1,1])[:j]);gain.append(effects[i]/(4 if i==0 else 1))
   if schedule=='seq':v[a+'damage']=float(np.mean(damage));v[a+'gain']=float(np.mean(gain))
 for a,z in [('rnn',3),('gru',4)]:
  w=start3(s,z);l,n,c=roll(w,mt,z,True,cap);v[a+'capcpu']=c;v[a+'capn']=n
  raw[a+'capw']=w.copy();attach(a+'cap',te,roll(w,te,z,False)[0]);assert n<len(mt[0])
  l2,n2,c2=roll(w,pick(mt,slice(n,None)),z,True);v[a+'cpu']=c+c2
  raw[a+'train']=compact(mt,np.concatenate([l,l2]));raw[a+'w']=w
  attach(a,te,roll(w,te,z,False)[0])
 for k,m in [('plain',4096+268435456),('static',U+1),('randomgate',R+4096),('positive',U+P),('shuffled',U+64),('regulated',U+TEMP)]:
  b=network(s);fit(k,b,mt,m);test(k,b,m&~64)
 for k,m in [('off',4096),('perm',U+524288),('norec',U+8),('blind',U+16),('notime',U+2)]:
  test(k,main,m)
 w,p=main;x=w.copy();x[core.lib().state(1):]=0;test('reset',(x,p))
 x=w.copy();ix=np.where(w[W:2*W])[0];x[ix]=rng.permutation(w[ix]);test('scrambled',(x,p))
 cal=[];gates=[]
 for i in ids:
  t=tape(s,i,24,711+2,1);l,c,z,u=act((w.copy(),p),t,U,support=True)
  cal.append(u/(1e-18+u.sum()));gates.append(z[:,0,64:76])
 raw['cal']=np.array(cal);raw['context']=np.array(gates)
 # Select shared modulated contacts from the gate-product region.
 rank=np.sort(raw['cal'],axis=0)[-2];hot=np.argsort(-rank[2096:3824])[:32]+2096
 assert np.min(rank[hot])>0
 active=np.flatnonzero(w[W:2*W]);pool=active[~np.isin(active,hot)];matched=[]
 for h in hot:
  j=np.argmin(abs(abs(w[pool])-abs(w[h])));matched.append(pool[j]);pool=np.delete(pool,j)
 for k,group in [('cut',hot),('control',np.array(matched)),('one',hot[:1])]:
  raw[k+'index']=group;x=w.copy();x[group]=0;test(k,(x,p))
 # New task forms, returning variants and matched-prior controls
 other=network(s);fit('other',other,unrelated(s,mt))
 rand=network(s);fit('rand',rand,mt,U+32768)
 for q in [4,7]:
  name=dv.TASKS[q];t=tape(s,q,480,750,0);held=tape(s,q,96,751,2)
  near=network(s);source=tape(s,q,480,752,0);source[1][:,80:84]=np.roll(source[1][:,80:84],1,axis=1)
  fit('related'+name,near,source)
  for tag,b0,m in [('fresh',network(s),U),('prior',main,U),('other',other,U),('random',rand,U),('near',near,U),('temp',(raw['regulatedw'],p),U+TEMP)]:
   b=(b0[0].copy(),p);hit=481
   for j in range(80,481,80):
    k=tag+name+str(j);fit(k,b,pick(t,slice(j-80,j)),m);test(k,b,m,held,[q])
    if v[k+name]>=.5:hit=min(hit,j)
   v[tag+'hit'+name]=hit
   v[tag+'steps'+name]=min(480,hit)*int(t[1][0,0])
 raw.update(dict(q=mt[0],rows=mt[1],stim=mt[2],clocks=mt[3],projection=p,initial=network(s)[0]))
 buf=io.BytesIO();np.savez(buf,**raw);data=zstd.compress(buf.getvalue(),level=1)
 dest.with_suffix('.zst').write_bytes(data)
 v['worker']=time.process_time()-tic;v['rss']=resource.getrusage(0).ru_maxrss
 dest.with_suffix('.tmp').write_text(json.dumps(v));dest.with_suffix('.tmp').replace(dest.with_suffix('.json'))
 return dest.name+' '+str(round(v['worker'],2))
if __name__=='__main__':
 Path('runs').mkdir(exist_ok=True)
 with ProcessPoolExecutor(5) as pool:
  for r in pool.map(job,[(s,f) for s in (range(310000,310100) if len(sys.argv)>1 else [309021]) for f in [1,4]]):print(r,flush=True)
