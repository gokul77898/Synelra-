from lab52 import *
from temporal.stats import stats
ranges={'smoke':range(319050,319051),'final':range(320000,320100),'rep':range(321000,321020)}
def submit(s):
 tic=time.process_time();file=Path(f'runs52/{s}.json')
 if file.exists():
  assert digest(file.with_suffix('.zst').read_bytes())==json.loads(file.read_bytes())['hash']
  return s
 load51();raw={};v={};tr,te=setdata(s,2,1005);mt=mix(s,cat(tr),0);tc=temporal(te)
 raw['p']=network(s)[1]
 for h,t in [('train',mt),('test',te)]:
  for name,z in zip('qrxc',t):
   if name!='x':raw[h+name]=z
 def run(k,b,data,mode,train=False,diag=False,lag=False):
  l,c,z=play(b,data,*mode,learn=train,detail=diag,lag=lag)
  if train:
   raw[k+'w']=b[0].copy();raw[k+'sha']=frozen(b);v[k+'cpu']=c[0]
   raw[k+'train']=l[:,[0,1,2,3,4,5,6,7]].copy()
   if diag:raw[k+'diag']=z[:300].copy();raw[k+'detailed']=l[:300].copy()
  else:raw[k+'log']=l.copy()
  return l
 cs=prepare(tr[2],s,2);ds=prepare(tr[3],s,3);ts=prepare(tc,s,4)
 # Independent C acquisition and frozen read interventions on the original U5.1 state.
 old=spawn(s);ol=run('refC',old,cs,arms['old'],True)
 original=spawn(s);ul=act(original,tr[2],A|ALL,True)[0]
 assert np.array_equal(ol[:,1],compact(tr[2],ul)[:,1])
 assert np.array_equal(old[0][:-480],np.r_[original[0][:16271],original[0][16751:]])
 raw['nativeC']=original[0]
 for m,name in enumerate(['intact','disabled','reversible','accumulate','uncertain','selective','times','contrary','continuous','randmask']):
  l=run(name,clone(old),ts,(m,NOW));v[name]=l[4::5,2].mean().item();v[name+'alarm']=(l[3::5,3]>.5).mean()
  if m==OLD:
   g=l[:,3].astype(float)
   native_log,z=trace4(original,tc,A|ALL)
   assert np.array_equal(compact(tc,native_log)[:,1],l[:,1]) and np.array_equal(z[:,:5,79].ravel(),l[:,3])
 for key in ['omit','only','relocate']:
  h=g.copy()
  if key=='omit':h[3::5]=0.
  if key=='only':h[np.arange(len(h))%5!=3]=0.
  if key=='relocate':np.random.default_rng([s,19]).shuffle(h)
  l=play(clone(old),ts,forced=h)[0];v[key]=l[4::5,2].mean().item();raw[key+'log']=l
 # U5.1 exact C horizon replications, with matched final motor clocks.
 for n in [3,4,5,6]:
  t=temporal(te,n)
  for k,m in [('old',OLD),('off',OFF),('mem',CONT)]:
   h=k+'length'+str(n);l=run(h,clone(old),prepare(t,s,4),(m,NOW));v[h]=l[n-1::n,2].mean().item()
 for kind in ['clean','missing','noise','contradict']:
  data=special(s,tc,kind)
  for k,m in [('old',OLD),('off',OFF),('mem',CONT)]:
   h=k+kind;l=run(h,clone(old),data,(m,NOW))
   v[h]=l[4::5,2].mean().item();v[h+'alarm']=(l[:,3].reshape(-1,5)[:,1:]>.5).any(1).mean()
   if kind=='clean' and k=='old':assert np.array_equal(l,raw['intactlog'])
 longtrain=delayed(s,True);probes=[delayed(s),delayed(s,False,True)]
 for label,(t,d,st,en) in zip(['long','cleanD','noisyD'],[longtrain,*probes]):
  raw[label+'events']=t[4];raw[label+'external']=t[5];raw[label+'clocks']=t[2]
 def creditprobe(k,b,mc,additional):
  l=run(k,b,ds,mc,True,k in ['oldD','creditD','bothD'])
  st,en=split(tr[3]);v[k+'shortID']=(l[en,4]==2).mean()
  v[k+'shortAcc']=l[en,2].mean().item()
  for t,lab in [(pick(te,te[0]==3),'held')]:
   l=run(k+lab,clone(b),prepare(t,s,7),mc);v[k+lab]=l[4::5,2].mean().item()
  if additional:
   data,d,st,en=longtrain
   l=run(k+'extended',b,data,mc,True)
   raw[k+'online']=metrics(l,d,st,en)
   v[k+'onlineID']=(l[en,4]==d).mean()
  for h,(data,d,st,en) in zip(['quiet','distract'],probes):
   if not additional and h!='quiet':continue
   name=k+h
   l=run(name,clone(b),data,mc);a=metrics(l,d,st,en);raw[name+'bydelay']=a
   for i,metric in enumerate(['acc','action','event'],1):
    v[name+metric]=a[:,i].mean()
    for delay in DELAYS:v[name+metric+str(delay)]=a[d==delay,i].mean()
   v[name+'onpaid']=a[:,1]@a[:,3]/max(1,a[:,1].sum())
   v[name+'payments']=a[:,1].sum()
 for k,mc in arms.items():
  if k!='old':b=spawn(s);run(k+'C',b,cs,mc,True)
  else:b=old
  l=run(k+'Ctest',clone(b),ts,mc)
  v[k+'Csolo']=l[4::5,2].mean().item();v[k+'Cfalse']=(l[3::5,3]>.5).mean()
  creditprobe(k+'D',spawn(s),mc,True)
 for k,cr in [('fast',FAST),('slow',DUAL),('bank',STOREONLY),('tag',UPDATEONLY),('dual',RETRO),('current',NOW)]:
  creditprobe(k,spawn(s),(OLD,cr),False)
 # Mixed learning and continuous retrieval, no episode relaxation.
 train=prepare(mt,s,9);held=prepare(te,s,10);st,en=split(te)
 transition=np.r_[False,te[0][1:]!=te[0][:-1]]
 within=np.ones(len(held[2]),bool);within[st]=False
 swD=transition&(te[0]==3);assert swD.sum()>0
 for k,mc in [*arms.items(),('lag',arms['both'])]:
  b=spawn(s);run(k+'mix',b,train,mc,True,lag=k=='lag')
  l=run(k+'frozen',clone(b),held,mc)
  for q,y in zip(TASKS,scores52(te,l)):v[k+'mix'+q]=y
  v[k+'hit']=(l[st[transition],3]>.5).mean()
  v[k+'FA']=(l[within,3]>.5).mean()
  v[k+'same']=(l[st[1:][~transition[1:]],3]>.5).mean()
  v[k+'switchD']=l[en[swD],2].mean().item()
  v[k+'Dhit']=(l[st[swD],3]>.5).mean()
  v[k+'Dcount']=swD.sum().item()
  if k=='both':
   h=l[:,3].astype(float);np.random.default_rng([s,104]).shuffle(h)
   perm=play(clone(b),held,*mc,forced=h)[0];raw['perm']=perm
   v['randomhit']=(perm[st[transition],3]>.5).mean()
   v['randomFA']=(perm[within,3]>.5).mean()
   v['randomD']=perm[en[swD],2].mean().item()
  if k in ['old','both']:
   a=raw[k+'mixtrain'];u,w=split(mt);sel=mt[0]==3
   paid=sel&(a[w,2]>0)
   v[k+'mixevent']=(a[w[paid],4]==2).mean()
   v[k+'mixaction']=(a[w[paid],5]==a[u[paid],1]).mean()
 assert np.isfinite(list(v.values())).all()
 buf=io.BytesIO();np.savez(buf,**raw);out=zstd.compress(buf.getvalue(),level=1)
 file.with_suffix('.zst').write_bytes(out);v['sha']=digest(out);v['cpu']=time.process_time()-tic
 file.with_suffix('.tmp').write_text(json.dumps(v,allow_nan=False));file.with_suffix('.tmp').replace(file)
 return s
def analyze52(phase):
 rows=[json.loads(Path(f'runs52/{s}.json').read_bytes()) for s in ranges[phase]]
 v={k:np.array([r[k] for r in rows]) for k in rows[0] if k!='sha'};x={}
 def diff(a,b):x[a+'Minus'+b]=v[a]-v[b]
 for k in ['omit','only','disabled','reversible','selective','accumulate','uncertain','times','contrary','continuous','relocate']:diff(k,'intact')
 for k in ['clean','noise','contradict','missing']:
  diff('mem'+k,'old'+k);diff('old'+k+'alarm','mem'+k+'alarm')
 for k in ['quietevent','quietacc','held']:
  for a,b in [('dual','current'),('dual','fast'),('dual','slow'),('bank','current'),('tag','current')]:diff(a+k,b+k)
 for k in ['hit','switchD','Csolo']:
  x['goal'+k]=v['both'+k]-.8
 x['lowFA']=.05-v['bothFA'];x['goalID']=v['bothDquietevent']-.9
 x['acrossID']=v['bothDonlineID']-.9
 for k in ['old','memory','credit','chance','off','lag']:
  for q in ['switchD','hit','Csolo','Dquietevent','Dquietacc','Ddistractevent','Ddistractacc','Dheld','mixC','mixD']:
   diff('both'+q,k+q)
  diff(k+'FA','bothFA');diff(k+'Cfalse','bothCfalse')
 for q in TASKS:x['preserve'+q]=v['bothmix'+q]-v['oldmix'+q]+(.1 if q=='A' else .02)
 diff('bothswitchD','randomD');diff('bothhit','randomhit')
 for d in DELAYS:
  x['ID'+str(d)]=v['bothDquietevent'+str(d)]-.9
  diff('bothDquietacc'+str(d),'oldDquietacc'+str(d))
 return stats(v,x,'u52'+phase)
if __name__=='__main__':
 phase=sys.argv[1]
 if phase!='smoke':subprocess.run('tail -n +2 u52.lock | shasum -a 256 -c - >locked52'+phase+'.log',shell=True,check=True)
 with ProcessPoolExecutor(4) as pool:
  for s in pool.map(submit,ranges[phase]):print(s,flush=True)
 if phase!='smoke':analyze52(phase)
