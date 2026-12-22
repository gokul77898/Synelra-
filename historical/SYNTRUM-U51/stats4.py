from study4 import *
def metrics4():
 r=[json.loads(Path(f'data4/{s}.json').read_text()) for s in range(314000,314100)]
 return {k:np.array([u[k] for u in r]) for k in r[0] if k!='sha'}
def tests4(v):
 x={}
 for q in TASKS:
  y=v['u4'+q];solo=v['u4solo'+q+q];b=0 if q=='A' else v['random'+q]
  x['floor'+q]=solo-b-(.5 if q=='A' else .03)
  x['margin'+q]=y-b-.90*(solo-b)
  x['marginGain'+q]=y-v['u3'+q]-.90*(solo-v['u3solo'+q+q])
  x['preserve'+q]=y-v['u3'+q]+(.10 if q=='A' else .02)
  for a in ['u3','silent','same','noise','ungated','fixedmean','fixedmask','zero','cutgate','cuthistory','cuterror','cutreward','cutrecurrent','cutmemory','cutforecast','cutloop','naive']:
   x['vs'+a+q]=y-v[a+q]
  for a in ['noise','same','silent']:x['preview'+a+q]=v['u3'+q]-v['u3'+a+q]
  for a in ['u3','u4']:
   x[a+'switchcost'+q]=v[a+'separated'+q]-v[a+'joined'+q]
   x[a+'bwt'+q]=v[a+'seq5'+q]-v[a+'seq'+str(TASKS.index(q))+q]
   x[a+'softgain'+q]=v[a+'soft'+q]-v[a+q]
   if q in 'ACG':
    for tag in ['motor','predictor','mean','activity']:
     x[a+'rev'+tag+q]=v[a+'restore'+tag+q+q]-v[a+'seq5'+q]
  for g in ['seq5','block5','joined']:x['diff'+g+q]=v['u4'+g+q]-v['u3'+g+q]
 x['damage']=v['u3damage']-v['u4damage']
 for q in 'EH':
  for k in ['near','mixed']:
   for a in ['fresh','uniform','other']:
    h=q+k+'vs'+a
    x[h+'time']=v[q+a+'hit']-v[q+k+'hit']
    for j in ['first','0'+q]:
     x[h+j]=v[q+k+j]-v[q+a+j]
 return x
if __name__=='__main__':
 v=metrics4();stats(v,tests4(v),'u4')
