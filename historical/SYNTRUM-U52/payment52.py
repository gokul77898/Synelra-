"""Supplementary bank reconstruction and distractor ablations. No model changes."""
from verify52 import *
def reservoir(log,w):
 paid=np.flatnonzero(log[:,2]>0);idx=np.arange(64)
 assert len(paid)==w[23519] and len(paid)>=64
 for n in range(65,len(paid)+1):
  h=n*2654435761&0xffffffff;h=(h^(h>>16))*2246822519&0xffffffff;h^=h>>13
  if h%n<64:idx[h%n]=n-1
 j=paid[idx]
 a=w[23519-256:23519].reshape(64,4).argmax(1)
 assert np.array_equal(a,log[j,5])
 source=j-log[j,4].astype(int);assert np.all(source>=0) and np.array_equal(log[source,1],a)
 return j,source,a
def audit(s):
 load51();v,r=unpack(s);out={}
 q=r['trainq'];length=r['trainr'][:,0].astype(int);end=length.cumsum()
 for k in ['old','credit','both','chance']:
  log=r[k+'mixtrain'];ix,source,a=reservoir(log,r[k+'mixw'])
  ep=end.searchsorted(ix,side='right');d=q[ep]==3
  assert np.array_equal(end[ep[d]]-1,ix[d])
  out[k+'Dentries']=int(d.sum());out[k+'Daction']=int((a[d]==log[ix[d]-2,1]).sum());out[k+'Devent']=int((source[d]==ix[d]-2).sum())
 for k in ['old','both']:
  data,d,st,en=delayed(s,False,True);base=delayed(s)[0]
  for label,x,y in [('noPay',data[4],base[5]),('onlyPay',base[4],data[5])]:
   stream=(*data[:4],x,y)
   l=play((r[k+'Dextendedw'],r['p']),stream,*arms[k])[0]
   val=metrics(l,d,st,en)
   for m,h in enumerate(['reward','motor','index'],1):
    out[k+label+h]=val[:,m].mean()
   if label=='onlyPay':
    out[k+'paidVsQuiet']=float((l[en,4]==r[k+'Dquietlog'][en,4]).mean())
   else:
    out[k+'distractorChoice']=float((l[en[d>=2],4]==(d-d//2)[d>=2]).mean())
 return out
if __name__=='__main__':
 file=open('payment52.csv','w');writer=csv.writer(file)
 for s in [*ranges['final'],*ranges['rep']]:
  while 'follow' in sys.argv and not Path(f'runs52/{s}.json').exists():
   for fn in ['final52.log','rep52.log']:
    if Path(fn).exists() and 'Traceback' in Path(fn).read_text():raise RuntimeError(fn)
   time.sleep(5)
  row=audit(s)
  if s==320000:writer.writerow(['seed',*row])
  writer.writerow([s,*row.values()]);file.flush()
 file.close()
