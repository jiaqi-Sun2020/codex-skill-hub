# Paper-build framework

[中文](README.md) | [English](README.en.md) | [Back to the root README](../README.en.md)

`10-paper-build/` organizes thirteen Skills in four source groups that turn research questions, evidence, and analysis into reviewable figures, Chinese author-review drafts, and final submission material. This document is the human entry point for the paper-build category; each Skill's `SKILL.md` remains its formal execution contract.

> The paper pipeline manages research arguments and deliverables. It does not perform the underlying research, invent data, or declare a scientific claim established because a figure, build, or polishing pass succeeded.

## Overall framework

**What does the paper ask, and what evidence would answer it?** Stage 1 defines the question, Stage 2 plans the evidence, and Stage 3 checks what the results support. Write up the claims the evidence supports; revisit only the questions that still need work. Existing projects need not restart at 0. [See owners, deliverables and exit conditions for all eight stages](#stage-guide).

```mermaid
---
config:
  htmlLabels: false
  flowchart:
    nodeSpacing: 14
    rankSpacing: 34
    padding: 8
---
flowchart TD
    accTitle: Paper stages 0–7, from intake and evidence to an author-reviewed manuscript
    accDescr: The main path is 0, 1, 2, 3, 5, 6, 7. Stage 4 is an optional research brief. At 3, verify suspect data or code in place. Return to 2 for an unplanned control, or to 1 for reliable counterevidence against a hypothesis, then to 2 to design a discriminating test. A control covered by the plan, budget and authorization stays at 3. English polishing follows author approval.
    s0["0 · Intake<br/>and inventory"]
    s1["1 · Logic and<br/>optional literature"]
    s2["2 · Experiment and<br/>evidence design<br/>Claim → evidence"]
    s3["3 · Research<br/>execution and analysis"]
    verify["Suspect data<br/>or code?<br/>Verify at 3"]
    s4["4 · Research brief<br/>Optional HTML"]
    s5["5 · Figures<br/>and Chinese<br/>manuscript"]
    s6["6 · Mock pre-review<br/>and author gate"]
    s7["7 · English<br/>polishing and<br/>submission checks"]
    s0 --> s1
    s1 --> s2
    s2 --> s3
    s3 -.-> verify
    s3 -.->|Unplanned<br/>control| s2
    s3 -.->|Reliable<br/>counterevidence:<br/>revisit hypothesis| s1
    s2 -.-> s4
    s3 -.-> s4
    s3 -->|Bounded answer| s5
    s5 --> s6
    %% Layout only: stagger the side branches; this is not a workflow arrow.
    verify ~~~ s4
    s6 -->|Author approves| s7
    classDef stage fill:#EAF0F1,stroke:#546A70,color:#182C32
    classDef focus fill:#115852,stroke:#115852,color:#FFFFFF
    classDef optional fill:#F8FAFA,stroke:#65787D,color:#33484D,stroke-dasharray:4 3
    class s0,s1,s2,s5,s6,s7,verify stage
    class s3 focus
    class s4 optional
```

**Stage 2 delivers an evidence plan, not results.** In `experiment_plan.md`, map each claim to existing evidence or a specific gap. Which conditions need comparing? What control, derivation or source is missing? What result would narrow the claim? If reliable counterevidence sends you back from 3, revisit the affected hypothesis at 1, then design a test at 2 that distinguishes the alternatives. If only a control is missing and the plan, budget and authorization already cover it, stay at 3.

- **Literature (1)** is consulted as needed. A check that leaves the question, hypotheses and contribution unchanged returns to the stage that requested it.
- **The brief (4)** can share the plan at 2 or progress at 3. It is not an approval gate; drafting does not depend on it.
- **Figures (2 → 5)** are optional. Decide what each figure should answer at 2. Once evidence is ready, `academic-figure-workflow` delivers editable sources, exports, captions, provenance and QA for the Chinese manuscript.

### Where do I resume after analysis?

Suppose A’s advantage is close to zero on large inputs. That number alone cannot tell you to change hypotheses. **First check whether the result is trustworthy. Then ask: is a control missing, or did a key prediction fail?**

| What you know | Where to go |
| :--- | :--- |
| **Suspect result.** Check sample, version or aggregation. | **Stay at 3.** Withhold the affected inference. Fix code that deviates from the plan. If the code followed an unfair design, repair that design at 2. |
| **Missing control.** The question and hypothesis still stand. | **Back to 2** for that comparison and its criterion. Go straight to 3 if the plan, budget and authorization already cover it. |
| **Failed prediction.** Reliable evidence contradicts the prediction within its scope. | **Back to 1, then 2.** Keep the question; reopen the affected hypothesis and design a test of rival explanations. Execute at 3 when authorized. Non-significance alone is not a refutation. |

**Another round or a stopping point?** Apply the same [after-analysis rule](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#after-analysis) to new evidence. Draft at 5 when the answer has a clear scope, even if it is negative. Pause the branch if evidence is insufficient and no feasible test remains. A derivation or a source check may suffice instead of an experiment. The author may open a separate question at 1; that does not authorize execution.

### Returning an evidence gap from a manuscript

Note the **original claim and where it appears** (draft version, paragraph, figure label or review ID). Then ask: what is missing for this particular sentence?

| Evidence available | Smallest next step |
|---|---|
| A current, valid analysis answers this question | Stay on the paper side. Cite that version and phrase the claim within its scope; do not rerun it. |
| The existing data can answer it, but this comparison has not been made | Give the analyst the question, data version and missing comparison. Request only that analysis, not a new experiment. |
| New observations, a control or changes to formal experiment code are needed | Send the original claim, location, gap and decision criterion to [research project management](../20-project-build/README.en.md#handling-an-evidence-request-from-a-manuscript) or directly to the project's authorized executor. A request is not permission to start. |

**Example: the same sampling rule need not select the same locations.** If the paper only says both groups used the same rule, cite the existing method. If it claims the groups were compared at the same locations, first see whether their recorded locations can be paired. Request new observations only if existing material cannot answer the question and the claim is still needed.

**Return to the claim, not the old page number.** If the sentence moved from P4 to P6, use the claim in context, a figure label or a review ID to establish that P6 is the unique match. If there is no match or two plausible ones, ask the author; do not edit or close the issue. Even at P6, check the returned evidence version, finding and scope. If they establish only “same rule,” keep “same locations” open or propose narrower wording to the author.

### Using research notes to build the manuscript argument

When outlining, drafting or arranging figure reading order, consult the project's authorized research log if available. Handwritten experiment notes need no RQ ID. Read only relevant entries; if there is no log, continue with the supplied evidence without creating one or searching other projects. Build-only and formatting work needs no log.

- Use notes to explain a control choice, a revised interpretation or the meaning of a negative result. Organize the argument by research question rather than diary chronology. Distinguish discovery, recording and execution times.
- Separate ideas, plans, observations and verified findings. Check numbers, performance, significance and causal claims against derivations, data, figures or run records. A diary-only observation stays attributed or pending; it is not independent validation.
- A writing handoff may locate an entry by heading, timestamp, identifying phrase or RQ. The published manuscript cites supporting evidence without automatically exposing private log paths, question IDs or personal remarks.

See the [manuscript diary-use rules](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#using-a-research-diary-in-the-manuscript), the [fillable template](../20-project-build/research-management-pipeline/references/research_log.md), and the [generic teaching examples](../20-project-build/research-management-pipeline/references/research-log-examples-public.md).

Example: “Use `latex-paper-build-skill` to explain this passage's control choice from the existing research log. Distinguish the original idea from verified evidence; do not copy the diary chronology or edit the log.”

## Repeatable goal-clarification loop

Enter as needed at any stage: existing material/decisions → current blockers → smallest next action → return to the requested stage. Start with a light check; clear goals do not require an interview. This adds neither a stage nor a Skill.

`latex-paper-build-skill` owns activation, scope and return routing; `research-logic` handles scientific questions only. The single execution protocol is the [goal-clarification reference](workflow-tools/latex-paper-build-skill/references/goal-clarification.md); its interview rules are not duplicated here.

- Assess work goals, scientific questions, acceptance and action authority separately; negative results and insufficient evidence are permitted research outcomes.
- Reuse located decisions on reentry and reopen affected branches only. Confirm chat proposals conflicting with formal contracts rather than operating under both goals.
- `intake.md` holds the work goal or formal-contract pointer, `research_logic.md` the scientific question, and stage artifacts local decisions; `pipeline_context.md` only navigates.
- Unsaved chat is not guaranteed to survive another session. Missing fields in legacy workspaces do not trigger regeneration or insertion.

Example: “Use `latex-paper-build-skill` at the current figure stage. Clarify only unresolved figure information, reuse confirmed goals and permissions, then return to the figure workflow; do not rebuild the workspace.”

## First principles

1. **Claims precede evidence design.** Existing charts or convenient experiments cannot justify a stronger claim after the fact.
2. **Research execution is outside the paper Skills.** Computational, field, laboratory, qualitative, or other research is performed by project code, domain Skills, or human experts.
3. **Analysis and figure work have separate owners.** `data-analysis` determines whether data, statistics, and uncertainty are defensible; `academic-figure-workflow` turns approved material into figures.
4. **A figure expresses evidence; it is not the evidence itself.** Visual and structural QA cannot promote the scientific claim state.
5. **Review Chinese scientific content before English polishing.** Unless explicitly overridden, approve the science, boundaries, and figure/table intent before translation and venue adaptation.
6. **Simple projects remain simple.** Do not create empty directories, manifests, or ceremonial placeholders when figures, statistics, or HTML reports do not apply.

## Unique responsibilities of the thirteen Skills

The four directories locate Skill packages; they are not four workflow stages. Invocation names, standalone use and generated paper workspaces are unchanged.

| Source group | Skill | Owns | Does not own |
|---|---|---|---|
| `workflow-tools` | [`latex-paper-build-skill`](workflow-tools/latex-paper-build-skill/SKILL.md) | Pipeline orchestration, LaTeX architecture, figure placement, cross-references, and compilation | Reimplementing statistics or figure-generation logic |
| `workflow-tools` | [`paper-project-initializer`](workflow-tools/paper-project-initializer/SKILL.md) | Discover, preview, initialize minimal entries and hand off a selected stage | Research planning, implicit Hook enablement or rebuilding existing workspaces |
| `workflow-tools` | [`interactive-skill-builder`](workflow-tools/interactive-skill-builder/SKILL.md) | Skill creation through interviews, specification confirmation, approval gates, and validation | Producing a final Skill without author confirmation |
| `research-cycle` | [`research-logic`](research-cycle/research-logic-skill/SKILL.md) | Question ideation, logic challenge and conditional method integration | Automatic winners, implementation or hypothesis validation |
| `research-cycle` | [`literature-review`](research-cycle/literature-review/SKILL.md) | Discovery, screening, source appraisal and thematic synthesis | Treat limited search, DOI registration or review completion as scientific approval |
| `research-cycle` | [`literature-triage-matrix`](research-cycle/literature-triage-matrix/SKILL.md) | Compare a known set with source levels and unresolved checks | Certify coverage or equate relevance with quality |
| `research-cycle` | [`experiment-design`](research-cycle/experiment-design-skill/SKILL.md) | Research questions, evidence gaps, controls, ablations, metrics, and claim boundaries | Experiment execution, runners, or execution authority |
| `research-cycle` | [`data-analysis`](research-cycle/data-analysis/SKILL.md) | Data integrity, statistical tests, effect sizes, intervals, uncertainty, and reviewable interpretation | Presenting missing or unreliable data as a confident conclusion |
| `figures-and-reports` | [`research-html-report`](figures-and-reports/research-html-report/SKILL.md) | Standalone HTML briefs, evidence and risk displays, and scoped revisions | Replacing research design or manufacturing evidence |
| `figures-and-reports` | [`academic-figure-workflow`](figures-and-reports/academic-figure-workflow/SKILL.md) | Figure arguments, editable sources, style, exports, captions, evidence trace, and rendered QA | Inventing data, mechanisms, modules, or scientific support |
| `manuscript-review` | [`paper-audit`](manuscript-review/paper-audit/SKILL.md) | Completed-manuscript mock review and revision re-review, one evidence-anchored report | Automatic edits, research execution, author approval or real editorial decisions |
| `manuscript-review` | [`paper-polishing-skill`](manuscript-review/paper-polishing-skill/SKILL.md) | Chinese or English passage edits, authorized structural revision and journal English for approved manuscripts | Inventing data, citations, or stronger claims |
| `manuscript-review` | [`prl-manuscript-polisher`](manuscript-review/prl-manuscript-polisher/SKILL.md) | PRL compression, adaptation, and evidence calibration for a technically complete physics manuscript | Hiding weak evidence with stronger prose |

`latex-paper-build-skill` is the paper-pipeline orchestrator but does not own the other Skills' specialist capabilities. `interactive-skill-builder` is a peer utility, not a mandatory paper-lifecycle stage.

<a id="stage-guide"></a>

## Stages 0–7

| Stage | Enter when | Owner | Core artifact | Exit condition |
|---|---|---|---|---|
| 0 Intake and inventory | Initialization or attaching an existing paper | Initializer → LaTeX Pipeline | Intake/context or existing equivalents; config when needed | Goal source, permission, gaps and next stage are visible |
| 1 Logic and optional literature | Question, contribution, context or combination is unclear | logic / review / matrix | `research_logic.md`, requested literature artifacts | Question, source limits, candidates and unresolved decisions are explicit |
| 2 Experiment and evidence design | The claim is known but the evidence plan is weak | `experiment-design` | `experiment_plan.md`, optional Figure Evidence Plan | Every claim maps to evidence or an explicit TODO |
| 3 Research execution and analysis | Results must be produced or reviewed | Project/domain executor + `data-analysis` | Raw results, analysis code, statistics, and interpretation | Sources, units, transforms, uncertainty, and boundaries are reviewable |
| 4 Research brief | A plan or finding needs sharing or printing | `research-html-report` | Standalone HTML report | Claim, evidence and limits are clear. Check typesetting in requested outputs. |
| 5 Figures and Chinese manuscript | Formal figures or manuscript structure are needed | Figure Skill + LaTeX Pipeline | Figure packets, `caption.md`, Chinese LaTeX manuscript | Paths, captions, prose interpretation, and build relationships resolve |
| 6 Mock pre-review and author gate | The complete manuscript and applicable figures exist | paper-audit → Author/domain expert | Applicable review, author decision and unresolved items | Version, coverage and findings are traceable; scientific approval remains human-owned |
| 7 English polishing and submission checks | Scientific content is author-approved | Polishing / PRL Skill | English manuscript and build/submission report | PDF, citations, figures, anonymity, and venue checks pass or expose gaps |

Completing a stage means only that its contract is satisfied. Work completion, data trustworthiness, figure quality, manuscript compilation, claim support, and publication authorization remain independent judgments.

## HTML reports and local revisions

`research-html-report` can independently present research plans, derivations or existing results. Oral briefings give each screen one question and visual focus; flow diagrams appear when they help explain a process. Comparisons identify common conditions, differences, scales and units, distinguishing teaching examples, theoretical calculations, observations and unchecked proposals. Null results remain reportable, and missing values are not borrowed from examples.

One negative finding may stand alone without contribution or status cards. Readers should see typeset math offline and in any requested print output. Use the [standalone example](figures-and-reports/research-html-report/SKILL.md#standalone-example) to check fractions, indices, matrices and conditions.

For a named passage or figure, preserve the rest of the report, navigation and existing notes. Explain the reach of shared style or script changes before proceeding. Claims that interaction still works require applicable navigation, save, reload, summary and export checks, rather than markup inspection alone. See the [Skill's output requirements](figures-and-reports/research-html-report/SKILL.md#output-requirements) for execution boundaries.

Example: “Revise only this comparison figure, showing comparable conditions and evidence sources. Preserve other passages and notes, and check affected interactions in an isolated copy.”

## Whole-manuscript mock review and revision re-review

[paper-audit](manuscript-review/paper-audit/SKILL.md) works independently of the Pipeline, config or sibling Skills. Abstract-only input allows limited feedback, not completed whole-paper pre-review. It defaults to one read-only chat report; saving needs authorization. It does not edit manuscripts, add experiments or submit papers.

```text
Complete draft → Understand argument → Mock review → Counter-review → One report → Author decision
Revision + identifiable old report → Verify closure and impact → Re-review report → Author decision
```

The report distinguishes validity, contribution, expression and consistency. There are no concern quotas, predetermined positive results or narrative substitutes for evidence. An author's "fixed" is not closure evidence; inspect the revised draft and retain unknown history. A mock recommendation is not an editorial decision.

For mathematical or computational claims, [technical consistency](manuscript-review/paper-audit/references/technical-consistency.md) traces object identity, parameter ownership, first-use definitions, and agreement across prose, equations and algorithms. When figures carry methods or evidence, [figure review](manuscript-review/paper-audit/references/figure-review.md) checks correspondence in both directions and readability at the placed size in the final PDF. Supplied language versions are compared for scientific meaning. Findings identify locations, the reader's question, impact, the smallest remedy and observable closure conditions; the Skill remains the execution contract.

`paper-polishing-skill` and `prl-manuscript-polisher` work independently within their respective scopes. Local edits, translation drafts and explicitly pending-review versions need no whole-paper review. PRL language-only mode still requires sound structure and evidence.

Stage 6 returns the report to the author. Before final whole-manuscript delivery, the Stage 7 shortcut and both polishers check the review version, coverage, open issues and author disposition. If `paper-audit` is missing, reuse a verifiable equivalent human review or leave review pending. After polishing, check semantic impact and reopen affected methods, data, evidence, formulas, figure meaning, scope or claim strength. Permission to continue is not review clearance.

Chinese drafting and Chinese or English polishing share [academic expression](manuscript-review/paper-polishing-skill/references/academic-expression.md) and [claim safety](manuscript-review/paper-polishing-skill/references/claim-safety.md). Locate a possible misreading of the object, comparison or inference and make the smallest useful edit. Keep the author's judgment, terms, values, negation and uncertainty. Compilation leaves prose untouched. Translation preserves the argument order. Review handoffs distinguish confirmed problems, risks to verify and optional suggestions; optional experiments stay in the report or author notes. Passage polishing proposes wording in chat by default; file output follows the actual authorization, and author-locked wording stays verbatim.

The generator adds navigation only, never reviews or empty reports. When saving is authorized and no location exists, use `06_review_gate/paper_audit_report.md`; reuse legacy workspaces and reports without a new ledger. Copying the standalone package neither globally installs it nor verifies host auto-discovery.

## Optional literature lane and scientific checks

- Unknown context enters `literature-review`; a known paper set enters `literature-triage-matrix`.
- `research-logic` supports ideation, integration and logic challenge. Integration depth is not a contribution-quality ladder. If a literature check leaves the question, hypotheses and contribution boundary unchanged, return its findings to the requesting stage without reopening ideation.
- Brainstorming's assumptions, alternatives, counterevidence and decisions inform logic. Critical Thinking informs source appraisal, evidence design and actual data analysis; no duplicate Skill is added.
- DOI registration, statement support, search coverage, independent study count and author approval are separate. Abstracts/AI summaries are not full-text assessment; repeated agent passes are not independent dual review.
- Retain negative evidence, overlapping samples, versions, unavailable reports and unassessed claims. Simple methods remain valid; theory and qualitative work do not require training, seeds, statistics or figures.

Use `00_research_logic/literature/` only when activated:

| Artifact | Purpose | Create when |
|---|---|---|
| `literature_matrix.md` | Known-set comparison with requested columns | Matrix requested |
| `review_protocol.md` | Queries, screening, report/study links, appraisal, revisions and gaps | Traceable review needed |
| `literature_review.md` | Question/theme-based synthesis | Narrative requested |

Do not create three placeholders or a hidden `.research/` system. Standalone use can be inline or reuse an owner-selected location. Preserve the manuscript's active `.bib` and keys; source passages and review records are not another bibliography.

The record tool does not search databases and defaults to stdout; explicit file outputs refuse overwrite. Unknown years are pending; duplicate/version data are retained. DOI checks are optional metadata/registration checks, not claim validation. No automatic dependencies, manuscript uploads or deletion of unresolved references. Commands: [literature-review](research-cycle/literature-review/SKILL.md).

## Optional figure-evidence lane

Choose a sentence, table, plot or diagram by the [reader's task](figures-and-reports/academic-figure-workflow/references/figure-method-selection.md). Apply the [rendered checks](figures-and-reports/academic-figure-workflow/references/rendered-figure-qa.md#reader-checks) as needed. Is the main comparison apparent in a three-second thumbnail glance? Do relationships survive without long explanations? Are the operations faithful? What does each color contribute, and can readers still distinguish groups in grayscale? Does the delivered layout preserve the math? Separate structural checks, observed renderings and human feedback.

Experiment design plans what a figure must answer; it does not draw the figure. The minimum handoff to `academic-figure-workflow` includes:

- figure ID and target manuscript section;
- primary claim anchor;
- source data, code, equations, text, or user-approved facts;
- evidence readiness: `unavailable / unreviewed / verified_for_figure`;
- statistics readiness: `not_applicable / unreviewed / verified_for_figure`;
- the non-redundant role of each panel;
- target venue, final physical size, editable source, and export formats;
- unresolved scientific decisions.

The output packet contains editable sources, SVG/PDF/PNG or other exports, `caption.md`, placement recommendation, evidence trace, related claim anchors, rendered/structural QA, and unresolved issues. Insufficient evidence permits only a specification, storyboard, or explicitly marked draft.

The generated paper pipeline has one figure root:

```text
05_manuscript_zh/figures/
├── style/                 # create only when a shared visual system is needed
└── figNN_<slug>/          # create only when this figure exists
    ├── source/
    ├── exports/
    ├── caption.md
    └── manifest
```

In the Pipeline, do not create a second root-level `figures/` or copy figure packets into `04_reports/` or `07_polished_submission/`. Standalone `academic-figure-workflow` accepts a user-selected figure root without a paper workspace. Choose drawing, export and inspection tools by deliverable. If a required tool is missing, offer a figure plan and leave unexported or unchecked outputs unverified.

## Minimal initialization

Use [paper-project-initializer](workflow-tools/paper-project-initializer/SKILL.md) for starting, onboarding checks or same-plan recovery. Default: two entries (`00_research_logic/intake.md`, `pipeline_context.md`), no config or empty stages. Existing rules/goals are referenced, not overwritten. Agent/memory baseline and persistent Hooks are separately disclosed and approved; entry creation grants no research authority. Return to the selected stage; ordinary editing remains in its current stage.

Standalone `inspect` can check an existing directory read-only. Both `preview` and `apply` read `scripts/create_paper_pipeline.py` and `references/goal-clarification.md` from the adjacent `latex-paper-build-skill`. Stop after inspection if either is missing. Writing also requires a reviewed preview and explicit authority. Invoke `project-agent-generator-skill` only for separately requested Agent setup.

## Explicit full workspace

```text
paper_pipeline/
├── paper_config.json
├── 00_research_logic/     # literature/ appears only when that lane is used
├── 01_experiment_design/
├── 02_training_code/      # use only when training or analysis code exists
├── 03_results/
├── 04_reports/            # optional
├── 05_manuscript_zh/
│   ├── main.tex
│   ├── preamble.tex
│   ├── frontmatter.tex
│   ├── sections/
│   ├── figures/           # create when figures exist
│   └── references/
├── 06_review_gate/
├── 07_polished_submission/
└── pipeline_context.md
```

Directory numbers are compatibility contracts and are not renumbered for the figure lane. `02_training_code/` is also a compatibility location; it does not require every research project to train a model.

## Choose the entry by current state

| Current state | Entry |
|---|---|
| Only a research idea exists | Stage 1: question ideation |
| Research context is unclear | literature-review; return to the requesting stage if its judgment is unchanged |
| Known papers need comparison | literature-triage-matrix |
| The claim is clear but the evidence plan is missing | Stage 2 |
| Results exist but data, statistics, or uncertainty are unreviewed | Stage 3 |
| A round is analyzed; the author wants more evidence or a new direction | Revisit the question at the Stage 3 exit; no project rebuild or HTML prerequisite |
| A shareable research brief is needed | Stage 4 |
| A figure, caption, style lock, or figure QA is needed | Optional figure lane, then return to Stage 5 |
| A `.tex` manuscript needs restructuring or configuration | Stage 5 |
| A Chinese or English passage needs a local edit | `paper-polishing-skill` in the original language. Keep final translation separate. |
| A complete manuscript needs mock review, or revisions need re-review | paper-audit standalone, or return to the Stage 6 author gate |
| Chinese scientific content awaits an author decision | Stage 6 |
| Content is approved and needs English or PRL adaptation | Check applicable pre-review before Stage 7; unchecked versions remain pending-review drafts |

Small edits do not restart from Stage 0. Missing evidence, an unapproved decision, or a failed gate returns the workflow to the earliest affected stage rather than being hidden by polishing.

## Usage and verification

For a substantial draft, follow the [whole-paper argument check](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#whole-paper-argument-check) and compare [author voice](manuscript-review/paper-polishing-skill/references/academic-expression.md#voice-comparison) only with designated samples. For [complex figures](figures-and-reports/academic-figure-workflow/references/figure-method-selection.md#complex-comparisons), trace one observation into the delivered artwork. The [24 review cases](workflow-tools/latex-paper-build-skill/tests/communication-cases.md) separate semantic judgment from automated regression tests.

Create a complete eight-stage pipeline only when explicitly requested, from the repository root:

```powershell
python -X utf8 -B ".\10-paper-build\workflow-tools\latex-paper-build-skill\scripts\create_paper_pipeline.py" `
  --project "D:\path\to\paper_pipeline" `
  --title "Paper Title"
```

When attaching an existing LaTeX manuscript, add `--latex-source`, `--bib`, and `--copy-figures` as needed. The generator creates scaffolding and routes only; agents invoke the two literature Skills on demand, not automatic searches or source appraisal. It does not run experiments, generate scientific conclusions, or approve a submission. DOI registration, metadata matching, content support, retraction screening and scientific quality are recorded independently; unchecked axes remain unassessed.

Run from the repository root in PowerShell. The paper initializer requires Python 3.11 or newer. Skill Creator validation also needs PyYAML. Set `$pythonExe` to the full interpreter path if `python` points elsewhere.
The two suites cover writing and formula examples and changes to diagram operations. Some export tests skip without Matplotlib or the PPT backend. Report skipped cases separately and inspect the actual rendering.

```powershell
$pythonExe = 'python'
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$validator = Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py'
if (-not (Test-Path -LiteralPath $validator -PathType Leaf)) { throw "Missing validator: $validator" }
$paperGroups = 'workflow-tools', 'research-cycle', 'figures-and-reports', 'manuscript-review'
$entries = @(foreach ($group in $paperGroups) {
    Get-ChildItem -Path ".\10-paper-build\$group\*\SKILL.md" -File -ErrorAction Stop
})
if ($entries.Count -ne 13) { throw "Expected 13 paper Skills, found $($entries.Count)" }
foreach ($entry in $entries) {
    & $pythonExe -X utf8 -B $validator $entry.DirectoryName
    if ($LASTEXITCODE -ne 0) { throw "Validation failed: $entry" }
}
$suites = @(
    '.\10-paper-build\workflow-tools\latex-paper-build-skill\tests'
    '.\10-paper-build\figures-and-reports\academic-figure-workflow\tests'
)
foreach ($suite in $suites) {
    & $pythonExe -X utf8 -B -m unittest discover -s $suite -p 'test_*.py'
    if ($LASTEXITCODE -ne 0) { throw "Tests failed: $suite" }
}
```

## Migration, provenance, and license

[AIScientists-Dev's Academic Humanizer](https://github.com/AIScientists-Dev/academic-humanizer) (MIT) informed checks of author voice and evidence. The [CNS Paper Figure Gallery maintained by daydayup-xq](https://daydayup-xq.github.io/cns-paper-figure-gallery/) (MIT code, separate image rights) provided examples of hierarchy, layout and color roles from Nature, Science and Cell. No external Skill or artwork is bundled. See the [source notes](THIRD_PARTY_NOTICES.md#academic-expression-and-figure-exemplars).

On 2026-11-24 the 13 Skill packages moved one level down into the four groups listed above. Update any hard-coded external source paths using the index; existing paper workspaces need no migration. Initializer previews bind tool paths: inspect any partially completed work, generate a new preview, and check its authority rather than replaying a pre-move plan.

On 2026-09-24, this directory imported eight Skills from the `main` snapshot of the retired `jiaqi-Sun2020/S_paper_skills` repository (source commit `dcd573b1768e48e794975100f8548dc0f1bcb50e`). Together with the existing `academic-figure-workflow`, they formed nine peer Skills. The old `data-analsys-skill/` path was normalized to `data-analysis/`; the wrapper, `util_skills/` layer, and shortcut were retired. The source repository's MIT notice is retained in [`S_PAPER_SKILLS_LICENSE`](S_PAPER_SKILLS_LICENSE).

The figure workflow draws on argument-driven multi-panel design, semantic colour, and submission QA ideas from [`nature-figure`](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-figure), and the data-first visualization-advisor approach from [`scipilot-figure-skill`](https://github.com/Haojae/scipilot-figure-skill). Its optional Apple-inspired academic-figure reference applies only after an explicit user selection; it independently adapts two pinned MIT sources, uses no Apple assets, and does not change the existing Style Manifest, scientific protections, or QA gates. The included CC0 PLOS article *Ten Simple Rules for Better Figures* is general design reading, not a venue requirement or scientific evidence. Specific publication-guideline sources are recorded in [`publisher-visual-source-map.md`](figures-and-reports/academic-figure-workflow/references/publisher-visual-source-map.md). These acknowledgements do not imply endorsement; third-party material remains subject to its original licenses and notices.

Fixed upstream commits, adaptation scope, and MIT, Apache-2.0 and CC0 notices for literature, scientific reasoning, mock review and the figure workflow are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The category now has 13 Skills; the historical eight imports plus the figure Skill remain the original nine-source history.
