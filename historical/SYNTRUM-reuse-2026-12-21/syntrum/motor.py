"""Motor-only training interventions. All sensing, routing and motor races are inherited."""
import numpy as np
from syntrum.retrieval import Retrieval

ARMS = ('baseline', 'activity', 'trace', 'inactive', 'importance',
        'functional', 'permuted', 'balanced', 'selective', 'scrambled', 'ewc', 'si')
FUNCTIONAL = ('functional','permuted','balanced','selective','scrambled')


def make(seed, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    if arm == 'baseline':
        return Retrieval(seed, 2)
    return Motor(seed, arm)


class Motor(Retrieval):
    def __init__(self, seed, arm):
        super().__init__(seed, 2)
        self.protect_arm = arm
        if arm == 'trace':
            self.protect_prev = np.zeros(2)
        if arm == 'importance' or arm in FUNCTIONAL:
            self.protect_evidence = np.zeros_like(self.bank)
        if arm in FUNCTIONAL:
            self.protect_credit = np.zeros_like(self.bank)
            if arm in ('permuted','scrambled'):
                self.protect_index = np.random.default_rng([seed,808]).permutation(self.contacts.sum())
        if arm in ('ewc','si'):
            from syntrum.motor_controls import init_control
            init_control(self, arm)

    def reset_episode(self):
        super().reset_episode()
        if hasattr(self,'protect_credit'):
            self.protect_credit.fill(0.)
        if hasattr(self,'protect_prev'):
            self.protect_prev.fill(0.)

    def support(self):
        """Exact log P(chosen) loss if each individual motor contact were removed."""
        v = self.routing[:,None,None]*self.pre[None,:,None]*self.bank
        return v*self.motor + np.log1p(self.probabilities*np.expm1(-v))

    def proposal(self, reward, delta):
        c = self.routing[:,None,None]
        score = c*self.trace
        a = self.protect_arm
        if a == 'trace':
            # Carry cannot grow and drops with the responsibility of its source.
            keep = np.minimum(1., self.routing / np.maximum(1.e-12,self.protect_prev))
            self.bank_tag = .6*keep[:,None,None]*self.bank_tag+score
            self.protect_prev[:] = self.routing
        else:
            self.bank_tag = .6*self.bank_tag+score
        g = delta*self.bank_tag
        eta = self.options.rate
        step = eta*delta*self.bank_tag  # match the baseline rounding order
        if a == 'activity':
            return self.bank + step*c
        if a == 'trace':
            return self.bank + step
        if a == 'inactive':
            return self.bank + step*(c>=.1)
        if a == 'importance':
            # Historical sensitivity for each pathway and transmitting contact.
            gain = 1/(1+4*self.protect_evidence)
            self.protect_evidence *= .995
            self.protect_evidence += .005*np.minimum(1., 16.*score**2)
            return self.bank + step*gain
        if a in FUNCTIONAL:
            # Earlier positive contribution earns slowly decaying protection.
            # Test one-sided, symmetric and responsibility-modulated attenuation.
            memory = self.protect_evidence
            prior = memory
            if a in ('permuted','scrambled'):
                prior = np.zeros_like(memory)
                prior[:,self.contacts] = memory[:,self.contacts][:,self.protect_index]
            if a in ('functional','permuted'):
                gain = np.where(g*self.bank < 0., 1/(1+5*prior), 1.)
            elif a == 'balanced':
                gain = 1/(1+5*prior)
            else:
                gain = 1/(1+5*prior*(1-c))
            self.protect_credit = .6*self.protect_credit + self.support()
            memory *= .995
            if reward > 0.:
                positive = np.clip(reward*self.protect_credit,0.,1.)
                memory += .4*positive*(1.-memory)
            return self.bank + step*gain
        if a in ('ewc','si'):
            from syntrum.motor_controls import control_update
            return control_update(self, a, g, c*(np.outer(self.pre, self.motor-self.probabilities)*self.contacts))
        raise ValueError(a)

    def reinforce(self,reward):
        if not self.training:
            return super().reinforce(reward)
        # Exact shared-predictor, fixed-rate relative-paths specialization of
        # RateController.reinforce. Only the motor proposal changes by arm.
        delta = reward-self.predicted_reward
        self.fast_reward = .92*self.fast_reward+.08*reward
        self.slow_reward = .995*self.slow_reward+.005*reward
        self.fast_error = .9*self.fast_error+.1*delta
        self.slow_error = .995*self.slow_error+.005*delta
        target = np.clip((self.slow_reward-self.fast_reward+.5*(self.slow_error-self.fast_error)-.025)/.12,0,1)
        self.drive = .9*self.drive+.1*target
        self.last_drive = self.drive
        self.rate_used = self.options.rate
        self.history_tag = .6*self.history_tag+self.trace
        self.bank[:] = np.clip(self.proposal(reward,delta),-5,5)*self.contacts
        self.weight[:] = np.einsum('k,kij->ij',self.routing,self.bank)
        self.previous = (self.pre.copy(),int(self.motor.argmax()),reward,self.routing.copy())
        self.predictor += .045*delta*self.context
        self.outcome_trace = .85*self.outcome_trace+.15*delta
        self.steps += 1
