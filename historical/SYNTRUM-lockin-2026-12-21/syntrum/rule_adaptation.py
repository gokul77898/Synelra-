"""Autonomous plasticity regulation on the validated error-correction circuit."""
from dataclasses import dataclass
import numpy as np
from syntrum.mistakes import Config,MistakeController

BASE=Config(sensory='adaptive',credit='trace')

@dataclass(frozen=True)
class Adaptation:
    gain: bool=False
    decay: bool=False
    paths: bool=False
    fixed_gate: bool=False
    fixed_drive: float=-1.
    rate: float=.38
    decay_rate: float=.035
    relative: bool=False
    contrast: bool=False
    cap_rate: float=1.52
    floor_decay: float=0.
    protect_inactive: bool=False
    separate_predictor: bool=False

class RateController(MistakeController):
    """All gate inputs are actual outcome/reward history and neural activity."""
    def __init__(self,seed,options=Adaptation()):
        self.options=options
        super().__init__(seed,BASE)
        self.fast_reward=0.
        self.slow_reward=0.
        self.fast_error=0.
        self.slow_error=0.
        self.drive=0.
        self.last_drive=0.
        self.rate_used=options.rate
        self.routing=np.array([.98,.02])
        self.bank=np.stack([self.weight.copy(), self.weight.copy()])
        self.bank_tag=np.zeros_like(self.bank)
        self.bank_predictor=np.zeros((2,16))
        self.models=np.zeros((2,4,12,13))
        self.model_offset=np.zeros((2,4,13))
        self.model_offset[:,:,:12]=1/3
        self.previous=None
        self.model_loss=np.full(2,.2)
        self.model_seen=np.zeros(2)
        self.training=True
        self.events=[]

    def reset_episode(self):
        super().reset_episode()
        if hasattr(self,'bank_tag'):
            self.bank_tag.fill(0)
            self.previous=None

    def infer(self,pre):
        if self.previous is None:return
        source,action,reward,prior=self.previous
        prediction=np.einsum('i,kij->kj',source,self.models[:,action])+self.model_offset[:,action]
        target=np.r_[pre,reward]
        residual=target-prediction
        # Both the next sensory outcome and the scalar previous reward are observable.
        # The likelihood is a bounded heuristic, not a calibrated probability.
        loss=np.mean(residual[:,:12]**2,axis=1)+.35*np.minimum(2.,residual[:,12]**2)
        if self.options.relative:
            # An unexpectedly poor active predictor loses prior influence.
            # Competition compares the excess residual to each bank's learned
            # typical error, with a small symmetric prior allowing exploration.
            unexpected=np.maximum(0.,loss-self.model_loss)
            evidence=loss+1.5*unexpected
            prior=(1-.12*self.drive)*self.routing+.06*self.drive
            log=np.log(.96*prior+.02)-6*evidence
        else:
            log=np.log(.98*self.routing+.01)-12*loss
        context=np.exp(log-log.max())
        context=context/context.sum()
        if not self.options.fixed_gate:
            self.routing=context
        if self.training:
            responsibility=self.routing**3
            responsibility/=responsibility.sum()
            self.model_loss+=.015*responsibility*(loss-self.model_loss)
            self.model_seen+=responsibility
            eta=.15*responsibility
            self.models[:,action]+=eta[:,None,None]*source[None,:,None]*residual[:,None,:]/(1+source@source)
            self.model_offset[:,action]+=eta[:,None]*residual/(1+source@source)
            np.clip(self.models,-2,2,out=self.models)
            np.clip(self.model_offset,-2,2,out=self.model_offset)
        self.previous=None

    def fire(self,observation):
        self.tick_log=[]
        self.pre=self.sense(np.asarray(observation),3)/3
        if self.options.paths:
            self.infer(self.pre)
            self.weight[:]=np.einsum('k,kij->ij',self.routing,self.bank)
        self.context=np.r_[self.pre,self.motor]
        self.predicted_reward=float(self.context@(self.routing@self.bank_predictor if self.options.separate_predictor else self.predictor))
        self.motor_potential=self.pre@self.weight+self.bias
        rates=np.exp(self.motor_potential)
        self.probabilities=rates/rates.sum()
        self.latencies=self.noise.exponential(1/rates)
        a=int(self.latencies.argmin())
        self.motor.fill(0)
        self.motor[a]=1
        self.trace=np.outer(self.pre,self.motor-self.probabilities)*self.contacts
        self.behavior_probability=self.probabilities[a]
        return a

    def reinforce(self,reward):
        if not self.training:return
        o=self.options
        delta=reward-self.predicted_reward
        # Low-pass signed deficits rather than absolute surprise; zero-mean
        # reward fluctuations have cancelling signs. Slow reference follows experience.
        self.fast_reward=.92*self.fast_reward+.08*reward
        self.slow_reward=.995*self.slow_reward+.005*reward
        self.fast_error=.9*self.fast_error+.1*delta
        self.slow_error=.995*self.slow_error+.005*delta
        if o.contrast:
            # Signed prediction deficit is scaled by a running level of
            # unpredictability. Isolated positive and negative errors cancel.
            self.error_scale=.97*getattr(self,'error_scale',.3)+.03*abs(delta)
            target=np.clip((self.slow_reward-self.fast_reward+.5*(self.slow_error-self.fast_error)-.02)/(.12+.35*self.error_scale),0,1)
        else:
            target=np.clip((self.slow_reward-self.fast_reward+.5*(self.slow_error-self.fast_error)-.025)/.12,0,1)
        self.drive=.9*self.drive+.1*target
        drive=self.drive if o.fixed_drive<0 else o.fixed_drive
        self.last_drive=drive
        eta=min(o.cap_rate,o.rate*(1+3*drive)) if o.gain else o.rate
        self.rate_used=eta
        shrink=1-o.floor_decay-o.decay_rate*drive if o.decay else 1.
        old=self.weight.copy()
        self.history_tag=.6*self.history_tag+self.trace
        if o.paths:
            # Gradient of the mixed efficacy with context held constant.
            # Each bank has its own decaying local eligibility tag.
            self.bank_tag=.6*self.bank_tag+self.routing[:,None,None]*self.trace
            bank_shrink=1-(1-shrink)*self.routing[:,None,None] if o.protect_inactive else shrink
            self.bank[:]=np.clip(bank_shrink*self.bank+eta*delta*self.bank_tag,-5,5)*self.contacts
            self.weight[:]=np.einsum('k,kij->ij',self.routing,self.bank)
            self.previous=(self.pre.copy(),int(self.motor.argmax()),reward,self.routing.copy())
        else:
            self.weight[:]=np.clip(shrink*self.weight+eta*delta*self.history_tag,-5,5)*self.contacts
        self.predictor+=.045*delta*self.context
        if o.separate_predictor:
            self.bank_predictor+=.045*self.routing[:,None]*delta*self.context
        self.outcome_trace=.85*self.outcome_trace+.15*delta
        self.steps+=1
        if self.audit:
            self.events.append(dict(error=delta,weight_before=old,weight_after=self.weight.copy(),
                tag=self.trace.copy(),history=self.history_tag.copy(),drive=self.drive,
                routing=self.routing.copy(),rate=eta,shrink=shrink,bank=self.bank.copy(),
                bank_tags=self.bank_tag.copy(),reward=reward,fast_reward=self.fast_reward,
                slow_reward=self.slow_reward,fast_error=self.fast_error,slow_error=self.slow_error))
