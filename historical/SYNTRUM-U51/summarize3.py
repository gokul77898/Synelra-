"""Render frozen run tables. All endpoints stay in registered raw units."""
from analyse3 import *
from statistics import mean
def out(f):
 d=json.loads(Path(f'evidence/u3_{f}-stats.json').read_text())
 v=collect(f)
 rows=[json.loads(Path(f'checks/{s}_{f}.json').read_text()) for s in range(310000,310100)]
 c={k:np.mean([r[k] for r in rows],axis=0) for k in ['gateSD','opposite','cpu']+(['gate_decode','passive'] if f==4 else [])}
 def mu(k):return d[k]['mean']
 def cell(k):
  x=d[k];return '{mean:.3f} [{lo:.3f}, {hi:.3f}]'.format(**x)
 def adj(k):return cell(k)+f" · {d[k]['holm']:.4g}"
 def pass0(k):return d[k]['lo']>0 and d[k]['holm']<.05
 txt=[]
 def tab(headers,data):
  txt.append('| '+' | '.join(headers)+' |\n|'+'---|'*len(headers)+'\n'+'\n'.join('| '+' | '.join(r)+' |' for r in data))
 txt.append('# '+('Full' if f==4 else 'Quarter')+' training exposure\n\n100 paired seeds. Entries are means with 95% seed bootstrap intervals. A uses episode return, G uses reward per available unit and other tasks use fractions. In contrast rows the last value after the dot separator is Holm-adjusted p. See [entire test family](evidence/u3_'+str(f)+'-stats.csv) for standardized effects and raw probabilities.')
 def panel(title,keys):
  txt.append('## '+title)
  tab(['Arm',*TASKS],[[k,*[cell(k+q) for q in TASKS]] for k in keys])
 panel('Frozen interleaved test',['chance','blank','orig','second','third','plain','randomgate','positive','static','regulated','shuffled','rnn','gru'])
 for a in ['third','orig','second']:
  txt.append('## '+a+' retention')
  data=[]
  for q in TASKS:
   solo=a+'solo'+q+q
   base=0 if q=='A' else mu('chance'+q)
   ok=pass0('floor'+q) if a=='third' else d[solo]['lo']-(0 if q=='A' else d['chance'+q]['hi'])>(.5 if q=='A' else .03)
   ratio=(mu(a+q)-base)/(mu(solo)-base)
   data.append([q,cell(solo),cell(a+q),f'{ratio:.1%}' if ok else 'weak denominator',adj('margin'+q) if a=='third' else '—'])
  tab(['Task','Independent','Mixed','Retention','90% margin · adjusted p'],data)
 txt.append('U3 ratios require the registered floor test. Historical controller ratios here are descriptive, conservatively suppressed if independent lower limit minus random upper limit misses the same absolute threshold (raw A).')
 panel('Frozen interventions',['off','perm','cut','control','one','reset','scrambled','blind','norec','notime'])
 tab(['U3 minus arm',*TASKS],[[k,*[adj('vs'+k+q) for q in TASKS]] for k in ['orig','second','positive','randomgate','static','off','perm','cut','control','one','blind','norec','notime','regulated','rnn','gru']])
 panel('Training CPU prefixes',[k+'cap' for k in ['third','orig','second','rnn','gru']])
 tab(['Arm','Training seconds','Prefix seconds','Prefix episodes'],[[k,cell(k+'cpu'),cell(k+'capcpu'),cell(k+'capn')] for k in ['third','orig','second','rnn','gru']])
 for a in ['third','second']:
  panel(a+' after each sequential stage in ABCDFGCAFB order',[a+'seq'+str(j) for j in range(10)])
  panel(a+' after each random block by position',[a+'block'+str(j) for j in range(6)])
  panel(a+' mixed learning at half and end',[a+str(i*f) for i in [1380,2760]])
  tab(['Task','Pre-stage vs blank','Final first pass vs arrival'],[[q,cell(a+'fwt'+q) if q!='A' else '—',cell(a+'bwt'+q)] for q in TASKS])
  txt.append('Earlier-task motor damage '+cell(a+'damage')+'. Mean current gain for five updates '+cell(a+'gain')+'.')
 txt.append('U2 damage minus U3 '+adj('lessdamage')+'.')
 for q in 'EH':
  txt.append('## Transfer to '+q)
  tab(['Prior','Capped episodes','Mean steps spent','Misses','Capped episodes minus six-task prior · adjusted p'],[[k,cell(k+'hit'+q),cell(k+'steps'+q),str(int((v[k+'hit'+q]==481).sum())),adj('speed'+k+q) if k!='prior' else '—'] for k in ['fresh','prior','other','random','near','temp']])
  tab(['Prior',*[str(j) for j in range(80,481,80)]],[[k,*[cell(k+q+str(j)+q) for j in range(80,481,80)]] for k in ['fresh','prior','other','random','near','temp']])
 Path(f'U3_TABLES_{f}.md').write_text('\n\n'.join(txt)+'\n')
 print(f,len([k for k in d if 'holm'in d[k]]),c)
 for k in ['floor','margin','vsorig','vssecond','vsstatic','vsrandomgate','vspositive','vsoff','vsperm','vscut','specific','vsone','vsblind','preserveorig','preservesecond','retvsorig','retvssecond']:
  print(k,' '.join(f"{q}{mu(k+q):+.3f}"+('*' if d[k+q]['holm']<.05 else '') for q in TASKS))
 print('lessdamage',adj('lessdamage'))
if __name__=='__main__':
 for f in (1,4):out(f)
