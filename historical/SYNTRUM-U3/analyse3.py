from execute3 import *
def collect(f):
 rows=[json.loads(Path(f'runs/{s}_{f}.json').read_text()) for s in range(310000,310100)]
 return {k:np.array([r[k] for r in rows]) for k in rows[0]}
def analyse(f):
 v=collect(f);x={}
 for q in TASKS:
  b=0 if q=='A' else v['chance'+q]
  y=v['third'+q];solo=v['thirdsolo'+q+q]
  x['floor'+q]=solo-b-(.5 if q=='A' else .03)
  x['margin'+q]=y-b-.9*(solo-b)
  for tag in 'orig second plain randomgate positive static off perm cut control one blind reset shuffled norec notime scrambled rnn gru regulated'.split():
   x['vs'+tag+q]=y-v[tag+q]
  for tag in ['orig','second','rnn','gru']:
   x['cpuvs'+tag+q]=v['thirdcap'+q]-v[tag+'cap'+q]
  x['specific'+q]=v['control'+q]-v['cut'+q]
  for a in ['third','second']:
   j=TASKS.index(q)
   x[a+'bwt'+q]=v[a+'seq5'+q]-v[a+'seq'+str(j)+q]
   if j:x[a+'fwt'+q]=v[a+'seq'+str(j-1)+q]-v['blank'+q]
  for a in ['orig','second']:
   x['retvs'+a+q]=y-.9*solo-v[a+q]+.9*v[a+'solo'+q+q]
   x['preserve'+a+q]=y-v[a+q]+(.1 if q=='A' else .02)
 x['lessdamage']=v['seconddamage']-v['thirddamage']
 for q in 'EH':
  for a in ['fresh','random','other','temp','near']:
   x['speed'+a+q]=v[a+'hit'+q]-v['priorhit'+q]
  x['neargain'+q]=v['freshhit'+q]-v['nearhit'+q]
 stats(v,x,'u3_'+str(f))
if __name__=='__main__':
 for f in [1,4]:analyse(f)
