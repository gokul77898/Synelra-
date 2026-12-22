"""Offline false alarm localization. Task labels never feed back."""
from common5 import *
import csv
results=[]
for s in range(316000,316100):
 d=Path(f'runs5/{s}.zst').read_bytes()
 assert hashlib.sha256(d).hexdigest()==json.loads(Path(f'runs5/{s}.json').read_text())['hash']
 r=np.load(io.BytesIO(zstd.decompress(d)))
 alarm=r['fullsignals'][:,:,3]>.5
 for q in ids:
  first=np.flatnonzero((r['joinq']==q)&(np.arange(len(alarm))%2==0))
  second=np.flatnonzero((r['joinq']==q)&(np.arange(len(alarm))%2==1))
  end=int(r['rows'][first[0],0]);f=alarm[first,1:end]
  results.append([s,dv.TASKS[q],alarm[second,0].mean(),f.mean(),f.any(1).mean(),int(f.mean(0).argmax()+2),f.mean(0).max()])
with open('alarms5.csv','w') as file:
 writer=csv.writer(file);writer.writerow(['seed','task','switch_hit','within_first_rate','first_episode_any','peak_decision','peak_rate']);writer.writerows(results)
for q in TASKS:
 a=np.array([r[2:] for r in results if r[1]==q]);print(q,a.mean(0).round(4))
