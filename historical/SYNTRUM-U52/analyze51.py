"""Descriptive, post-lock error localization. No labels or outputs flow into training."""
from trial51 import *
def localization(s):
 path=Path(f'runs51/{s}.json')
 v=json.loads(path.read_bytes());blob=path.with_suffix('.zst').read_bytes()
 assert digest(blob)==v['hash']
 raw=np.load(io.BytesIO(zstd.decompress(blob)))
 q=raw['pairq'];r=raw['pairr'];idx=np.arange(0,len(q),2)
 d=idx[q[idx+1]==3]+1
 onset={};row={}
 valid=np.arange(24)[None,:]<r[:,:1]
 row['u5_source_disagreement']=np.sum(raw['sourcepair'][:,:,1]!=raw['u5pair'][:,:,1])
 for k in ['u5','reg','recall','assoc','noacc','hard','excess','pulse']:
  z=raw[k+'signals'];l=raw[k+'pair']
  alarm=z[:,:,3]>.5
  for h,i in zip(TASKS,ids):
   inworld=(q[:,None]==i)&valid&(np.arange(24)>0)
   row[k+'_FA_'+h]=alarm[inworld].mean()
   row[k+'_hit_'+h]=alarm[idx[q[idx+1]==i]+1,0].mean()
  for h,i in zip(TASKS,ids):
   if i==3:continue
   ix=d[q[d-1]==i]
   row[k+'_'+h+'toD']=l[ix,:,2].sum()*.01/len(ix)
   row[k+'_'+h+'toD_onset']=alarm[ix,0].mean()
  row[k+'_D_onset_and_correct']=np.mean(alarm[d,0]&(l[d,:,2].sum(1)>0))
  row[k+'_D_miss_and_correct']=np.mean(~alarm[d,0]&(l[d,:,2].sum(1)>0))
  if k in ['u5','reg','recall']:
   # Reconstruct probability of the rewarded action using evaluator-only world metadata.
   action=r[d,80+r[d,1]]
   p=raw[k+'traces'][d,0,36:40]
   assert np.allclose(p.sum(1),1) and np.array_equal(l[d,0,1]==action,l[d,:,2].sum(1)>0)
   row[k+'_D_probability']=p[np.arange(len(d)),action].mean()
 for k in ['ordinary','utility','strong','selective','react','permute','both']:
  old=raw['soloAw'];new=raw[k+'w']
  row[k+'_motor_l2']=np.linalg.norm(new[:W]-old[:W])
  row[k+'_contacts_lost']=np.sum((old[W:2*W]==1)&(new[W:2*W]==0))
 for k in ['plain','regulate','full']:
  on=raw[k+'traces'][:,:,79];mask=np.arange(24)[None,:]<raw['ter'][:,:1]
  row[k+'_avg_attenuation']=on[mask].mean()
  row[k+'_active_associations']=(raw[k+'w'][core.lib().state(1)-192:core.lib().state(1)]>0).sum()
 return row
def summarize():
 load51()
 recs=[localization(s) for s in range(318000,318100)]
 with open('evidence/errors51.csv','w') as f:
  w=csv.writer(f);w.writerow(['seed',*recs[0]])
  for s,r in enumerate(recs,318000):w.writerow([s,*r.values()])
 for k in recs[0]:print(k,round(np.mean([r[k] for r in recs]),5))
if __name__=='__main__':summarize()
