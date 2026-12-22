from temporal.outcome import *
def compile_credit():
    s=Path('temporal/outcome.cpp').read_text()
    s=s.replace('Cells mot{};World','Cells mot{};double density=0;World').replace('std::abs(lambda));','lambda>1?.94*(1-density):std::abs(lambda));\n     density=std::max(.90*density,std::min(1.,std::abs(r)));')
    s=s.replace('mot.consequence=clip(r,1);','mot.consequence=clip(cut==2?prev[t]:r,1);').replace('std::abs(r)));','std::abs(mot.consequence)));')
    Path('temporal/credit.cpp').write_text(s)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/credit.cpp','-o','temporal/credit.dylib'],check=True)
@lru_cache(None)
def creditlib():
    l=ct.CDLL(str(Path('temporal/credit.dylib').resolve()))
    l.testnet.argtypes=lib().testnet.argtypes
    return l
def play(w,q,tape,train=False,cut=0,lam=2):
    b=w.copy();x,c,_=tape;n=len(c);dim=len(w)//4-1
    l=np.zeros((n,24,3),'h');z=np.zeros((n,24,40),'f');m=np.zeros(4)
    assert dim in [324,328,424,524] and x.shape==(n,96) and c.shape==(n,24,4)
    assert creditlib().testnet(*ptr(w),18,dim,q,n,train,cut,.055,lam,0.,*ptr(x,c,l,m,z))==n
    assert np.isfinite(w).all() and (train or np.array_equal(b,w))
    return l[:,:x[0,0]],z[:,:x[0,0]],m[0]
modes={'dual':(324,.94),'command':(328,.94),'context':(424,.94),'fixed':(524,.94),'instant':(524,0.),'reset':(524,-.94),'dynamic':(524,2.),'short':(324,2.),'shuffled':(524,2.)}
def study(seed,rep=False):
    v={};raw={}
    for q in [1,2,3,5,7]:
        tr=dv.environment(seed,q,45,2400,0);te=dv.environment(seed,q,46,128,2)
        for a,(dim,lam) in modes.items():
            if q!=5 and a in ['command','context','reset','short']:continue
            if rep and a in ['command','context','reset']:continue
            k=dv.TASKS[q]+a
            w=f.model(seed,dim)
            l,z,sec=play(w,q,tr,True,2 if a=='shuffled' else 0,lam)
            if a=='dual':
                wc=init(seed,a);lc=run(wc,a,q,tr,True)[0]
                assert np.array_equal(l,lc) and np.array_equal(w,wc)
            raw[k+'train']=l[:,:,1].astype('u1')
            raw[k+'w']=w.copy();v[k+'cpu']=sec
            for cut in ([0,5,6] if a=='dynamic' else [0]):
                g=k+(str(cut) if cut else '')
                l,z,sec=play(w,q,te,cut=cut)
                raw[g+'test']=l;raw[g+'trace']=z[:2].copy()
                v[g]=dv.unit(q,l);v[g+'infer']=sec
                if q==5:
                    for j in range(12):v[g+'step'+str(j)]=l[:,j,2].mean()*.01
                    v[g+'motion']=.5*np.abs(np.diff(z[:,1:,36:],axis=1)).sum(-1).mean().item()
    return v,raw
if __name__=='__main__':
    compile_credit()
    with ProcessPoolExecutor(3) as p:vs=[x[0] for x in p.map(study,range(266000,266006))]
    Path('credit_dev.json').write_text(json.dumps(vs))
    for t in 'BCDFH':
        print(t,[(k,round(np.mean([v[t+k] for v in vs]),3)) for k in list(modes)+['dynamic5','dynamic6'] if t+k in vs[0]])
