# U3 equations and limitations

[U1 equations](UNIFIED_ARCHITECTURE.md) specify the unchanged receptor dynamics, predictor, base features, race and budget rule. This document specifies the differences. All offsets, tags and running means start at zero. Weights start normally distributed with SD .02 on the active mask, zero elsewhere.

## What a multiplier can express

For a fixed presynaptic value x and persistent W, the contribution xWM cannot switch sign when M is nonnegative. This is restrictive if the same isolated input must excite a motor in one context and suppress it in another. A population of nonnegative gates **can** reverse an action preference by changing the relative influence of multiple positive and negative contributors. Signed modulation relaxes the single-contact constraint. It is an algebraic abstraction of opposing influences. No literal biological sign switch is implied.

Let n₀,n₁ be counts of ports whose category-0 and category-1 cells fired at least once in a passive frame. Set h=5n₀+n₁. Over 24 frames count successive ordered pairs N(h,k), outgoing count O(h), index i=25h+k. Ignore absent pairs. For self-pairs of a uniform population (h in {0,4,20}) use amplitude .45N/23. Otherwise use (1+.04O)^(−1/2). This engineered distinction discounts long repeats that changed with the held horizon. It treats the three uniform patterns symmetrically. It assumes this sensory alphabet and does not eliminate timing leakage.

For each of twelve channels j, compute φⱼ as the sum of these amplitudes times deterministic ±1 signs from brain3.cpp lines 60–68. Let aⱼ=cos(1.15φⱼ+phaseⱼ). During training μⱼ ← .998μⱼ+.002aⱼ once per preview. The signed gate is gⱼ=tanh(1.5(aⱼ−.55μⱼ)). Fixed random modulation omits centering. The nonnegative arm uses |gⱼ| with the same centering. The latter also changes the distribution of the readout, so a difference is not solely a sign effect.

Let x denote U1 features before temporal state advances, e the mean squared sensory prediction error (zero when there was no last choice), and m ← .88m+.12e. For i outside [524,956), let j=(7i+floor(i/13)) mod 12. Multiply xᵢ by .89+.15gⱼ, and for 12 ≤ i < 524 divide by 1+1.9m. For i=524+36j+k use .56gⱼ times the **already modulated** feature k. The first 12 modulated values update both memories with the original pre-gate contrast-energy factor. Temporal products are formed before modulation. Write the resulting feature vector as z. A shared synapse contributes Wᵢₐ zᵢ. Thus all four outputs share each input's context multiplier. This is a restriction on general WᵢₐMᵢₐ.

Motor probabilities are softmax of clipped summed contributions. With recent feedback density d and chosen action A,
```
λ = .94(1−d)/(1+m)
E[i,a] ← λ E[i,a] + z[i] (1[A=a] − p[a])
W[i,a] ← clip(W[i,a] + .043 reward E[i,a], −4, 4)
```
U2 uses the same λ. U1 omits the denominator. The eligibility term approximates a local policy score and ignores clipping derivatives. No gradient is propagated through gates, traces or the environment. The optional regulation arm tracks b ← b+.04(r−b) and s ← .91s+.09|r−b_old|. The next drive divides by 1+3 max(0,s−.25). This is an unsigned reward surprise proxy that can react to stochastic feedback as well as genuine change.

Bounded rates, clipped temporal traces, |g|≤1, |λ|≤.94 and clipped weights keep states finite for these worlds. Neither convergence nor protection follows. Per active event dense work scales with motor contacts and predictor size. Context preprocessing per trial scales with the square of count-state bins plus occupied transitions times channels. The fixed budget may swap a contact every 128 decisions. Overlapping or shifted gates can still drive opposing updates. Failure to lower previous-task loss under matched readout restoration falsifies protection at the tested budgets.
