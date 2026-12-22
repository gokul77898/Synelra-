"""Event-based sensory/motor circuit. One decision window ends at the first motor spike."""
import numpy as np


class NeuralController:
    def __init__(self, seed, rewiring=True):
        init, noise, growth = np.random.SeedSequence(seed).spawn(3)
        rng = np.random.default_rng(init)
        self.noise = np.random.default_rng(noise)
        self.growth = np.random.default_rng(growth)
        self.rewiring = rewiring
        # Channel identity encodes a sensory receptor, never a preferred action.
        self.contacts = rng.random((12, 4)) < .8
        self.weight = rng.normal(0, .08, (12, 4)) * self.contacts
        self.predictor = np.zeros(16)
        self.coactivity = np.zeros_like(self.weight)
        self.steps = self.grown = self.pruned = 0
        self.reset_episode()

    def reset_episode(self):
        self.voltage = np.zeros(12)
        self.motor = np.zeros(4)
        self.trace = np.zeros_like(self.weight)
        self.pre = np.zeros(12)
        self.predicted_reward = 0.

    def prediction_context(self):
        return np.r_[self.pre, self.motor]

    def fire(self, observation):
        current = np.zeros(12)
        current[np.arange(4)*3 + observation] = .65
        self.pre.fill(0)
        for _ in range(2):
            self.voltage = .85*self.voltage + current
            fired = self.voltage >= 1.
            self.voltage[fired] -= 1.
            self.pre += fired

        # Escape-rate neurons with constant postsynaptic potential during a race.
        # Independent exponential clocks give exact first-event times.
        self.context = self.prediction_context()
        self.predicted_reward = float(self.context @ self.predictor)
        self.motor_potential = self.pre @ self.weight
        rates = np.exp(self.motor_potential)
        self.latencies = self.noise.exponential(1/rates)
        action = int(self.latencies.argmin())
        self.motor.fill(0)
        self.motor[action] = 1.
        # Centered motor spike is the score derivative of the first-event law.
        centered = self.motor - rates/rates.sum()
        self.trace = .75*self.trace + np.outer(self.pre, centered)*self.contacts
        return action

    def reinforce(self, reward):
        error = reward - self.predicted_reward
        self.predictor += .018*error*self.context
        self.weight += .09*error*self.trace
        np.clip(self.weight,-3.,3.,out=self.weight)
        self.coactivity *= .97
        self.coactivity += .03*np.outer(self.pre,self.motor)
        self.steps += 1
        if self.rewiring and self.steps%48 == 0:
            self.rewire()

    def rewire(self):
        # Maintain the contact budget. Activity is measured even for unconnected pairs.
        candidates = np.flatnonzero(~self.contacts & (self.coactivity > .002))
        if not len(candidates):
            return
        utility = (np.abs(self.weight)+.02)*self.coactivity
        weakest = np.argmin(np.where(self.contacts,utility,np.inf))
        p = self.coactivity.flat[candidates]
        new = self.growth.choice(candidates,p=p/p.sum())
        self.contacts.flat[weakest] = False
        self.weight.flat[weakest] = self.trace.flat[weakest] = 0.
        self.contacts.flat[new] = True
        self.weight.flat[new] = .02
        self.grown += 1
        self.pruned += 1


class TemporalNeuralController(NeuralController):
    """Temporal conjunctive predictor and distinct baselines for delayed credit."""
    def __init__(self,seed,rewiring=True):
        super().__init__(seed,rewiring)
        self.predictor = np.zeros(64)
        self.reward_mean = 0.

    def prediction_context(self):
        return np.r_[super().prediction_context(),self.lagged_pairs]

    def fire(self,observation):
        self.lagged_pairs = np.outer(self.pre,self.motor).ravel()
        self.history_credit = .75*self.trace
        return super().fire(observation)

    def reinforce(self,reward):
        # Current sensory input can reveal the outcome of a previous action.
        # Use the slowly varying reward mean as the baseline on older tags.
        self.weight += .09*(self.predicted_reward-self.reward_mean)*self.history_credit
        super().reinforce(reward)
        self.reward_mean += .01*(reward-self.reward_mean)
