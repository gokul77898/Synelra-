"""Independent Python implementation on the original sensory and escape-rate simulator."""
import numpy as np
from syntrum.lockin import Persistence

class Expand(Persistence):
    def __init__(self,seed,width=2,grow=True):
        super().__init__(seed)
        self.grow=grow
        self.width=width
        self.routing=np.zeros(8);self.routing[0]=.98;self.routing[1:width]=.02/(width-1)
        self.bank=np.zeros((8,12,4));self.bank[:width]=self.weight
        self.mask=np.zeros_like(self.bank);self.mask[:width]=self.contacts
        self.syn=np.zeros((8,4,13))
        if width>2:
            self.syn[2:width]=np.random.default_rng([seed,23051]).normal(0,.01,(6,4,13))[:width-2]
        self.seen=np.zeros(8);self.excess=np.zeros(8);self.success=np.zeros(8)
        self.age=np.zeros(8);self.demand=np.zeros_like(self.bank)
        self.bank_tag=np.zeros_like(self.bank)
        self.repeat=self.uncertainty=self.short=self.long=0.
        self.swaps=0
        # Compute unmasked race scores. Only self.mask defines live synapses.
        self.contacts[:]=True

    def transition(self,obs):
        if self.previous is not None:
            a=self.previous
            same=int(np.array_equal(self.last_ports,obs))
            idx=3*np.arange(4)+self.last_ports
            n=self.width
            model=self.syn[:n,a]
            p=1/(1+np.exp(-(model[:,12]+model[:,idx].sum(1))))
            L=p if same else 1-p
            self.surprise+=.18*(self.routing[:n]@(1-L)-self.surprise)
            mass=(.9998*self.routing[:n]+.0002/n)*(.01+.98*L)**.85
            self.routing[:n]=mass/mass.sum()
            if self.training:
                evidence=self.excess[:n]
                evidence[:]=np.clip(.98*evidence+np.minimum(1.5,-np.log(.01+.98*L))-.49,0,24)
                mature=self.seen[:n].min()
                rho=self.routing[:n]**3;rho/=rho.sum()
                factor=1/(1+self.seen[:n]/900.) if self.grow else 1.
                step=.28*factor*rho*(same-p)
                self.seen[:n]+=rho
                model[:,12]=np.clip(model[:,12]+step,-4,4)
                model[:,idx]=np.clip(model[:,idx]+step[:,None],-6,6)
                if self.grow and n<8 and mature>320 and evidence.min()>6:
                    stall=np.clip(1-20*(self.short-self.long),0,1)
                    pressure=evidence.min()+1.8*self.repeat+1.1*self.uncertainty+.8*stall+1.2*self.surprise
                    if pressure>9:
                        self.routing[:n]*=.02;self.routing[n]=.98
                        self.mask[n]=self.mask[0]
                        self.width+=1;self.excess.fill(0);self.bank_tag.fill(0)
        self.last_ports=obs.copy()

    def reinforce(self,reward):
        delta=reward-self.predicted_reward
        self.deficit=.85*self.deficit-.15*np.clip(delta,-.4,.4)
        a=int(self.motor.argmax())
        if self.training:
            self.steps+=1
            self.repeat+=.09*((a==self.previous and reward<0)-self.repeat)
            self.short+=.03*(reward-self.short);self.long+=.003*(reward-self.long)
            self.uncertainty+=.08*(1-self.routing.max()-self.uncertainty)
            self.predictor+=.045*delta*self.context
            factor=1/(1+self.success/450.) if self.grow else np.ones(8)
            self.success+=self.routing*max(0,reward)
            g=self.routing[:,None,None]*self.trace
            self.bank_tag=.6*self.bank_tag+g*self.mask
            self.bank[:]=np.clip(self.bank+.38*factor[:,None,None]*delta*self.bank_tag,-5,5)
            k=int(self.routing.argmax())
            if self.grow and self.routing[k]>.9:
                self.demand[k]+=.012*(np.abs(g[k])-self.demand[k])
                self.age[k]+=1
                if self.age[k]>=1024:
                    self.age[k]=0
                    lo=np.where(self.mask[k],abs(self.bank[k])+self.demand[k],np.inf)
                    hi=np.where(self.mask[k],-1,self.demand[k])
                    if lo.min()<.12 and hi.max()>.002:
                        j=lo.argmin();h=hi.argmax()
                        self.mask[k].flat[j]=0;self.mask[k].flat[h]=1
                        self.bank[k].flat[j]=self.bank[k].flat[h]=0
                        self.bank_tag[k].flat[j]=self.bank_tag[k].flat[h]=0
                        self.swaps+=1
        self.previous=a
