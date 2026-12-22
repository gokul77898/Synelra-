from cycle import *
s=Path('variant.cpp').read_text().replace('counter,swaps;', 'counter,swaps,adapt[180];').replace('void listen(', 'void listen(bool learn,').replace('b->listen(stim','b->listen(learn,stim').replace('auto v=projection+j*16;', '''auto v=projection+j*16;
      double local[16];
      if(flags&65536){
       for(int h=0;h<15;h++) local[h]=v[h]+l.adapt[j*15+h];
       local[15]=v[15];v=local;
       double y=tanh(dot(local,c,15));
       if(learn)for(int h=0;h<15;h++)l.adapt[j*15+h]=bound(l.adapt[j*15+h]+.0002*y*(c[h]-y*local[h]),.5);
      }''').replace('if(flags&8192)', '''if(flags&131072)for(int h=0;h<4;h++)if(a!=h)y[a]-=.4*t.on[h];
      if(flags&8192)''')
s=s.replace('for(int a=0;a<4;a++){\n      if(flags&131072)','double orig[4];std::copy_n(y,4,orig);for(int a=0;a<4;a++){\n      if(flags&131072)').replace('.4*t.on[h]', '.12*std::max(0.,orig[h])')
Path('supp.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib supp.cpp -o supp.dylib'.split(),check=True)
l=ct.CDLL(str(Path('supp.dylib').resolve()))
for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
core.lib=lambda:l
def trial(s):
 tr,te=setdata(s,.5);t=mix(s,cat(tr),0);r=[]
 for m in [0,65536,131072]:
  flags['v']=m;b=network(s);run(b,t,True,'v');r.append(scores(te,run(b,te,False,'v')[0]))
 return r
x=np.array([trial(s) for s in range(296000,296006)])
np.save('supp.npy',x);print(x.mean(0))
