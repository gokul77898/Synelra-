from temporal.research import *
def build_feedback():
    s=Path('temporal/cells.cpp').read_text()
    s=s.replace('M=324','M=424').replace('double strength=1;', 'double strength=1; int previous=-1;')
    s=s.replace('   if(!clock)return -1;', '''   if(dim>324){
     for(int a=0;a<4;a++){
       x[324+a]=(previous==a&&cut!=5);
       if(dim>328)for(int i=0;i<24;i++)x[328+24*a+i]=x[324+a]*x[12+i];
     }
   }
   if(!clock)return -1;''')
    s=s.replace('   return a;','   previous=a;return a;')
    Path('temporal/feedback.cpp').write_text(s)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/feedback.cpp','-o','temporal/feedback.dylib'],check=True)
@lru_cache(None)
def fb():
    dll=ct.CDLL(str(Path('temporal/feedback.dylib').resolve()))
    dll.testnet.argtypes=lib().testnet.argtypes
    return dll
def model(seed,dim):
    w=np.random.default_rng([seed,26101]).normal(0,.02,4*(dim+1))
    w[-4:]=init(seed,'dual')[-4:]
    return w
def sim(w,q,tape,train=False,cut=0,lam=.94):
    b=w.copy();x,c,_=tape;n=len(c);dim=len(w)//4-1
    l=np.zeros((n,24,3),'h');z=np.zeros((n,24,40),'f');m=np.zeros(4)
    assert dim in [324,328,424] and x.shape==(n,96) and c.shape==(n,24,4)
    assert fb().testnet(*ptr(w),18,dim,q,n,train,cut,.055,lam,0.,*ptr(x,c,l,m,z))==n
    assert np.isfinite(w).all() and (train or np.array_equal(b,w))
    return l[:,:x[0,0]],z[:,:x[0,0]],m[0]
def dev(seed):
    q=5;te=dv.environment(seed,q,46,256,2);tr=dv.environment(seed,q,45,2400,0)
    v={}
    for dim in [324,328,424]:
        for lam in [.94,0]:
            w=model(seed,dim);sim(w,q,tr,True,lam=lam)
            for cut in [0,5]:
                l,z,_=sim(w,q,te,cut=cut);v[f'{dim} {lam} {cut}']=list(l[:,:,2].mean(0)*.01)
    return v
if __name__=='__main__':
    build_feedback()
    v=[dev(s) for s in range(266000,266006)]
    Path('feedback_dev.json').write_text(json.dumps(v))
    for k in v[0]:
        a=np.mean([r[k] for r in v],0)
        print(k,round(a.mean(),3),a.round(2))
