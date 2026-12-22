"""Descriptive report from the registered outputs. Run after the three cohorts finish."""
from stats4 import *
import csv
def report():
 v=metrics4()
 def load(k):return json.loads(Path(f'evidence/{k}-stats.json').read_text())
 d=load('u4');a=load('context4');b=load('extra4')
 def ci(k,r=d):
  t=r[k]
  return f"{t['mean']:.3f} [{t['lo']:.3f}, {t['hi']:.3f}]"
 def adj(k,r=d):return ci(k,r)+f" · {r[k]['holm']:.4g}"
 def passed(k):return d[k]['lo']>0 and d[k]['holm']<.05
 lines=[]
 def table(h,rows):
  lines.append('| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(r)+' |' for r in rows))
 def panel(title,tags,r=d):
  lines.append('## '+title)
  table(['Arm',*TASKS],[[tag,*[ci(tag+q,r) for q in TASKS]] for tag in tags])
 lines.append('# U4 results tables\n\nAll 100 paired seeds. Intervals are pointwise 95% bootstrap intervals. The value after · is the Holm-adjusted probability. See the [complete family](evidence/u4-stats.csv) for paired standardized effects and other contrasts. A is navigation return, G is successes per budget unit and other scores are fractions. B recall, C temporal relations, D delayed association, F alternation. See [definitions](U4_ARCHITECTURE.md).')
 panel('Interleaved frozen tests',['random','naive','u3','u4','silent','noise','same','fixedmean','fixedmask','ungated'])
 for k in ['u3','u4']:
  lines.append('## '+k+' retention')
  data=[]
  for q in TASKS:
   h=k+'solo'+q+q
   base=0 if q=='A' else d['random'+q]['mean']
   ok=passed('floor'+q) if k=='u4' else d[h]['lo']-(0 if q=='A' else d['random'+q]['hi'])>(.5 if q=='A' else .03)
   u=(d[k+q]['mean']-base)/(d[h]['mean']-base)
   data.append([q,ci(h),ci(k+q),f'{u:.1%}' if ok else 'weak denominator',adj('margin'+q) if k=='u4' else '—'])
  table(['Task','Independent','Interleaved','Retention','90% margin · adjusted p'],data)
  lines.append('U4 uses the registered floor test. U3 uses a descriptive conservative filter requiring the independent lower limit to exceed the random upper limit by .03 (raw A above .5).')
  for style in ['seq','block']:
   panel(k+' '+('sequential after each ABCDFG block' if style=='seq' else 'random blocks by position'),[k+style+str(j) for j in range(6)])
  panel(k+' history and shifted combinations',[k+x for x in ['iid','','noise','same','joined','separated','soft']]+(['u3silent'] if k=='u3' else []))
  lines.append('Mean normalized previous-task damage '+ci(k+'damage')+'. Current-block normalized gain '+ci(k+'benefit')+'.')
  table(['Memory intervention','A','C','G'],[[h,*[adj(k+'rev'+h+q) for q in 'ACG']] for h in ['motor','mean','predictor','activity']])
  lines.append('G is last in the primary sequence, so its restoration is an identity check. See diagnostic G-first test below.')
 panel('Frozen interventions',['cutgate','cuthistory','cuterror','cutreward','cutrecurrent','cutforecast','cutmemory','cutloop','zero'])
 table(['U4 minus',*TASKS],[[tag,*[adj('vs'+tag+q) for q in TASKS]] for tag in ['u3','silent','noise','same','fixedmean','fixedmask','ungated','cutgate','cuthistory','cuterror','cutreward','cutrecurrent','cutforecast','cutmemory','cutloop']])
 lines.append('## Context decoding\n\nFor each decision the examiner has the current observation and only previous actions and feedback. Ambiguous denotes an exact observed prefix shared by multiple tasks in this sample.')
 table(['Representation','1','2','3'],[[k,*[ci(k+str(i),a) for i in (1,2,3)]] for k in ['u3gates','u4gates','u4rates','u4raw','u4ambiguous','u4empirical']]+[[k,*[ci(k+str(i),b) for i in (1,2,3)]] for k in ['initial','unlearn']])
 panel('Motor entropy in nats',['u3entropy','u4entropy'],a)
 panel('Share of decisions with maximum probability above .95',['u3sat','u4sat'],a)
 panel('Diagnostic G then A then C',['u3before','u3afterA','u3afterC','u4before','u4afterA','u4afterC','u4motor','u4avg','u4pred'],b)
 for q in 'EH':
  lines.append('## Transfer to '+q)
  rows=[]
  for tag in ['fresh','near','uniform','other','mixed']:
   k=q+tag
   rows.append([tag,ci(k+'first'),ci(k+'0'+q),ci(k+'hit'),ci(k+'steps'),str(sum(v[k+'hit']==481))])
  table(['Prior','First episode','Frozen zero shot','Capped trials','Actual actions to stop','Misses'],rows)
  table(['Prior',*[str(j) for j in range(80,481,80)]],[[tag,*[ci(q+tag+str(j)+q) for j in range(80,481,80)]] for tag in ['fresh','near','uniform','other','mixed']])
  table(['Prior vs control','First difference','Zero-shot difference','Time saved'],[[k+' vs '+t,*[adj(q+k+'vs'+t+j) for j in ['first','0'+q,'time']]] for k in ['near','mixed'] for t in ['fresh','uniform','other']])
 Path('U4_TABLES.md').write_text('\n\n'.join(lines)+'\n')
 print('cpu',sum(v['worker']),v['rss'].max()/2**20,'RAM MiB')
 for k in ['u3','u4']:print(k,ci(k+'cpu'),ci(k+'damage'),ci(k+'benefit'),v[k+'growth'].mean())
 for path in ['resources4','resourceaudit4','resourceextra4']:
  y=np.loadtxt(path+'.log');print(path,y[:,2].max()/1024,y[:,3].min()/1024**3,y[-1,0]-y[0,0])
 for k in ['floor','margin','marginGain','preserve','vsu3','vssilent','vsfixedmean','vsfixedmask','vsungated','vssoft','u4switchcost','diffjoined','u4softgain','vscutgate','vscuthistory','vscuterror','vscutreward','vscutrecurrent','vscutforecast','vscutmemory','vscutloop','u4bwt']:
  if k+'A' in d:print(k,' '.join(f"{q}{d[k+q]['mean']:+.3f}"+('*' if d[k+q]['holm']<.05 else '') for q in TASKS))
 print('joint',sum(np.all([v['u4'+q]-.9*v['u4solo'+q+q]-.1*(v['random'+q] if q!='A' else 0)>0 for q in TASKS],axis=0)))
 print('damage',adj('damage'))
if __name__=='__main__':report()
