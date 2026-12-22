"""Task-free, windowed adaptations of online EWC and Synaptic Intelligence.

The caller supplies the unregularized ascent direction and instantaneous
policy score, then installs the masked, clipped proposal. Neither method
receives a boundary marker, task label, target action or environmental state.
"""
import numpy as np

WINDOW = 128
DECAY = 0.95
DAMPING = 0.10
STRENGTH = 0.04
CAP = 0.50
RATE = 0.38


def init_control(b, name):
    """Initialize once before training. Episode resets must leave these intact."""
    if name not in ('ewc', 'si'):
        raise ValueError(name)
    b.protect_anchor = b.bank.copy()
    b.protect_precision = np.zeros_like(b.bank)
    b.protect_window = np.zeros_like(b.bank)
    b.protect_scale = 0.


def control_update(b, name, gradient, score):
    """Return a proposal without mutating the motor weights or incrementing steps.

    b.steps is the number of completed updates. gradient = delta * bank_tag.
    score is the instantaneous derivative of log action probability for each
    bank, holding its routing probability constant.
    """
    if not b.training or name not in ('ewc', 'si'):
        raise ValueError('Training-only motor control')
    stiffness = np.minimum(CAP, b.protect_scale * b.protect_precision)
    proposal = b.bank + RATE * (gradient - stiffness * (b.bank - b.protect_anchor))
    boundary = (b.steps + 1) % WINDOW == 0
    if name == 'si' or boundary:
        # SI counts the realized displacement, including clipping and penalty.
        endpoint = np.clip(proposal, -5., 5.) * b.contacts
    if name == 'ewc':
        b.protect_window += score * score
    else:
        b.protect_window += gradient * (endpoint - b.bank)
    if boundary:
        if name == 'ewc':
            b.protect_precision *= DECAY
            b.protect_precision += b.protect_window / WINDOW
        else:
            motion = endpoint - b.protect_anchor
            b.protect_precision += np.maximum(b.protect_window, 0.) / (motion * motion + DAMPING)
        occupied_mean = float(b.protect_precision[:, b.contacts].mean())
        b.protect_scale = STRENGTH / (occupied_mean + 1e-12)
        b.protect_anchor[:] = endpoint
        b.protect_window.fill(0.)
    return proposal
