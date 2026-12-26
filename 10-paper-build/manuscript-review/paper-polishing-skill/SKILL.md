---
name: paper-polishing-skill
description: Polish Chinese or English scientific prose, diagnose formulaic writing (中文学术润色、论文 AI 味、套话、图文重复), and translate author-reviewed manuscripts. Use for passage-level editing, argument and claim checks, LaTeX-safe revision, journal-specific writing for Nature, PRL and PRA, and final Chinese-to-English paper translation after approval. Preserve the author's voice, scientific meaning, citations, equations and evidence boundaries.
---

# Paper Polishing Skill

## Purpose

Use this skill on existing text. Keep the manuscript language unless asked to
translate. Chinese passage editing can happen during author review. Preserve
scientific decisions and leave unsupported ones open. For final translation
in the hub's `10-paper-build` workflow, the default sequence is

```text
Chinese author-review manuscript
-> user scientific/content approval
-> journal-targeted English translation and polishing
```

This skill inherits the discipline of `nature-polishing`: fix the argument before the sentence, protect the author's scientific core, and never hide weak logic under fluent prose. It extends that stance to PRL and PRA in addition to Nature-family writing.

## Whole-manuscript pre-review handoff

For whole-manuscript final delivery, follow the shared
[paper-audit handoff](../paper-audit/SKILL.md#final-manuscript-handoff).
Check the applicable review's version, whole-paper coverage, unresolved issues
and author disposition before calling the manuscript final/pre-reviewed.
If the sibling is unavailable, reuse a verifiable equivalent human review or
leave pre-review pending; do not install it or invent a passed review.

Local polishing, translation drafts and explicitly pending-review manuscripts
need not undergo whole-paper pre-review. An explicit instruction to continue
permits only that work, not an upgrade to scientific approval or submission-ready.
After polishing, check semantic impact and re-review affected methods, data,
evidence, formulas, figure meaning, scope or claim strength. Reuse unaffected
findings; purely verbal/layout edits need a meaning check, not another full audit.
Do not create a competing review ledger or overwrite an old report.

## Hard Gates

- Do not perform a full Chinese-to-English final manuscript translation until the user states that the Chinese scientific content is approved or asks explicitly to translate despite pending review.
- Do not invent data, citations, baselines, theory, mechanisms, novelty claims, or limitations.
- Do not upgrade a planned, partial, or missing result into a completed result.
- Do not change the manuscript's scientific logic, argument architecture, section order, equations, experimental design, table values, figure evidence, or claim hierarchy when the user asks only for translation or polishing.
- Preserve numeric values, units, equations, figure/table references, LaTeX labels, citation keys, and BibTeX workflow unless the user explicitly asks for a technical correction.
- Treat Chinese manuscripts, `.tex` sources, and skill guidance as UTF-8 by default; on Windows, set `PYTHONUTF8=1` before Python-based reading, validation, or transformation.
- Preserve qualifiers that change the meaning; use the claim-safety reference below to decide what belongs in prose and what needs only an author note. Keep author-locked wording verbatim; propose substantive changes to approved content for confirmation.

## Workflow

1. Identify the target journal style and task mode.
   - `nature`: broad conceptual significance, non-specialist accessibility, strong but bounded significance.
   - `prl`: one central physics result, fast motivation, compact evidence chain, strict claim discipline.
   - `pra`: complete physics context, reproducible method detail, careful notation, mechanisms, limitations, and parameter regimes.
   - `generic`: clear scientific prose in the requested language.
   - Distinguish local Chinese or English edits, diagnosis only, translation, and authorized structural revision.
2. Check terminology in the affected passage. Reuse an existing ledger when available.
   - Record canonical method names, abbreviations, physical quantities, metrics, datasets, symbols, and notation.
   - Use one canonical form throughout; do not vary technical terms for style.
3. Diagnose the highest-level problem first.
   - For full drafts, check the question, evidence and conclusion across sections. For a passage, start with its local purpose. Flag structural gaps outside the requested edit.
   - Paper type and venue fit where relevant.
   - Section job.
   - Paragraph logic.
   - Claim, evidence, boundary.
   - Sentence-level polish.
4. Load only the needed references.
   - Read [claim safety](references/claim-safety.md) and [academic expression](references/academic-expression.md) for diagnosis and prose work, including Chinese-only edits.
   - For a contested change, apply [the disputed edit check](references/claim-safety.md#resolve-a-disputed-edit). Compare the delivered wording with the source and any locked author term. Preserve the original where no specific improvement survives that reading.
   - For Nature, PRL, PRA, or target-style work, read `references/journal-styles.md`.
   - For translation into English or Chinese-influenced English, read `references/translation-workflow.md`. Skip it for Chinese-only editing.
   - For `.tex` files or LaTeX snippets, read `references/latex-preservation.md`.
   - For whole-paper `.tex` translation or English-version generation, read `references/latex-full-paper-translation.md` and, when available, the sibling `../../workflow-tools/latex-paper-build-skill/SKILL.md`.
5. Apply the requested level of editing.
   - In diagnosis mode, locate the problem, explain the likely misreading and suggest the smallest remedy. A clear passage may need no edit.
   - For polishing or translation, keep the argument in place. Make implicit links explicit only when supported. Preserve the strength and scope of each proposition.
   - Change argument order only in an authorized structural revision. Never supply a missing scientific premise.
   - Apply venue guidance within those limits. Use the [voice comparison](references/academic-expression.md#voice-comparison) for authorized examples. Recheck the evidence after style edits. If the source already serves the reader, keep it unchanged.

## Output Contract

For passage edits, return the proposed text in the requested language.
Include a terminology ledger only for new or changed terms. Use `Revision notes:`
for material edits and `Needs author check:` for unresolved scientific or
terminology decisions. Match a request for text only. In diagnosis mode
report the findings without silently revising the passage.

For whole-manuscript or LaTeX work, preserve the user's file structure unless they ask for a rewrite. Return proposed wording in chat unless file output is authorized; prefer a sibling English file such as `<main>_EN.tex` to overwriting the original. Keep each citation and cross-reference attached to the proposition it supports. If editing files, keep references in `.bib` files and figures in `figures/` according to the paper-build rules.
