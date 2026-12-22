"""Exploratory causal checks after the primary results, no policy selection."""
from verify4 import *
def make():
 s=Path('brain4.cpp').read_text().replace('b->listen(learn,stim+96*i,projection,flags);','''b->listen(learn,stim+96*i,projection,flags);
   else if(flags&8388608){
    b->t.pool=1-.0005*(1-b->t.pool);
    for(auto& x:b->t.a)x*=.0005;
    for(auto& x:b->t.b)x*=.0005;
   }else if(flags&16777216){
    for(auto& x:b->t.u)x*=.0005;
    for(auto& x:b->t.prev)x*=.0005;
    b->t.density*=.0005;b->t.feedback*=.0005;
   }
   flags &= ~(8388608|16777216);
   ''')
 # Keep the diagnostic option separate from ordinary policy flags.
 s=s.replace('Learned before=b->l;', 'int diag=flags&(8388608|16777216);flags &= ~(8388608|16777216);Learned before=b->l;').replace('else if(flags&8388608){','else if(diag&8388608){').replace('else if(flags&16777216){','else if(diag&16777216){')
 Path('split4.cpp').write_text(s)
 subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib split4.cpp -o split4.dylib'.split(),check=True)
def visit(s):
 dll=ct.CDLL(str(Path('split4.dylib').resolve()))
 for k in ['execute','window','state']:getattr(dll,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:dll
 r=read4(s);b=network(s);mt=tuple(r['mt'+k] for k in 'qxzc');te=tuple(r['te'+k] for k in 'qxzc')
 n=len(mt[0])*7//8
 act(b,pick(mt,slice(0,n)),A,True)
 tail=pick(mt,slice(n,None));v={};raw={'checkpoint':b[0]}
 for name,flag in [('ordinary',0),('softer',1073741824)]:
  x=(b[0].copy(),b[1]);l,_,z,_=act(x,tail,A+flag,True)
  raw[name+'train']=compact(tail,l);raw[name+'state']=x[0].copy()
  if not flag:assert np.array_equal(x[0],r['u4w'])
  y=z[:,0,36:40];v[name+'entropy']=float(-(y*np.log(y)).sum(1).mean())
  l=act(x,te,A)[0];raw[name]=compact(te,l)
  for q,val in zip(TASKS,scores(te,l)):v[name+q]=val
 comb=pairs(s);second=pick(comb,slice(1,None,2))
 for name,flag in [('joined',0),('trace',8388608),('feedback',16777216)]:
  l=act((r['u4w'],b[1]),comb,A+4194304+flag)[0][1::2]
  raw[name]=compact(second,l)
  if not flag:assert np.array_equal(r['u4joinedlog'],raw[name])
  for q,val in zip(TASKS,scores(second,l)):v[name+q]=val
 d=Path('more4')/str(s);buf=io.BytesIO();np.savez(buf,**raw)
 d.with_suffix('.zst').write_bytes(zstd.compress(buf.getvalue(),level=1));d.with_suffix('.json').write_text(json.dumps(v));return v
if __name__=='__main__':
 Path('more4').mkdir(exist_ok=True);make()
 with ProcessPoolExecutor(4) as pool:r=list(pool.map(visit,range(314000,314100)))
 v={k:np.array([u[k] for u in r]) for k in r[0]}
 x={k+'gain'+q:v[k+q]-v[base+q] for k,base in [('trace','joined'),('feedback','joined'),('softer','ordinary')] for q in TASKS}
 stats(v,x,'more4')
