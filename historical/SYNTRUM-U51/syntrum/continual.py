"""Continual-learning ablations on the existing 12 sensory and four motor cells."""
from dataclasses import dataclass
import numpy as np
from syntrum.neural import NeuralController


@dataclass(frozen=True)
class Mechanisms:
    consolidation: bool = False
    structure: bool = False
    replay: bool = False
    recurrence: bool = False
    replay_rate: float = .10
    protection: float = 2.


VARIANTS = {
    'consolidation': Mechanisms(consolidation=True),
    'rewiring': Mechanisms(structure=True),
    'replay': Mechanisms(replay=True),
    'recurrent': Mechanisms(recurrence=True),
    'combined': Mechanisms(True, True, True, True),
    'fixed': Mechanisms(True, False, True, True),
    'matched-base': Mechanisms(),
    'combined-no-replay': Mechanisms(True, True, False, True),
}


class ContinualController(NeuralController):
    def __init__(self, seed, mechanisms):
        super().__init__(seed, rewiring=False)
        self.mechanisms = mechanisms
        self.slow = self.weight.copy()
        self.importance = np.zeros_like(self.weight)
        self.demand = np.zeros_like(self.weight)
        self.experiences = []
        self.replay_rng = np.random.default_rng(np.random.SeedSequence([seed,951]))
        self.replayed = 0
        self.outcome_trace = 0.

    def reset_episode(self):
        super().reset_episode()
        self.recurrent_current = np.zeros(12)
        self.outcome_trace = 0.

    def sense(self, observation, ticks):
        current = np.zeros(12)
        channels = np.arange(4)*3 + observation
        observed = observation >= 0
        current[channels[observed]] = .72
        spikes = np.zeros(12)
        for _ in range(ticks):
            self.voltage *= .76
            self.voltage += current
            if self.mechanisms.recurrence:
                self.voltage += self.recurrent_current*(1+min(.2,abs(self.outcome_trace)))
            fired = self.voltage >= 1.
            self.voltage[fired] -= 1.
            spikes += fired
            if self.mechanisms.recurrence:
                # Each sensory cell has an autapse with a decaying current.
                self.recurrent_current *= .88
                self.recurrent_current += .37*fired
                np.minimum(self.recurrent_current, 1.35, out=self.recurrent_current)
        return spikes

    def fire(self, observation):
        self.pre = self.sense(observation, 3)/3
        self.context = np.r_[self.pre, self.motor]
        self.predicted_reward = float(self.context @ self.predictor)
        self.motor_potential = self.pre @ self.effective()
        rates = np.exp(self.motor_potential)
        self.latencies = self.noise.exponential(1/rates)
        action = int(self.latencies.argmin())
        self.motor.fill(0)
        self.motor[action] = 1.
        self.behavior_probability = rates[action]/rates.sum()
        self.trace = np.outer(self.pre, self.motor-rates/rates.sum())*self.contacts
        return action

    def effective(self):
        if self.mechanisms.consolidation:
            return .65*self.weight + .35*self.slow
        return self.weight

    def update(self, reward, prediction, rate, eligibility):
        error = reward-prediction
        adaptive = 1/(1+self.mechanisms.protection*self.importance) if self.mechanisms.consolidation else 1.
        self.weight += rate*error*eligibility*adaptive
        if self.mechanisms.consolidation:
            self.weight += .012*self.importance*(self.slow-self.weight)
            self.slow += .022*(self.weight-self.slow)/(1+self.importance)
        np.clip(self.weight, -5, 5, out=self.weight)

    def reinforce(self, reward):
        action = int(self.motor.argmax())
        prediction = self.predicted_reward
        error = reward-prediction
        self.update(reward, prediction, .38, self.trace)
        self.predictor += .045*error*self.context
        if self.mechanisms.consolidation or self.mechanisms.structure:
            self.importance *= .995
            self.importance[:,action] += .08*max(0.,error)*self.pre*self.contacts[:,action]
        self.coactivity *= .97
        self.coactivity[:,action] += .03*self.pre
        self.demand *= .97
        self.demand[:,action] += .03*self.pre*abs(error)
        self.outcome_trace = .85*self.outcome_trace + .15*error
        self.steps += 1
        if self.mechanisms.replay:
            event = (self.pre.copy(), action, reward, prediction, self.behavior_probability)
            if len(self.experiences)<192:
                self.experiences.append(event)
            else:
                index = self.replay_rng.integers(self.steps)
                if index<192:
                    self.experiences[index] = event
        if self.mechanisms.structure and self.steps%24 == 0:
            self.rewire()

    def rewire(self):
        score = self.coactivity*self.demand
        candidates = np.flatnonzero(~self.contacts & (score > .0001))
        if not candidates.size:
            return
        utility = (abs(self.effective())+.02)*self.coactivity + self.importance
        weak = np.argmin(np.where(self.contacts,utility,np.inf))
        if self.importance.flat[weak] > .15:
            return
        p = score.flat[candidates]
        new = self.growth.choice(candidates,p=p/p.sum())
        self.contacts.flat[weak] = False
        self.contacts.flat[new] = True
        for matrix in (self.weight,self.slow,self.importance,self.trace):
            matrix.flat[weak] = matrix.flat[new] = 0.
        self.grown += 1
        self.pruned += 1

    def offline(self):
        if not self.experiences:
            return
        # Replay stored spike patterns and outcomes with clipped off-policy correction.
        indices = self.replay_rng.integers(len(self.experiences), size=4)
        for idx in indices:
            pre,action,reward,prediction,behavior = self.experiences[idx]
            rates = np.exp(pre @ self.effective())
            probabilities = rates/rates.sum()
            derivative = -probabilities.copy()
            derivative[action] += 1.
            eligibility = np.outer(pre,derivative)*self.contacts
            ratio = min(2.,probabilities[action]/behavior)
            self.update(reward,prediction,self.mechanisms.replay_rate*ratio,eligibility)
            self.replayed += 1
