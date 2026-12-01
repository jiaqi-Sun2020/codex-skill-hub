---
type: project
---

# Skill hub governance

## Durable decisions

- `My_skills` is the canonical local source and navigation hub for reusable Codex Skills. Its public repository is `jiaqi-Sun2020/codex-skill-hub`.
- `README.md` and `README.en.md` are concise bilingual repository-wide entrypoints. They explain the eight numbered categories, index all thirty-seven active Skills whose canonical source is stored here, and route readers to category documentation.
- Every numbered category has a bilingual README pair. `10-paper-build` owns the paper lifecycle and optional figure-evidence map; `20-project-build` owns one-time onboarding and repeated-management architecture; `30-papertrace` and `40-skill-registry` are navigation or compatibility boundaries; `50-core-utils` owns reusable maintenance utilities, logic-chain teaching, public-page art direction, prose editing, and Registry infrastructure; `60-visual-computing` owns reusable real-time web visual-computing sources; `98-inbox` and `99-archive` define staging and archive safety.
- Category READMEs are human-facing maps. Each Skill's `SKILL.md` remains its formal execution contract. README acknowledgements identify confirmed open-source influences with author or maintainer, project link, scope of influence, and license when known. Do not infer unrecorded provenance.
- Original or otherwise relicensable hub content is MIT licensed. Third-party license, copyright, and notice obligations remain in force.
- The hub directly maintains thirteen paper-build Skills under `10-paper-build/`, six project-build Skills under `20-project-build/`, nine reusable core Skills under `50-core-utils/`, and nine visual-computing Skills under `60-visual-computing/`.
- The thirteen paper-build Skills are `academic-figure-workflow`, `research-logic`, `experiment-design`, `data-analysis`, `research-html-report`, `latex-paper-build-skill`, `paper-audit`, `paper-polishing-skill`, `prl-manuscript-polisher`, `interactive-skill-builder`, `literature-review`, `literature-triage-matrix`, and `paper-project-initializer`.
- On 2026-09-24, eight paper-build Skills were imported as a source snapshot from `S_paper_skills` commit `dcd573b1768e48e794975100f8548dc0f1bcb50e`. The old directory typo `data-analsys-skill/` is normalized to `data-analysis/`; the old wrapper and `util_skills/` layer are not retained. The old repository's full refs are preserved in an external verified bundle with SHA-256 `261B5C3496DABC7BBE3087F40B626C0499606827672E3458599E619B7BE0C521` before retirement.
- The imported paper-build Skills are direct hub source, not immutable Skill Registry releases and not components of the six-Skill `20-project-build/` architecture.
- `experiment-design` owns research questions, hypotheses, evidence gaps, datasets, baselines, ablations, metrics, controls, and claim boundaries. It does not implement experiment execution, runners, adapters, or runtime gates and grants no execution or publication authority.
- `S_PAPER_SKILLS_LICENSE` preserves the imported source repository's MIT notice. The root MIT license does not override retained third-party obligations.
- `project-agent-generator-skill`, `research-project-pipeline`, and `research-workspace-governance` moved to `20-project-build/` on 2026-09-16; their former `50-core-utils/` paths are retired.
- `experiment-protocol-audit` validates explicit project-contained normalized protocol and evidence contracts and emits evidence-bound records. It never runs project commands or adapters, chooses a method, or establishes a scientific claim.
- `project-submission-audit` is an independent read-only gate over an exact change surface. It reports `PASS`, `BLOCKED`, or `INCOMPLETE` and never commits, pushes, publishes, or establishes scientific validity.
- `research-management-pipeline` routes post-onboarding contracts, evidence, independent states, gates and amendment impact; no research execution, Agent creation, method choice or authority. Reuse current admissible analysis with matching evidence/question/method/scope. Return manuscript gaps to the unique current claim before closure. Requested diary/RQ appends reuse one editable log (default `.agents/research_log.md`); reject ambiguous, stale or linked targets and preserve notes. Logs are data outside loaders, not approvals or execution proof; paper claims require source evidence.
- `handoff` writes a compact evidence-linked continuation note outside the project by default. It neither establishes completion nor expands mutation authority.
- `50-core-utils/skill-registry` is integrated version-governance infrastructure, not a separate repository or active Skill. Its `reader-learner` `1.0.0` release remains immutable historical material; PaperTrace owns its current project-specific fork.
- Project-owned Skills remain in their canonical projects and are linked from the hub. Do not copy them into this repository merely for publication.
- Former utility duplicates under `S_paper_skills/util_skills/` remain retired in favor of their canonical hub sources.
- Generator and Onboarding Pipeline are one-time onboarding components. Generator creates missing Agent scaffolding; forced refresh is break-glass recovery. Its restricted bootstrap-only path creates only missing managed startup files around one safe existing Agent bundle and requires a current hash-bound preview. Current project rules and an accepted task guide integration; absent precedent is explicit, conflicts need an owner decision. Integration means the intended consumer can use the result, without granting execution authority.
- `neat-freak` owns routine post-onboarding project-information maintenance. It uses a hash-bound `plan` / `apply` flow and may repair only existing marked Bootstrap wiring with explicit authorization; it does not regenerate a framework.
- `research-workspace-governance` owns domain-neutral asset roles, locations, SCI/STAT/ENG/GOV contracts, state axes, provenance, evidence, amendments, invalidation, migration, retention, deletion boundaries, project contracts, relocation maps, and derived traceability. It validates metadata and review boundaries without performing domain science.
- Engineering repair remains a contract lane rather than a seventh project-build Skill. Governance owns additive repair, execution-plan, execution-receipt, and GitHub Actions evidence schemas; Management routes one next action; project code or an authorized operator implements; Submission Audit independently checks live Git/CI facts. Repair state and scientific-run authorization are separate and never promote one another.
- Atomic create-new writers use short identity-bound random siblings, same-filesystem no-clobber publication, and exact ownership checks for cleanup and rollback. Windows path budgets, stale/current/legacy transactions, links, and external replacement races fail closed; long-path configuration is never the sole mitigation. Tokens use Windows st_birthtime_ns when available and POSIX st_ctime_ns, consistently for descriptors and paths.
- Project contracts and topology declarations are untrusted data. Mandatory-policy topology binds canonical policy hashes to applicable execution roots through explicit references, verified loader evidence, or owner-approved isolation; Pipeline boundary-checks and Neat-Freak audits content.
- Relocation maps preserve historical paths without rewriting history. Comparison semantics come from a domain Profile or authorized reviewer; governance preserves evidence, review, invalidation, allowed uses, and forbidden inferences.
- `celestial-body-formation-skill` is canonical under `60-visual-computing/`. It governs the construction, improvement, and review of real-time web visuals for planets, stars, neutron stars, black holes, their surface and emission structures, and motion. Its public source contains generic rendering and verification guidance plus reusable stellar and neutron-star material references; project-specific cases, machine paths, internal build evidence, and conversation material remain outside the hub.
- On 2026-10-04, the owner confirmed importing eight official GreenSock `gsap-skills` contracts under `60-visual-computing/`: `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`, `gsap-utils`, `gsap-react`, `gsap-performance`, and `gsap-frameworks`. They are third-party MIT-licensed Skill contracts, retain `60-visual-computing/GSAP_SKILLS_LICENSE`, and do not include the GSAP runtime or override a project-selected animation library.
- On 2026-10-10, the owner approved AI ROASTING's MIT-licensed `find-skills` as the fifth direct `50-core-utils` Skill. The Hub preserves an execution-complete, fixed snapshot of v1.2.1 at upstream commit `55aba1789fe0504734964d98ae1ccd39e2fefea0`: its execution contract, license, selected runtime files, offline regression test, and provenance record remain; website assets and Claude plugin packaging are excluded. It discovers and inspects candidates but never installs them without explicit user approval, and this source-only integration does not create a user-level Codex installation.
- On 2026-10-12, the owner retired the `90-personal/` category and relocated its sole `logic-chain-tutor` source to `50-core-utils/logic-chain-tutor/`. No duplicate source or retained navigation directory remains; the Hub still has thirty-three active Skills, with six under `50-core-utils`.
- `logic-chain-tutor`: full derivations on request; check reasons, leave unstated work unknown; cue missing practice steps.
- On 2026-10-17, the owner approved Leonxlnx's MIT-licensed Taste Skill v2 as the seventh direct `50-core-utils` Skill, named `design-taste-frontend` and fixed to upstream commit `f624f37a8c650b9cc550253104925efe4c8de246`. The Hub retains its complete 29-file execution source, upstream MIT notice, and `UPSTREAM.md` provenance record. It provides art direction and visual checks for public-facing pages, not dashboards or app screens; the source-only integration does not globally install it or authorize its later working-file, asset-download, browser, or local-server actions.
- On 2026-10-21, the owner approved a figure-workflow update that adds an optional, explicitly selected Apple-inspired academic styling reference and a CC0 PLOS general-design reading source. The Apple-inspired reference independently adapts fixed MIT sources from naplesblue (`e81692da299d64b9bf38ae26db2d709fc60c8bf3`) and 2TheFar (`f709388017307d8cefcdab4b9bc0f9f54e32bb8e`); it is not an Apple standard or asset source, never becomes the default, and cannot alter the Style Manifest's protected science, delivery, or QA boundaries. `Ten Simple Rules for Better Figures` is retained as a verified CC0 reference PDF (SHA-256 `95B6714AA1CE1E058475C9A807FA85E058BDAA5C3261E792DC5E8DFD9AE83AD6`), not a venue or scientific-evidence gate. Counts and canonical Skill locations remain unchanged.
- On 2026-10-26, the owner approved Archify v3.2.0 as the eighth direct `50-core-utils` Skill, fixed to tt-a1i/archify commit `81c6be8d87090670c45d08a8f97f9d29c5af0bec`. The Hub retains the upstream `archify/` source unchanged plus `UPSTREAM.md`; Apache-2.0, NOTICE, historical MIT, font and brand-mark obligations remain intact. Archify renders interactive standalone HTML diagrams and optional explainers, but does not replace scientific validation, academic-figure delivery, global installation, browser launch, update checks, or global-rule changes.
- On 2026-10-28, the owner approved `paper-audit` as the thirteenth `10-paper-build` Skill. It performs a read-only, evidence-grounded mock peer review of a completed manuscript or revision re-review and returns one report to the human author gate; it never edits manuscripts, runs research, grants approval, or makes a real editorial decision. The local adaptation records fixed MIT and Apache-2.0 sources and retained notices in `10-paper-build/manuscript-review/paper-audit/LICENSE`; the pipeline checks applicable whole-manuscript review before final delivery while keeping review, scientific support, author approval and action authority separate.
- On 2026-10-28, the owner approved Humanizer v3.1.0 as the ninth direct `50-core-utils` Skill, fixed to blader/humanizer commit `8c307f367c91bd974002f10f2be2965d642c13df`. The Hub retains nine selected MIT-licensed source files plus `UPSTREAM.md`; its original offline validator remains available, while workflows, maintainer instructions, Git metadata, and external manuscript material are excluded. This source-only snapshot does not install globally, authorize file edits, perform scientific review, identify authorship, or guarantee detector evasion. Authorized use must preserve supported claims, numbers, terms, and citations.
- On 2026-11-13, the paper-audit update adds conditional technical-consistency and figure-review references for object/parameter identity, reading dependencies, two-way figure/text correspondence, final-PDF readability and supplied bilingual meaning. Findings retain one report and stable IDs with located evidence, linked minimum remedies and observable closure conditions. Read-only authority, the author gate and the 37-Skill inventory remain unchanged.
- On 2026-11-23, results writing and polishing were aligned to the shared paper-polishing claim-safety reference: match evidence type and claim strength, keep conditions where interpretation needs them, and preserve author-locked text. Review handoffs distinguish confirmed problems, risks to verify and optional suggestions. Optional tests stay in review/author notes; unsupported claims require narrowing or verification. Passage-only polishing proposes chat text; file edits need applicable authorization. Counts, Pipeline stages and scientific approval remain unchanged.
- On 2026-11-24, the 13 paper packages moved into four source groups (workflow-tools 3, research-cycle 5, figures-and-reports 2, manuscript-review 3). Invocation names and generated workspaces stay unchanged; review and regenerate previews tied to old tool paths. The Pipeline owns the sole Stage 3 after-analysis route: check evidence reliability, distinguish a challenged hypothesis from a missing comparison, and route one next action under existing authority. Reuse prior judgments and keep HTML optional.
- `.agents/AGENTS.md` is the single project Agent entrypoint. Trusted project-local `.codex/` hooks load it at supported lifecycle events; do not add a root `AGENTS.md`.
- The Skill Registry accepts only portable 1–64 character lowercase identifiers with single `.`, `_`, or `-` separators and rejects Windows reserved basenames; all identifier-bearing inputs are validated before filesystem side effects, while every derived filesystem path remains independently root-confined.
- Repository CI lives only in `.github/workflows/ci.yml`: Windows core tests are required, Linux compatibility is informational, action dependencies are pinned by commit SHA, and Gitleaks scans committed history. Integrity assertions stay inline; do not add a root `tests/` directory merely to hold repository checks. Windows also requires two Python 3.12 file-safety runs.

- On 2026-10-10, the approved paper Pipeline expansion imported Literature Triage Matrix from Research Hub commit `cfc40cc27d45a78783266f9f4312290778ae6f5e` and Literature Review from K-Dense commit `92ace75ac21efe19a620434e0ca4e356081fe807`. MIT notices and adaptation scope are in `10-paper-build/THIRD_PARTY_NOTICES.md`. Brainstorming and Critical Thinking inform existing stage owners, not new Skills; optional literature artifacts are lazy, and DOI registration, source support, coverage and author approval remain separate. Offline record processing and optional metadata checks do not add mandatory dependencies or user-level installs.

### Publication contract

- Before publishing, validate all thirty-seven active Skills, compile relevant Python scripts, smoke-test documented entry points, check links and unique Skill names, scan tracked files for secrets and machine-specific paths, run Neat-Freak and Bootstrap audits, run the Registry check and tests, and perform a read-only submission audit.
- Compare linked external projects against fetched upstream before committing; never force-push.
- Keep generated backups, local inbox material, shortcut files, caches, credentials, private environment files, and migration bundles out of the public repository.
- Do not delete a migrated remote or local source until the hub commit is pushed, new public paths are verified, and a complete external bundle is verified.

### Evidence

- `README.md`
- `README.en.md`
- `.github/workflows/ci.yml`
- `10-paper-build/README.md`
- `10-paper-build/README.en.md`
- `10-paper-build/S_PAPER_SKILLS_LICENSE`
- `10-paper-build/THIRD_PARTY_NOTICES.md`
- `10-paper-build/research-cycle/literature-review/SKILL.md`
- `10-paper-build/research-cycle/literature-triage-matrix/SKILL.md`
- `10-paper-build/research-cycle/experiment-design-skill/SKILL.md`
- `20-project-build/README.md`
- `20-project-build/README.en.md`
- `30-papertrace/README.md`
- `30-papertrace/README.en.md`
- `40-skill-registry/README.md`
- `40-skill-registry/README.en.md`
- `50-core-utils/README.md`
- `50-core-utils/README.en.md`
- `60-visual-computing/README.md`
- `60-visual-computing/README.en.md`
- `60-visual-computing/GSAP_SKILLS_LICENSE`
- `60-visual-computing/gsap-core/SKILL.md`
- `60-visual-computing/gsap-timeline/SKILL.md`
- `60-visual-computing/gsap-scrolltrigger/SKILL.md`
- `60-visual-computing/gsap-plugins/SKILL.md`
- `60-visual-computing/gsap-utils/SKILL.md`
- `60-visual-computing/gsap-react/SKILL.md`
- `60-visual-computing/gsap-performance/SKILL.md`
- `60-visual-computing/gsap-frameworks/SKILL.md`
- `60-visual-computing/celestial-body-formation-skill/SKILL.md`
- `60-visual-computing/celestial-body-formation-skill/references/rendering-methods.md`
- `60-visual-computing/celestial-body-formation-skill/references/verification.md`
- `60-visual-computing/celestial-body-formation-skill/references/stellar-materials.md`
- `60-visual-computing/celestial-body-formation-skill/references/neutron-star-materials.md`
- `98-inbox/README.md`
- `98-inbox/README.en.md`
- `99-archive/README.md`
- `99-archive/README.en.md`
- `.agents/DECISIONS.md`
- `50-core-utils/skill-registry/README.md`
- `20-project-build/experiment-protocol-audit/SKILL.md`
- `20-project-build/project-submission-audit/SKILL.md`
- `20-project-build/research-management-pipeline/SKILL.md`
- `20-project-build/research-project-pipeline/SKILL.md`
- `20-project-build/research-workspace-governance/SKILL.md`
- `20-project-build/research-workspace-governance/references/engineering-repair-contract.md`
- `20-project-build/research-workspace-governance/references/transaction-safety.md`
- `20-project-build/research-management-pipeline/references/engineering-operations.md`
- `20-project-build/project-agent-generator-skill/SKILL.md`
- `50-core-utils/handoff/SKILL.md`
- `50-core-utils/neat-freak/SKILL.md`
- `50-core-utils/find-skills/SKILL.md`
- `50-core-utils/find-skills/UPSTREAM.md`
- `50-core-utils/logic-chain-tutor/SKILL.md`
- `50-core-utils/taste-skill/SKILL.md`
- `50-core-utils/taste-skill/UPSTREAM.md`
- `50-core-utils/taste-skill/LICENSE`
- `10-paper-build/manuscript-review/paper-audit/SKILL.md`
- `10-paper-build/manuscript-review/paper-audit/references/method-checks.md`
- `10-paper-build/manuscript-review/paper-audit/references/report-template.md`
- `10-paper-build/manuscript-review/paper-audit/references/technical-consistency.md`
- `10-paper-build/manuscript-review/paper-audit/references/figure-review.md`
- `10-paper-build/manuscript-review/paper-audit/LICENSE`
- `10-paper-build/manuscript-review/paper-polishing-skill/references/claim-safety.md`
- `10-paper-build/manuscript-review/paper-polishing-skill/references/translation-workflow.md`
- `10-paper-build/workflow-tools/latex-paper-build-skill/references/qct-writing-methodology.md`
- `50-core-utils/archify/SKILL.md`
- `50-core-utils/archify/UPSTREAM.md`
- `50-core-utils/archify/LICENSE`
- `50-core-utils/archify/NOTICE`
- `50-core-utils/archify/THIRD_PARTY_NOTICES.md`
- `50-core-utils/humanizer/SKILL.md`
- `50-core-utils/humanizer/UPSTREAM.md`
- `50-core-utils/humanizer/LICENSE`

`paper-project-initializer` creates only approved minimal paper entries and
returns to the selected stage. Agent/memory/Hook need scoped approval;
routine updates stay with Neat-Freak. See the paper Skill's source contract.
