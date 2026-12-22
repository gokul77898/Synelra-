from cycle import *
def inspect(s):
 setup();flags['v']=4096
 tr,te=setdata(s,.5);net=network(s);w,p=net;W=lib().state(2)
 raw={};rows=[]
 for i,t in enumerate(tr):
  old=w.copy();run(net,t,True,'v')
  uses=[]
  for q in ids:
   trial=pick(te,te[0]==q)
   uses.append(run((w.copy(),p),trial,False,'v',support=True)[3])
  uses=np.array(uses);uses/=uses.sum(1)[:,None]+1e-15
  def probe(tmp):
   l=run((tmp,p),te,False,'v')[0]
   return scores(te,l)
  base=probe(w.copy())
  change=w[:W]-old[:W]
  rank=np.argsort(-np.abs(change)*np.sort(uses,axis=0)[-2])
  selected=rank[:8];effects=[]
  for j in selected:
   clone=w.copy();clone[j]=old[j]*w[W+j]
   effects.append(base-probe(clone))
  rows.extend([[s,i,j,*y] for j,y in zip(selected,effects)])
  for k,y in [('use',uses),('updates',change),('selected',selected),('effects',effects),('weight',w[:W].copy())]:raw[str(i)+k]=y
 np.savez_compressed(f'traces/{s}.npz',**raw)
 return rows
if __name__=='__main__':
 Path('traces').mkdir(exist_ok=True)
 a=np.vstack([inspect(s) for s in range(296030,296036)])
 np.savetxt('traces/effects.csv',a,delimiter=',',header='seed,stage,contact,A,B,C,D,F,G')
 y=a[:,3:];print(len(a),((y.max(1)>0)&(y.min(1)<0)).sum(),((y>0).sum(1)>1).sum())
