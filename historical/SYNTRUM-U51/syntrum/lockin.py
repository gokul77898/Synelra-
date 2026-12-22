"""Two existing motor banks, online prediction of receptor persistence.
Uses the historical Python simulator's receptors, feedback, eligibility and weight update.
"""
import numpy as np
from syntrum.retrieval import Retrieval

class Persistence(Retrieval):
    def __init__(self,seed,attenuate=True):
        super().__init__(seed)
        self.attenuate=attenuate
        self.deficit=self.surprise=0.

    def transition(self,obs):
        if self.previous is not None:
            _,a,_,_=self.previous
            same=int(np.array_equal(self.last_ports,obs))
            idx=3*np.arange(4)+self.last_ports
            u=self.model_offset[:,a,12]+self.models[:,a,idx,12].sum(1)
            p=1/(1+np.exp(-u))
            likelihood=p if same else 1-p
            self.surprise+=.18*(self.routing@(1-likelihood)-self.surprise)
            mass=(.9998*self.routing+.0001)*(.01+.98*likelihood)**.85
            self.routing=mass/mass.sum()
            if self.training:
                rho=self.routing**3
                rho/=rho.sum()
                self.model_seen+=rho
                step=.28*rho*(same-p)
                self.model_offset[:,a,12]=np.clip(self.model_offset[:,a,12]+step,-4,4)
                self.models[:,a,idx,12]=np.clip(self.models[:,a,idx,12]+step[:,None],-6,6)
            self.previous=None
        self.last_ports=obs.copy()

    def fire(self,observation):
        obs=np.asarray(observation)
        self.pre=self.sense(obs,3)/3
        self.transition(obs)
        level=np.clip((self.deficit+.42*max(0,self.surprise-.20)-.075)/.10,0,1)
        scale=1-.80*level if self.attenuate else 1.
        self.weight[:]=np.einsum('k,kij->ij',self.routing,self.bank)
        self.context=np.r_[self.pre,self.motor]
        self.predicted_reward=float(self.context@self.predictor)
        self.motor_potential=scale*(self.pre@self.weight+self.bias)
        rates=np.exp(self.motor_potential)
        self.probabilities=rates/rates.sum()
        self.latencies=self.noise.exponential(1/rates)
        a=int(self.latencies.argmin())
        self.motor.fill(0)
        self.motor[a]=1
        self.trace=np.outer(self.pre,(self.motor-self.probabilities)*scale)*self.contacts
        self.behavior_probability=self.probabilities[a]
        return a

    def reinforce(self,reward):
        self.deficit=.85*self.deficit-.15*np.clip(reward-self.predicted_reward,-.4,.4)
        super().reinforce(reward)
