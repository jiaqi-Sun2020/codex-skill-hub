# Codex Skill Hub

[中文](README.md) | [English](README.en.md)

`codex-skill-hub` is the central source and navigation repository for reusable Codex Skills. It keeps project governance, paper delivery, cross-project utilities (including logic-chain teaching), and visual computing separate so every capability has one canonical source while users retain one concise place to find the correct workflow.

The repository directly maintains 39 active Skills: thirteen under `10-paper-build`, six under `20-project-build`, ten under `50-core-utils`, and ten under `60-visual-computing`. Version-registry infrastructure, external shortcuts, staging, and archives are not counted as active Skills.

The [paper index](10-paper-build/README.en.md) groups its entries by purpose: workflow tools, research and evidence, figures and reports, and manuscript review. Grouping changes neither invocation names nor paper stages.

> Reusable instructions, scripts, tests, templates, and documentation may be public. Manuscripts, experimental data, learning profiles, conversation records, credentials, tokens, and machine-private state are not public repository content.

## Overall framework

```text
Initial onboarding and ongoing governance → 20-project-build
Research results to paper delivery         → 10-paper-build
Cross-project maintenance and quality      → 50-core-utils
Web animation and 3D optical diagrams      → 60-visual-computing
Learning and logic-chain teaching          → 50-core-utils/logic-chain-tutor
External and compatibility entry points    → 30-papertrace / 40-skill-registry
Unreviewed and historical material         → 98-inbox / 99-archive
```

**Choose by what you need to deliver.** To decide whether to trust an experimental result or add a control, use [20: research project management](20-project-build/README.en.md#handling-an-evidence-request-from-a-manuscript). To decide what the manuscript can say on the available evidence, use [10: writing and paper delivery](10-paper-build/README.en.md#returning-an-evidence-gap-from-a-manuscript). Either works on its own. If writing exposes a gap, send the **original claim, its location and the missing evidence** to the research team. Match the finding to the same claim in the current draft; changing workflows is not a reason to repeat an analysis.

**From research notes to a manuscript.** On an explicit request, `research-management-pipeline` reuses the project's existing log or creates one manually editable `.agents/research_log.md`: routine notes need no ID, while tracked questions retain stable RQ IDs. The [log template and examples entry](20-project-build/README.en.md#handling-an-evidence-request-from-a-manuscript) explains the workflow. `latex-paper-build-skill` may use relevant notes to organize rationale, comparisons and figure reading order; scientific claims still require source evidence. A log is neither Agent instructions, authorization nor proof of execution. Build-only and formatting work needs no log.

The three documentation layers have distinct responsibilities:

1. This README explains the repository-wide framework, categories, and entry selection.
2. Numbered-category READMEs explain the components, workflows, boundaries, and verification for their category.
3. Each Skill's `SKILL.md` is its formal execution contract; READMEs do not duplicate the complete rules.

## Category navigation

| Category | Nature | Purpose | Details |
|---|---|---|---|
| `10-paper-build` | Active source | Move from research logic, evidence design, and analysis to figures, Chinese review drafts, review, and submission | [Paper-build framework](10-paper-build/README.en.md) |
| `20-project-build` | Active source | Initial onboarding, governance contracts, repeated research management, protocol audits, and submission audits | [Project-build framework](20-project-build/README.en.md) |
| `30-papertrace` | External navigation | Point to reader, teaching, and briefing Skills owned by PaperTrace | [PaperTrace entry](30-papertrace/README.en.md) |
| `40-skill-registry` | Compatibility navigation | Point to the repository's one canonical Skill Registry source | [Registry entry](40-skill-registry/README.en.md) |
| `50-core-utils` | Active source and infrastructure | Project-information maintenance, Skill discovery and review, handoff, Skill audits, training architecture, logic-chain teaching, and version governance | [Core utilities](50-core-utils/README.en.md) |
| `60-visual-computing` | Active source | Real-time web graphics, GSAP animation, performance checks and Blender optical diagrams | [Visual computing](60-visual-computing/README.en.md) |
| `98-inbox` | Unreviewed staging | Hold patches, plans, and candidate documents that have not been approved | [Staging rules](98-inbox/README.en.md) |
| `99-archive` | Historical archive | Hold historical material excluded from current discovery and execution | [Archive rules](99-archive/README.en.md) |

`.agents/` stores project Agent context and durable knowledge; `.codex/` stores project-local startup loading. Neither replaces the human overview or creates another root `AGENTS.md`.

## 39 active Skills

| Category | Skill | One-line responsibility |
|---|---|---|
| Paper build | `paper-project-initializer` | Preview and initialize minimal paper entries under scoped permission |
| Paper build | `literature-review` | Discover, screen, appraise and synthesize literature with coverage and evidence limits |
| Paper build | `literature-triage-matrix` | Compare a known source set in a traceable literature matrix |
| Paper build | `research-logic` | Form questions, challenge reasoning, and analyze method integration when applicable |
| Paper build | `experiment-design` | Derive evidence gaps, controls, ablations, and claim boundaries from a claim |
| Paper build | `data-analysis` | Check data integrity and produce statistics, intervals, and reviewable interpretation |
| Paper build | `research-html-report` | Present standalone HTML reports with evidence boundaries and support scoped local revisions |
| Paper build | `academic-figure-workflow` | Produce editable, traceable academic figures with rendered QA |
| Paper build | `latex-paper-build-skill` | Orchestrate LaTeX paper delivery, consulting research notes as needed while checking claim evidence |
| Paper build | `paper-audit` | Independently mock-review completed manuscripts and revisions, returning one grounded report |
| Paper build | `paper-polishing-skill` | Translate, restructure, and polish approved content for a target venue |
| Paper build | `prl-manuscript-polisher` | Adapt, compress, and evidence-calibrate a technically complete manuscript for PRL |
| Paper build | `interactive-skill-builder` | Create or update Skills through interviews, specifications, and approval gates |
| Project build | `project-agent-generator-skill` | Create missing `.agents` scaffolding and startup loading once |
| Project build | `research-project-pipeline` | Orchestrate project discovery, onboarding, verification, and handoff once |
| Project build | `research-workspace-governance` | Manage research contracts, state, evidence, migration, and traceability |
| Project build | `research-management-pipeline` | Summarize state, route the smallest next action and maintain research notes or question logs on request |
| Project build | `experiment-protocol-audit` | Read-only audit explicit Profiles, Protocols, manifests, and runtime evidence |
| Project build | `project-submission-audit` | Read-only audit the actual change surface before submission or delivery |
| Core utility | `neat-freak` | Repeatedly reconcile README, Agent documents, and durable project knowledge |
| Core utility | `handoff` | Produce a compact, evidence-linked continuation handoff |
| Core utility | `agent-team` | Delegate investigation, challenge and verification to real subagents for one evidence-linked report |
| Core utility | `skill-audit-refactor` | Audit, simplify, split, or refactor an existing Skill |
| Core utility | `training-code-architecture` | Turn training scripts into reusable, configuration-driven architecture |
| Core utility | `find-skills` | Find candidate Skills from local, curated, and public sources; inspect them before helping install with user approval |
| Core utility | `logic-chain-tutor` | Bridge the specified gap through full derivations, beginner walkthroughs or guided practice |
| Core utility | `design-taste-frontend` | Taste v2: art direction, layout, imagery, motion, and visual checks for public-facing pages |
| Core utility | `archify` | Turn descriptions or repository evidence into interactive standalone HTML diagrams and on-demand one-page explainers |
| Core utility | `humanizer` | Reduce formulaic prose while preserving meaning and facts, with edits limited to authorized text |
| Scientific 3D illustration | `blender-optics` | Build, check and render editable optical schematics in Blender |
| Real-time visual computing | `celestial-body-formation-skill` | Build, improve, or audit real-time celestial visuals on the web |
| Real-time visual computing | `gsap-core` | Use the GSAP core tween, easing, stagger, and responsive-animation APIs |
| Real-time visual computing | `gsap-timeline` | Sequence multi-step animation and playback with GSAP timelines |
| Real-time visual computing | `gsap-scrolltrigger` | Build scroll-triggered, pinned, and scrub-driven animation |
| Real-time visual computing | `gsap-plugins` | Register and use GSAP interaction, SVG, text, and easing plugins |
| Real-time visual computing | `gsap-utils` | Use `gsap.utils` for value mapping, randomness, snapping, and collections |
| Real-time visual computing | `gsap-react` | Use GSAP safely in React or Next.js with scope and cleanup |
| Real-time visual computing | `gsap-performance` | Optimize GSAP layout, paint, and batching costs |
| Real-time visual computing | `gsap-frameworks` | Handle GSAP lifecycle and cleanup in Vue, Svelte, and other non-React frameworks |

## Where should I start?

| Current goal | Entry point |
|---|---|
| Initialize or check a paper-project entry | Use [paper-project-initializer](10-paper-build/workflow-tools/paper-project-initializer/SKILL.md); Agent/memory/Hook need scoped approval |
| New research project or a legacy project not yet onboarded | Start with the one-time onboarding flow in [20-project-build](20-project-build/README.en.md) |
| Contracts, evidence, or state changed in an onboarded project | Use the repeated research-management flow in the project-build framework |
| Discover research context or compare known papers | Use the literature-review or matrix entry in [10-paper-build](10-paper-build/README.en.md) |
| Turn existing research into a paper | Enter [10-paper-build](10-paper-build/README.en.md) at the earliest missing stage |
| Update README, `.agents`, or durable knowledge in an initialized project | Use the repeated maintenance tools in [50-core-utils](50-core-utils/README.en.md) |
| A completed manuscript needs mock peer review or revision re-review | Use [paper-audit](10-paper-build/manuscript-review/paper-audit/SKILL.md); read-only report by default, no automatic edits |
| Audit a Skill or reorganize training code | Choose the corresponding core utility |
| Have multiple agents investigate and cross-check one question | Use [agent-team](50-core-utils/agent-team/SKILL.md) in a session that allows delegation; read-only by default |
| Find, verify, or compare an external Skill | Use `find-skills` in [50-core-utils](50-core-utils/README.en.md); candidate installation still needs explicit authorization |
| Design or improve a landing page, portfolio, brand site, or product showcase | Use [Taste Skill](50-core-utils/taste-skill/SKILL.md); dashboards and app screens are outside its default scope |
| Explain a system, workflow, relationship, or code architecture interactively, or request a one-page explainer | Use [Archify](50-core-utils/archify/SKILL.md); the central snapshot grants neither global installation nor execution authority |
| Remove redundant, inflated or formulaic prose | Use [Humanizer](50-core-utils/humanizer/SKILL.md); file edits need authorization and do not replace scientific review |
| Turn an apparatus sketch or parts list into an editable 3D optical diagram | Use [blender-optics](60-visual-computing/blender-optics/SKILL.md), not for physical simulation |
| Build real-time web graphics, or use GSAP for interaction, scroll, or framework animation | Use the graphics and animation entry in [60-visual-computing](60-visual-computing/README.en.md) |
| Prepare a submission, delivery, or session transfer | Use submission audit and handoff separately; neither grants automatic commit authority |
| Learn an unfamiliar concept, formula, or paper method | Use [logic-chain-tutor](50-core-utils/logic-chain-tutor/SKILL.md) in core utilities |

## Showcase: Blender Optics

| Synthetic beam path · Optical Bench | Component atlas · Scientific Light |
|---|---|
| ![Multi-branch optical schematic on a dark bench](60-visual-computing/blender-optics/examples/sample-01/optics/bench.png) | ![3D optical component atlas on a light background](60-visual-computing/blender-optics/examples/sample-01/atlas/light.png) |

[Sample 1: four full-size renders, two editable Blender files and verification steps](60-visual-computing/blender-optics/examples/sample-01/index.md). Both files use native Blender models. The atlas shows the identification rings on five component types; the synthetic setup shows where they sit and how they connect. Colors identify components, not measured optical properties or simulation results.

## Quick start

```powershell
git clone https://github.com/jiaqi-Sun2020/codex-skill-hub.git
Set-Location .\codex-skill-hub
```

Ask Codex to read the target directory's `SKILL.md`, or install the complete Skill directory. Do not copy only `SKILL.md`: `scripts/`, `references/`, `assets/`, and `templates/` may also be part of the execution contract.

Run the minimum repository checks from the repository root:

```powershell
git diff --check
python -X utf8 -B ".\50-core-utils\neat-freak\scripts\manage_project_knowledge.py" "." audit
```

See each category README for category commands and tests. The corresponding `SKILL.md` remains authoritative for execution semantics.

## External projects, provenance, and license

Project-owned PaperTrace Skills are maintained in their [separate repository](https://github.com/jiaqi-Sun2020/PaperTrace/tree/main/skills). This repository provides navigation only and does not copy their current source. The one canonical Skill Registry source is [`50-core-utils/skill-registry/`](50-core-utils/skill-registry/README.md).

Each category README records the migration sources, open-source influences, and licenses directly relevant to that category. New influences must record the author or maintainer, project link, scope of influence, and license rather than leaving provenance only in commit history.

Content created by `jiaqi-Sun2020` or otherwise eligible for relicensing is provided under the [MIT License](LICENSE). Third-party and derivative portions remain subject to their original licenses, copyright notices, and notice obligations; the root MIT License does not override those requirements.
