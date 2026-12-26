# Chinese-To-English Translation Workflow

Do not translate Chinese scientific prose clause by clause. First recover the argument, then write English prose that serves the target venue. Prefer paragraph-level academic argumentation over short, compressed literal sentences.

Encoding rule: read Chinese source, LaTeX source, and terminology ledgers as UTF-8 by default. On Windows, set `PYTHONUTF8=1` for Python-based extraction or validation so Chinese text is not decoded as GBK.

## Pass 1: Proposition Extraction

For each paragraph, identify the applicable elements.

- the core claim;
- the evidence or equation supporting it;
- the contrast with prior work or baseline;
- any condition needed to interpret the claim, separately from an author TODO;
- terms that must enter the terminology ledger.

## Pass 2. Preserve the author's argument

Check how adjacent claims are connected. A contrast, a mechanism, a
consequence and a condition call for different language. Preserve the
distinction even when the original leaves it implicit. No transition is
needed between independent observations unless it improves orientation.

Keep the degree of certainty that the original evidence warrants. Put
unresolved questions in the author notes according to [claim safety](claim-safety.md).

Keep the source paragraph's order of claims and their evidence. Change
sentence boundaries only as needed for intelligible English. A translation
request alone does not authorize a new argument or a stronger conclusion.

For instance, if a traffic-sensing study explicitly ties a communication
failure to irregular gaps, retain that relation. If it reports only a gap
in the record, the cause remains unknown. Do not insert a proposed cause,
task reformulation or model requirement merely to complete a narrative.

Avoid semantic drift from over-explanation:

- Do not turn `originally sampled at fixed intervals` into `should have been sampled` unless the source implies an obligation.
- Do not turn variable or uncertain valid observation positions into `unknown timestamps` unless the model truly lacks timestamp information.
- Do not turn `missing observations` into missing ground-truth values if the source only means missing historical inputs.
- Do not add new task categories, statistical claims, or causal mechanisms.


## Pass 3: Venue Rewrite

Use the requested venue's level of detail within the scope of the source.
For Nature, explain specialist terms where needed. For PRL, compress wording
around the central result. For PRA, retain the necessary mathematical and
procedural detail. Flag any change requiring new context or reorganization.

## Pass 4: Sentence Polish

- Use direct subject-verb sentences where possible.
- Split comma-linked chains into smaller sentences.
- Keep technical terms stable rather than using synonyms.
- Match hedge strength to evidence strength.
- Avoid rhetorical flourishes that are not supported by the results.
