"""Exploratory development factorial. No access to final trials or scores."""
from lab3 import *
def compile_factorial():
 s=Path('brain3.cpp').read_text().replace('if(i>=12&&i<B)x[i]/=1+1.9*t.novel;','if(!(flags&536870912)&&i>=12&&i<B)x[i]/=1+1.9*t.novel;')
 s=s.replace('   double g=energy','   if(flags&1073741824)for(int i=12;i<B;i++)x[i]/=1+1.9*t.novel;\n   double g=energy')
 Path('factorial.cpp').write_text(s)
 subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib factorial.cpp -o factorial.dylib'.split(),check=True)
def one(s):
 l=ct.CDLL(str(Path('factorial.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
 tr,te=setdata(s,.5,500);mt=mix(s,cat(tr),0);d=[]
 for m in [4096,4096+1073741824,4096+M+536870912,4096+M]:
  b=network(s);act(b,mt,m,True);base=scores(te,act((b[0].copy(),b[1]),te,m)[0])
  u=list(te);u[2]=u[2][np.random.default_rng([s,7515]).permutation(len(u[0]))]
  swapped=scores(te,act((b[0].copy(),b[1]),tuple(u),m)[0])
  d.append([base,swapped])
 return d
if __name__=='__main__':
 compile_factorial()
 x=np.array([one(s) for s in range(308000,308008)])
 np.save('mechanism3.npy',x);print(np.round(x.mean(0),3))
