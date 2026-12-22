from lab3 import *
def buildpeers():
 h=Path('experiments/diverse_policy.hpp').read_text().replace('P=256, H=10','P=4800, H=50').replace('case RNN:return 5;case GRU:return 2;', 'case RNN:return 50;case GRU:return 25;').replace('13','33')
 src=Path('experiments/diversity.cpp').read_text()
 src=src[src.index('#include <math'):src.index('struct Motor')]+src[src.index('static double cpu'):src.index('extern "C" int dims')]
 r=Path('temporal/comparison.inc').read_text().replace('int q,int n','const uint8_t*q,const uint8_t*stim,int n').replace('rows+96*i,q);','''rows+96*i,q[i]);
        double cxt[15]{},hist[24][3]{};
        for(int j=0;j<24;j++)for(int k=0;k<4;k++){
          int z=stim[96*i+4*j+k];hist[j][z]+=.25;cxt[z]+=1./96;
        }
        for(int d=1;d<=12;d++)for(int j=d;j<24;j++)for(int k=0;k<3;k++)
          cxt[d+2]+=std::abs(hist[j][k]-hist[j-d][k])/(24-d);''').replace('f.x[12]=1;', '''f.x[12]=1;std::copy_n(cxt,15,f.x+13);
            if(t){f.x[28+seq[t-1].action]=1;f.x[32]=seq[t-1].reward;}''')
 Path('peers3.cpp').write_text(h.replace('lr=.01','lr=.001')+'\n'+src+'\n'+r)
 subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -Iexperiments -dynamiclib peers3.cpp -o peers3.dylib'.split(),check=True)
@lru_cache(None)
def dll3():
 l=ct.CDLL(str(Path('peers3.dylib').resolve()))
 p,i,d=ct.c_void_p,ct.c_int,ct.c_double
 l.roll.argtypes=[p,i,p,p,i,i,d,p,p,p,p]
 l.check_gradient.argtypes=[i,p,i,p];l.check_gradient.restype=d
 return l
def start3(s,a,h=4194):
 k=dll3().size_peer(a);w=np.zeros(4*k+2)
 rng=np.random.default_rng([s,503,a]);w[:k]=rng.normal(0,.125,k);w[3*k:4*k]=1
 j=rng.choice(k,k-h,False);w[j]=w[3*k+j]=0
 return w
def roll(w,t,a,train,budget=0.):
 q,x,z,c=t;n=len(q);m=np.zeros(1);l=np.zeros((n,24,3),'h');b=w.copy()
 r=dll3().roll(*ptr(w),a,*ptr(q,z),n,train,budget,*ptr(x,c,l,m))
 assert 0<r<=n and (train or np.array_equal(b,w)) and np.isfinite(w).all()
 return l[:r],r,m[0]
if __name__=='__main__':
 buildpeers()
 for a in [3,4]:
  w=start3(308000,a);k=dll3().size_peer(a)
  def f(w):
   g=np.zeros(k);return dll3().check_gradient(a,*ptr(w),6,*ptr(g)),g
  d=f(w)[1];mx=0
  for i in range(k):
   b=w.copy();b[i]+=1e-5;u=f(b)[0];b[i]-=2e-5
   mx=max(mx,abs((u-f(b)[0])/2e-5-d[i]))
  print(a,k,dll3().peer_frames(),mx);assert mx<1e-6
