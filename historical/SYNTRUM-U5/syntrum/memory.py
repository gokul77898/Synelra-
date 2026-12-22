"""Bounded event memory. Patterns contain sensory indices available to the agent."""
from collections import deque
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Episode:
    cue: tuple
    outcome: tuple
    value: float
    time: int


class Memory:
    def __init__(self, capacity=64, horizon=8):
        self.capacity = capacity
        self.sensory = deque(maxlen=2)
        self.working = deque(maxlen=horizon)
        self.episodes = deque(maxlen=capacity)
        self.long_term = {}
        self.clock = 0

    def observe(self, pattern):
        pattern = tuple(sorted(set(pattern)))
        self.sensory.append(pattern)
        self.working.append(pattern)
        self.clock += 1
        return pattern

    def remember(self, cue, outcome, value=0.):
        self.episodes.append(Episode(tuple(cue), tuple(outcome), value, self.clock))

    def consolidate(self):
        for e in self.episodes:
            k = (e.cue,e.outcome)
            strength, last = self.long_term.get(k,(0.,self.clock))
            self.long_term[k] = (min(10., strength*np.exp(-(self.clock-last)/200)+1+abs(e.value)),self.clock)
        self.episodes.clear()
        def strength(k):
            weight, last = self.long_term[k]
            return weight*np.exp(-(self.clock-last)/200)
        keys = sorted(self.long_term,key=strength,reverse=True)
        self.long_term = {k:self.long_term[k] for k in keys[:self.capacity] if strength(k)>.05}

    def recall(self, cue):
        cue = set(cue)
        scores = {}
        for (key,outcome),(weight,last) in self.long_term.items():
            overlap = len(cue.intersection(key))/max(1,len(cue.union(key)))
            scores[outcome] = scores.get(outcome,0.) + overlap**2*weight*np.exp(-(self.clock-last)/200)
        return max(scores,key=scores.get) if scores and max(scores.values())>0 else ()

    def protect(self, brain):
        """Tag strong excitatory contacts reactivated by consolidated episodes."""
        for cue,outcome in self.long_term:
            for i in cue:
                mask = np.isin(brain.dst[i],outcome) & (brain.weight[i] >= .5) & (brain.sign[i]>0)
                brain.importance[i,mask] = .75

    def replay(self, brain, count):
        entries = list(self.long_term)
        if not entries:
            return
        weights = np.array([self.long_term[k][0]*np.exp(-(self.clock-self.long_term[k][1])/200) for k in entries])
        for idx in brain.rng.choice(len(entries),count,p=weights/weights.sum()):
            cue,outcome = entries[idx]
            for tick in range(240):
                drive = np.zeros(brain.c.n)
                if tick in (0,8):
                    drive[list(cue if tick==0 else outcome)] = 20000
                brain.step(drive)
