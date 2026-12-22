from reference3 import *
if __name__=='__main__':
 import subprocess
 subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib variant.cpp -o variant.dylib'.split(),check=True)
 for k,m in [('orig',0),('second',4096)]:
  if m:setup()
  for s in [310000,310001]:
   for f in [1,4]:
    raw=get(s,f);b=network(s);t=tuple(raw[key] for key in ['q','rows','stim','clocks'])
    l=act(b,t,m,True)[0];w=b[0];u=raw[k+'w']
    assert np.array_equal(compact(t,l),raw[k+'train'])
    old=core.lib().state(1)
    assert np.array_equal(w[:old],u[:old])
    assert np.array_equal(w[old:],u[old+13:-13])
    print(k,s,f,old,len(l),'ok',flush=True)
