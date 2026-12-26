# Full LaTeX Paper Translation

Use this reference for whole-manuscript Chinese-to-English translation or English-version generation from `.tex` sources.

## Borrowed Workflow Pattern

Borrow the robust document-handling discipline of GPT-Academic-style LaTeX translation tools: split the paper into translation-safe units, preserve LaTeX syntax through the whole pass, maintain terminology consistency, and validate the rebuilt document before reporting completion. Do not copy external prompt text verbatim; translate the pattern into this skill's claim-safety and LaTeX-preservation rules.

## Preflight

1. Identify the active main `.tex`, `.bib`, figure directory, document class, build command, labels, citations, equations, tables, and figures.
2. Read the sibling `../../../workflow-tools/latex-paper-build-skill/SKILL.md` when available to preserve the project layout and build conventions.
3. Decode and write `.tex` as UTF-8 first; on Windows, set `PYTHONUTF8=1` for Python-based extraction, validation, and rebuild scripts. Fall back to `gb18030`/`cp936` only if UTF-8 fails and record that exception.
4. If a prior English version exists, verify whether its Chinese source is identical to the current source. When it is identical, reuse it as the safest base, then polish it instead of retranslating from scratch.
5. Create a new English output file or directory. Do not overwrite the source manuscript unless explicitly requested.

## Translation Unit Rules

- Translate by logical units: title, abstract, section heading, paragraph, caption, table note, and algorithm prose.
- Preserve LaTeX commands, labels, citations, math environments, equation bodies, table values, figure paths, BibTeX hooks, comments that are structural, and custom macros.
- Translate captions and visible prose while keeping `\includegraphics`, `\label`, `\ref`, `\eqref`, `\cite`, and numeric values unchanged.
- Keep section order, subsection order, paragraph argument order, and figure/table evidence order unchanged unless the user explicitly asks for structural rewriting.
- Keep a terminology ledger for method names, abbreviations, datasets, metrics, symbols, model variants, and physical concepts.

## Logic-Link Polish

Apply the [translation workflow](translation-workflow.md#pass-2-preserve-the-authors-argument)
to each logical unit and use [claim safety](claim-safety.md) to check the
verbs. Keep the author's argument and technical terms. A change of language
does not license a new sequence of claims or a new causal link.

For example, translate a proven result as a proof on its stated domain.
Keep a simulation finding tied to its tested cases. Recheck a caption
without its surrounding text so that compression cannot detach a qualifier
from the values or a citation from its claim.

## Validation

Before finalizing a translated `.tex` manuscript:

1. Check that no unintended Chinese prose remains.
2. Compare structural anchors against the source: document class, section labels, figure labels, table labels, equation labels, citations, bibliography command, and major environments.
3. Confirm that equations, numeric table values, figure paths, labels, and citations are preserved.
4. Compile with the project build command when tools are available. If compilation is unavailable, report that explicitly and provide the exact command to run.
5. Summarize only language-level changes and any unresolved author checks.
