"""Generate conventional comparators from a copy of the audited historical policy."""
from temporal.lab import *
agents=['RNN','GRU','ATTN','LSTM','RNNmem','GRUmem','ATTNmem','LSTMmem']
def compile_peers():
    h=Path('experiments/diverse_policy.hpp').read_text()
    h=h.replace('P=256, H=10','P=1600, H=30').replace('ATTNBIG};','ATTNBIG,LSTM};')
    h=h[:h.index('inline int width')]+'''inline int width(int a){int n[]={30,15,14,13,11,5,6,4};return n[a];}
inline int kind(int a){int b[]={RNN,GRU,ATTN,LSTM};return b[a%4];}
'''+h[h.index('inline int npar'):]
    h=h.replace('case GRU:return','case LSTM:return 4*h*(13+h)+4*(h+1);case GRU:return')
    h=h.replace('if(b==RNN||b==GRU){','''if(b==LSTM){
        int m=h+13;
        for(int i=0;i<h;i++){
            double val[4];
            for(int j=0;j<4;j++){
                auto row=w+(i+h*j)*m;
                val[j]=dot(row,f.x,13)+dot(row+13,prev,h);
            }
            f.z[i]=sigmoid(val[0]);f.r[i]=sigmoid(val[1]+1);f.q[i]=sigmoid(val[2]);f.cand[i]=tanh(val[3]);
            f.k[i]=f.r[i]*(t?seq[t-1].k[i]:0)+f.z[i]*f.cand[i];f.h[i]=f.q[i]*tanh(f.k[i]);
        }
        for(int a=0;a<4;a++)f.p[a]=dot(w+4*m*h+a*(h+1),f.h,h)+w[4*m*h+a*(h+1)+h];
    }else if(b==RNN||b==GRU){''')
    h=h.replace('double dh[H]={};','double dh[H]={},dc[H]={};')
    h=h.replace('if(b==PG||b==AC){','''if(b==LSTM){
            int m=h+13;
            double next[H]={},zero[H]={};
            auto prev=t?seq[t-1].h:zero;
            for(int a=0;a<4;a++){
                int j=4*m*h+a*(h+1);
                dw[j+h]+=dl[a];
                for(int i=0;i<h;i++){dh[i]+=w[j+i]*dl[a];dw[j+i]+=dl[a]*f.h[i];}
            }
            for(int i=0;i<h;i++){
                double y=tanh(f.k[i]);dc[i]+=dh[i]*f.q[i]*(1-y*y);
                double v[4]={dc[i]*f.cand[i]*f.z[i]*(1-f.z[i]),dc[i]*(t?seq[t-1].k[i]:0)*f.r[i]*(1-f.r[i]),
                    dh[i]*y*f.q[i]*(1-f.q[i]),dc[i]*f.z[i]*(1-f.cand[i]*f.cand[i])};
                dc[i]*=f.r[i];
                for(int j=0;j<4;j++){
                    int at=(j*h+i)*m;
                    for(int l=0;l<13;l++)dw[at+l]+=v[j]*f.x[l];
                    for(int l=0;l<h;l++){dw[at+13+l]+=v[j]*prev[l];next[l]+=v[j]*w[at+13+l];}
                }
            }
            std::copy_n(next,h,dh);
        }else if(b==PG||b==AC){''')
    # Only the unmodified world is needed, remove historical motor batch.
    src=Path('experiments/diversity.cpp').read_text()
    src=src[src.index('#include <math'):src.index('struct Motor')]+src[src.index('static double cpu'):src.index('extern "C" int dims')]
    src=src.replace('if(a==AC)objective+=.5*u*f[t].value;','')
    Path('temporal/generated.cpp').write_text(h+'\n'+src+'\n'+Path('temporal/comparison.inc').read_text())
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-ffp-contract=off','-Iexperiments','-dynamiclib','temporal/generated.cpp','-o','temporal/comparison.dylib'],check=True)
@lru_cache(None)
def dll():
    l=ct.CDLL(str(Path('temporal/comparison.dylib').resolve()))
    p,i,d=ct.c_void_p,ct.c_int,ct.c_double
    l.check_gradient.argtypes=[i,p,i,p];l.check_gradient.restype=d
    l.roll.argtypes=[p]+4*[i]+[d]+4*[p]
    return l
def start(seed,a):
    i=agents.index(a);k=dll().size_peer(i)
    rng=np.random.default_rng([seed,26108,i])
    w=np.zeros(4*k+2);w[:k]=rng.normal(0,.19,k);w[3*k:4*k]=1
    if i<4:
        z=rng.choice(k,k-1299,False)
        w[z]=0;w[3*k+z]=0
    else:assert w.nbytes<=10400
    return w
def evaluate(w,a,q,tape,train=False,budget=0.):
    rows,c,_=tape;n=len(c);z=np.zeros((n,24,3),'h');m=np.zeros(1);b=w.copy()
    count=dll().roll(*ptr(w),agents.index(a),q,n,train,budget,*ptr(rows,c,z,m))
    assert 0<count<=n and np.isfinite(w).all() and (train or np.array_equal(w,b))
    return z[:count,:rows[0,0]].copy(),m[0],None
if __name__=='__main__':
    compile_peers()
    for i,a in enumerate(agents):
        w=start(261000,a);k=dll().size_peer(i)
        def f(w):
            d=np.zeros_like(w);return dll().check_gradient(i,*ptr(w),6,*ptr(d)),d
        d=f(w)[1];worst=0
        for j in range(k):
            b=w.copy();b[j]+=1e-5;y=f(b)[0];b[j]-=2e-5
            worst=max(worst,abs((y-f(b)[0])/2e-5-d[j]))
        print(a,k,w.nbytes,worst)
        assert worst<1e-5
