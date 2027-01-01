# When is the next investigation worth doing?

Use this for consequential decisions. Report the observations and decisive
objections, not a separate worksheet for every step.

## 1. Recover the decision

Identify the owner's objective, intended population/use, core hypothesis,
metric direction and aggregation, hard limits, available budget and authority.
Separate the adopted baseline, current candidate and suggested next step.
An improved diagnostic does not redefine success. If goals conflict, show
which choice depends on their priority; do not invent weights or thresholds.

## 2. Locate the blocker

Trace the finding to its question, source, version, method and conditions.
Distinguish observed results, derivations, simulations and speculation. Check
pairing, leakage and reproducibility before interpreting a pattern. A missing
or stale result is a gap, not a refutation. Isolate only affected conclusions.

Complete: "We cannot decide ___ because ___. Evidence ___ would let us
accept, reject or revise ___." If this fails, report no demonstrated blocker.

- **Validity:** even one verified violation can invalidate a comparison.
- **Scientific:** identify which competing explanations predict different
  outcomes. A valid counterexample within scope can settle a universal claim.
- **Performance:** distinguish a large residual from an actionable cause.
- **Engineering:** refer a failed run or broken implementation to the existing
  repair route; it does not by itself disprove a hypothesis.
- **Feasibility:** check measurement, physical or resource constraints in use.
- **Non-blocking:** retain an interesting lead with a reason to revisit it.

## 3. Bound the effect

For a lower-is-better additive loss with fixed nonnegative weights summing to one:

- Overall loss `E = Σ wᵢ eᵢ`; subgroup contribution `C(S) = Σ_{i∈S} wᵢ eᵢ`.
  For nonnegative losses and E > 0, the share is C(S)/E. Count, weight,
  conditional mean and share answer different questions.
- For a specified intervention changing only S, `G(S) = Σ_{i∈S} wᵢ(eᵢ − e′ᵢ)`.
  Report the alternative's source, what stays fixed, absolute change and,
  only with a meaningful positive denominator, relative reduction G(S)/E.
  A negative gain is deterioration. Do not infer gain from C(S) alone.

Keep original units, nesting, pairing and weights. For equally weighted groups of
unequal sizes, average within group before combining groups. Do not add
overlapping contributions or compare changed populations as a paired gain.
For other directions state the sign convention. For nonlinear metrics or
spillover effects, request full recomputation under the intervention.
Without comparable evidence leave the unsupported quantity unknown.

Check worst cases and prespecified tail limits independently of the mean.
Separate targeted stress-test frequency from natural prevalence. Show
concentration by independent unit and stability across runs when available;
seeds do not create independent datasets. Flag post-hoc subgroup searches
and reused validation data as exploratory. Selection using unavailable truth
describes an oracle scenario, neither deployable gain nor a bound on other
methods. For nonnumeric questions state what conclusion or feasibility
decision changes instead of manufacturing a score.

## 4. Compare the simplest adequate alternatives

Consider pursuing the anomaly, returning to the main objective, and keeping
the incumbent or stopping. Compare the same decision, evidential adequacy,
reach, cost, displaced work and reversibility. Among adequate options prefer
fewer assumptions and lower cost: existing evidence, matched reanalysis,
frozen-model predictions, a discriminating control, then larger studies as
needed. A cheap correlation cannot replace a needed causal contrast.

## 5. Challenge the recommendation

Give the strongest evidence-based case for each live alternative, especially
the one you would reject. Could a rare failure reveal a general mechanism?
Could selection or a different cause explain it? Before ruling out a
discriminating test, compare predictions across all accessible observations:
equal means can hide different distributions; equal marginals can hide
different joint patterns. Check whether the design retains the necessary
pairing and can resolve differences given noise, precision and sample size.
Unknown sensitivity is not proof of no information.
Identify the observation that would reverse the advice and any unresolved dissent.
Do not present successive passes as independent reviewers.

## 6. Decide when to stop

Specify in advance how supporting, contrary and inconclusive results would
affect the decision. If they all lead to the same action, check for a real
replication duty, precision requirement or other information value. Stop or
reformulate only if no such reason remains. Do not chase a positive result,
override a prespecified stopping rule, or silently switch metrics.
A completed negative study can be
useful. State the evidence or changed constraint needed to reopen a deferred
branch. Return the recommendation under the entrypoint's intervention rules.
