"""Matched-budget topology selectors on the existing continual spiking policy."""
import numpy as np
from syntrum.continual import ContinualController, Mechanisms

METHODS = ('fixed','uniform','syntrum','magnitude','correlation','rigl-style','utility')
BUDGET = 30
PERIOD = 24


class ConnectivityController(ContinualController):
    def __init__(self, seed, method):
        super().__init__(seed, Mechanisms(consolidation=True,recurrence=True))
        self.method = method
        self.contacts.fill(False)
        self.contacts.flat[self.growth.choice(48,BUDGET,replace=False)] = True
        self.weight[:] = self.growth.normal(0,.08,self.weight.shape)*self.contacts
        self.slow[:] = self.weight
        self.average = np.zeros_like(self.weight)
        self.second = np.zeros_like(self.weight)
        self.correlation = np.zeros_like(self.weight)
        self.mean_pre = np.zeros(12)
        self.mean_motor = np.zeros(4)
        self.last_gradient = np.zeros_like(self.weight)
        self.redundancy = np.zeros((12,12))
        self.swaps = []

    def reinforce(self,reward):
        error = reward-self.predicted_reward
        rates = np.exp(self.motor_potential)
        g = error*np.outer(self.pre,self.motor-rates/rates.sum())
        self.last_gradient[:] = g
        self.average += .06*(g-self.average)
        self.second += .06*(g*g-self.second)
        pre = self.pre-self.mean_pre
        motor = self.motor-self.mean_motor
        self.correlation += .06*(np.outer(pre,motor)-self.correlation)
        self.redundancy += .06*(np.outer(pre,pre)-self.redundancy)
        self.mean_pre += .06*pre
        self.mean_motor += .06*motor
        super().reinforce(reward)
        if self.steps%PERIOD==0:
            self.rewire()

    def rewire(self):
        active = self.contacts.ravel()
        present = np.flatnonzero(active)
        absent = np.flatnonzero(~active)
        w = np.abs(self.effective()).ravel()
        demand = (self.demand*self.coactivity).ravel()
        historic = ((np.abs(self.effective())+.02)*self.coactivity+self.importance).ravel()
        corr = np.abs(self.correlation).ravel()
        scale = np.sqrt(np.maximum(0.,np.diag(self.redundancy)))
        overlap = np.abs(self.redundancy)/(.02+np.outer(scale,scale))
        np.fill_diagonal(overlap,0.)
        coverage = (overlap @ self.contacts)/np.maximum(1,self.contacts.sum(0))
        reliability = np.abs(self.average)/np.sqrt(.001+self.second)
        proposal = (reliability*(1-.5*coverage)).ravel()
        retain = (np.abs(self.effective())*np.sqrt(self.second)+.15*self.importance).ravel()
        random_order = self.growth.random((2,48))
        # Evaluate all scores in every arm to match scheduled statistical work.
        pick = {
            'uniform': (present[np.argmin(random_order[0,present])],absent[np.argmax(random_order[1,absent])]),
            'syntrum': (present[np.argmin(historic[present])],
                        absent[np.argmax(np.log(demand[absent]+1e-12)-np.log(-np.log(random_order[1,absent])))]),
            'magnitude': (present[np.argmin(w[present])],absent[np.argmax(random_order[1,absent])]),
            'correlation': (present[np.argmin(corr[present])],absent[np.argmax(corr[absent])]),
            'rigl-style': (present[np.argmin(w[present])],absent[np.argmax(np.abs(self.last_gradient.ravel()[absent]))]),
            'utility': (present[np.argmin(retain[present])],absent[np.argmax(proposal[absent])]),
        }
        if self.method=='fixed':
            return
        drop,grow = pick[self.method]
        self.contacts.flat[drop] = False
        self.contacts.flat[grow] = True
        for array in (self.weight,self.slow,self.trace,self.importance):
            array.flat[drop] = array.flat[grow] = 0.
        self.swaps.append((self.steps,int(drop),int(grow)))
