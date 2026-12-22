"""Separate transient-state experiments. The prior Persistence reference stays untouched."""
import numpy as np
from syntrum.lockin import Persistence

class EpisodeLocal(Persistence):
    """Limit modulation history to uninterrupted sequences, preserving the route."""
    def reset_episode(self):
        super().reset_episode()
        self.deficit=self.surprise=0.

class NoEvidence(Persistence):
    def transition(self,obs):
        self.previous=None

class NoRecurrence(Persistence):
    """Ablate the autaptic current only, retaining leak, shunt and membrane dynamics."""
    def sense(self,obs,ticks):
        count=np.zeros(12)
        for _ in range(ticks):
            self.recurrent_current.fill(0)
            count+=super().sense(obs,1)
        return count
