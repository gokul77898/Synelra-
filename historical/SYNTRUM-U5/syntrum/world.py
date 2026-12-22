"""Partial observation grid. Actions are relative to fixed compass directions."""
import numpy as np


class World:
    directions = ((-1,0),(0,1),(1,0),(0,-1))
    def __init__(self,seed,regime=0):
        self.rng = np.random.default_rng(seed)
        self.grid = np.zeros((7,7),dtype=int)
        self.grid[[0,-1],:] = self.grid[:,[0,-1]] = 1
        self.grid[2:5,3 if regime==0 else 4] = 1
        self.energy = 35
        self.pending = 0
        self.pos = self.empty()
        for _ in range(4):
            self.grid[self.empty()] = 2

    def empty(self):
        cells = [tuple(p) for p in np.argwhere(self.grid==0) if tuple(p)!=getattr(self,'pos',None)]
        return cells[self.rng.integers(len(cells))]

    def obs(self):
        return tuple(int(self.grid[self.pos[0]+dy,self.pos[1]+dx]) for dy,dx in self.directions)

    def step(self,a):
        dy,dx = self.directions[a]
        dst = self.pos[0]+dy,self.pos[1]+dx
        tile = self.grid[dst]
        reward = self.pending-.03
        self.pending = 0
        self.energy -= 1
        if tile==1:
            reward -= .2
        else:
            self.pos = dst
            if tile==2:
                self.pending = 1
                self.grid[dst] = 0
                self.grid[self.empty()] = 2
                self.energy = min(35,self.energy+5)
        return self.obs(),reward,self.energy<=0
