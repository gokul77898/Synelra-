from trial52 import *
def analyze52(phase):
 rows=[json.loads(Path(f'runs52/{s}.json').read_bytes()) | json.loads(Path(f"lag52/{s}.json").read_bytes()) for s in ranges[phase]]
 v={k:np.array([r[k] for r in rows]) for k in rows[0] if k not in ('sha','shaLag')};x={}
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

if __name__=='__main__':analyze52(sys.argv[1])
