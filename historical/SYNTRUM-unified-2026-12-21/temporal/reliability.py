from temporal.two import *
methods=['contrast','slowcontrast','persistence','covariance','both']
def compile():
    text=Path('temporal/predict.cpp').read_text()
    text=text.replace('int remap){','int remap,double*history){')
    text=text.replace('       if(train&&mode)', '''       if(train&&mode>=5){
          double h=pa*pb;
          double y=std::equal(o,o+4,mot.past);
          double joint=0;
          for(int k=0;k<3;k++){
             double prevalence=0;
             for(int j=0;j<4;j++)prevalence+=.25*(mot.past[j]==k);
             double centered=prevalence-history[1+k];
             history[4+k]+=.02*(centered*(y-history[0])-history[4+k]);
             history[1+k]+=.02*centered;
             joint+=std::abs(history[4+k]);
          }
          history[0]+=.02*(y-history[0]);
          history[7]+=.02*(y*h-history[7]);
          double rel=std::min(1.,history[7]/.08),corr=std::min(1.,joint/.04);
          gain=h*(mode==5?.25:mode==6?rel:mode==7?corr:corr*rel);
       }
       if(train&&mode)''')
    Path('temporal/reliability.cpp').write_text(text)
    subprocess.run(['clang++','-O3','-Wall','-std=c++17','-ffp-contract=off','-fno-strict-aliasing','-dynamiclib','temporal/reliability.cpp','-o','temporal/reliability.dylib'],check=True)
@lru_cache(None)
def kernel():
    l=ct.CDLL(str(Path('temporal/reliability.dylib').resolve()))
    l.predictor.argtypes=predict.kernel().predictor.argtypes+[ct.c_void_p];return l
def sim(w,method,q,tape,train=False,recode=False):
    before=w.copy();x,c,_=tape;n=len(x);l=np.zeros((n,24,3),'h');z=np.zeros((n,24,28),'f');m=np.zeros(4)
    mode=[1,5,6,7,8][methods.index(method)]
    assert len(w)==288 and x.shape==(n,96) and c.shape==(n,24,4)
    assert kernel().predictor(*ptr(w),mode,q,n,train,*ptr(dv.CELLS,x,c,l,m,z),recode,*ptr(w[280:]))==n
    assert np.isfinite(w).all() and (train or (np.array_equal(before[:262],w[:262]) and np.array_equal(before[280:],w[280:])))
    return l[:,:x[0,0]],m,z[:,:x[0,0]]
def job2(pair):
    phase,seed=pair;r=root/phase
    if (r/f'{seed}.json').exists():return
    tic=time.process_time();v={};raw={}
    tasks=[0,5,1,7,4,6,0]
    tapes=[dv.environment(seed,q,80+i,240,0) for i,q in enumerate(tasks)]
    held=dv.environment(seed,0,99,96,2)
    for method in methods:
        w=np.r_[dv.initial(seed,'reuse'),np.zeros(8)]
        for i,q in enumerate(tasks):
            if i==6:w=trained.copy()
            k=method+str(i);t=tapes[i]
            if method=='contrast':b=w[:280].copy()
            l,m,z=sim(w,method,q,t,True,i==6)
            if method=='contrast':
                ll=predict.pred(b,'contrast',q,t,True,i==6)[0]
                assert np.array_equal(b,w[:280]) and np.array_equal(ll,l)
            if i==0:trained=w.copy()
            raw[k+'actions']=l[:,:,1].astype('u1');raw[k+'w']=w.copy()
            raw[k+'trace']=z[:1].copy()
            h,m2,_=sim(w.copy(),method,0,held,False,i==6)
            raw[k+'held']=h[:,:,1].astype('u1')
            for s,y in zip(['cpu','train','gain','loss','infer','','amount','heldloss'],[*m,*m2]):v[k+s]=y
            if i==5:
                clone=w.copy();clone[112:115]=trained[112:115]
                v[k+'repair']=sim(clone,method,0,held)[1][1]
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,seed,v,raw);return seed
def review(v,phase):
    x={}
    for a in methods:
        print(a,np.round([v[a+str(i)].mean() for i in range(7)],3))
        if a!='contrast':
            for i in ['0','3','5','6']:
                x[a+i+'diff']=v[a+i]-v['contrast'+i]+(.20 if i!='5' else 0)
            x[a+'positive']=v[a+'5']
            x[a+'vsSlow']=v[a+'5']-v['slowcontrast5']
    x.pop('slowcontrastvsSlow')
    stats(v,x,phase)
if __name__=='__main__':
    if len(sys.argv)==1:
        compile();review(batch('pdev',272000,job2,6),'pdev')
    else:
        lock();subprocess.run(['shasum','-a','256','-c','reliability.lock'],check=True)
        for phase,start in [('reliability',273000),('reliabilityrep',274000)]:review(batch(phase,start,job2),phase)
