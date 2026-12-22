"""Frozen prediction-driven retrieval, with variable numbers of competing banks."""
import hashlib
import numpy as np
from syntrum.rule_adaptation import RateController, Adaptation

class Retrieval(RateController):
    def __init__(self, seed, banks=2):
        super().__init__(seed, Adaptation(paths=True, relative=True))
        if banks != 2:
            self.routing=np.full(banks,.02/(banks-1))
            self.routing[0]=.98
            for name in ('bank','bank_tag','bank_predictor','models','model_offset','model_loss','model_seen'):
                v=getattr(self,name)
                setattr(self,name,np.repeat(v[:1],banks,axis=0))

    def infer(self,pre):
        if len(self.routing)==2:
            return super().infer(pre)
        if self.previous is None:return
        source,action,reward,_=self.previous
        residual=np.r_[pre,reward]-(np.einsum('i,kij->kj',source,self.models[:,action])+self.model_offset[:,action])
        loss=np.mean(residual[:,:12]**2,axis=1)+.35*np.minimum(2,residual[:,12]**2)
        n=len(self.routing)
        prior=(1-.12*self.drive)*self.routing+.12*self.drive/n
        log=np.log(.96*prior+.04/n)-6*(loss+1.5*np.maximum(0,loss-self.model_loss))
        if not self.options.fixed_gate:
            self.routing=np.exp(log-log.max());self.routing/=self.routing.sum()
        if self.training:
            rho=self.routing**3;rho/=rho.sum()
            self.model_loss+=.015*rho*(loss-self.model_loss)
            self.model_seen+=rho
            eta=.15*rho/(1+source@source)
            self.models[:,action]+=eta[:,None,None]*source[None,:,None]*residual[:,None,:]
            self.model_offset[:,action]+=eta[:,None]*residual
            np.clip(self.models,-2,2,out=self.models)
            np.clip(self.model_offset,-2,2,out=self.model_offset)
        self.previous=None

    def reinforce(self,reward):
        if self.training:
            super().reinforce(reward)
        else:
            # Supply the observed transition to the fixed learned predictors.
            # No predictor, plasticity statistic, eligibility or coefficient is trained.
            self.previous=(self.pre.copy(),int(self.motor.argmax()),reward,self.routing.copy())

    def digest(self):
        # All nonvolatile array state, including unused inherited parameters.
        # weight is the derived instantaneous mixture of the immutable banks.
        volatile={'weight','routing','voltage','recurrent_current','motor','trace','pre','context',
                  'motor_potential','probabilities','latencies','fatigue','last_receptor','history_tag','bank_tag'}
        h=hashlib.sha256()
        for k,v in sorted(vars(self).items()):
            if isinstance(v,np.ndarray) and k not in volatile:
                h.update(k.encode());h.update(str(v.shape).encode());h.update(v.tobytes())
        return h.hexdigest()
