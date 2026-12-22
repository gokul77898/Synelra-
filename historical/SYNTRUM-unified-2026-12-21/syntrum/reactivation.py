"""Readout plasticity by reactivation of actual sensory spikes in the same two banks."""
import numpy as np
from syntrum.motor import Motor

CAPACITY, RECENT, PERIOD, POOL = 192, 24, 6, 8
MODES=('none','uniform','reward','surprise','success','interference','reactivation')
OFFLINE=('sham','uniform','reactivation','continued','stimulation')
EVENT=np.dtype([('id','i4'),('obs','i1',4),('pre','f8',12),('route','f8',2),('prob','f8',4),
                ('action','u1'),('prediction','f8'),('reward','f8'),('cue','i1',4),('gap','u1')])
REPORT=np.dtype([('step','i4'),('id','i4'),('slot','i4'),('reward','f8'),('delta','f8'),
                 ('oldkl','f8'),('newkl','f8'),('l1','f8'),('change','f8'),('p','f8',4)])
EYE=np.eye(4)

def response_probs(records,bank):
    """Activate the same two routed motor matrices with stored firing fractions.

    Rates normalized over competing motors give first-spike probabilities.
    Bias is exactly zero in the historical controller.
    """
    v=np.einsum('...i,...k,kij->...j',records['pre'],records['route'],bank)
    rates=np.exp(v)
    return rates/rates.sum(axis=-1,keepdims=True)

def drift(records,bank):
    p=records['prob']
    q=response_probs(records,bank)
    return (p*np.log(p/q)).sum(-1)

class Reactivation(Motor):
    def __init__(self,seed,mode):
        if mode not in MODES: raise ValueError(mode)
        super().__init__(seed,'importance')
        if self.bias.any(): raise ValueError('requires original zero motor bias')
        self.mode=mode
        self.memory=np.zeros((CAPACITY,2),dtype=EVENT)
        self.recent=np.zeros((RECENT,2),dtype=EVENT)
        self.last_event=np.zeros(1,dtype=EVENT)
        self.last_report=np.zeros(1,dtype=REPORT)
        self.filled=self.slots=self.writes=0
        self.store_rng=np.random.default_rng([seed,18101])
        self.recall_rng=np.random.default_rng([seed,18102])
        self.cue=np.full(4,-1,dtype='i1')
        self.gap=0
        self.receptors=self.cue.copy()

    def reset_episode(self):
        super().reset_episode()
        if hasattr(self,'last_event'):
            self.last_event.fill(0)
            self.cue.fill(-1)
            self.gap=0

    def sense(self,observation,ticks):
        # Capture pre-decision stimulation in delayed trials. No outcome labels.
        if ticks==5 and np.any(observation>=0):
            self.cue[:]=observation
        elif ticks>=3 and np.all(observation<0) and not self.gap and np.any(self.cue>=0):
            self.gap=ticks
        return super().sense(observation,ticks)

    def fire(self,observation):
        self.receptors[:]=observation
        return super().fire(observation)

    def _remember(self,r):
        # ID is a time index used for audit only. A zero ID marks omitted prior activity.
        packet=self.recent[(self.steps-1)%RECENT]
        packet[0]=self.last_event[0]
        packet[1]=(self.steps,self.receptors,self.pre,self.routing,self.probabilities,
                   self.motor.argmax(),self.predicted_reward,r,self.cue,self.gap)
        self.last_event[0]=packet[1]
        j=self.steps-1 if self.steps<=CAPACITY else self.store_rng.integers(self.steps)
        if j<CAPACITY:
            self.memory[j]=packet
        self.filled=min(self.steps,CAPACITY)

    def reinforce(self,reward):
        if not self.training:
            raise RuntimeError('Use the historical read-only probe for evaluation')
        due=(self.steps+1)%PERIOD==0
        old=self.bank.copy() if due else None
        super().reinforce(reward)
        if due:
            self.reactivate(self.mode,old)
        self._remember(reward)

    def reactivate(self,mode,old_bank=None,recent_index=0):
        """One matched budget. No interaction with the parent world or live motor RNG."""
        if not self.training or not self.filled: raise RuntimeError('training and genuine memory required')
        if mode not in (MODES if old_bank is not None else OFFLINE):
            raise ValueError(mode)
        rng=self.recall_rng
        # Identical random streams and candidate computations for all selectors.
        ids=rng.integers(self.filled,size=POOL)
        samples=self.memory[ids]
        ends=samples[:,1]
        after=drift(ends,self.bank)
        before=drift(ends,old_bank if old_bank is not None else self.bank)
        # At rest, compare to the stored response itself (its original KL was zero).
        if old_bank is None: before.fill(0.)
        inc=after-before
        reward=ends['reward']
        surprise=np.abs(reward-ends['prediction'])
        # Weighted exponential race with the same random keys for both priorities.
        keys=rng.standard_exponential(POOL)
        r_idx=int(np.argmin(keys/(.01+abs(reward))))
        s_idx=int(np.argmin(keys/(.01+surprise)))
        best=int(np.argmax(inc))
        winners=np.flatnonzero(self.memory['reward'][:self.filled,1]>0.)
        win=int(winners[int(rng.random()*len(winners))]) if len(winners) else int(ids[0])
        # Always consume one extra scalar even in histories without a positive return.
        if not len(winners): rng.random()
        order=rng.permutation(12)
        idx={'reward':r_idx,'surprise':s_idx,'interference':best,
             'reactivation':best,'stimulation':best}.get(mode,0)
        slot=int(ids[idx])
        if mode=='success': slot=win
        if mode=='continued':
            packet=self.recent[recent_index].copy()
            slot=-1-recent_index
        else:
            packet=self.memory[slot].copy()
        permuted=packet['pre'][:,order]
        if mode=='stimulation':
            # Random afferent stimulation preserves spike counts and paired outcome tape.
            packet['pre']=permuted
        p=response_probs(packet,self.bank)
        # Recompute the current motor response from actual prior firing and bank activity.
        # No action is executed. The historical action supplies the eligibility event.
        action=packet['action']
        cached=packet['prob']
        last=packet[1]
        delta=last['reward']-last['prediction']
        ratio=min(2.,p[1,action[1]]/cached[1,action[1]])
        factors=np.array([.6 if packet[0]['id'] else 0., .75**2 if last['gap'] else 1.])
        def score(discrepancy):
            return np.einsum('t,tk,ti,tj->kij',factors,packet['route'],packet['pre'],discrepancy)
        reward_gradient=ratio*delta*score(EYE[action]-p)
        restore=score(cached-p)
        # Separate outcome-based replay from an explicitly ablated response constraint.
        # Only a positive experience can contribute the extra consistency term.
        strength=float(mode in ('reactivation','stimulation') and last['reward']>0)
        update=.10*(reward_gradient+strength*restore)/(1+4*self.protect_evidence)
        candidate=np.clip(self.bank+update,-5.,5.)*self.contacts
        applied=mode not in ('none','sham')
        installed=candidate if applied else self.bank
        q=response_probs(packet,installed)
        movement=float(np.abs(installed-self.bank).sum())
        selected_live=drift(packet[1:],self.bank)[0]
        selected_old=drift(packet[1:],self.bank if old_bank is None else old_bank)[0]
        self.last_report[0]=(self.steps,last['id'],slot,last['reward'],delta,
            selected_old if old_bank is not None else 0.,selected_live,movement,
            .5*np.abs(q[1]-p[1]).sum(),q[1])
        self.bank[:]=installed
        self.weight[:]=np.einsum('k,kij->ij',self.routing,self.bank)
        self.slots+=1
        self.writes+=int(movement>0)
