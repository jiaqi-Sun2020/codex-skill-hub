#!/usr/bin/env python3
"""Create a complete research-paper pipeline workspace."""

from __future__ import annotations

import argparse
import json
import re
import runpy
import stat
import sys
from datetime import date
from pathlib import Path
from typing import Any


STAGE_DIRS = (
    "00_research_logic",
    "01_experiment_design",
    "02_training_code",
    "03_results",
    "04_reports",
    "05_manuscript_zh",
    "06_review_gate",
    "07_polished_submission",
)


DEFAULT_ABSTRACT = "Write the abstract here."


def slugify(text: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+", text.lower())
    return "-".join(tokens[:8]) if tokens else "paper-project"


def latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in str(text))


def validate_pipeline_output(project: Path) -> None:
    """Reject linked output roots/ancestors and linked existing stage content.

    Check lexical paths before resolve(), otherwise a junction loses its identity.
    This is a local preflight, not a transaction against concurrent path swaps.
    """
    def check(path: Path) -> None:
        for candidate in (path.absolute(), *path.absolute().parents):
            try:
                info = candidate.lstat()
            except FileNotFoundError:
                continue
            if (stat.S_ISLNK(info.st_mode) or
                    getattr(info, 'st_file_attributes', 0) & 0x400):
                raise ValueError(f'linked/reparse pipeline output path is not allowed: {candidate}')

    for destination in (project, project / 'paper_config.json', project / 'pipeline_context.md'):
        check(destination)
    pending = [project / stage for stage in STAGE_DIRS]
    while pending:
        path = pending.pop()
        check(path)  # never traverse a linked directory
        if path.is_dir():
            pending.extend(path.iterdir())


def default_paper_config(title: str, project_key: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "project_key": project_key,
        "title": title,
        "short_title": "",
        "venue": "",
        "language": "zh-CN",
        "date": "",
        "authors": [],
        "affiliations": [],
        "correspondence": {},
        "keywords": [],
        "abstract": "",
        "acknowledgments": "",
        "notes": "",
    }


def load_paper_config(path: Path) -> dict[str, Any]:
    def unique(pairs):
        result = {}
        for field, value in pairs:
            if field in result:
                raise ValueError(f"Duplicate field {field} in {path}; reconcile the inputs")
            result[field] = value
        return result

    loaded = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(loaded, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return loaded


def effective_config(destination, provided, title, project_key):
    defaults = default_paper_config(title, project_key or slugify(title))
    current = load_paper_config(destination) if destination.exists() else None
    incoming = load_paper_config(provided) if provided else None
    if current is not None and incoming is not None:
        # Missing optional fields in a partial input do not request clearing existing values.
        left = defaults | current
        conflicts = [k for k in sorted(incoming) if k not in left or left[k] != incoming[k]]
        if conflicts:
            raise ValueError(f"Config conflict {', '.join(conflicts)}: {destination} vs {provided}; "
                             "reconcile the fields first or choose a fresh project")
    source = destination if current is not None else provided
    explicit = current if current is not None else (incoming or {})
    for field, arg in (("title", title), ("project_key", project_key)):
        if arg and explicit.get(field) and explicit[field] != arg:
            raise ValueError(f"{source}: {field} conflicts with --{field.replace('_', '-')}; "
                             "use the same value or reconcile the source first")
    config = defaults | explicit
    for field in ("title", "project_key"):
        config[field] = config[field] or defaults[field]
    return config, source


def affiliation_lookup(config: dict[str, Any]) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for item in config.get("affiliations", []):
        if not isinstance(item, dict):
            continue
        key = str(item.get("id", "")).strip()
        if not key:
            continue
        name = str(item.get("name", "")).strip()
        address = str(item.get("address", "")).strip()
        joined = ", ".join(part for part in (name, address) if part)
        lookup[key] = joined or key
    return lookup


def render_frontmatter(config: dict[str, Any]) -> str:
    lines: list[str] = [f"\\title{{{latex_escape(config.get('title', 'Paper Title'))}}}", ""]
    affiliations = affiliation_lookup(config)
    aps = revtex_journal(config)
    blocks = []
    for author in config.get("authors") or []:
        name = latex_escape(author.get("name") or "")
        email = author.get("email")
        ids = author.get("affiliations") or []
        refs = [ids] if isinstance(ids, str) else ids
        addresses = [latex_escape(affiliations.get(str(k), str(k))) for k in refs]
        if aps:
            lines.append(f"\\author{{{name}}}")
            if email and email != "TODO":
                lines.append(f"\\email{{{latex_escape(email)}}}")
            lines.extend(f"\\affiliation{{{address}}}" for address in addresses)
        else:
            if email and email != "TODO":
                name += f"\\thanks{{{latex_escape(email)}}}"
            blocks.append(r"\\".join([name, *addresses]))
    if not aps:
        lines.append(r"\author{" + r" \and ".join(blocks) + "}")

    date_value = str(config.get("date", r"\today"))
    if date_value == r"\today":
        lines.append(r"\date{\today}")
    else:
        lines.append(f"\\date{{{latex_escape(date_value)}}}")
    lines.append("")

    if not aps:
        lines.append(r"\maketitle")
    abstract = str(config.get("abstract") or DEFAULT_ABSTRACT).strip()
    lines.extend([r"\begin{abstract}", abstract, r"\end{abstract}", ""])

    keywords = config.get("keywords") or []
    if keywords:
        if isinstance(keywords, list):
            keyword_text = "; ".join(str(item) for item in keywords)
        else:
            keyword_text = str(keywords)
        prefix = r"\keywords{" if aps else r"\noindent\textbf{Keywords: }{"
        lines.append(prefix + latex_escape(keyword_text) + "}")
        lines.append("")

    correspondence = config.get("correspondence") or {}
    if isinstance(correspondence, dict):
        email = correspondence.get("email")
        address = correspondence.get("address")
        if email or address:
            lines.append("% Correspondence")
            if email:
                lines.append(f"% Email: {email}")
            if address:
                lines.append(f"% Address: {address}")
            lines.append("")

    if aps:
        lines.append(r"\maketitle")
    return "\n".join(lines).rstrip() + "\n"


def revtex_journal(config: dict[str, Any]) -> str:
    venue = str(config.get("venue", "")).strip().lower()
    return {"prl": "prl", "physical review letters": "prl",
            "pra": "pra", "physical review a": "pra"}.get(venue, "")


def render_preamble(config: dict[str, Any]) -> str:
    journal = revtex_journal(config)
    language = str(config.get("language", "zh-CN")).strip().lower()
    is_chinese = language.startswith("zh") or "chinese" in language
    if not journal:
        ctex = "\\usepackage[UTF8]{ctex}\n" if is_chinese else ""
        return "\\documentclass{article}\n" + ctex + "\\usepackage{amsmath,amssymb,graphicx}\n"

    if is_chinese:
        return f"""
\\documentclass[aps,{journal},reprint,groupedaddress]{{revtex4-2}}

\\usepackage[UTF8, heading=true]{{ctex}}
\\usepackage{{fontspec}}
\\usepackage{{amsmath,amssymb,bm}}
\\usepackage{{graphicx}}
\\usepackage{{xcolor}}

\\newcommand{{\\ket}}[1]{{\\left|#1\\right\\rangle}}
\\newcommand{{\\bra}}[1]{{\\left\\langle#1\\right|}}
\\newcommand{{\\braket}}[2]{{\\left\\langle #1 \\middle| #2 \\right\\rangle}}
\\newcommand{{\\Tr}}{{\\mathrm{{Tr}}}}
\\newcommand{{\\TODO}}[1]{{\\textcolor{{red}}{{[TODO: #1]}}}}
""".strip() + "\n"

    return f"""
\\documentclass[aps,{journal},reprint,superscriptaddress]{{revtex4-2}}

\\usepackage{{amsmath,amssymb,bm}}
\\usepackage{{graphicx}}
\\usepackage{{xcolor}}

\\newcommand{{\\ket}}[1]{{\\left|#1\\right\\rangle}}
\\newcommand{{\\bra}}[1]{{\\left\\langle#1\\right|}}
\\newcommand{{\\braket}}[2]{{\\left\\langle #1 \\middle| #2 \\right\\rangle}}
\\newcommand{{\\Tr}}{{\\mathrm{{Tr}}}}
""".strip() + "\n"

def check_metadata(text: str, config: dict, source: Path, authority: Path | None) -> None:
    """Compare declared values only. A complicated mismatch needs author review, not inference."""
    def normal(value):
        return " ".join(value.split())

    def compare(field, found, expected):
        if not expected or not found:
            return
        candidates = [[normal(transform(v)) for v in expected] for transform in (str, latex_escape)]
        if [normal(v) for v in found] not in candidates:
            raise ValueError(f"{field} conflict or ambiguous markup: {source} vs "
                             f"{authority or '--title'}; reconcile manually before writing")

    authors = config.get("authors") or []
    email = [a["email"] for a in authors if a.get("email") and a["email"] != "TODO"]
    if not email and config.get("correspondence"):
        email = [config["correspondence"].get("email")]
    for command, expected in (
        ("title", [config["title"]]),
        ("date", [config.get("date")]),
        ("author", [a.get("name") for a in authors]),
        ("affiliation", list(affiliation_lookup(config).values())),
        ("email", email),
        ("keywords", [config.get("keywords")]),
    ):
        if not any(expected):
            continue
        if command == "keywords" and isinstance(expected[0], list):
            expected = ["; ".join(expected[0])]
        pattern = rf"\\{command}\b(?:\[[^\]]*\])?\s*"
        values = re.findall(pattern + r"\{((?:[^{}]|\{[^{}]*\})*)\}", text)
        if len(values) != len(re.findall(pattern, text)):
            raise ValueError(f"{source}: review complex {command} manually against {authority or '--title'}")
        compare(command, values, expected)

    if config.get("abstract"):
        abstracts = re.findall(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
        compare("abstract", abstracts, [config["abstract"]])
    # The caller masks comments. TeX permits whitespace before either argument.
    classes = re.findall(r"\\documentclass\b\s*(?:\[([^]]*)\]\s*)?\{([^{}]+)\}", text)
    if len(classes) != len(re.findall(r"\\documentclass\b", text)) or len(classes) > 1:
        raise ValueError(f"{source}: ambiguous venue declaration; check the document class manually")
    for options, name in classes:
        if "\\" in name or (name.strip() == "revtex4-2" and "\\" in options):
            raise ValueError(f"{source}: dynamic venue declaration; confirm a literal class and options")
        if name.strip() == "revtex4-2":
            journals = {v.strip() for v in options.split(",")} & {"pra", "prl"}
            if len(journals) > 1:
                raise ValueError(f"{source}: conflicting venue options pra and prl; choose one")
            if config.get("venue"):
                compare("venue", journals, [revtex_journal(config)])


def pipeline_context(title: str, project_key: str, latex_source: Path | None, config: dict[str, Any]) -> str:
    source_line = f"- LaTeX source: `{latex_source}`" if latex_source else "- LaTeX source: TODO"
    authors = config.get("authors") or []
    author_names = ", ".join(str(a.get("name")) for a in authors if isinstance(a, dict) and a.get("name"))
    author_names = author_names or ("Check source manuscript" if latex_source else "TODO")
    venue = config.get("venue") or "Unspecified"
    return f"""
# Paper Pipeline Context

- Title: {title}
- Project key: {project_key}
- Created: {date.today().isoformat()}
- Target venue: {venue}
- Authors: {author_names}
- Paper config: `paper_config.json`
{source_line}

## Stage Map

This table is a navigation hint, not a second current-state authority. Read the
relevant artifact and approval source before relying on any stage's readiness.

| Stage | Folder | Sibling skill | Status |
|---|---|---|---|
| Intake and inventory | `00_research_logic/` | this skill | TODO |
| Optional literature discovery and synthesis | `00_research_logic/literature/` | `literature-review` | N/A until activated |
| Optional known-set comparison | `00_research_logic/literature/literature_matrix.md` | `literature-triage-matrix` | N/A until activated |
| Research logic | `00_research_logic/research_logic.md` | `research-logic` | TODO |
| Experiment design | `01_experiment_design/experiment_plan.md` | `experiment-design` | TODO |
| Evidence production | `02_training_code/`, `03_results/` | project/domain workflow | TODO/N/A |
| Data integrity and analysis | `03_results/` | `data-analysis` | TODO/N/A |
| HTML research report | `04_reports/` | `research-html-report` | N/A until requested |
| Optional figure-evidence lane | `05_manuscript_zh/figures/` | `academic-figure-workflow` | N/A until activated |
| Chinese LaTeX manuscript | `05_manuscript_zh/` | `latex-paper-build-skill` | TODO |
| Mock pre-review and author gate | `06_review_gate/` | `paper-audit` then author | TODO |
| Polished submission | `07_polished_submission/` | `paper-polishing-skill` | TODO |

## Next Step

Continue the requested stage; reopen only dependencies that cannot support its
next action. Use `00_research_logic/intake.md` for the work goal or its formal
contract pointer, `00_research_logic/research_logic.md` for scientific questions,
and the active stage artifact for local decisions. This context does not copy
goals or maintain their current state. For a blocking ambiguity or material
change, use the installed `latex-paper-build-skill` reference
`references/goal-clarification.md`, then return to the requested stage.

After a round of analysis, use the Skill reference
`latex-paper-build-skill/references/paper-pipeline.md#after-analysis`.
For example, if an apparent reversal might come from mismatched inputs or code,
check it at Stage 3 first. If only a control is missing, reuse the approved plan
or extend its design. If reliable evidence contradicts a key prediction,
revisit that hypothesis at Stage 1, then design a discriminating check at
Stage 2. Keep the paper's question if it still stands.
No new workspace, HTML report or automatic execution is required.

Check `paper_config.json` against the actual manuscript before finalizing metadata. Preserve imported declarations and resolve differences with the author. Activate the figure-evidence lane only when the paper needs figures; do not create empty figure packages for figure-free work. Figure/package QA and scientific claim review remain separate states.

Unknown context routes to literature-review; a known paper set routes to
literature-triage-matrix. Return source checks to the requesting stage when the
question, hypotheses and contribution boundary are unchanged. The generator
creates routing/scaffolding only; agents invoke these literature Skills on
demand. It performs no searches or source appraisal. Create literature artifacts only when requested;
DOI registration, metadata matching, source support, retraction screening,
scientific quality, search coverage and author claim approval
are separate judgments. Theory, qualitative and literature work may use direct
reasoning/synthesis without new experiments, training or numerical analysis.

Completed-manuscript mock review and revision re-review route to `paper-audit`,
then return to the human Stage 6 gate. Before whole-manuscript final delivery,
including a Stage 7 shortcut, follow paper-audit's final-manuscript handoff.
Reference the reviewed version, coverage, unresolved issues and author decision;
this context is not a second review state. The generator does not run reviews
or create an empty `06_review_gate/paper_audit_report.md`. Existing equivalent
reports may be reused; saving a report requires applicable authorization.
"""


def work_goal_section() -> str:
    """Shared intake content; neither a scientific decision nor authorization."""
    return """## Work Goal and Decision Source

- Current requested deliverable/decision and audience: TODO
- Scope and non-goals: TODO
- Observable acceptance: TODO
- Approved formal goal contract, if present: TODO/N/A (reference, not a copy)
- Decision source and applicable action-authority reference: TODO
- Remaining blocker and smallest next action: TODO/N/A

The scientific question belongs in `research_logic.md`. Goal agreement is not
scientific approval or permission for experiments, networking, writes or release.
Use only applicable fields; do not invent missing history. For saved amendments,
retain the prior decision as history and note source/approval, reason, results
already seen, affected artifacts and reviews. Local decisions stay in the active
stage artifact; do not create a question ledger."""


def initialization_entries(inputs: dict[str, Any]) -> dict[str, str]:
    """Render only two paper entry points, without config or venue defaults."""
    section = work_goal_section()
    replacements = {
        "Current requested deliverable/decision and audience: TODO":
            "Current requested deliverable/decision and audience: " + inputs['work_goal'],
        "Observable acceptance: TODO": "Observable acceptance: " + inputs['acceptance'],
        "Approved formal goal contract, if present: TODO/N/A (reference, not a copy)":
            "Approved formal goal contract, if present: " + (inputs['formal_goal_ref'] or 'not located; do not infer approval'),
        "Decision source and applicable action-authority reference: TODO":
            "Decision source: " + inputs['goal_source'] + "; action authority is checked separately at apply",
        "Remaining blocker and smallest next action: TODO/N/A":
            "Remaining blocker and smallest next action: " + inputs['next_action'],
    }
    for old, new in replacements.items():
        section = section.replace(old, new)
    if inputs['formal_goal_ref']:
        section = section.replace(inputs['work_goal'], 'See the formal goal reference; proposed changes require owner confirmation', 1)
    materials = '\n'.join('- `' + p + '`' for p in inputs['references']) or '- No supplied material; scientific evidence remains unknown.'
    intake = f"# Intake\n\n- Paper title: {inputs['title']}\n\n{section}\n\n## Existing Assets\n\n{materials}\n"
    goal_ref = inputs['intake_ref'] or '00_research_logic/intake.md'
    context = (
        '# Paper Pipeline Context\n\n'
        f"- Work-goal source: `{goal_ref}`\n"
        f"- Starting stage: {inputs['start_stage']}\n"
        f"- Next action: {inputs['next_action']}\n\n"
        'This is navigation, not a second goal or current-state authority.\n'
        'Use latex-paper-build-skill for the selected stage; read its sole\n'
        'references/goal-clarification.md only for a blocker or material change.\n'
        'Scientific questions belong to research-logic. Optional literature and\n'
        'figure lanes stay lazy; no search, experiment, writing or publication\n'
        'has been performed or authorized by creating these entries.\n'
        'Missing paper_config.json is allowed until manuscript metadata is needed.\n'
        'Agent framework, persistent Hook and memory are separate approved steps.\n'
    )
    return {'00_research_logic/intake.md': intake, 'pipeline_context.md': context}


def intake_template(title: str) -> str:
    return f"""
# Intake

- Paper title: {title}
- One-sentence identity: TODO
- Target venue: TODO
- Language: TODO
- Page limit: TODO
- Blind-review constraints: TODO
- Paper config: `../paper_config.json`

{work_goal_section()}

## Existing Assets

- Manuscript: TODO
- Bibliography: TODO
- Figures: TODO
- Experiment code: TODO
- Result files: TODO
- Reports/notes: TODO
- Literature set, reviewed source sections and search limits: TODO/N/A

## Missing Decisions

- TODO
"""


def research_logic_template() -> str:
    return """
# Research Logic

Use `research-logic` for this stage.

## Focal Question and Mode

TODO

## Candidate Directions, Assumptions and Rival Explanations

TODO

## Located Support, Counterevidence and Literature Gaps

TODO

## Chosen Direction or Unresolved Decision

TODO

## Claim Discipline

TODO

Use a method-integration reconstruction only when that is the actual question.
Candidate ideas are not validated findings; a simple adequate method is allowed.
"""


def experiment_plan_template() -> str:
    return """
# Experiment Plan

Use `experiment-design` for this stage.

## Central Claim

TODO

## Research Questions

TODO

## Applicable Evidence Sources and Independent Units

TODO

## Rival Explanations and Discriminating Evidence

TODO

## Applicable Controls, Sampling or Proof Obligations

TODO

## Failure Cases, Confounding and Missingness

TODO

## Analysis Plan and Exploratory / Confirmatory Status

TODO

Datasets, baselines, ablations, seeds and numerical metrics are conditional
modules, not required for theoretical, qualitative or literature-only research.
Record any amendment and results already seen; do not invent preregistration.

## Optional Figure Evidence Plan

- Applicable: TODO (yes/no, with reason)
- Figure id and target manuscript section: TODO
- Primary claim anchor: TODO
- Evidence/material sources: TODO
- Evidence readiness: TODO (`unavailable`, `unreviewed`, or `verified_for_figure`)
- Statistics readiness: TODO (`not_applicable`, `unreviewed`, or `verified_for_figure`)
- Panel roles and non-redundant message per panel: TODO
- Target venue and final physical size: TODO
- Required editable source and export formats: TODO
- Open scientific decisions: TODO

This section defines figure intent only. Use `data-analysis` for applicable
data/statistical review and `academic-figure-workflow` for drawing, exports,
captions, evidence trace, and rendered QA.

## Claim Boundaries

TODO
"""


def review_gate_template() -> str:
    return """
# Author Review Checklist

Before whole-manuscript final delivery via `paper-polishing-skill` or
`prl-manuscript-polisher`, the author should check:

- [ ] An applicable whole-manuscript pre-review from `paper-audit` or an equivalent human review is located with its version, coverage, unresolved issues and author disposition; a limited report is not whole-paper coverage.
- [ ] Revision concerns are verified against current text/evidence, not closed merely because an author says they were fixed; prior IDs and history remain identifiable.
- [ ] The mock recommendation is separate from scientific support, author approval and next-action authority. Local edits and explicitly pending-review drafts do not require whole-paper pre-review.

- [ ] The requested deliverable matches the approved goal source in intake or its formal contract; unresolved changes are proposals, not concurrent goals.
- [ ] Goal, method, data, source-evidence and figure-meaning changes since the reviewed version have an impact check, including formulas, scope and claim strength; re-review affected portions even if conclusion wording is unchanged. Apply this after polishing too; pure wording/layout changes reuse review after a meaning check.
- [ ] Post-outcome amendments and their reasons are disclosed; historical approvals are not silently rewritten.
- [ ] Author approval is separate from action authority; the intended next action has an applicable authorization source, not merely goal agreement.
- [ ] `paper_config.json` has the correct title, authors, affiliations, correspondence address, email, and acknowledgments.
- [ ] Abstract and introduction follow `latex-paper-build-skill/references/qct-writing-methodology.md` when the paper is QCT/QWCT.
- [ ] Abstract and introduction match the demonstrated scope; a theorem is claimed only when its assumptions and proof justify it.
- [ ] Project-specific distinctions (e.g. influence versus invertibility in QCT) are checked only when applicable.
- [ ] Internal process IDs/status labels are not mistaken for scientific prose; legitimate scientific terms such as claim are allowed.
- [ ] Load-bearing citations have located source/version support, not only DOI registration or abstract screening.
- [ ] Search coverage, duplicate/overlapping studies, unavailable reports and review limitations are disclosed where applicable.
- [ ] Exploratory and confirmatory reasoning, rival explanations and unresolved scientific decisions are explicit.
- [ ] The Chinese scientific claim is correct and appropriately bounded.
- [ ] Completed, partial, and planned experiments are clearly separated.
- [ ] Figure/table intent and captions are correct.
- [ ] Each applicable figure traces its claim, labels, values, and annotations to reviewed source material; missing evidence remains draft or blocked.
- [ ] Applicable statistical findings, units, uncertainty, and exclusions agree with the `data-analysis` output or documented human review.
- [ ] Each applicable figure has the required editable source or approved exception, exports, `caption.md`, evidence trace, and final-size QA under `05_manuscript_zh/figures/`.
- [ ] Final-size readability, clipping, typography, colour accessibility, editability, and scientific consistency have been reviewed.
- [ ] A visual/package PASS has not been interpreted as scientific claim approval. Mark these figure checks `N/A` with a reason when the manuscript has no figure work.
- [ ] TODO markers are either resolved or deliberately retained.
"""


def build_report_template() -> str:
    return """
# Build and Submission Report

## Build Command

```powershell
latexmk -xelatex -bibtex -interaction=nonstopmode -file-line-error -outdir=build main.tex
```

## Checks

| Check | Status | Notes |
|---|---|---|
| Requested deliverable against approved goal source | TODO | Reference intake or formal contract; do not duplicate current goal state |
| Review impact of method/data/evidence/figure changes | TODO/N/A | After polishing too: include formulas, scope and claim strength; reuse unaffected review after a meaning check, re-review affected portions; unchanged conclusion text is not sufficient |
| Authority for the proposed next action | TODO | Goal/content approval and a successful build do not authorize execution or release |
| Applicable whole-manuscript pre-review | TODO | Reference report/version/coverage and unresolved issues; no duplicate review state |
| Author disposition of review | TODO | Mock recommendation and permission to continue a draft do not imply scientific approval or submission readiness |
| PDF builds | TODO | |
| Undefined references | TODO | |
| Undefined citations | TODO | |
| Citation identity and located statement support | TODO/N/A | DOI registration is not claim support |
| Literature coverage, versions and unresolved checks | TODO/N/A | Reuse review_protocol.md; do not infer completeness from a tool exit code |
| Figure lane applicable | TODO/N/A | Give a reason when N/A |
| Missing figures or broken paths | TODO/N/A | All applicable paths remain under `05_manuscript_zh/figures/` |
| Editable figure sources or approved exceptions | TODO/N/A | |
| Required figure exports and final formats | TODO/N/A | |
| Figure captions and manuscript references | TODO/N/A | |
| Figure evidence/source trace | TODO/N/A | |
| Rendered final-size and accessibility QA | TODO/N/A | Visual QA does not approve the scientific claim |
| Bibliography drift | TODO | |
| Page count | TODO | |
| Anonymization | TODO | |
| Paper config checked | TODO | Compare `paper_config.json` with manuscript metadata, including imported declarations |
"""


def create_pipeline(args: argparse.Namespace) -> None:
    original_project = Path(args.project)
    validate_pipeline_output(original_project)
    # The initializer loads this file alone. Only full generation needs the trusted sibling.
    script = Path(__file__).resolve().with_name("scaffold_latex_paper.py")
    if not script.is_file() or script.is_symlink() or getattr(script.lstat(), "st_file_attributes", 0) & 0x400:
        raise ValueError(f"Expected a local scaffold script: {script}")
    scaffold = runpy.run_path(str(script))
    checked = scaffold["checked_path"]
    project = checked(original_project)
    source = checked(Path(args.latex_source)) if args.latex_source else None
    provided = checked(Path(args.paper_config)) if args.paper_config else None
    destination = project / "paper_config.json"
    manuscript_dir = project / "05_manuscript_zh"
    dirs = [project / stage for stage in STAGE_DIRS]
    docs = {
        project / "pipeline_context.md": lambda: pipeline_context(title, key, source, config),
        project / "00_research_logic/intake.md": lambda: intake_template(title),
        project / "00_research_logic/research_logic.md": research_logic_template,
        project / "01_experiment_design/experiment_plan.md": experiment_plan_template,
        project / "06_review_gate/author_review_checklist.md": review_gate_template,
        project / "07_polished_submission/build_report.md": build_report_template,
    }
    if (args.no_template and not any((source, provided, args.force, args.project_key))
            and destination.is_file() and all(d.is_dir() for d in dirs)
            and all(p.is_file() for p in docs)):
        # Preserve the legacy, fully populated --no-template no-op. No rendering follows.
        if load_paper_config(destination).get("title") != args.title:
            print(f"--title differs from {destination}; no writes, existing title retained", file=sys.stderr)
        return

    config, authority = effective_config(destination, provided, args.title, args.project_key)
    title, key = config["title"], config["project_key"]
    for path in docs:
        if path.exists() and not path.is_file():
            raise ValueError(f"Expected a file at {path}; choose a fresh project")
    files = {path: template() for path, template in docs.items() if args.force or not path.exists()}
    if not destination.exists():
        files[destination] = json.dumps(config, ensure_ascii=False, indent=2)
        # Without project metadata a pre-existing manuscript is not a known template refresh.
        if args.force and (source or not args.no_template):
            for name in ("main.tex", "preamble.tex", "frontmatter.tex", "backmatter.tex", "sections"):
                path = manuscript_dir / name
                if path.exists():
                    raise ValueError(f"Cannot infer ownership of {path} without {destination}; "
                                     "reconcile the existing manuscript or use a fresh project")

    if not args.force and (project / "pipeline_context.md").exists():
        context = (project / "pipeline_context.md").read_text(encoding="utf-8-sig")
        old_title = re.search(r"(?m)^- Title: (.+)$", context)
        if old_title and old_title[1].strip() != title:
            raise ValueError(f"Title conflict in {project / 'pipeline_context.md'}; reconcile with {title!r}")
    if source:
        imports, folders, text = scaffold["plan_scaffold"](
            source, manuscript_dir, args.bib, args.copy_figures, args.force)
        check_metadata(text, config, source, authority)
        files.update(imports)
        dirs.extend(folders)
    elif not args.no_template and (args.force or not (manuscript_dir / "main.tex").exists()):
        if (manuscript_dir / "notes/paper_context.md").exists():
            raise ValueError(f"Existing import at {manuscript_dir}; use --latex-source or a fresh draft project")
        # Keep the modular entry, not the domain-specific sample sections or bibliography.
        body = scaffold["SectionFile"]("Body", "01_body.tex", "% Write the manuscript here.")
        draft = {
            "main.tex": scaffold["main_tex"]([body]),
            "preamble.tex": render_preamble(config),
            "frontmatter.tex": render_frontmatter(config),
            "sections/" + body.filename: body.content,
            "backmatter.tex": "% Add confirmed references here.",
            "latexmkrc": scaffold["latexmkrc"](),
        }
        for name, content in draft.items():
            target = manuscript_dir / name
            if args.force or not target.exists():
                files[target] = content

    if files and not source:
        for name in ("frontmatter.tex", "preamble.tex"):
            path = manuscript_dir / name
            if path.is_file() and path not in files:
                existing = scaffold["read_text"](path)[0]
                generated = render_frontmatter(config) if name == "frontmatter.tex" else render_preamble(config)
                if existing.strip() != generated.strip():
                    check_metadata(scaffold["visible"](existing), config, path, authority)
    inputs = [p for p in (source, provided, destination) if p and p.exists()]
    scaffold["publish"](project, files, dirs, inputs, args.force)

    print(f"Created paper pipeline: {project}")
    print(f"Paper config: {project / 'paper_config.json'}")
    print(f"Pipeline context: {project / 'pipeline_context.md'}")
    print(f"Manuscript folder: {manuscript_dir}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Output project/pipeline directory.")
    parser.add_argument("--title", required=True, help="Paper title used in generated context and template.")
    parser.add_argument("--project-key", help="Stable short key for reports and artifacts.")
    parser.add_argument("--paper-config", help="Input metadata; must agree with existing project metadata.")
    parser.add_argument("--latex-source", help="Existing .tex file to scaffold into 05_manuscript_zh/.")
    parser.add_argument("--bib", help="Bibliography file to use when --latex-source is provided.")
    parser.add_argument("--copy-figures", action="store_true", help="Copy referenced figures when scaffolding LaTeX.")
    parser.add_argument("--no-template", action="store_true", help="Do not copy the default LaTeX template when no source is provided.")
    parser.add_argument("--force", action="store_true", help="Overwrite generated files.")
    return parser.parse_args(argv)


if __name__ == "__main__":
    try:
        create_pipeline(parse_args(sys.argv[1:]))
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
