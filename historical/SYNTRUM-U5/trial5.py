from common5 import *
BRAIN=SLOW+E+T+F
def detection(prefix,t,l,z,v):
 n=len(t[0]);valid=np.arange(24)[None,:]<t[1][:,:1]
 alarm=z[:,:,79]>.5
 active=valid&(np.arange(24)>0)
 yes=alarm[1::2,:3]
 v[prefix+'hit']=yes[:,0].mean();v[prefix+'within3']=yes.any(1).mean()
 v[prefix+'delay']=np.where(yes.any(1),np.argmax(yes,axis=1),3).mean()
 v[prefix+'fa']=alarm[active].mean()
 # compare transition candidates with normal movement, identical sensory bigrams
 u=l[:,:,0].astype(int);prev=np.roll(u,1,1);prev[1::2,0]=u[np.arange(0,n,2),t[1][::2,0].astype(int)-1]
 key=prev*81+u;control=key[active];target=key[1::2,0]
 count=np.bincount(control,minlength=6561);hit=np.bincount(control,alarm[active],minlength=6561)
 ok=count[target]>0
 v[prefix+'matchedN']=int(ok.sum());v[prefix+'matchedDiff']=(yes[ok,0]-hit[target[ok]]/count[target[ok]]).mean()
def job5(s):
 load5();dest=Path('runs5')/str(s)
 if dest.with_suffix('.json').exists():return s
 tic=time.process_time();tr,te=setdata(s,2,920);mt=mix(s,cat(tr),0);t=pair5(s)
 raw={};v={}
 def fit(k,b,t,m=0,lr=.043):
  flags['v5']=A+m
  l,c,_,_=run(b,t,True,'v5',eta=lr)
  v[k+'cpu']=c[0];raw[k+'train']=compact(t,l);raw[k+'w']=b[0].copy()
 b=network(s);fit('mix',b,mt)
 raw['p']=b[1];raw['joinq']=t[0];raw['rows']=t[1];raw['clocks']=t[3]
 for name,m in [('pause',0),('joined',J),('error',J+T+F),('distance',J+SLOW+T+F),('trace',J+BRAIN-F),('full',J+BRAIN)]:
  row,l,z=test(b,t,m)
  for q,val in zip(TASKS+TASKS.lower(),row[:12]):v[name+q]=val
  raw[name+'log']=l;raw[name+'signals']=z[:,:,76:80]
  if name in ['full','distance','error']:detection(name,t,l,z,v)
 # A -> C, causal learning-rule interventions on exactly the same acquired A state
 single=network(s);fit('soloC',single,tr[2]);base=network(s);fit('soloA',base,tr[0])
 probe=pick(te,np.isin(te[0],[0,2]))
 def measure(k,net):
  l=act((net[0].copy(),net[1]),probe,A)[0];v[k+'nav'],v[k+'rel']=scores(probe,l,[0,2]);raw[k+'held']=compact(probe,l)
 measure('soloA',base);measure('soloC',single)
 for k,mode,lr in [('ordinary',0,.043),('protected',PROT,.043),('slower',0,.0344)]:
  net=(base[0].copy(),base[1]);fit(k,net,tr[2],mode,lr);measure(k,net)
  w=net[0].copy();w[:2*W]=base[0][:2*W];measure(k+'revert',(w,base[1]))
  v[k+'damage']=v[k+'revertnav']-v[k+'nav']
 buf=io.BytesIO();np.savez(buf,**raw);data=zstd.compress(buf.getvalue(),level=1);dest.with_suffix('.zst').write_bytes(data)
 v['cpu']=time.process_time()-tic;v['hash']=hashlib.sha256(data).hexdigest()
 dest.with_suffix('.tmp').write_text(json.dumps(v));dest.with_suffix('.tmp').replace(dest.with_suffix('.json'));return s
def compare():
 r=[json.loads(Path(f'runs5/{s}.json').read_text()) for s in range(316000,316100)]
 v={k:np.array([a[k] for a in r]) for k in r[0] if k!='hash'};x={}
 for q in TASKS:
  x['delta'+q]=v['full'+q]-v['joined'+q]
  x['safe'+q]=v['full'+q.lower()]-v['joined'+q.lower()]+(.1 if q=='A' else .02)
  for k in ['distance','error','trace']:x['versus'+k+q]=v['full'+q]-v[k+q]
 for name in ['ordinary','slower']:
  x['save'+name]=v[name+'damage']-v['protecteddamage']
  x['learn'+name]=v['protectedrel']-v[name+'rel']+.02
  x['retain'+name]=v['protectednav']-v[name+'nav']
 x['specific']=v['fullmatchedDiff'];x['lowFA']=.05-v['fullfa']
 stats(v,x,'u5')
if __name__=='__main__':
 Path('runs5').mkdir(exist_ok=True)
 with ProcessPoolExecutor(4) as pool:
  for s in pool.map(job5,range(316000,316100) if len(sys.argv)>1 else [315050]):print(s,flush=True)
 if len(sys.argv)>1:compare()
