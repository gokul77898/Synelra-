"""Read-only probes on the two-pathway Retrieval circuit. No task or world inputs."""
from copy import deepcopy
from hashlib import sha256
import numpy as np
from syntrum.retrieval import Retrieval

CONTROLS = ('auto', 'path0', 'path1', 'equal', 'random', 'reset', 'permuted')
TESTS = ('step', 'reward_only', 'reward_history', 'sensory', 'temporal',
         'competition', 'accumulator', 'inhibition')
ARMS = CONTROLS + TESTS

# Exhaustive allowlist. Novel attributes default to protected. The unused
# growth and replay RNG states, all model statistics and drive are protected.
TRANSIENT = frozenset("""
noise route_noise routing previous voltage recurrent_current pre motor context
trace predicted_reward motor_potential probabilities latencies behavior_probability
weight tick_log evidence previous_pattern
""".split())


def guard(b):
    """SHA-256 of every field except the explicit per-decision activity above."""
    # Hash values independently of aliasing and pickle memoization on restart.
    h = sha256()
    for key, val in sorted(vars(b).items()):
        if key in TRANSIENT:
            continue
        h.update(key.encode() + b'\0')
        if isinstance(val, np.ndarray):
            h.update(f'{val.dtype.str}{val.shape}'.encode())
            h.update(val.tobytes())
        else:
            if isinstance(val, np.random.Generator):
                val = val.bit_generator.state
            h.update(repr((type(val).__name__, val)).encode())
        h.update(b'\0')
    return h.hexdigest()


def check(b, expected):
    if b.training or guard(b) != expected:
        raise RuntimeError("Parameter, topology or protected state changed during a frozen probe")
    if not np.array_equal(b.weight, np.einsum('k,kij->ij', b.routing, b.bank)):
        raise RuntimeError("Motor efficacy inconsistent with immutable synapses and routing")
    if not (0 <= b.routing[0] <= 1 and 0 <= b.routing[1] <= 1 and
            abs(float(b.routing.sum()) - 1) < 1e-12):
        raise RuntimeError("Invalid pathway activity")


class Probe(Retrieval):
    """No learning code is called while probing. Motor race and sensing are inherited."""
    def reset_episode(self):
        super().reset_episode()
        self.previous_pattern = None
        self.evidence = np.zeros(2)

    def probe_infer(self, pre):
        # One intervention at a time on a common memoryless residual readout.
        # Predictions use only fixed learned coefficients and the motor command.
        if self.previous is None:
            return
        source, command, reward, _ = self.previous
        prediction = np.einsum('i,kij->kj', source, self.models[:,command]) + self.model_offset[:,command]
        residual = np.r_[pre, reward] - prediction
        sensory = np.mean(residual[:, :12]**2, axis=1)
        outcome = .35*np.minimum(2., residual[:, 12]**2)
        score = -6*(sensory + outcome)
        if self.arm == 'reward_only':
            score = -6*outcome
        elif self.arm == 'reward_history':
            score = .75*self.evidence - .25*6*outcome
        elif self.arm == 'sensory':
            score = -6*sensory
        elif self.arm == 'temporal':
            # Compare changes in the actual and predicted spike patterns.
            if self.previous_pattern is not None:
                difference = residual[:, :12] - self.previous_pattern
                score = -6*(.5*np.mean(difference**2, axis=1) + outcome)
            self.previous_pattern = residual[:, :12].copy()
        elif self.arm == 'accumulator':
            score = np.clip(.8*self.evidence + score - score.mean(), -6, 6)
        elif self.arm not in ('step', 'competition', 'inhibition'):
            raise ValueError(self.arm)
        self.evidence = score.copy()
        activity = np.exp(score-score.max())
        if self.arm == 'competition':
            # Winner-take-all on simultaneous predictor match, exact ties split.
            activity = (activity == activity.max()).astype(float)
        elif self.arm == 'inhibition':
            activity = np.maximum(0., activity - .5*activity[::-1])
        self.routing = activity / activity.sum()
        self.previous = None

    def reinforce(self, reward):
        if self.training:
            raise RuntimeError("Frozen probe cannot train")
        self.previous = (self.pre.copy(), int(self.motor.argmax()), reward, self.routing.copy())

    def infer(self, pre):
        if self.training:
            raise RuntimeError("Frozen probe cannot train")
        if self.arm in ('path0', 'path1', 'equal'):
            self.previous = None
        elif self.arm == 'random':
            j = int(self.route_noise.integers(2))
            self.routing[:] = [1-j, j]
            self.previous = None
        elif self.arm in ('auto', 'permuted', 'reset'):
            super().infer(pre)
        else:
            self.probe_infer(pre)


def frozen(trained, arm, seedseq):
    if type(trained) is not Retrieval or trained.bank.shape != (2, 12, 4) or arm not in ARMS:
        raise ValueError("Two-pathway Retrieval and known arm required")
    b = deepcopy(trained)
    b.__class__ = Probe
    b.reset_episode()
    b.arm = arm
    b.training = b.audit = False
    b.route_noise = np.random.default_rng(seedseq)
    b.evidence = np.zeros(2)
    b.previous_pattern = None
    if arm == 'permuted':
        for bank in b.bank:
            bank[b.contacts] = b.route_noise.permutation(bank[b.contacts])
    if arm in ('reset', 'equal'):
        b.routing[:] = .5
    if arm in ('path0', 'path1'):
        b.routing[:] = [1., 0.] if arm == 'path0' else [0., 1.]
    b.weight[:] = np.einsum('k,kij->ij', b.routing, b.bank)
    # bank_tag is zeroed on reset by the historical controller. It has no
    # frozen use and is hashed. Allow reset of these four zero arrays.
    for name, a in vars(b).items():
        if isinstance(a, np.ndarray) and name not in TRANSIENT and name not in ('bank_tag', 'last_receptor', 'fatigue', 'history_tag'):
            a.flags.writeable = False
    return b
