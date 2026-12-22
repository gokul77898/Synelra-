"""Local TD readout plus observation-level learned reward and transition model."""
from collections import defaultdict,Counter,deque
import numpy as np
from syntrum.engine import Brain,Config
from syntrum.memory import Memory


def action_values():
    return np.zeros(4)


class Agent:
    def __init__(self,seed,fixed=False):
        self.rng = np.random.default_rng(seed)
        self.brain = Brain(Config(rewire_ticks=0 if fixed else 400),seed)
        self.mem = Memory()
        self.q = defaultdict(action_values)
        self.head = np.zeros((4,self.brain.c.n))
        self.model = {}
        self.buffer = deque(maxlen=256)
        self.error = self.progress = 0.
        self.pred_errors = {}
        self.spikes = np.array([],dtype=int)
        self.prev = -1
        self.use_readout = True

    def encode(self,obs,train):
        state = (obs,self.prev)
        drive = self.rng.normal(260,35,self.brain.c.n)
        cue = [3*i+x for i,x in enumerate(obs)]
        for i in cue:
            drive[i*24:(i+1)*24] += 1450
        features = np.zeros(self.brain.c.n)
        for _ in range(8):
            s = self.brain.step(drive,learn=train)
            features += s
        self.spikes = np.flatnonzero(features)
        if train:
            self.mem.observe(cue)
        return state,features

    def plan(self,state,action,depth):
        entry = self.model.get((state,action))
        if entry is None:
            return self.q[state][action]
        r,transitions = entry
        nxt = max(transitions,key=transitions.get)
        if nxt is None:
            return r
        future = max(self.q[nxt]) if depth==1 else max(self.plan(nxt,a,depth-1) for a in range(4))
        return r+.9*future

    def act(self,state,f,train=True,planning=True):
        v = self.q[state].copy()
        if self.use_readout:
            v += self.head@f/max(1,f.sum())
        if planning:
            v = v + .35*np.array([self.plan(state,a,2) for a in range(4)])
        if train:
            for a in range(4):
                e = self.model.get((state,a))
                v[a] += .18/(1+(sum(e[1].values()) if e else 0))**.5 + .1*self.pred_errors.get((state,a),(0,0))[1]
            if self.rng.random()<.16:
                return int(self.rng.integers(4))
        return int(self.rng.choice(np.flatnonzero(v==v.max())))

    def learn(self,s,f,a,r,nxt):
        key = s,a
        mean,counts = self.model.setdefault(key,(0.,Counter()))
        n = sum(counts.values())
        self.error = abs(r-mean)+1-counts[nxt]/max(1,n)
        old,_ = self.pred_errors.get(key,(self.error,0))
        self.progress = max(0.,old-self.error)
        self.pred_errors[key] = (.8*old+.2*self.error,self.progress)
        counts[nxt] += 1
        self.model[key] = (mean+(r-mean)/(1+n),counts)
        target = r+(.9*max(self.q[nxt]) if nxt is not None else 0)
        delta = target-self.q[s][a]
        self.q[s][a] += .2*delta
        self.head[a] += .04*(delta-self.head[a]@f/max(1,f.sum()))*f
        self.brain.step(reward=np.clip(delta,-1,1))
        self.buffer.append((s,a,r,nxt))
        if nxt:
            self.mem.remember(tuple(3*i+x for i,x in enumerate(s[0])),tuple(3*i+x for i,x in enumerate(nxt[0])),r)
        if self.brain.tick%16==0:
            self.mem.consolidate()

    def rest(self):
        for idx in self.rng.integers(len(self.buffer),size=min(32,len(self.buffer))):
            s,a,r,nxt = self.buffer[idx]
            self.q[s][a] += .1*(r+(.9*max(self.q[nxt]) if nxt is not None else 0)-self.q[s][a])
