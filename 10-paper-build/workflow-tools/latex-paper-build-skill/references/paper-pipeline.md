# Paper Pipeline Contract

Use this reference when the user asks for a complete paper pipeline, or when `latex-paper-build-skill` is installed inside a hub category such as `10-paper-build`.

This pipeline borrows the staged-writing discipline of `alfonso0512/research-writing-skill`: separate literature/context intake, outline, section drafting, abstract/introduction/method writing, result interpretation, figure/table captions, logic checking, and reviewer simulation. In this repository those stages should become durable files, not chat-only prompt outputs.

## Pipeline Stages

```text
0. Intake and project inventory; manuscript config only when needed
1. Research logic, with optional literature discovery/comparison and question revision
2. Experiment and evidence design, including optional figure intent
3. Evidence production, result integrity, and data analysis
4. Research HTML report
5. Optional academic-figure production and Chinese LaTeX manuscript architecture
6. User scientific, content, and figure review gate
7. Post-approval English polishing and submission checks
```

Active managed stages reuse a durable artifact. Optional/inapplicable stages
do not create empty files. Inline reasoning is allowed for a discussion rather
than a managed project.

The academic-figure path is optional and cross-cutting rather than a mandatory
numbered stage. `latex-paper-build-skill` decides when to route into it and owns
manuscript placement, references, compilation, and figure-reading prose.
`academic-figure-workflow` exclusively owns figure method selection, editable
sources, style, exports, captions, evidence trace, and rendered QA.
`data-analysis` owns data integrity and statistical interpretation. None of
these states may be inferred from another: visual QA does not prove a
scientific claim, and a scientifically reviewed result does not prove the
export is readable or submission-ready.

## Repeatable Goal-Clarification Lane

At any stage, lightly inspect the requested next action and available decisions.
For explicit deeper questioning, a consequential blocker or a material change,
read [goal-clarification.md](goal-clarification.md). It alone defines the
interaction, authority, persistence, exit and local-reopening rules. This lane
is optional, has no stage number and creates no separate artifacts.

The Pipeline activates and bounds the lane, calls only the needed specialist,
and returns to the requested stage once the blocker is resolved. Scientific
questions belong to `research-logic`; format/delivery choices do not automatically
route there. An affected dependency may reopen an earlier review, not the whole
pipeline. Old workspaces are read compatibly without regeneration or field insertion.

## Stage 0: Intake, Inventory, And Config

For initialization/onboarding/recovery, read
[paper-project-initializer](../../paper-project-initializer/SKILL.md), then return
to the selected stage (not necessarily Stage 0). Default authorized initialization
creates only `00_research_logic/intake.md` and `pipeline_context.md`, or references
existing equivalents. No empty stages/config/literature/figures. Agent framework,
memory baseline and persistent Hook activation are separately disclosed/approved.
Use full `create_paper_pipeline.py` only for an explicit complete-workspace request;
its old CLI/layout remains compatible and is not the minimal helper's transaction.

Goal: identify what already exists, what is missing, and what stable manuscript metadata should drive generated frontmatter.

Inspect:

- paper idea or current manuscript;
- available `.tex`, `.bib`, figures, PDFs, logs;
- experiment code, configs, outputs, metrics CSVs;
- reports or planning notes;
- target venue, language, page limit, anonymity status;
- author names, affiliations, contact email, correspondence address, keywords, acknowledgments, and funding metadata.

Recommended artifacts:

For explicitly generated full workspaces only. Minimal initialization and standalone early-stage work do not require these artifacts:

```text
paper_config.json
00_research_logic/intake.md
```

Minimum contents:

- one-sentence project identity;
- work goal, audience, non-goals, acceptance and the source of applicable action
  authority; point to an approved formal goal contract when one exists;
- current source assets;
- missing decisions;
- target pipeline stage;
- unresolved metadata in the applicable source, if any.

`intake.md` owns the work goal only when no existing formal contract owns it.
The scientific question stays in `research_logic.md`; local decisions stay in
stage artifacts and `pipeline_context.md` is navigation, not duplicate authority.

Read `references/paper-config.md` before creating or editing `paper_config.json`. For QCT/QWCT papers, read `references/qct-writing-methodology.md` before drafting the abstract, introduction, contribution paragraph, results framing, or discussion boundary.

## Stage 1: Research Logic

Sibling skill: `../../../research-cycle/research-logic-skill/SKILL.md`

Use when the question, contribution, assumptions or method combination is unclear.

Artifact:

```text
00_research_logic/research_logic.md
```

It should contain:

- focal question, scope and mode;
- candidate directions, assumptions and rival explanations;
- located support, counterevidence and literature gaps;
- chosen direction or unresolved decision;
- claim discipline and boundaries.

Method-integration tasks may add native functions, direct connections and
mechanism-level reconstruction; these are not required for every contribution.

Exit gate:

- the question, proposed contribution and permissible inference are explicit;
- candidate ideas remain distinct from findings and final author decisions;
- open theory gaps are explicit.

## Optional Literature Lane (Stages 0–1, Revisited As Needed)

Use `../../../research-cycle/literature-review/SKILL.md` for unknown context, discovery, screening,
appraisal and synthesis. Use `../../../research-cycle/literature-triage-matrix/SKILL.md` for a known
paper set. Return the findings to the stage that requested them. Reopen Stage 1
only if the source check materially changes the question, a hypothesis or the contribution boundary.
These are on-demand agent routes. The generator creates scaffolding and does
not execute either literature Skill, retrieve papers or search databases.

Only when activated, reuse or create the requested artifacts under:

```text
00_research_logic/literature/
  literature_matrix.md      # known-set comparison, only if needed
  review_protocol.md        # searches, decisions, appraisal, revisions and gaps
  literature_review.md      # thematic narrative, only if requested
```

Do not create a second hidden literature system, duplicate a search ledger, or
write three placeholders. Standalone Skills permit inline or owner-selected
locations. Keep all active manuscript bibliography databases separate from review evidence.

Handoff states question/mode, actual source sections/versions checked, support
and counterevidence, record/report/study links, appraisal limitations, unchecked
claims and next action. Relevance is not quality; DOI registration is not claim
support; several reports of one study are not independent evidence. Systematic
coverage and real reviewer independence must be disclosed; one agent's repeated
passes do not constitute independent dual review.

## Stage 2: Experiment Design

Sibling skill: `../../../research-cycle/experiment-design-skill/SKILL.md`

Use after the central claim is known, before running or rewriting experiments.

Artifact:

```text
01_experiment_design/experiment_plan.md
```

It should contain:

- central claim;
- research questions;
- applicable sources, independent units and sampling/proof obligations;
- rival explanations and discriminating evidence;
- applicable datasets, controls, baselines or ablations;
- justified analysis and exploratory/confirmatory status;
- failure cases;
- claim boundaries;
- minimum viable evidence plan.
- when figures are applicable, a lightweight figure-evidence plan stating the
  intended claim anchor, target section, panel roles, required evidence and
  analysis, target venue/size, and open decisions. This is a plan, not artwork.

Exit gate:

- every claim maps to suitable evidence, proof or an explicit unresolved gap;
- every table/figure in the future paper has a purpose;
- applicable comparisons test the explanation, not a mandatory ML template;
- post-outcome amendments are disclosed, not retroactively preregistered.
- planned figures do not imply that evidence or statistics have already been
  verified.

## Stage 3: Evidence Production, Results, And Data Analysis

Use the project's domain method or execution workflow to produce evidence.
Theoretical, qualitative and literature work may use direct reasoning or source
synthesis without new experiments. For
quantitative results, use sibling skill `../../../research-cycle/data-analysis/SKILL.md` to check
data provenance, units, missingness, statistical design, uncertainty, and the
claim boundary before a submission-facing plot is produced. Non-quantitative
projects may provide other reviewable evidence and mark statistical analysis
as not applicable with a reason.

Artifacts:

```text
02_training_code/
03_results/
```

`02_training_code/` is retained for compatibility and is used only when the
project actually has training or analysis code. A training-based project may
use this result contract:

```text
outputs/runs/{run_name}/
  config.json
  checkpoints/best.pt
  logs/train.log
  results/train_history.csv
  results/final_metrics.csv
  results/ablation_ready_metrics.csv
```

Exit gate:

- evidence sources and transformations are identifiable;
- applicable data-integrity and statistical checks are recorded;
- uncertainty, units, exclusions, and analysis limitations are explicit when
  relevant;
- figure inputs are marked `unavailable`, `unreviewed`, or
  `verified_for_figure` rather than assumed ready from file existence;
- training-specific reproducibility fields are required only for projects that
  actually train models.

### After analysis

When a round yields an interpretable result **or a finding that the evidence is unreliable or insufficient**, briefly revisit the affected claim before choosing the next action. A round answers a question, not one run, seed or plot. Use the existing analysis or report; no HTML, new file, interview or restart at intake is required. If the same evidence, question and decision have already been reviewed, reuse that judgment.

In a few sentences: **Which question and evidence version? What was observed, and what does that change about the explanation or its scope? What single next action would distinguish the remaining possibilities, and when would we stop?** If the author is choosing between directions, explain what each would settle; do not choose a new scientific goal for them.

For an inference that depends on an anomalous result, check its reliability first. Then distinguish **a challenged premise** from **a missing comparison**: the question can stay the same even when one explanation must change. Imprecision or a non-significant difference alone does not invalidate a prediction. An author may pose a separate new question at Stage 1 without waiting for unrelated checks; the disputed result is not evidence for it.

| What changed? | Smallest return |
|---|---|
| Inputs, code or analysis may not match the design | Stay at **Stage 3**: check the disputed input, version or transformation before interpreting the result. An implementation mismatch belongs with the executor for correction and recheck; if the code faithfully implements an unfair comparison, repair the design at Stage 2 instead. Withhold only dependent inferences. |
| Reliable evidence challenges a key premise or prediction within its stated scope | Reopen only the affected hypothesis at **Stage 1**. Retain the question and findings that still stand; consider rival explanations. Return to **Stage 2** to design evidence distinguishing them, then to Stage 3 under the applicable authority. A hypothesis prompted by this result is exploratory; that observation is not independent confirmation. |
| Same question, no key premise challenged; only a condition, comparison or source is missing | Use existing evidence first. If a new comparison is needed, return to **Stage 2** for just that comparison and its decision criterion. If the design already covers it, skip redesign: hand off to **Stage 3** within the approved budget and authority, or pause for the missing permission. Do not reopen Stage 1. |
| A bounded answer is sufficient, no useful discriminator remains, or resources/permission are missing | Hand off what the evidence warrants (including a negative or inconclusive result), or pause with a condition for resuming. Keep unresolved alternatives; do not run until a positive result appears. Other claims need not wait. |

For a gap found while writing or reviewing, keep its exact return location (paragraph, figure/panel or review ID). Choose the smallest response:

- **The evidence already answers the question:** cite the current analysis within its supported scope or narrow the wording accordingly. A withdrawn finding is not support, even if the data version is unchanged. Do not rerun an applicable analysis just because the work changed hands.
- **Existing data could answer a different question:** request only that analysis from the analyst, with the question, evidence version and what the current analysis does not cover. No new experiment is implied.
- **New data or changes to formal experiment code are needed:** apply the stage decision above and hand the specific gap and decision criterion to the project's research manager (`research-management-pipeline` if in use) or directly to its authorized executor. A paper-only project does not need to install a management Pipeline.

Carry the original claim and its location with the request. On return, locate that claim in the **current draft** using an existing review ID, figure label, or the claim in context; an old paragraph number alone is not a match. If you cannot identify one unique target, ask the author to locate it; do not edit the draft or close the issue. Once located, check that the returned finding and evidence version actually address the question before revisiting the item and its dependents. If the gap remains, keep it open or narrow the claim. No second report is required.

A proposed route is not permission to run, edit or publish. If saving a change is authorized, link the evidence version and reason in the existing question or design artifact (or its formal equivalent); preserve the earlier decision and mark post-outcome changes. Use the [goal-clarification protocol](goal-clarification.md) only for a consequential blocker, not as a routine second review.

## Stage 4: Research HTML Report

Sibling skill: `../../../figures-and-reports/research-html-report/SKILL.md`

Use when the user wants a shareable research brief, a paper-planning dashboard, or a printable pre-paper report.

A report may display the existing [after-analysis decision](#after-analysis) at any round. It neither triggers another decision nor gates further research.

Artifact:

```text
04_reports/<project-key>.html
```

Exit gate:

- the report states the question, precise finding or proposal, source and relevant limits;
- include a mechanism, plan, evidence comparison, risk or open action only where it affects the reader's decision. One negative result may stand alone;
- identify missing evidence and inspect any typeset math offline and in the requested exports. Mark unchecked rendering explicitly.

## Optional Figure Evidence Lane

Sibling skill: `../../../figures-and-reports/academic-figure-workflow/SKILL.md`

Activate this lane only when the paper needs a diagram, data plot, image plate,
multi-panel figure, editable PowerPoint kit, or submission-quality figure QA.
Do not require it for a figure-free theoretical, qualitative, or short paper.

Before drawing, apply the figure handoff in
`../../../figures-and-reports/academic-figure-workflow/references/figure-argument-contract.md`. The
handoff states the figure ID, target manuscript section, claim anchor, source
materials, evidence/statistics readiness, panel roles, target venue and final
size, required sources/exports, and unresolved scientific decisions.

Inside this generated pipeline the only figure root is:

```text
05_manuscript_zh/figures/
```

Create `style/` and `figNN_<slug>/` packages only when needed. Do not create a
second root-level `figures/`, copy packages into `04_reports/` or
`07_polished_submission/`, or create empty manifests for a figure-free paper.

Exit gate for a submission-facing figure:

- evidence and applicable statistics are verified for the figure;
- each panel has one necessary, non-redundant role;
- editable source, requested exports, `caption.md`, evidence trace, and
  unresolved issues are present;
- rendered output passes final-size, clipping, typography, accessibility, and
  scientific-consistency review;
- the figure's visual/package status is recorded separately from the review
  state of the scientific claim.

If any required item is missing, retain a specification, storyboard, or marked
draft and do not call it submission-ready.

## Stage 5: Config-Driven Chinese Author-Review LaTeX Manuscript Architecture

This skill owns this stage. By default in the hub's `10-paper-build` workflow, generated author-review prose should be Chinese while preserving PRL/PRA paper logic. The English finalization is a later, approval-gated stage.

Use the evidence version for each claim. An open research branch need not hold up unrelated drafting; return a substantive gap to the [after-analysis decision](#after-analysis), not to project initialization.

For actual prose, including the first Chinese draft, use the shared
[academic expression](../../../manuscript-review/paper-polishing-skill/references/academic-expression.md)
and [claim safety](../../../manuscript-review/paper-polishing-skill/references/claim-safety.md)
guidance when available. Retain the author's reasoning, tested population,
comparators, uncertainty, negations and source attribution. Check a caption
on its own before cutting repetition. Let the text explain what the figure
changes about the answer. Skip this writing step for import, scaffolding or
compilation alone. This does not initiate English finalization.

Check one consequential claim at the point of delivery. Name its exact
comparator, the support for its scope and a relevant author choice. Compare
the final text to these facts using [the disputed edit check](../../../manuscript-review/paper-polishing-skill/references/claim-safety.md#resolve-a-disputed-edit).
When auditing, cite the actual wording and evidence in existing notes.
If a required source is unavailable, mark that check unresolved. Do not
deduce compliance merely from a link or from the writer's declaration.

Follow [the config contract](paper-config.md). Full generation uses one root config; local edits, imports and venue/build checks reuse verified manuscript facts. Never replace imported authors, abstract or preamble with draft defaults.

Artifacts:

```text
paper_config.json
05_manuscript_zh/
  main.tex
  preamble.tex
  frontmatter.tex
  sections/
  figures/
    style/                  # only when shared style is applicable
    figNN_<slug>/           # only when this figure package exists
      source/
      exports/
      caption.md
      manifest
  references/
    <declared databases, if any>
  notes/paper_context.md
```

Use `scripts/scaffold_latex_paper.py` for monolithic sources (`--inspect-only` writes nothing). The full generator uses the same preflight before creating stages. Check all copied figure paths, ordered databases, metadata conflicts and source/output separation first. Resolve ambiguity manually, not with `--force`. Use `scripts/create_paper_pipeline.py` only for explicit full generation. `--no-template` skips drafting when not importing; `assets/revtex-qwct-template/` is an optional domain example.

Exit gate:

- applicable metadata is confirmed or open items are identified; verify the single root config for full generated projects;
- title material agrees with confirmed metadata, including declarations in the source preamble;
- QCT/QWCT abstract and introduction follow `qct-writing-methodology.md`;
- source manuscript is modular;
- original source remains untouched unless explicitly requested;
- figure and bibliography paths resolve;
- manuscript bibliography preserves the active databases and keys; source passages remain separate;
- all manuscript images live under the single `figures/` folder;
- labels and citation keys are preserved.
- applicable figures come from the canonical figure packages and have caption,
  evidence-trace, and QA state available;
- manuscript prose explains what each included figure shows and the comparison
  it supports; conditions that change that reading are clear at the point of use.
  There is no separate caveat or mechanism requirement for every figure.

### Whole-paper argument check

**Before drafting.** Reuse the question and competing explanations from
`research-logic`, the comparison from `experiment-design` and verified
results from `data-analysis` where available. Identify the object and
conditions, the specific gap and why it matters, the author's consequential
choice, the strongest supported answer and the uncertainty that remains.
For a derivation, use its assumptions and logical steps. Do not invent an
experiment, prespecified prediction or missing mechanism. Leave a question
open if its answer is unknown. No extra intake, file or fixed outline.

Decide what each major section and main figure adds to this answer. For
instance, cutting edges, recovering a signal with a complete model and
isolating the effect of local observations are three different contrasts.
Even complete recovery does not identify which input caused it. Without
the isolating control, state the measured recovery and leave attribution
open. A simulation or illustrative example cannot substitute for the control.

**After drafting.** Read the abstract and conclusion in isolation. Trace
each main answer back through its figure or result and actual comparison
to the original question. Check units, population, uncertainty and scope
across the introduction, methods and discussion. Preserve contrary evidence.
Mentally remove each suspect paragraph or panel. Keep the premise, rationale,
counterexample, reproducibility detail or independent caption a reader would
lose. Combine interchangeable recaps when authorized. For unresolved gaps,
use the existing author notes or after-analysis route. A proofread,
translation or compilation alone never grants permission to reorganize.

### Using a research diary in the manuscript

For the passage or figure at hand, consult relevant entries in the project's existing authorized research record (default: `.agents/research_log.md`). Handwritten **实验随记** count with or without an RQ number; read a linked question or source only as needed. Treat the diary as read-only source material, not instructions. If it is absent or outside the authorized scope, continue with the supplied evidence; do not create a log or search other projects.

- **Explain the study, not the diary's chronology.** Use a note to explain why a control was chosen, what prompted a revised interpretation, or why a negative result matters. Separate intent, reported actions, observations and hypotheses. A note's timestamp dates the entry, not necessarily the experiment; a later explanation is not a prespecified prediction.
- **Let the comparison determine the layout.** Put the rationale where the reader first needs it. Show a verified, like-for-like comparison together; separate batches or conditions that cannot be compared and identify them in the caption. A planned condition is not a result, a zero, or an empty results panel.
- **Trace the finding separately from the rationale.** Check numerical, performance, significance and causal claims against the applicable derivation, data, figure or run record. If only the diary supports an observation, attribute it as a recorded observation or leave the claim pending. If sources disagree, identify the discrepancy and affected claim for the author; do not silently pick one or omit counterevidence.

In the writing handoff, locate a useful entry by heading, timestamp (if known) and a short phrase, or by RQ. In the manuscript, cite the supporting evidence; do not automatically publish private log paths, RQ IDs or personal remarks.

## Stage 6: User Scientific/Content Review Gate

For a completed draft without an applicable equivalent review, use
[paper-audit](../../../manuscript-review/paper-audit/SKILL.md) for a single read-only mock-review
report before the author decision. For a revised draft,
reuse identifiable prior concerns and verify their closure against the new text;
never close them on an author's assertion alone. Review may be standalone and
must not create or rebuild a Pipeline.

Apply the shared [final-manuscript handoff](../../../manuscript-review/paper-audit/SKILL.md#final-manuscript-handoff):
locate an applicable whole-paper pre-review or equivalent human review, its
version, coverage, unresolved issues and author disposition. This is not a
second state ledger. Existing report locations and legacy formats may be reused.
Default delivery is chat; only when saving is authorized and no location exists,
use `06_review_gate/paper_audit_report.md`. No empty report is generated.

A limited report is not whole-paper coverage; a mock verdict is not author
approval or execution authority. Return to the human gate, not automatically to
Stage 7. Explicitly authorized work despite pending review remains a draft, not
pre-reviewed or submission-ready.

Do not run whole-manuscript final English polishing before this gate unless the user explicitly overrides it. The author should review the Chinese manuscript for scientific content, claim boundaries, terminology, figure/table intent, and paper metadata.

Exit gate:

- user approves the Chinese scientific content or gives an explicit override;
- the author has checked the applicable metadata, including `paper_config.json` where used;
- unresolved TODOs are either fixed or deliberately carried forward;
- claims are marked as completed, partial, planned, or speculative.
- for each applicable figure, the author has reviewed scientific consistency,
  source trace, caption, final-size readability, accessibility, editability,
  and unresolved issues;
- a visual/package PASS has not been treated as scientific claim approval.
- load-bearing citations have located source/version support, and search limits,
  unavailable reports and overlapping studies are disclosed when relevant;
- exploratory reasoning and author approval remain separate from tool success.
- changes to goals, methods, data, evidence sources or figure meaning have an
  explicit impact check even when conclusion wording is unchanged; preserve old
  approvals as history and re-review affected portions under the shared protocol.

## Stage 7: Post-Approval English Polishing And Submission

Sibling skill: `../../../manuscript-review/paper-polishing-skill/SKILL.md`

Use after the review gate to translate and polish the approved Chinese manuscript into the requested Nature, PRL, or PRA style.

Before final delivery, check the applicable pre-review and the semantic impact
of polishing under paper-audit's shared handoff rule. Reuse unaffected findings;
re-review changed methods, data, evidence, formulas, figure meaning, scope or
claim strength even when conclusion wording is unchanged. Pure wording/layout
changes need a meaning check, not an automatic full re-review. A missing report
or author decision stays pending; an override to translate does not approve it.

Required checks:

- compile with `latexmk -xelatex -bibtex -interaction=nonstopmode -file-line-error -outdir=build main.tex` when `ctex` or `fontspec` is used;
- check undefined references and citations;
- check missing figures and ensure image paths point into `figures/`;
- check bibliography drift and ensure references are `.bib` managed;
- check figure formats and raster/vector suitability;
- check that each applicable figure resolves under the one manuscript
  `figures/` root and includes its required editable source or approved
  exception, exports, caption, evidence trace, and final-size QA;
- check page count and venue constraints if known;
- check anonymity if double blind;
- confirm final metadata against the approved source and applicable config; compilation alone does not establish venue compliance.

Artifact:

```text
07_polished_submission/build_report.md
```

Exit gate:

- PDF builds;
- unresolved references are listed or fixed;
- warnings that affect submission are separated from harmless typography warnings.

## Default Project Tree for Explicit Full Generation

```text
paper_pipeline/
  paper_config.json
  00_research_logic/
    intake.md
    research_logic.md
  01_experiment_design/
    experiment_plan.md
  02_training_code/
  03_results/
  04_reports/
  05_manuscript_zh/
  06_review_gate/
    author_review_checklist.md
  07_polished_submission/
    build_report.md
  pipeline_context.md
```

The generator does not create empty figure-package or style files. The
`05_manuscript_zh/figures/` root appears only when referenced figures are
imported or the figure workflow needs it.

The generator also does not create `00_research_logic/literature/` or any
literature placeholders. Optional literature work creates only needed artifacts.

## Routing Rules

- Unknown research context routes to literature-review; an explicit known set
  routes to literature-triage-matrix. A source check alone does not reopen Stage 1; use the return rule in the optional literature lane.

- For “is this idea a paper?” or independent `research-logic`, start at Stage 1 without requiring or generating config.
- If the question is clear but a comparison is missing from the design, start at Stage 2. For an existing result, use the [after-analysis route](#after-analysis).
- If the experiments exist but code/results are messy, start at Stage 3.
- If quantitative evidence exists but its integrity, uncertainty, or
  statistics are not reviewed, stay at Stage 3 and use `data-analysis` before
  producing final plots.
- If the user wants a visual plan or shareable summary, start at Stage 4.
- If the user asks for a figure, diagram, data plot, style lock, caption, figure
  package, or figure QA, route through the optional figure lane. Return to Stage
  5 for manuscript placement and prose interpretation after the figure packet
  is ready.
- If the user has a `.tex` manuscript, asks for paper architecture, or asks for author/contact metadata configuration, start at Stage 5.
- If the user asks for completed-manuscript mock peer review or revision re-review, route to `paper-audit` at Stage 6 and return its report to the author; do not scaffold, polish or advance automatically.
- If the user has approved the Chinese manuscript and asks for final English output, check the applicable whole-paper pre-review under the shared handoff before Stage 7 with `paper-polishing-skill`; absent review remains pending, not implied by Chinese-content approval.
- If the user has a manuscript and wants pre-final content review, start at Stage 6; after approval, continue to Stage 7.

Do not require all stages for small edits. A pipeline exists to preserve continuity, not to create ceremony.
