from cycle import *
r=[json.load(open(f'results/{s}.json')) for s in range(297000,297100)]
v={k:np.array([a[k] for a in r]) for k in r[0]};x={}
for q in TASKS:
 b=0 if q=='A' else v['random'+q].mean()
 def ratio(k):return (v[k+q].mean()-b)/(v[k+'solo'+q+q].mean()-b)
 print('|',q,'|',' | '.join('%.3f'%y for y in [v[k+q].mean() for k in ('u1','u2','u2solo'+q,'u2seq5','u2block5','u2fix','u2blind')]+[ratio('u1'),ratio('u2')]),'|')
for q in 'EH':
 for a in ['fresh','prior','other','random']:
  t=v['u2'+a+'time'+q];print(q,a,t.mean(),sum(t==481))
for k in ['cpu','u1cpu','u2cpu']:print(k,v[k].mean())
