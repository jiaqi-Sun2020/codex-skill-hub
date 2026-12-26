# Academic expression in Chinese and English

Use for the passage at hand, including the first Chinese draft. For a
translation, keep the source argument and follow the requested language.
For a review, give a diagnosis without rewriting unless asked. Read
[claim safety](claim-safety.md) for the evidence and qualification rules.

## What is the author saying?

- Identify the passage's job in context. Take the author's question, choice
  or judgment from the sources. An observation may stand alone. A proof
  needs its premises and inference. A method may need the reason for a
  control. Do not force each into the same sequence of moves.
- Pin the supporting comparison or derivation before changing a sentence.
  Check the sample, denominator, units, uncertainty, conditions, negation,
  notation, citation scope and figure version that matter here. If evidence
  is missing or contradictory, flag that exact gap for the author. Never
  repair a scientific gap by polishing the assertion.
- If the author supplies or designates a comparable passage, observe how
  they name the subject, make a judgment and express doubt. Retain that
  voice and any locked language. Do not import the sample's facts or
  distinctive phrases. Without a sample, start from the current passage.

## Voice comparison

Use only a sample the author designated, preferably the same genre and
language. Compare how it introduces the object, explains a choice, moves
from a measurement to an interpretation, defines symbols and expresses
uncertainty. Choose a feature only if it serves this passage. A single
first-person sentence supports a local choice of subject, not a claim
about the author's general style. Without a sample, preserve local usage.
Do not import its findings, metaphors, causal links or errors.

Compare two possible renderings of a difficult sentence when useful. Prefer
the one that preserves both the author's judgment and the evidence, even
when longer. If neither improves the original, keep it. In text-only mode
omit the comparison notes. Report a material conflict outside the passage.

Example sample — “我们先比较同一批试件的两次读数。”
A paired test with one missing record could use “我们比较同一试件的两次读数。
其中一个试件缺少第二次读数，未纳入配对分析。” The sample informs the
subject and sequencing. The exclusion must come from the study record.

## Make the smallest useful edit

1. Replace the method name mentally. If the same praise could describe
   any method, find the actual decision or contrast. Remove filler that
   contributes neither evidence nor orientation. Preserve a clear sentence
   unchanged. In a first draft, leave unsupported praise out.
2. Test each transition against the neighboring sentences. Is the second
   finding a consequence, a contrast, a qualification or simply another
   observation? Name the relation only when the evidence supports it.
   A repeated term can keep the object clear. Avoid mechanical synonyms,
   forced lists of contributions and stock paragraph endings.
3. For a figure, let the marks show the pattern, the caption decode what a
   reader needs in isolation and the body explain why the comparison
   matters. Keep a necessary condition at each independent point of use.
4. Read the edited passage against the source. Could a reader infer a
   different result, population, causal link, degree of certainty or
   attribution? Revert that change or flag it for the author. Report a
   material correction with its reason. Do not score prose by vocabulary,
   sentence length, AI detectors or assumptions about who wrote it.

## Read the result as the author

Let the reader see the decision at stake. Averages can answer one question
while a counterexample settles another. Keep each baseline attached to its
own comparison. Put a caveat where omitting it would change the answer.
Preserve a writer's choice of subject, uncertainty and locked terms across
the abstract, figure caption and discussion. Try deleting your added
sentence. Keep it only if the reader would lose a distinction or evidence.
For a contested edit apply [the claim check](claim-safety.md#resolve-a-disputed-edit)
to the final wording. Do not copy the review labels into prose.

## Examples with invented inputs

**One negative observation.** The source supplies a paired comparison,
not an equivalence test. The citation key below is illustrative.

- Before — `值得注意的是，在低噪声条件下的 12 次配对测量中，与基线 A 相比，方法 B 的平均误差未降低（差值 B−A 为 0.2 mm，95\% 置信区间为 −0.1 至 0.5 mm）\cite{demo}。这一发现具有重要意义。`
- After — `在低噪声条件下的 12 次配对测量中，方法 B 的样本平均误差比基线 A 高 0.2 mm（B−A 的 95\% 置信区间为 −0.1 至 0.5 mm）\cite{demo}。`

The observed direction survives. “两种方法等效” would require a different
justification. A general claim that B cannot help would also exceed the data.

**Proof.** Keep “当矩阵可逆时，解唯一。” Removing the condition changes
the theorem. An empirical score would add nothing.

**Author voice.** If the source says “We suspect drift contributed to the
offset,” preserve the hypothesis. “Drift caused the offset” changes the claim.
If the source already identifies the uncertainty clearly, leave it alone.

Method inspiration from [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)
v0.3.3. These examples are local and require no upstream installation.
