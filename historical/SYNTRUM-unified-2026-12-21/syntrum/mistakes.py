"""Error correction experiments. Twelve processing neurons and four escape-rate motors."""
from dataclasses import dataclass
import numpy as np
from syntrum.connectivity import ConnectivityController
from syntrum.continual import Mechanisms


@dataclass(frozen=True)
class Config:
    sensory: str = 'existing'
    credit: str = 'immediate'
    rate: float = .38
    adaptation: bool = False
    homeostasis: bool = False
    structure: bool = False
    learning: bool = True


class MistakeController(ConnectivityController):
    def __init__(self, seed, config=Config()):
        self.config = config
        super().__init__(seed, 'fixed')
        self.mechanisms = Mechanisms(recurrence=True)
        self.bias = np.zeros(4)
        self.frequency = np.full(4,.25)
        self.value = np.zeros(12)
        self.audit = False
        self.events = []
        self.tick_log = []
        self.credit_average = np.zeros_like(self.weight)
        self.reset_episode()

    def reset_episode(self):
        super().reset_episode()
        self.pending = None
        self.history_tag = np.zeros_like(self.weight)
        self.fatigue = np.zeros(12)
        self.last_receptor = np.zeros(8)
        self.tick_log = []

    def sense(self, observation, ticks):
        mode = self.config.sensory
        current = np.zeros(12)
        observed = observation >= 0
        if mode == 'hidden':
            # Eight receptors use a two-bit population code, four cells integrate
            # receptor spikes with recurrent self-excitation. Empty uses both bits.
            ports = np.flatnonzero(observed)
            current[ports*2] = .72*(observation[ports]!=2)
            current[ports*2+1] = .72*(observation[ports]!=1)
        else:
            current[(np.arange(4)*3+observation)[observed]] = .72
        count = np.zeros(12)
        for _ in range(ticks):
            prior = self.voltage.copy()
            rec = self.recurrent_current.copy()
            inhibitory = np.zeros(12)
            if mode == 'feedforward':
                rec.fill(0)
            elif mode == 'inhibited':
                # Lateral inhibition, driven by afferent current in the same
                # receptor group. No interpretation of wall/food categories.
                groups = current.reshape(4,3)
                inhibitory = 2.5*(groups.sum(1,keepdims=True)-groups).ravel()
            elif mode == 'adaptive':
                # Input-driven shunting of conflicting recurrent currents.
                groups = current.reshape(4,3)
                inhibition = (groups.sum(1,keepdims=True)-groups).ravel()
                rec *= np.exp(-5*inhibition)
                self.recurrent_current[:] = rec
                inhibitory = inhibition
            elif mode == 'hidden':
                rec[:8] = 0
            if mode == 'existing':
                rec *= 1+min(.2,abs(self.outcome_trace))
            if mode in ('adaptive','inhibited'):
                self.voltage = np.maximum(0,.76*self.voltage+current+rec-inhibitory)
            else:
                self.voltage = .76*self.voltage+current+rec
            if mode == 'hidden':
                # Fixed convergent receptor-to-hidden transmission driven by
                # preceding tick's receptor events (not by category labels).
                self.voltage[8:] += .30*self.last_receptor.reshape(4,2).sum(1) if hasattr(self,'last_receptor') else 0
            threshold = 1+self.fatigue if self.config.adaptation else 1.
            fired = self.voltage >= threshold
            self.voltage -= fired*threshold
            if self.config.adaptation:
                self.fatigue = .85*self.fatigue+.15*fired
            count += fired
            self.recurrent_current = np.minimum(1.35,.88*self.recurrent_current+.37*fired)
            if mode == 'hidden':
                self.last_receptor = fired[:8].copy()
            if self.audit:
                self.tick_log.append(dict(input=observation.copy(),current=current.copy(),prior=prior,
                    recurrent=rec,inhibition=inhibitory,threshold=np.broadcast_to(threshold,(12,)).copy(),
                    voltage=self.voltage.copy(),spikes=fired.copy()))
        return count

    def fire(self, observation):
        self.tick_log=[]
        self.pre=self.sense(np.asarray(observation),3)/3
        self.context=np.r_[self.pre,self.motor]
        self.predicted_reward=float(self.context@self.predictor)
        self.motor_potential=self.pre@self.weight+self.bias
        rates=np.exp(self.motor_potential)
        self.probabilities=rates/rates.sum()
        self.latencies=self.noise.exponential(1/rates)
        action=int(self.latencies.argmin())
        self.motor.fill(0)
        self.motor[action]=1
        self.trace=np.outer(self.pre,self.motor-self.probabilities)*self.contacts
        self.behavior_probability=self.probabilities[action]
        return action

    def update_motor(self, delta, tag):
        self.weight[:]=np.clip(self.weight+self.config.rate*delta*tag,-5,5)*self.contacts

    def reinforce(self,reward):
        if not self.config.learning:
            return
        cfg=self.config
        error=reward-self.predicted_reward
        old=self.weight.copy()
        if cfg.credit=='immediate':
            self.update_motor(error,self.trace)
        elif cfg.credit=='trace':
            self.history_tag=.6*self.history_tag+self.trace
            self.update_motor(error,self.history_tag)
        elif cfg.credit=='td':
            # Earlier decision transitions into the present sensory state.
            # Scalar r from that decision is stored until the next observation.
            if self.pending is not None:
                trace,pre,r=self.pending
                error=r+.9*(self.pre@self.value)-pre@self.value
                self.history_tag=.54*self.history_tag+trace
                self.update_motor(error,self.history_tag)
                self.value+=.08*error*pre
            self.pending=(self.trace.copy(),self.pre.copy(),reward)
        elif cfg.credit=='lag':
            # A symmetric temporal difference of eligibility: current and previous
            # decision get credit with bounded attenuation, no reward decomposition.
            self.update_motor(error,self.trace+.35*self.history_tag)
            self.history_tag=self.trace.copy()
        self.predictor+=.045*(reward-self.predicted_reward)*self.context
        self.outcome_trace=.85*self.outcome_trace+.15*(reward-self.predicted_reward)
        if cfg.homeostasis:
            self.frequency=.97*self.frequency+.03*self.motor
            self.bias=np.clip(self.bias+.06*(.25-self.frequency),-1.5,1.5)
        self.steps+=1
        if cfg.structure:
            corr=abs(np.outer(self.pre,self.motor-self.probabilities))
            self.credit_average=.98*self.credit_average+.02*corr*abs(error)
            if self.steps%48==0:
                present=np.flatnonzero(self.contacts)
                absent=np.flatnonzero(~self.contacts)
                drop=present[np.argmin((abs(self.weight)*self.credit_average).ravel()[present])]
                grow=absent[np.argmax(self.credit_average.ravel()[absent])]
                self.contacts.flat[drop]=False
                self.contacts.flat[grow]=True
                for mat in (self.weight,self.trace,self.history_tag,self.credit_average):
                    mat.flat[drop]=mat.flat[grow]=0.
                self.swaps.append((self.steps,int(drop),int(grow)))
                if self.pending is not None:
                    self.pending[0].flat[drop]=self.pending[0].flat[grow]=0.
        if self.audit:
            self.events.append(dict(error=float(error),reward=reward,before=old,after=self.weight.copy(),
                                    delta=self.weight-old,tag=self.trace.copy()))
