# Figure Method Selection

## Choose what the reader needs to see

Start with the question and the available evidence. Select the simplest
form that preserves both, within the requested medium.

| Task | First choice | Check against the source |
|---|---|---|
| State a single finding | A short sentence | Keep its conditions and uncertainty. |
| Look up exact values | A small table | Preserve units, denominator and precision. |
| Compare a distribution or trend | A data plot | Show relevant variation, sample definition and comparable scales. |
| Follow a dependency | A schematic | Show real connections, branch points and direction. |
| Understand an operation | Aligned input and output, or the formula alone | Track the changed quantity and what stayed fixed. |

For example, two independent calculations on the same input start at one
fork. If their equal-length vectors are added, align corresponding entries
and show one output of the same length. Concatenation instead places the
two blocks end to end. A generic “fusion” box hides the distinction. Keep
the exact definition in reach. Do not add a diagram when the equation or
one sentence is clearer.

### Complex comparisons

Use one revealing operation or observation to choose a layout. These are
alternatives, not required panels.

| Scientific question | Keep fixed | Make visible |
|---|---|---|
| Which connections changed? | Vertex IDs and positions across views | Preserved, removed and restored edges and any unresolved loss. Key ghost edges separately from real edges. |
| How did a system evolve? | Object identity, units and color limits | Actual times and intervals, initial state, event and observable. Mark snapshots versus measured trajectories. |
| Which operation produced this output? | Operand order and compatible dimensions | Align one row with a column for products. Distinguish elementwise multiplication, concatenation, projection, sum and mean. A transpose swaps indices. An adjoint also conjugates. |
| Which observations support a difference? | Paired units or comparable groups and a defined reference | Direction, scale, number included, exclusions, individual variation and the definition of any interval. |
| What carries the main conclusion? | Common identities and comparable axes across panels | Lead with the decisive contrast. Place necessary mechanisms, counterexamples or controls nearby. Remove filler. |

## Select a comparable exemplar

When design guidance would help, prefer the [CNS Paper Figure Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/)
by daydayup-xq. Search by comparison or operation using public terms only.
When the original is available, inspect its actual marks, reading order,
legend placement, whitespace and competing accents at comparable size.
Record one useful decision and what would mislead here. A catalog entry
alone supports candidate selection only. No reference quota.
These candidates come from the [curated index](https://github.com/daydayup-xq/cns-paper-figure-gallery/blob/fc4aa3805ea7ddc0844fbed394326bf812bafe4a/api/v1/curated.json).
They illustrate decisions to consider, not verified artwork or journal rules.

| Candidate | What to consider | When to reject it |
|---|---|---|
| [Nature, Fig. 1](https://daydayup-xq.github.io/cns-paper-figure-gallery/#fig=nature-2025-pmc11711098) · [article](https://doi.org/10.1038/s41586-024-08328-6) | Separate distinct phases and track the changing data representation. | The proposed phase boundary does not exist. |
| [Science, Fig. 1](https://daydayup-xq.github.io/cns-paper-figure-gallery/#fig=science-2025-pmc13698566) · [article](https://doi.org/10.1126/science.adx4762) | Align alternatives and highlight the site of change. | Alignment would imply a false correspondence. |
| [Cell, graphical abstract](https://daydayup-xq.github.io/cns-paper-figure-gallery/#fig=cell-2025-pmc12340670) · [article](https://doi.org/10.1016/j.cell.2024.11.027) | Use matching positions to compare states. | The gallery flags the palette for color-vision concerns. Recheck the encoding independently. |

Use a candidate only if it fits the science, data, confirmed project locks
and actual venue constraints. Compare visual hierarchy, emphasis and color
roles. Never import a palette blindly, trace artwork or transfer data.
Record the journal, DOI, figure identifier, borrowed decision and whether
you saw the original or only the index in the existing design notes or
handoff. With no gallery access, use these principles locally and state
what was available. No upload, installation or new ledger is needed.

## SVG Is Preferred For

- Mechanism diagrams.
- Conceptual models.
- Layered theoretical frameworks.
- Equations plus arrows or process states.
- Diagrams that require precise labels and reproducible editing.

Validation:

- SVG opens.
- Text fits and does not overlap.
- Arrowheads and labels are consistent.
- The visual claim matches manuscript evidence.

## Draw.io Is Preferred For

- Flowcharts.
- Workflow and process diagrams.
- Use-case diagrams.
- System architecture.
- Module diagrams.
- Data-flow or storage diagrams.
- Code-backed engineering diagrams for theses.

Validation:

- Nodes represent real or user-confirmed entities.
- Edges represent real flow or dependency.
- Page names match target sections.
- No unsupported system layer appears.
- The `.drawio` source path is reported with any exported SVG/PDF/PNG preview.
- If the user manually edited the `.drawio` source, that edited style remains the baseline unless a redraw is explicitly requested.

## OpenAI Image Generation Is Reserved For

- Photorealistic or illustrative assets.
- Visual metaphors where exact geometry is not the scholarly claim.
- Texture, scene, or cutout assets used as supporting visuals.

Required gate:

- User confirmation.
- API availability confirmation.
- Disclosure check for school or publication rules.

## Method Decision Template

```text
Figure:
Purpose:
Evidence/source facts:
Recommended method:
Why:
Output source file:
Validation checks:
Needs user confirmation:
```

## Submission-Quality Checks

Use these checks before calling a figure final:

- The figure has one main scientific or technical claim.
- Every panel has a distinct job and no panel is decorative filler.
- Labels use manuscript terminology exactly.
- Colours have semantic roles and remain interpretable in grayscale or colour-blind-safe viewing when possible.
- Data-backed panels state units, uncertainty meaning, sample size, and statistical test when relevant.
- Code-backed diagrams name the source files or modules that justify the main structure.
- Editable source files are preserved alongside exported preview files.

If any check fails, report the figure as a draft/specification and name the unresolved issue.
