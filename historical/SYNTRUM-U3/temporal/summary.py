from temporal.lab import *
for ph in ['final','replication']:
 f=Path('evidence/'+ph+'-stats.json')
 if not f.exists():continue
 v=json.loads(f.read_text())
 print(ph)
 for task in 'ABCDEFGH':
    print(task,' '.join(a+' '+str(round(v[task+a]['mean'],3)) for a in 'dual reuse GRU RNN LSTM ATTN nojoin noelig erase'.split() if task+a in v))
 for k in ['threshold_'+q for q in 'BCDFH']+['threshold_1d256','adv_clean1d256','adv_erased1d256','adv_Dnoelig','adv_Cnojoin','select_early0','select_late1','predoriginal3held','predcontrast3held','navigation_3original','predcontrast5held','navigation_5original','predcontrast6held','navigation_6original']:
    print(k,*[round(x,4) for x in v[k].values() if x!=None])
