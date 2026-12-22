from lab51 import *
NOACC=2
REG=BRAIN|ASSOC|SAFE
SELECT=STABLE|LONG
STREAM=OPEN|REG|CLEAR
ALL=STREAM|SELECT|STORE|RECALL
ARMS=dict(pause=0,joined=J,u5=J|BRAIN,hard=J|BRAIN|HARD,pulse=J|BRAIN|PULSE,excess=J|BRAIN|ACC,assoc=J|BRAIN|ASSOC,noacc=J|REG|NOACC,reg=J|REG,recall=J|REG|RECALL,shuffled=J|REG|RECALL|SHUFFLED)
STREAMS=dict(plain=OPEN,regulate=STREAM,full=ALL)
def replay(b,t,g):
 g=np.ascontiguousarray(g,dtype='d');fn=core.lib().diagnostic51;fn.argtypes=[ct.c_void_p];fn.restype=None
 assert g.shape==(len(t[0]),24) and 0<=g.min()<=g.max()<=1
 fn(g.ctypes.data)
 try:return act((b[0].copy(),b[1]),t,A|J|BRAIN)[0]
 finally:fn(None)
def redistribute(t,z):
 # causal accumulation on a recorded stream. Flush residual at the last sample.
 valid=np.arange(24)[None,:]<t[1][:,:1]
 a=z[:,:,79].astype(float);y=a[valid];carry=0.
 for i,u in enumerate(y):
  carry+=u
  y[i]=min(carry,1.) if carry>.5 else 0.
  carry-=y[i]
 y[-1]+=carry
 assert y.max()<=1. and abs(y.sum()-a.sum())<1e-8
 g=np.zeros_like(a);g[valid]=y
 return a,g
def record51(s):
 load51();tic=time.process_time()
 dest=Path('runs51')/str(s)
 if dest.with_suffix('.json').exists():
  assert digest(dest.with_suffix('.zst').read_bytes())==json.loads(dest.with_suffix('.json').read_bytes())['hash']
  return s
 tr,te=setdata(s,2,950);mt=mix(s,cat(tr),0);t=pair5(s)
 assert {x[:51].tobytes() for x in t[1][t[0]==0]}.isdisjoint(x[:51].tobytes() for x in tr[0][1])
 raw={'p':network(s)[1]};v={}
 for k,seq in [('mt',mt),('te',te),('pair',t)]:
  for h,u in zip('qrzx',seq):raw[k+h]=u
 def train(k,seq,m=0,base=None,lr=.043):
  b=network(s) if base is None else (base[0].copy(),base[1])
  flags['v51']=A|m
  l,c,z,_=run(b,seq,True,'v51',eta=lr,trace=True)
  raw[k+'train']=compact(seq,l);raw[k+'w']=b[0].copy();raw[k+'z']=z
  raw[k+'hash']=guard(*b);v[k+'cpu']=c[0];v[k+'steps']=c[2];v[k+'swaps']=b[0][4*W+577]
  return b
 def record(k,seq,l,idx=ids):
  raw[k+'log']=compact(seq,l)
  for q,val in zip(idx,scores(seq,l,idx)):v[k+dv.TASKS[q]]=val
 def probe(k,b,m,seq=te,idx=ids):
  l,z=trace4(b,seq,A|m);record(k,seq,l,idx)
  raw[k+'traces']=z if k in STREAMS else z[:8]
  return l,z
 base=train('mixed',mt,STORE)
 for k,m in ARMS.items():
  row,l,z=test(base,t,m)
  for q,val in zip(TASKS+TASKS.lower(),row[:12]):v[k+q]=val
  raw[k+'pair']=l;raw[k+'signals']=z[:,:,76:80]
  if k in ('reg','u5','joined','recall'):raw[k+'traces']=z
  if k not in ('pause','joined'):
   detection(k,t,l,z,v)
   v[k+'dose']=z[:,:,79].astype(float).sum()
  if k=='u5':
   a,g=redistribute(t,z)
   for name,h in [('source',a),('redistributed',g)]:
    l2=replay(base,t,h);raw[name+'pair']=l2;raw[name+'dose']=h
    for j,qs in enumerate([TASKS.lower(),TASKS]):
     for q,val in zip(qs,scores(pick(t,slice(j,None,2)),l2[j::2])):v[name+q]=val
 # Branch at identical acquisition checkpoint. Held evaluations kept free of recall.
 pair=pick(te,np.isin(te[0],[0,2]))
 a=train('soloA',tr[0],TRACK|LONG|STORE)
 c=train('soloC',tr[2])
 for k,b in [('onlyA',a),('onlyC',c)]:probe(k,b,0,pair,[0,2])
 for k,m in dict(ordinary=0,slow=0,utility=PROT,selective=SELECT,strong=SELECT|STRONG,react=STORE|RECALL,permute=STORE|RECALL|SHUFFLED,both=SELECT|STORE|RECALL).items():
  b=train(k,tr[2],m,a,.0344 if k=='slow' else .043)
  probe(k,b,0,pair,[0,2])
  w=b[0].copy();w[:2*W]=a[0][:2*W];probe(k+'restore',(w,b[1]),0,pair,[0,2])
  v[k+'damage']=v[k+'restoreA']-v[k+'A']
  if m&RECALL:probe(k+'live',b,m,pair,[0,2])
 probe('random',network(s),128|OPEN)
 probe('untrained',network(s),OPEN)
 for k,m in STREAMS.items():
  for i,q in enumerate(ids):
   h=k+'single'+TASKS[i]
   b=train(h,tr[i],m)
   probe(h+'held',b,m,pick(te,te[0]==q),[q])
  b=train(k,mt,m)
  l,z=probe(k,b,m)
  valid=np.arange(24)[None,:]<te[1][:,:1]
  change=te[0][1:]!=te[0][:-1]
  v[k+'onset']=(z[1:,0,79][change]>.5).mean()
  v[k+'same']=(z[1:,0,79][~change]>.5).mean()
  v[k+'noise']=(z[:,:,79][valid&(np.arange(24)>0)]>.5).mean()
  if k=='full':
   probe('cutrecall',b,m^RECALL)
   probe('cutreg',b,m^(REG|CLEAR))
   w=b[0].copy();active=w[W:2*W]>0
   w[:W][active]=np.random.default_rng([s,951]).permutation(w[:W][active])
   probe('scramble',(w,b[1]),m)
 for k,m in dict(fixed=ALL|1,lag=ALL|64,noclear=STREAM^CLEAR).items():
  b=train(k,mt,m);probe(k,b,m&~64)
 buf=io.BytesIO();np.savez(buf,**raw);out=zstd.compress(buf.getvalue(),level=1)
 assert np.isfinite(list(v.values())).all()
 dest.with_suffix('.zst').write_bytes(out)
 v['hash']=digest(out);v['cpu']=time.process_time()-tic
 dest.with_suffix('.tmp').write_text(json.dumps(v,allow_nan=False));dest.with_suffix('.tmp').replace(dest.with_suffix('.json'))
 return s
def compare51(seeds):
 rows=[json.loads(Path(f'runs51/{s}.json').read_bytes()) for s in seeds]
 v={k:np.array([a[k] for a in rows]) for k in rows[0] if k!='hash'};x={}
 for k in ('reg','recall'):
  for h in ('hit','D'):
   x[k+'target'+h]=v[k+h]-.8
   x[k+'gain'+h]=v[k+h]-v['u5'+h]
  x[k+'lowFA']=.05-v[k+'fa'];x[k+'specific']=v[k+'matchedDiff']
  for q in TASKS.lower():x[k+'safe'+q]=v[k+q]-v['joined'+q]+(.10 if q=='a' else .02)
 for k,r in [('reg','noacc'),('reg','assoc'),('hard','u5'),('pulse','u5'),('recall','reg'),('recall','shuffled'),('excess','u5'),('redistributed','source')]:
  for q in ['D','c']:x[k+'vs'+r+q]=v[k+q]-v[r+q]
 for k in ['selective','strong','react','both','utility']:
  x[k+'saved']=.3*v['ordinarydamage']-v[k+'damage']
  x[k+'learn']=v[k+'C']-.742
  for r in ['ordinary','utility','slow']+(['permute'] if k=='react' else []):
   if k==r:continue
   x[k+'less'+r]=v[r+'damage']-v[k+'damage']
   x[k+'preserve'+r]=v[k+'C']-v[r+'C']+.02
 for q in TASKS:
  floor=0 if q=='A' else v['random'+q]
  for k in STREAMS:
   solo=v[k+'single'+q+'held'+q]-floor
   x[k+'acq'+q]=solo-(.50 if q=='A' else .03)
   x[k+'retain'+q]=v[k+q]-floor-.9*solo
  for k,r in [('full','regulate'),('regulate','plain'),('regulate','noclear')]+[('full',h) for h in ['plain','lag','fixed','cutrecall','cutreg','scramble','random']]:
   x[k+'versus'+r+q]=v[k+q]-v[r+q]
 return stats(v,x,'u51' if len(rows)==100 else 'smoke51')
if __name__=='__main__':
 Path('runs51').mkdir(exist_ok=True)
 seeds=range(318000,318100) if sys.argv[1]=='final' else range(317050,317052)
 if sys.argv[1]=='final':
  subprocess.run("tail -n +2 u51.lock | shasum -a 256 -c - >lockcheck51.log",shell=True,check=True)
 with ProcessPoolExecutor(4) as pool:
  for s in pool.map(record51,seeds):print(s,flush=True)
 compare51(seeds)
