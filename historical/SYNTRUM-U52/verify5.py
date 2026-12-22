from trial5 import *
def check(s):
 path=Path(f'runs5/{s}.json')
 while not path.exists():time.sleep(2)
 b=json.loads(path.read_text());buf=path.with_suffix('.zst').read_bytes()
 assert hashlib.sha256(buf).hexdigest()==b['hash']
 r=np.load(io.BytesIO(zstd.decompress(buf)));t=pair5(s)
 load5();out=[]
 for name,m in [('pause',0),('joined',J),('full',J+BRAIN)]:
  w=r['mixw'];p=r['p'];h=guard(w,p);row,l,z=test((w,p),t,m)
  assert guard(w,p)==h and np.array_equal(r[name+'log'],l) and np.array_equal(r[name+'signals'],z[:,:,76:80])
  assert all(row[i]==b[name+q] for i,q in enumerate(TASKS+TASKS.lower()))
  out.append(h)
 if s in [316000,316049,316099]:
  load4();tr,te=setdata(s,2,920);mt=mix(s,cat(tr),0);b=network(s)
  for name,stream in [('mix',mt),('soloA',tr[0]),('ordinary',tr[2])]:
   if name=='soloA':b=network(s)
   l=act(b,stream,A,True)[0];w=b[0];x=r[name+'w']
   assert np.array_equal(w[:L],x[:L]) and np.array_equal(w[L:],x[L+480:-6]) and np.array_equal(compact(stream,l),r[name+'train'])
  assert np.array_equal(act((np.r_[r['mixw'][:L],r['mixw'][L+480:-6]],r['p']),t,A+J)[0],r['joinedlog'])
  out.append('original-training-ok')
 return out
for s in range(316000,316100):
 print(s,*check(s),flush=True)
