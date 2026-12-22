"""Fixed-topology AdEx backend with spike-indexed delivery and STDP."""
import numpy as np
from syntrum.engine import Brain


class EventBrain(Brain):
    """Use compact live edges and source/destination adjacency; retain clocked cells."""

    def __init__(self, config, seed):
        if config.rewire_ticks:
            raise ValueError("EventBrain requires fixed topology")
        super().__init__(config, seed)
        rows,slots = np.nonzero(self.dst>=0)
        self.sources = rows
        self.targets = self.dst[rows,slots].copy()
        self.delays = self.delay[rows,slots].copy()
        self.strength = self.weight[rows,slots].copy()
        self.tags = np.zeros(len(rows))
        self.exc_index = np.flatnonzero(self.sign[rows]>0)
        self.outgoing = self.adjacency(rows,np.arange(len(rows)),config.n)
        self.incoming = self.adjacency(self.targets[self.exc_index],self.exc_index,config.n)
        self.pair_terms = self.deliveries = 0
        # The compact arrays are authoritative in this backend.
        del self.weight, self.dst, self.delay, self.elig, self.importance

    @staticmethod
    def adjacency(nodes,edges,n):
        order = np.argsort(nodes,kind='stable')
        boundaries = np.r_[0,np.bincount(nodes,minlength=n).cumsum()]
        return np.split(edges[order],boundaries[1:-1])

    @staticmethod
    def active_edges(adjacency,cells):
        if cells.size:
            return np.concatenate([adjacency[i] for i in cells])
        return np.empty(0,dtype=int)

    def step(self, current=0., reward=0., learn=True):
        c = self.c
        slot = self.tick % len(self.queue)
        self.dend *= np.exp(-c.dt/c.dend_tau)
        self.dend += self.queue[slot]
        self.queue[slot].fill(0)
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
        fired = np.flatnonzero(spike)
        send = self.active_edges(self.outgoing,fired)
        delivery = (slot+self.delays[send]) % len(self.queue)
        np.add.at(self.queue,(delivery,self.targets[send]),
                  c.pulse*self.sign[self.sources[send]]*self.strength[send])
        self.deliveries += len(send)
        self.rate *= np.exp(-c.dt/1000)
        self.rate += spike*(1000/c.dt)*(-np.expm1(-c.dt/1000))
        self.trace *= np.exp(-c.dt/20)
        self.tags *= np.exp(-c.dt/200)
        if learn and (fired.size or reward):
            arrivals = self.active_edges(self.incoming,fired)
            departures = send[self.sign[self.sources[send]]>0]
            touch = self.exc_index if reward else np.union1d(arrivals,departures)
            i,j = self.sources[touch],self.targets[touch]
            pairs = self.trace[i]*spike[j]/(1+self.rate[j]/40)-1.05*spike[i]*self.trace[j]
            self.tags[touch] += pairs
            self.strength[touch] = np.clip(self.strength[touch]+c.eta*pairs+c.reward_gain*reward*self.tags[touch],0,1)
            self.pair_terms += len(touch)
            sums = np.bincount(self.sources,weights=self.strength,minlength=c.n)
            self.strength *= np.minimum(1.,c.budget/np.maximum(sums,1e-12))[self.sources]
        self.trace += spike
        self.tick += 1
        return spike
