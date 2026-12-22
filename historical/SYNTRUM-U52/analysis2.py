from cycle import *
r=[json.load(open(f'results/{s}.json')) for s in range(297000,297100)]
v={k:np.array([a[k] for a in r]) for k in r[0]};x={}
for q in TASKS:
 for j in ['','block5','seq5','fix']:
  x['gain'+j+q]=v['u2'+j+q]-v['u1'+j+q]
  b=0 if q=='A' else v['random'+q]
  x['margin'+j+q]=v['u2'+j+q]-b-.9*(v['u2solo'+q+q]-b)
 for a in ['u1','u2']:x[a+'growth'+q]=v[a+q]-v[a+'fix'+q]
for q in 'EH':
 for k in ['fresh','other','random']:x['speed'+q+k]=v['u2'+k+'time'+q]-v['u2priortime'+q]
stats(v,x,'interference')
for k in x:print(k,x[k].mean())
