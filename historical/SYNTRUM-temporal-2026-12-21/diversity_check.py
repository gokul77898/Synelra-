from experiments.diversity import *
def gradients():
    for a in [3,4,5,6,7,10,11,12]:
        s=initial(251000,NAMES[a]);k=PARS[a]
        def obj():
            d=np.zeros(k)
            v=lib().check_gradient(a,s.ctypes.data,7,d.ctypes.data)
            return v,d
        g=obj()[1];numeric=np.empty_like(g)
        for j in range(k):
            orig=s[j];s[j]=orig+1e-5;u=obj()[0];s[j]=orig-1e-5;v=obj()[0];s[j]=orig
            numeric[j]=(u-v)/2e-5
        print(NAMES[a],k,params(NAMES[a],s),abs(numeric-g).max(),flush=True)
        assert np.max(abs(numeric-g))<1e-6 and np.linalg.norm(g)>0
def concordance():
    for seed in DEV:
        rows,c,perm=environment(seed,0,0,240,0)
        tr=np.ascontiguousarray(rows[:,1:75]);r=rows[0,80:84].copy()
        for arm in ('expand','reuse','nogrow'):
            s=initial(seed,arm);m=s.copy()
            log,_,_=play(s,arm,0,(rows,c,perm),240,True)
            control=prior.play(m,'adaptive' if arm=='expand' else arm,(tr,tr,c,c,np.zeros((240,24))),r,0,240,True)[0]
            prior_rewards=(control[:,:,1]//16)*100.-3-20*((control[:,:,1]//4)%4==1)
            print('historical',seed,arm,abs(s-m).max(),flush=True)
            assert np.array_equal(m,s) and np.array_equal(control[:,:,0],log[:,:,0])
            assert np.array_equal(control[:,:,1]%4,log[:,:,1]) and np.array_equal(prior_rewards,log[:,:,2])
if __name__=='__main__':
    build();prior.build_all();gradients();concordance()
    seed=DEV[0]
    for q in range(8):
        tape=environment(seed,q,0,LIMIT,0)
        print(TASKS[q],[(name,len(play(initial(seed,name),name,q,tape,LIMIT,True,budget=.00013*LENGTH[q])[0])) for name in NAMES if name not in ('random','disabled')])
