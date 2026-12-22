"""Post-lock replication checks. Never used by training or selection."""
from trial51 import *
def check(s):
 path=Path(f'runs51/{s}.json')
 v=json.loads(path.read_bytes())
 data=path.with_suffix('.zst').read_bytes()
 assert digest(data)==v['hash']
 raw=np.load(io.BytesIO(zstd.decompress(data)))
 load51()
 p=raw['p']
 assert np.array_equal(p,network(s)[1])
 def tapeof(k):return tuple(raw[k+h] for h in 'qrzx')
 def net(k):return (raw[k+'w'],p)
 t=tapeof('pair');te=tapeof('te');mt=tapeof('mt')
 assert all(np.array_equal(x,y) for x,y in zip(t,pair5(s)))
 checks=0
 for key in raw.files:
  if key.endswith('hash'):
   k=key[:-4];b=net(k)
   assert guard(*b)==raw[key].item() and np.isfinite(b[0]).all()
   assert b[0][W:2*W].sum()==round(.92*W)
   checks+=1
 for k in ('u5','reg','recall'):
  row,l,z=test(net('mixed'),t,ARMS[k])
  assert np.array_equal(l,raw[k+'pair']) and np.array_equal(z,raw[k+'traces'])
  assert all(row[j]==v[k+q] for j,q in enumerate(TASKS+TASKS.lower()))
 assert abs(raw['sourcedose'].sum()-raw['redistributeddose'].sum())<1e-8
 for k,m in STREAMS.items():
  b=net(k);h=guard(*b);l,z=trace4(b,te,A|m)
  assert np.array_equal(compact(te,l),raw[k+'log']) and np.array_equal(z,raw[k+'traces'])
  # Test one unbroken execute call, removing all synthetic passive inputs.
  y=act(b,(te[0],te[1],np.zeros_like(te[2]),te[3]),A|m)[0]
  assert np.array_equal(y,l) and guard(*b)==h
  assert all(v[k+q]==val for q,val in zip(TASKS,scores(te,l)))
 pair=pick(te,np.isin(te[0],[0,2]))
 for k in ('ordinary','selective','both'):
  w,p=net(k)
  for r in ('','restore'):
   if r:w[:2*W]=raw['soloAw'][:2*W]
   l=act((w.copy(),p),pair,A)[0]
   assert np.array_equal(compact(pair,l),raw[k+r+'log'])
   assert v[k+r+'A']==scores(pair,l,[0])[0] and v[k+r+'C']==scores(pair,l,[2])[0]
 if s in [318000,318049,318099]:
  tr2,te2=setdata(s,2,950)
  assert all(np.array_equal(x,y) for x,y in zip(te,te2))
  assert all(np.array_equal(x,y) for x,y in zip(mt,mix(s,cat(tr2),0)))
  # Exact halfway restart with no relaxation in stream.
  b=network(s);split=len(mt[0])//2;logs=[]
  for sl in [slice(0,split),slice(split,None)]:
   l=act(b,pick(mt,sl),A|ALL,True)[0];logs.append(l)
   b=(np.frombuffer(b[0].tobytes(),dtype='d').copy(),b[1].copy())
  assert np.array_equal(b[0],raw['fullw']) and np.array_equal(compact(mt,np.vstack(logs)),raw['fulltrain'])
  # Compare original U5 library, dropping added internal state.
  size=core.lib().state(1);load5()
  for k,seq in [('mixed',mt),('soloA',tr2[0]),('ordinary',tr2[2])]:
   if k!='ordinary':b=network(s)
   l=act(b,seq,A,True)[0];w=raw[k+'w']
   assert np.array_equal(b[0],np.r_[w[:16751],w[size:-2]]) and np.array_equal(compact(seq,l),raw[k+'train'])
 return checks
if __name__=='__main__':
 for s in range(318000,318100):
  if 'follow' in sys.argv:
   while not Path(f'runs51/{s}.json').exists():
    if 'Traceback' in Path('final51.log').read_text():raise RuntimeError('training failure')
    time.sleep(3)
  print(s,check(s),'state hashes; 12 probes; replay OK',flush=True)
