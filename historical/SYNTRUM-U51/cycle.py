from unified.study import *
import unified.core as core
def build2():
 s=Path('unified/brain.cpp').read_text().replace('   double g=energy','''   for(int i=0;i<F;i++){
     double z=t.context[(i*7+i/13)%12];
     if(flags&256)x[i]*=1+1.6*z;
     if(flags&512)x[i]=tanh(x[i]*(1+z));
     if(flags&1024)x[i]*=1+.6*t.fatigue[i%12];
     if((flags&2048)&&z<-.2)x[i]=0;
   }
   double g=energy''').replace('double lambda=.94','double lambda=((flags&4096)?.94/(1+t.novel):.94)').replace('double drive=x[i]', 'double drive=x[i]').replace('p[a]=flags&RANDOM_ACT','if(flags&8192)y[a]*=1.25; p[a]=flags&RANDOM_ACT').replace('t.context[j]= (flags','t.context[j]= (flags').replace('v[15]);','v[15]); if(flags&16384)t.context[j]*=1+t.pred[j];')
 Path('variant.cpp').write_text(s.replace('../experiments','experiments'))
 subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib variant.cpp -o variant.dylib'.split(),check=True)
def setup():
 l=ct.CDLL(str(Path('variant.dylib').resolve()))
 for k in ['execute','window','state']:getattr(l,k).argtypes=getattr(lib(),k).argtypes
 core.lib=lambda:l
def dev(s):
 setup();tr,te=setdata(s,.5);t=mix(s,cat(tr),0);v=[]
 for m in [0,256,512,1024,2048,4096,8192,16384]:
  flags['m']=m;b=network(s);run(b,t,True,'m');v.append(scores(te,run(b,te,False,'m')[0]))
 return v
if __name__=='__main__':
 build2()
 with ProcessPoolExecutor(3) as pool:v=np.array(list(pool.map(dev,range(296000,296006))))
 np.save('pilot.npy',v);print(v.mean(0))
