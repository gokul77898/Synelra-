"""The examiner alone knows mappings. Learners receive four ports and scalar outcomes."""
from copy import deepcopy
import numpy as np
from experiments.continual import response
from experiments.connectivity_trial import obstacle_world

ORDER = (0, 1, 2, 0, 4)
BLANK = np.full(4, -1)


def design(seed):
    rng = np.random.default_rng([seed, 11])
    (a,b), (c,d) = (rng.permutation(3)[:2] for _ in range(2))
    cues = np.array([(a,c), (a,d), (b,c), (b,d), (a,c)])
    # Two commuting, nontrivial permutation factors. The return reversal has no cue.
    motor = rng.permutation(4)
    first, second = rng.permutation([1,2,3])[:2]
    actions = np.array([motor[np.arange(4)^k] for k in (0, first, second, first^second)])
    return cues, np.vstack([actions, np.roll(actions[0],1)])


def run(net, nav, seed, full=False):
    scale = 4 if full else 1
    n, trials = 20*scale, 8*scale
    cues, maps = design(seed)
    rng = np.random.default_rng([seed, 12])
    samples, paths, probes = [], [], []
    counts = np.zeros(4)
    sensory, overdrive, saturation = [], [], []

    def monitor(brain, action):
        counts[action] += 1
        sensory.append(float(brain.pre.mean()))
        overdrive.append(float(brain.motor_potential.max() > 8))
        saturation.append(float((abs(brain.effective()[brain.contacts]) >= 4.99999).mean()))

    def test(stage, skill, noisy=False):
        # Identical clocks on repeated probes. No trained or RNG state is written back.
        model = deepcopy(net)
        model.outcome_trace = 0.
        model.noise = np.random.default_rng([seed, 13, skill, int(noisy)])
        corrupt = np.random.default_rng([seed,14,skill])
        results = []
        for t in range(trials):
            s, gap = t%4, (4 if t%8<4 else 7)
            cue, symbol = cues[skill].copy(), s
            if noisy:
                port = int(corrupt.integers(4))
                if port < 2:
                    cue[port] = (cue[port]+int(corrupt.integers(1,3)))%3
                else:
                    symbol ^= 1<<(port-2)
            act = response(model,cue,symbol,gap)
            reward = int(act == maps[skill,s])
            probes.append([stage,skill,t,int(noisy),*cue,s,symbol,gap,act,reward])
            results.append(reward)
        return float(np.mean(results))

    fresh = test(-1,3)
    untrained = test(-1,0)
    seen = []
    early, online = [], []
    for stage,k in enumerate(ORDER):
        hits = []
        for t in range(n):
            symbol = int(rng.integers(4))
            gap = (3,5,6)[int(rng.integers(3))]
            act = response(net,cues[k],symbol,gap)
            reward = int(act == maps[k,symbol])
            monitor(net,act)
            net.sense(BLANK,2)
            net.trace *= .75**2
            net.reinforce(reward)
            hits.append(reward)
            samples.append([stage,k,t,*cues[k],symbol,gap,act,reward])
        early.append(np.mean(hits[:n//2]))
        online.append(np.mean(hits))
        seen.append(test(stage,k))
        if stage == 2:
            combo = test(stage,3)
            before_return = test(stage,0)
        if stage == 3:
            before_reverse = test(stage,4)
            b_mid = test(stage,1)
    retain = np.array([test(5,k) for k in (1,2)])
    noise = test(5,1,True)
    peak = np.maximum(retain,[max(seen[1],b_mid),seen[2]])
    returns = []
    layouts = []
    for held in (False,True):
        for episode in range(scale):
            env = int(np.random.SeedSequence([seed,15,int(held),episode]).generate_state(1,dtype=np.uint64)[0])
            w = obstacle_world(env,held)
            layouts.append(w.grid.copy())
            brain = deepcopy(nav) if held else nav
            if held:
                brain.noise = np.random.default_rng([seed,16,episode])
            brain.reset_episode()
            total = 0.
            for t in range(24):
                x = np.array(w.obs())
                pos = w.pos
                a = brain.fire(x)
                y,r,_ = w.step(a)
                if not held:
                    monitor(brain,a)
                    brain.reinforce(r)
                paths.append([int(held),episode,t,*pos,*x,a,*y,r])
                total += r
            if held:
                returns.append(total)
    metrics = dict(acquire=np.mean(seen[:3]), retain=retain.mean(), forget=(peak-retain).mean(),
                   speed=np.mean(early[:3]), efficiency=np.mean(online), adapt=seen[4]-before_reverse,
                   reversal=seen[4], transfer=combo-fresh, combo=combo, delay=np.mean(seen),
                   returning=seen[3]-before_return, untrained=untrained, noise=noise, nav=np.mean(returns),
                   collapse=counts.max()/counts.sum(), firing=np.mean(sensory), saturation=np.mean(saturation),
                   overdrive=np.mean(overdrive))
    raw = dict(cues=cues,maps=maps,train=samples,probes=probes,nav=paths,layouts=layouts,
               firing=sensory,overdrive=overdrive,saturation=saturation)
    return {k:float(v) for k,v in metrics.items()}, {k:np.asarray(v) for k,v in raw.items()}
