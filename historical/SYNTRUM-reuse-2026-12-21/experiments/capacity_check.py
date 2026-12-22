"""Reproduce state-transition tests with the untouched Python reference."""
import sys
import numpy as np
from experiments.capacity import *

def reference(seed,rule,episodes=24):
    tr,te,c,t,r=streams(seed)
    m=initial(seed,16)
    b=Retrieval(seed)
    # First 24 match historical training layouts and motor races exactly.
    max_error=0.
    for test,env,clocks in [(False,tr[:episodes],c[:episodes]),(True,te[:HELD],t[:HELD])]:
        if test:
            b.training=False
            b.noise=np.random.default_rng([seed,11115])
        log,z,_,_=run(m,env,clocks,r[[rule]*len(env)],not test,detail=True)
        for i in range(len(env)):
            w=world(seed,11111 if test else 0,i,test)
            assert np.array_equal(w.grid.ravel(),env[i,:49])
            b.reset_episode()
            for j in range(24):
                obs=w.obs()
                a=b.fire(obs)
                code,packed,pos,_=log[i,j]
                assert code==sum(x*3**k for k,x in enumerate(obs)) and pos==7*w.pos[0]+w.pos[1]
                _,reward,_=w.step(r[rule,a])
                assert a==packed%4 and reward==packed//16-.03-.2*(packed//4%4==1)
                actual=np.r_[b.pre,b.probabilities,b.predicted_reward,b.routing[0]]
                max_error=max(max_error,abs(actual-z[i,j,:18]).max())
                b.reinforce(reward)
        ref=np.r_[b.models.ravel(),b.model_offset.ravel(),b.model_loss,b.model_seen,b.predictor,
                  b.fast_reward,b.slow_reward,b.fast_error,b.slow_error,b.drive,b.routing,b.bank.ravel()]
        max_error=max(max_error,np.abs(ref-m[0]).max())
        print('seed',seed,'rule',rule,'frozen',test,'decisions',log.shape[0]*24,'max error',max_error,flush=True)
        print("state diff",abs(ref-m[0]).max(),"max index",int(np.argmax(abs(ref-m[0]))))
        assert max_error<1e-6

def restart(seed):
    tr,te,c,t,r=streams(seed)
    for size in SIZES:
        m=initial(seed,size)
        whole=run(m,tr,c,r[[1]*480])[0]
        part=initial(seed,size)
        head=run(part,tr[:24],c[:24],r[[1]*24])[0]
        rest=tuple(np.frombuffer(x.tobytes(),x.dtype).copy().reshape(x.shape) for x in part)
        tail=run(rest,tr[24:],c[24:],r[[1]*456])[0]
        assert np.array_equal(whole,np.vstack((head,tail))) and np.array_equal(m[0],rest[0])
        print('restart matched',size,flush=True)

if __name__=='__main__':
    build()
    for i in range(4):reference(DEV[0],i,480 if i==1 else 24)
    restart(DEV[1])
