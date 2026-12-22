from val3 import *
def trial(s):
 load3();v={};raw={}
 for q in (4,7):
  a=dv.TASKS[q];src=tape(s,q,480,752,0)
  # draw a different motor permutation for the prior world
  src[1][:,80:84]=np.roll(src[1][:,80:84],1,axis=1)
  train=tape(s,q,480,750,0);probe=tape(s,q,96,751,2)
  for tag in ['fresh','near','other','random']:
   b=network(s);k=a+tag
   if tag!='fresh':
    t=unrelated(s,src) if tag=='other' else src
    l,c,_,_=act(b,t,U+(32768 if tag=='random' else 0),True)
    raw[k+'prior']=compact(t,l);raw[k+'initial']=b[0].copy()
   hit=481
   for j in range(80,481,80):
    t=pick(train,slice(j-80,j));name=k+str(j)
    raw[name+'train']=compact(t,act(b,t,U,True)[0]);raw[name+'w']=b[0].copy()
    l=act((b[0].copy(),b[1]),probe,U)[0];raw[name+'log']=compact(probe,l)
    v[name]=scores(probe,l,[q])[0]
    if v[name]>=.5:hit=min(hit,j)
   v[k]=hit
 buf=io.BytesIO();np.savez(buf,**raw)
 p=Path('equal')/str(s);p.with_suffix('.zst').write_bytes(zstd.compress(buf.getvalue(),level=1));p.with_suffix('.json').write_text(json.dumps(v))
 return v
if __name__=='__main__':
 Path('equal').mkdir(exist_ok=True);r=[]
 for s in range(311000,311100):
  p=Path(f'equal/{s}.json')
  if p.exists():r.append(json.loads(p.read_text()))
  else:r.append(trial(s))
  print(s,flush=True)
 v={k:np.array([row[k] for row in r]) for k in r[0]}
 stats(v,{a+'vs'+c:v[a+c]-v[a+'near'] for a in 'EH' for c in ['fresh','other','random']},'matched3')
