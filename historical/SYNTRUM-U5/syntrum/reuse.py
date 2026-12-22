"""Factorized motor competition. No mapping, world coordinates or task index."""
import math
import numpy as np
from syntrum.lockin import Persistence

class Reuse(Persistence):
    def __init__(self,seed):
        super().__init__(seed)
        self.direct=self.weight.copy()
        self.shared=np.zeros(3)
        self.conditional=np.zeros(3)
        self.residual=np.zeros((12,4))
        self.active=np.zeros((12,4),bool)
        self.usage=np.zeros((12,4))
        self.routing=np.full((4,4),.25)
        self.bank_tag=np.zeros(99)
        self.last_ports=None

    def transition(self,obs):
        if self.previous is not None:
            a=self.previous
            same=int(np.array_equal(obs,self.last_ports))
            mass=[];pr=[];loss=0.
            for i,c in enumerate(self.last_ports):
                p=1/(1+math.exp(-self.conditional[c]));pr.append(p)
                likelihood=p if same else 1-p
                q=self.routing[a,i]
                loss+=q*(1-likelihood)
                mass.append((.999*q+.00025)*(.01+.98*likelihood))
            self.surprise+=.18*(loss-self.surprise)
            self.routing[a]=np.array(mass)/sum(mass)
            if self.training:
                grad=np.zeros(3)
                for i,c in enumerate(self.last_ports):
                    grad[c]+=self.routing[a,i]*(same-pr[i])
                self.conditional[:]=np.clip(self.conditional+.06*grad,-6,6)
        self.last_ports=obs.copy()

    def fire(self,observation):
        obs=np.asarray(observation)
        self.pre=self.sense(obs,3)/3
        self.transition(obs)
        h=[1/(1+math.exp(-v)) for v in self.conditional]
        g=min(1.,1.25*(max(h)-min(h)))
        scale=1-.8*min(1.,max(0.,(self.deficit+.42*max(0.,self.surprise-.20)-.075)/.1))
        self.context=np.concatenate((self.pre,self.motor))
        self.predicted_reward=sum(self.pre*self.predictor[:12])
        if self.previous is not None:self.predicted_reward+=self.predictor[12+self.previous]
        gates=np.repeat(self.routing.T,3,axis=0)*g
        self.weight[:]=(1-g)*self.direct+gates*(self.shared[None,:,None]+self.residual.reshape(4,3,4)).reshape(12,4)
        self.motor_potential=sum(self.pre[:,None]*self.weight)*scale
        rates=np.array([math.exp(y) for y in self.motor_potential])
        self.probabilities=rates/sum(rates)
        self.latencies=self.noise.exponential(1/rates)
        a=int(self.latencies.argmin());self.motor.fill(0);self.motor[a]=1
        self.trace=self.pre[:,None]*(scale*(self.motor-self.probabilities))
        self.behavior_probability=self.probabilities[a]
        return a

    def reinforce(self,reward):
        delta=reward-self.predicted_reward
        self.deficit=.85*self.deficit-.15*min(.4,max(-.4,delta))
        if self.training:
            h=[1/(1+math.exp(-v)) for v in self.conditional]
            g=min(1.,1.25*(max(h)-min(h)))
            gates=np.repeat(self.routing.T,3,axis=0)*g
            self.usage+=self.pre[:,None]*gates
            self.active|=self.usage>=25
            self.bank_tag*=.6
            self.bank_tag[:48]+=((1-g)*self.trace*self.contacts).ravel()
            self.bank_tag[48:96]+=(self.trace*gates*self.active).ravel()
            pooled=np.zeros(3)
            for j,v in enumerate((self.trace*gates).flat):pooled[(j//4)%3]+=v
            self.bank_tag[96:]+=pooled
            self.direct[:]=np.clip(self.direct+.38*delta*self.bank_tag[:48].reshape(12,4),-5,5)
            self.residual[:]=np.clip(self.residual+.12*delta*self.bank_tag[48:96].reshape(12,4),-3,3)
            self.shared[:]=np.clip(self.shared+.24*delta*self.bank_tag[96:],-5,5)
            self.predictor+=.045*delta*self.context
        self.previous=int(self.motor.argmax())
