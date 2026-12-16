# Dispatch and review

## Real dispatch

A00 keeps a transient work list in the current session, not a project ledger.
Freeze a short common brief (question, definitions, authorized sources and
versions, constraints, stopping budget). Adapt the following brief to the
deliverable for that phase (finding, challenge, verification, draft or audit):

> You are [role ID]. Answer [specific question] for [decision]. Use only
> [materials and allowed actions]. Do not delegate or write. Return a bounded
> finding with original source locations or a checkable derivation, what it
> establishes, strongest contrary evidence, unknowns and the smallest next check.
> Stop at [scope/budget]. If blocked, say what was and was not examined.

1. Use the host's native create/delegate action for each new worker. Capture
   the returned ID or independently inspectable thread reference, role, batch
   and assignment. A plan, tool invocation without a receipt, or role label is
   not evidence of creation.
2. Run only ready jobs, bounded by available slots and user limits. If capacity
   is unknown, start small. Wait for actual results; associate each with its
   host reference, status, finding and evidence. Check that it answers the
   assignment. A documented evidence gap is useful; an empty success is not.
3. Collect before closing a worker. Release completed slots when supported;
   resume pending jobs without replaying finished work. At four available
   worker slots the full batches can be 4+4+2, 4+1, 2, 1, 1. Keep the writer
   available for feedback only if A18 can still start. With one slot, collect
   the draft and release A19 before dispatching A18. If the host cannot free
   capacity, stop and report the shortfall rather than waiting indefinitely.
4. A wait timeout is not a failed launch. Check status before any retry.
   For a recoverable gap allow one focused follow-up on the same thread within
   budget. Do not replace failed participants beyond the agreed total. Stop
   new work on cancellation, a permission conflict or exhausted budget.
   If a prerequisite is missing, block dependent conclusions, name the gap
   and report available work as partial. Do not invent a handoff.

## Evidence flow

**Explore — A01–A10.** Assign distinct questions from the same brief. Give
fresh contexts where supported, without preferred answers or peer conclusions.
Disclose inherited context or shared models; separate threads are not proof of
independence. Wait for this group before passing claims to challengers.

A00 groups findings by proposition, not by agent. Use short handles such as
`C01` for a claim and `S01` for an original source. Preserve conditions,
source version, locator (page/table, file/line, record or derivation), and
which findings support or oppose the claim. Trace reposts and reused datasets
to their common origin before assessing corroboration. Keep incompatible
versions separate. Do not send everyone the full transcript.

**Review 1 — A11–A15 challenge the claims.** Give reviewers the propositions,
scope and relevant original evidence, without author identity or vote counts
where practical. For each material challenge request the claim ID, failing
condition or missing premise, impact, smallest correction and closure test.
No quota: report the checks performed even if no objection survives.

**Review 2 — A16 and A17 check both sides.** Send the claims, original
locators and objections, including minority findings. A16 checks *what the
source says*; A17 checks *what follows*, including whether the proposed
counterexample satisfies every premise. Return a disposition with a reason
for each decisive objection: retain, narrow, merge, withdraw or leave open.
If a source cannot be accessed, say so; an agent summary is not verification.

A00 adjudicates each material claim using the verified scope:

- **Supported** within the stated conditions; **Limited** to a narrower scope.
- **Contradicted** by applicable evidence; **Insufficient** when evidence is
  missing; **Unresolved** when conflicting evidence cannot be reconciled.

One verified in-domain counterexample defeats a universal claim regardless
of votes. An out-of-domain example does not. Neither settles an average-case
question. Distinguish proof, observation, simulation, hypothesis and proposal;
do not report planned work as executed. A source's existence is not support.

**Draft — A19.** Send the rulings, evidence, unresolved objections, scope and
report format. Keep the draft identifiable (e.g. D1). Do not ask the writer
to arbitrate disputes or invent new facts.

**Review 3 — A18 audits the draft.** Send that exact draft, the brief, original
evidence, minority findings, rulings and run record so far. Require the draft
ID and checks performed, with locations and corrections for any discrepancies.
If needed, have A19 revise once and A18 recheck the affected claims and
passages on their original threads.
If either cannot be reached, label any coordinator correction and missing
recheck explicitly. A substantive change after audit needs its own check;
do not transfer D1's clearance to an unchecked D2. Leave residual disputes open.
A00 reconciles the execution counts after review, delivers one report and stops.
