"""Sparse, discrete-time AdEx research simulator. Units: ms, mV, pA, pF, nS."""
from dataclasses import dataclass
import os
import pickle
import tempfile
import numpy as np


@dataclass(frozen=True)
class Config:
    n: int = 1000
    slots: int = 16
    degree: int = 8
    dt: float = 0.5
    capacitance: float = 200.
    leak: float = 10.
    rest: float = -70.
    threshold: float = -50.
    slope: float = 2.
    cutoff: float = -30.
    reset: float = -58.
    refractory_ms: float = 2.
    adapt_a: float = 2.
    adapt_b: float = 30.
    adapt_tau: float = 150.
    dend_tau: float = 5.
    pulse: float = 350.
    max_delay: int = 6  # ticks
    excitatory_fraction: float = .8
    target_hz: float = 8.
    eta: float = .015
    reward_gain: float = .03
    rewire_ticks: int = 400
    budget: float = 5.


class Brain:
    def __init__(self, c=Config(), seed=1):
        if not (0 <= c.degree <= c.slots < c.n and c.dt > 0 and c.max_delay >= 1):
            raise ValueError("invalid topology or time step")
        self.c = c
        self.rng = np.random.default_rng(seed)
        n = c.n
        self.v = self.rng.uniform(c.rest, c.reset, n)
        self.w = np.zeros(n)
        self.ref = np.zeros(n, dtype=int)
        self.rate = np.full(n, c.target_hz)
        self.trace = np.zeros(n)
        self.dend = np.zeros(n)
        self.sign = np.where(np.arange(n) < round(n*c.excitatory_fraction), 1, -1)
        self.dst = np.full((n, c.slots), -1, dtype=int)
        for i in range(n):
            choices = self.rng.choice(n-1, c.degree, replace=False)
            self.dst[i, :c.degree] = choices + (choices >= i)
        self.weight = np.where(self.dst >= 0, .25, 0.)
        self.delay = self.rng.integers(1, c.max_delay+1, self.dst.shape)
        self.elig = np.zeros_like(self.weight)
        self.importance = np.zeros_like(self.weight)
        self.queue = np.zeros((c.max_delay+1, n))
        self.tick = self.grown = self.pruned = 0

    def reorganize(self):
        weak = (self.dst >= 0) & (self.weight < .025) & (self.importance < .5)
        self.pruned += int(weak.sum())
        self.dst[weak] = -1
        self.weight[weak] = self.elig[weak] = self.importance[weak] = 0
        # Sample co-active pairs. Allow at most one birth per candidate source.
        active = np.flatnonzero(self.trace > .05)
        for i in self.rng.permutation(active)[:max(1, self.c.n//20)]:
            free = np.flatnonzero(self.dst[i] < 0)
            j = self.rng.choice(active)
            if free.size and j != i and j not in self.dst[i]:
                k = free[0]
                self.dst[i,k], self.weight[i,k] = j, .12
                self.grown += 1
        self.normalize()

    def normalize(self):
        sums = self.weight.sum(axis=1, keepdims=True)
        self.weight *= np.minimum(1., self.c.budget / np.maximum(sums, 1e-12))

    def step(self, current=0., reward=0., learn=True):
        c = self.c
        slot = self.tick % len(self.queue)
        self.dend *= np.exp(-c.dt/c.dend_tau)
        self.dend += self.queue[slot]
        self.queue[slot].fill(0)
        # Bounded rate feedback shifts the exponential threshold.
        threshold = c.threshold + np.clip(.12*(self.rate-c.target_hz), -3, 6)
        ionic = c.leak*(c.rest-self.v + c.slope*np.exp(np.clip((self.v-threshold)/c.slope,-50,12)))
        self.w += c.dt*(c.adapt_a*(self.v-c.rest)-self.w)/c.adapt_tau
        ready = self.ref == 0
        self.v += ready*c.dt*(ionic-self.w+current+self.dend)/c.capacitance
        spike = self.v >= c.cutoff
        self.ref = np.maximum(0, self.ref-1)
        self.ref[spike] = int(np.ceil(c.refractory_ms/c.dt))
        self.v[spike] = c.reset
        self.w[spike] += c.adapt_b
        rows, cols = np.nonzero(spike[:,None] & (self.dst >= 0))
        delivery = (slot+self.delay[rows,cols]) % len(self.queue)
        np.add.at(self.queue, (delivery,self.dst[rows,cols]),
                  c.pulse*self.sign[rows]*self.weight[rows,cols])
        self.rate *= np.exp(-c.dt/1000)
        self.rate += spike*(1000/c.dt)*(-np.expm1(-c.dt/1000))
        self.trace *= np.exp(-c.dt/20)
        self.elig *= np.exp(-c.dt/200)
        if learn and (spike.any() or reward):
            # Emission-time pair STDP with rate-dependent potentiation.
            j = self.dst
            pairs = (self.trace[:,None]*spike[j]/(1+self.rate[j]/40)
                     - 1.05*spike[:,None]*self.trace[j])
            pairs *= (j >= 0) & (self.sign[:,None] > 0)
            self.elig += pairs
            update = c.eta*pairs + c.reward_gain*reward*self.elig
            self.weight += np.where(update < 0, update*(1-self.importance), update)
            np.clip(self.weight, 0, 1., out=self.weight)
            self.normalize()
        self.trace += spike
        self.tick += 1
        if learn and c.rewire_ticks and self.tick % c.rewire_ticks == 0:
            self.reorganize()
        return spike

    def save(self, path):
        with tempfile.NamedTemporaryFile(dir=os.path.dirname(os.path.abspath(path)), delete=False) as f:
            pickle.dump(self, f, protocol=5)
        os.replace(f.name, path)

    @staticmethod
    def load(path):
        """Load a trusted local experiment checkpoint."""
        with open(path, 'rb') as f:
            return pickle.load(f)
