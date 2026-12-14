# Paper Config Contract

Use this reference when creating or updating a paper pipeline that needs stable author, affiliation, correspondence, venue, abstract, keyword, funding, or acknowledgment metadata.

## When a configuration is needed

| Task | Source of metadata |
|---|---|
| Discuss an idea or call `research-logic` independently | None required. |
| Edit part of an existing draft or request `paper-audit` | Read the supplied sources; do not scaffold to satisfy a checklist. |
| Minimal initialization | `00_research_logic/intake.md` and `pipeline_context.md` or equivalents only. |
| Explicit full workspace | Use the single root `paper_config.json` (schema 1); the generator accepts partial input. |
| Adapt to a venue or build | Confirm required facts and class against the actual manuscript and venue; reuse the existing config where applicable. |

## Example partial input

```json
{
  "schema_version": 1,
  "title": "Study of seasonal variation",
  "language": "zh-CN",
  "venue": "",
  "authors": [],
  "affiliations": [],
  "correspondence": {},
  "abstract": "",
  "keywords": []
}
```

## Authority and preservation

- The full generator takes `--title` and optionally `--project-key` and `--paper-config`. Supply matching values. An existing project config wins over equivalent input and retains its original bytes. Reconcile conflicting fields explicitly or use a fresh destination. `--force` overwrites generated outputs; it does not arbitrate input conflicts or replace the config.
- New drafts render author names, affiliation IDs (mapped to name/address), optional email, abstract and keywords from that effective config. Preserve existing short title, correspondence, author identifiers, date and acknowledgments; do not infer unknowns or store secrets. Verify public contact details before release.
- Only explicit PRA or PRL (including the full English journal name) selects its APS/REVTeX layout. All other venues, including missing or undecided ones, get a neutral article draft, not a venue compliance claim. Existing physics configurations remain valid.
- An imported manuscript keeps its own preamble and title material, wherever declared. Compare supplied metadata against the source; ambiguous macros, affiliation mappings and missing values need author confirmation. Never regenerate an import's front matter from defaults. An unfilled config field does not erase a manuscript fact.
- Preserve user edits on ordinary reruns. Preview replacement separately: `--force` may refresh generated files but cannot claim an existing manuscript without a project config or turn a recognized import into an empty draft. Prefer a fresh output for reimport; compare with the original before adoption.


## Borrowed Writing-Workflow Principle

The external `research-writing-skill` pattern is useful as a staged-writing reminder: separate literature/context, outline, section drafting, polishing, figure/table captions, result interpretation, and reviewer simulation. In this skill, those stages become durable pipeline artifacts rather than chat-only prompts.
