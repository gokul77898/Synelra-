from temporal import feedback as f
from temporal.research import *
def build_outcome():
    s=Path('temporal/feedback.cpp').read_text()
    s=s.replace('M=424','M=524').replace('int previous=-1;', 'int previous=-1; double consequence=0;')
    s=s.replace('   if(!clock)return -1;', '''   if(dim==524){
     for(int i=0;i<100;i++)x[424+i]=cut==6?0:consequence*x[324+i];
   }
   if(!clock)return -1;''')
    s=s.replace('     if(train)mot.reward','     mot.consequence=clip(r,1);\n     if(train)mot.reward')
    s=s.replace("     log[3*j]=o[0]","""     if(train&&lambda<0&&r!=0){std::fill_n(mot.credits,dim*4,0.);std::fill_n(mot.bias,4,0.);}
     log[3*j]=o[0]""").replace("r,eta,lambda);","r,eta,std::abs(lambda));")
    Path('temporal/outcome.cpp').write_text(s)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/outcome.cpp','-o','temporal/outcome.dylib'],check=True)
@lru_cache(None)
def dll():
    dll=ct.CDLL(str(Path('temporal/outcome.dylib').resolve()))
    dll.testnet.argtypes=lib().testnet.argtypes
    return dll
def sim(w,q,tape,train=False,cut=0,lam=.94):
    b=w.copy();x,c,_=tape;n=len(c);dim=len(w)//4-1
    l=np.zeros((n,24,3),'h');z=np.zeros((n,24,40),'f');m=np.zeros(4)
    assert dim in [324,328,424,524] and x.shape==(n,96) and c.shape==(n,24,4)
    assert dll().testnet(*ptr(w),18,dim,q,n,train,cut,.055,lam,0.,*ptr(x,c,l,m,z))==n
    assert np.isfinite(w).all() and (train or np.array_equal(b,w))
    return l[:,:x[0,0]],z[:,:x[0,0]],m[0]
if __name__=='__main__':
    build_outcome()
    v={}
    for s in range(266000,266006):
        q=5;te=dv.environment(s,q,46,256,2);tr=dv.environment(s,q,45,2400,0)
        for lam in [-.94]:
            w=f.model(s,524);sim(w,q,tr,True,lam=lam)
            for cut in [0,5,6]:
                l,z,_=sim(w,q,te,cut=cut)
                v.setdefault(str((lam,cut)),[]).append(list(l[:,:,2].mean(0)*.01))
    Path('reset_dev.json').write_text(json.dumps(v))
    for k in v:print(k,np.mean(v[k]),np.mean(v[k],0).round(2))
