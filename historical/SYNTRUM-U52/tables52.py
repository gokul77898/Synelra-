from trial52 import *
import csv
def render(phase):
 r=json.loads(Path('evidence/u52'+phase+'-stats.json').read_text())
 out=[]
 def put(*s):out.extend(s)
 put('# U5.2 · '+('100-seed primary cohort' if phase=='final' else '20-seed fresh replication'),'',
     'Entries are seed means with pointwise 95% bootstrap intervals. Rates are percentages. A is return, G is reward per unit. The two cohorts are kept separate. For paired differences, standardized effects and multiplicity corrections see the [statistical archive](evidence/u52'+phase+'-stats.csv).','')
 def rate(k):
  t=r[k];return f"{t['mean']*100:.1f} [{t['lo']*100:.1f}, {t['hi']*100:.1f}]"
 def raw(k):
  t=r[k];return f"{t['mean']:.3f} [{t['lo']:.3f}, {t['hi']:.3f}]"
 def tab(title,labels,rows):
  put('## '+title,'','| '+' | '.join(labels)+' |','|'+'---|'*len(labels))
  for row in rows:put('| '+' | '.join(map(str,row))+' |')
  put('')
 names={'old':'U5.1','off':'Off','memory':'Continuity','credit':'Credit','both':'Combined','chance':'Random targets','lag':'Shuffled feedback'}
 tab('Mixed training and uninterrupted retrieval',['Policy','Onset','Within-world false alarm','Same-family restart','Switch into D accuracy','Switch into D detection'],[[n,*[rate(k+h) for h in ['hit','FA','same','switchD','Dhit']]] for k,n in names.items()])
 tab('Six-world frozen performance',['Policy',*TASKS],[[n,*[(raw if h in 'AG' else rate)(k+'mix'+h) for h in TASKS]] for k,n in names.items()])
 tab('Independent acquisition and delayed credit',['Policy','C five decisions','C fourth alarm','D five decisions','Quiet index','Quiet success','Distracted index','Distracted success'],[[n,*[rate(k+h) for h in ['Csolo','Cfalse','Dheld','Dquietevent','Dquietacc','Ddistractevent','Ddistractacc']]] for k,n in names.items()])
 tab('Frozen C interventions',['Intervention','Accuracy','Fourth alarm'],[[k,rate(k),rate(k+'alarm') if k+'alarm' in r else 'Replay'] for k in ['intact','disabled','omit','only','relocate','reversible','accumulate','uncertain','selective','times','contrary','continuous','randmask']])
 tab('Gap length from the same C checkpoint',['Steps','U5.1','Off','Continuity'],[[n,*[rate(k+'length'+str(n)) for k in ('old','off','mem')]] for n in [3,4,5,6]])
 tab('Observation perturbations from the same C checkpoint',['Intervention','U5.1 accuracy','Off accuracy','Continuity accuracy','U5.1 trial alarm','Continuity trial alarm'],[[h,rate('old'+h),rate('off'+h),rate('mem'+h),rate('old'+h+'alarm'),rate('mem'+h+'alarm')] for h in ['clean','missing','noise','contradict']])
 tab('Credit ablations with short training only',['Training','D five decisions','Quiet success','Motor value','Selected event'],[[k,rate(k+'held'),rate(k+'quietacc'),rate(k+'quietaction'),rate(k+'quietevent')] for k in ['current','fast','slow','bank','tag','dual']])
 put('The tag-only row reports the event used in learning. Its reservoir still records the payment event.','')
 for kind in ['quiet','distract']:
  for metric,desc in [('acc','rewarded first action'),('event','correct source event'),('action','matching motor output')]:
   tab(kind.title()+' grid, '+desc,['Lag',*[names[k] for k in arms]],[[d,*[rate(k+'D'+kind+metric+str(d)) for k in arms]] for d in DELAYS])
 seeds=list(ranges[phase])
 def read(path):
  with open(path) as f:rows=[a for a in csv.DictReader(f) if int(a['seed']) in seeds]
  assert [int(a['seed']) for a in rows]==seeds
  return {k:np.array([float(a[k]) for a in rows]) for k in rows[0]}
 p=read('evidence/payment52.csv');v=read('evidence/verify52.csv')
 tab('D items in mixed-stream reservoirs, pooled descriptive counts',['Policy','Stored','Output match','Event match'],[[names[k],*[int(p[k+h].sum()) for h in ['Dentries','Daction','Devent']]] for k in ['old','credit','both','chance']])
 tab('Supplementary independent distractor interventions',['Policy','Only distracting cue, index','Only distracting reward, index','Selection of distractor on cue-only trials with a gap'],[[names[k],*[f"{100*p[k+h].mean():.2f}%" for h in ['noPayindex','onlyPayindex','distractorChoice']]] for k in ['old','both']])
 tab('First 126 independent D decisions, 48 sensory contacts',['Policy','Paid events','Update norm','Projection on causal drive','Tag norm','Event match'],[[names[k],int(v[k+'nPaid'].sum()),*[f"{v[k+h].mean():.6f}" for h in ['magnitude','aligned','traceNorm','event']]] for k in ['old','credit','both']])
 put('Paid event count is pooled. Other values average within seed before averaging across seeds. Different arms can earn different payments. Alignment measures the signed projection of the update onto the unit vector of the initiating masked local drive. All comparisons in these last three tables are descriptive.','')
 tab('Mean mixed training CPU seconds per seed',['Arm','CPU seconds'],[[n,raw(k+'mixcpu')] for k,n in names.items()])
 Path('U52_'+phase.upper()+'_TABLES.md').write_text('\n'.join(out))
if __name__=='__main__':
 for h in ['final','rep']:render(h)
