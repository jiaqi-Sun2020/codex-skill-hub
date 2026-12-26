---
name: research-html-report
description: Present a research finding, negative result, plan, or paper as a standalone HTML report (研究简报、单项结果汇报、离线公式、可打印报告). Use for visual research briefs, experiment summaries, printable academic pages and HTML with offline equations, figures, tables or citations. Accepts research-logic and experiment-design outputs or a single supplied result.
---

# Research HTML Report

## Purpose

Start with the question the reader needs to answer. Show the finding or
proposal, the evidence needed to read it and the limit that could change the
interpretation. Include only the parts that serve that purpose.

For a Pipeline report, carry forward the [after-analysis decision](../../workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#after-analysis) where it affects interpretation or next steps.
Mark an absent decision open. Return a separate request to resolve a research
question to the Pipeline if in use. Rendering alone never reopens research.
A standalone report needs no Pipeline.

- Keep the HTML self-contained. Use external assets only with explicit permission.
- Never invent metrics, citations, data or image URLs. Identify a specific missing
  source or check where needed. Omit unrelated empty sections.
- Use a sentence for one result, a table for exact lookup, a plot for a pattern,
  a diagram for relationships. Give repeated items a common layout only when
  readers need to compare them. Use semantic HTML and embedded responsive CSS.

## Acknowledgements

This skill is inspired by:

- HTML-first thinking from [nexu-io/html-anything](https://github.com/nexu-io/html-anything).
- PubCSS-style academic HTML publishing ideas: semantic structure, counters, printable pages, figure/table/equation numbering, and citation-aware markup.

Do not copy either project's source text, branding, or stylesheet wholesale.

## Report Modes

For a short brief, a specific title and one bounded finding with its source
can be enough. Keep a negative result visible. Never add a contribution,
risk list, status card or next step just to fill the page. A group of independent
statuses may merit a table or cards. Preserve a requested structure.

For a plan, connect the question to the proposed change, comparison and
decisive check. Distinguish expected outcomes from measurements. Explain a
novelty claim only if its comparator, source and validation path are available.
Add risks or decisions where they affect what should be done next.

For a paged oral briefing, give each screen one question and one visual focus:
a conclusion, a key figure, or a comparison (several aligned panels can be one
comparison). Lead the eye from the question to the relevant mark to the answer.
Keep decisive limitations visible; put calculations and lookup tables below
the focus. Use labels, shapes or line patterns as well as color; if everything
is bold, nothing stands out. Do not add speaker notes to an ordinary report
just to satisfy this presentation convention.

For a publication-style report, follow the supplied venue or document format.
Use its front matter and section order, number referenced items consistently,
and set `@page` and `@media print` rules. Check pagination with actual
captions and equations. Supply real citations or identify the gap.

## Equations offline

- Keep editable TeX in the author source. The reader must see typeset math on
  first load, offline and in each requested export. Do not expose commands or
  delimiters in prose, expanded details, tables, captions, SVG labels, tooltips
  or accessibility labels. Keep a requested source listing separate.
- Simple indices can use `sub` and `sup`. For structured expressions use native
  MathML supported by the target viewer, a bundled renderer, or an equation
  typeset to verified local vector artwork with a meaningful text alternative.
  In SVG, use positioned glyphs or verified paths. HTML math scripts may skip
  SVG text. A remote renderer requires permission and a working offline version.
- Define unfamiliar symbols near first use. Align multi-step expressions by
  operation when that helps. Keep conditions, units and operator order visible.
- Open the finished file with network disabled and cache empty. Check narrow
  and intended widths, then inspect the applicable print/PDF pages after fonts
  and equations settle. Compare actual glyphs to the definition, including
  fraction extent, index attachment, matrix grouping, transpose, signs and
  conditions. Check line breaks and clipping. If rendering fails, change the
  representation and retest. Mark any unviewed surface unverified. A source
  scan alone cannot pass this check.

For a numerical example, recompute one informative case from the supplied
operands and compare the displayed operation, units and result with the prose.
Test a case where the wrong operation yields a different value. For example,
a zero sum also gives a zero mean. Check the denominator and the overbar
separately and use a nonzero control in a test copy only. Never alter reported
data for a demonstration. At screen and print size check for hidden, transparent
or clipped math even if its markup is present. Inspect expanded reader controls
and visible unformatted indices. Keep source annotations separate.

## Diagram Rules

Show a mechanism only if positions or marks help explain it. Keep the input
recognizable, mark what changes, and follow the output through the actual
dependencies. Draw independent branches side by side. Distinguish a sum
from concatenation, and training loss from a prediction. Keep the exact
formula nearby when the drawing suppresses detail.

Prefer inline SVG with short direct labels. Cover the explanatory sentences
and check whether the marks still express the relation. Keep labels needed
for decoding. Put interpretation in the caption or text once. For each
color, identify the object, scale or emphasis it encodes and why. Preserve
that meaning within the comparison and test the same reading in grayscale
with labels, line patterns, shapes or position.

## Chart and SVG Label Rules

Charts must be readable without text collisions.

- Reserve explicit label space before drawing bars, lines, nodes, or axes. For horizontal bar charts, keep a dedicated left label column and start the plotting area far enough to the right.
- Do not draw shapes on top of labels. If labels and shapes share an SVG, either render labels after shapes with a non-overlapping background or, preferably, separate the label column from the plotting area.
- Split long labels into short role/name text and secondary detail text. Do not force long labels into one SVG text node when they can overlap bars, values, ticks, or captions.
- Keep value labels inside the SVG viewBox. If a value label may overflow the right edge, shorten it, move it inside the bar, or increase the right margin.
- Add a caption or legend that explains label columns, color encodings, axis origin, and any scaling choices.
- Before finishing, inspect generated SVG coordinates: text x/y ranges, plot start, axis ticks, and value labels must not occupy the same visual space.

## Table Rules

Tables must be readable research artifacts.

- Use meaningful captions that explain the claim or evidence summarized.
- Do not use wide `letter-spacing`, forced all-caps, or decorative tracking in table headers.
- Preserve readable headers such as `Evidence Needed`, `Success Criterion`, and `Claim Supported`.
- Use `letter-spacing: 0`, normal casing, and natural wrapping.
- Explain non-obvious columns in the caption or a short note.
- Preserve the comparator, units, uncertainty and sample definition where relevant.

## Reading a figure or table

Define unfamiliar terms where they first matter. Attach the key to the marks
it decodes. Keep a standalone caption intelligible when detached from the
body. Avoid narrating every label again in the surrounding paragraph.

For a key visual, point to the marks that answer the question and show how to
read them. In a process diagram, follow one input through an operation to its
output; in a distribution, read the pattern against the axes or map legend.
For a comparison, identify what differs, what is held in common and which
values to compare. Use comparable scales, units and denominator definitions; disclose
unmatched conditions rather than attributing a difference to just one change.

Distinguish a teaching example, a theoretical calculation, an observed result
and an unchecked proposal. Give the source and conditions beside the claim.
If several real configurations matter, put a compact lookup table below the
visual with the sourced settings, selections and results; mark missing entries
unverified instead of borrowing example values. State what the comparison
establishes and what it leaves open; agreement in one pair is not universal agreement.

## Claim Discipline

State what was derived, observed or proposed and under which conditions.
Use causal language only where supported. A plan may name the outcome that
would weaken a claim. A completed experiment should report what actually
happened, including null or conflicting observations.

Preserve the author's distinctions. For example, in a continuous-time quantum
walk with event updates, separate evolution between events from the correction
at an event. Retain the supplied before/after indices in the typeset equations.
Use that sequence only when the model specifies it.

## Output Requirements

For a local revision, change only the named passage or figure; full-report
requirements below are not a reason to rebuild. Flag a conflicting premise
outside the edit instead of silently changing it. Preserve existing anchors,
navigation, keyboard controls, note text and placement, storage keys, summaries and exports
where present. Compare untouched regions before/after. For style or event
changes, also check that selectors and handlers affect only the
target, even if declared inside it. If a shared rule or script must change,
explain its reach and get confirmation first. To claim interaction still works,
test navigation and a note's save, reload, summary and export as
applicable in an isolated copy; markup alone does not verify persistence.

For a new report, write a complete file, usually `reports/<topic-name>.html`.
Create parent directories as needed. Include an acknowledgement footer only
when requested or when explaining HTML generation. Return the path, finding
or decision, and verification limits.

## Quality Checklist

- Squint at a thumbnail for about three seconds. Can you locate the main
  comparison or change? Reduce competing emphasis if it is hard to find.
  Describe a self-check as a simulation. Claim a reader test only if performed.
- At reading size verify evidence, conditions, units and uncertainty against
  the source. Check labels, legends, table headers and diagram dependencies.
  Keep decisive caveats visible.
- Read the headline, standalone chart and conclusion separately. Confirm
  the same comparator, aggregation level and scope. Label a selected case
  and keep the population result visible. A lower mean need not imply that
  every case improved or that a separate acceptance rule was met.
- Inspect the delivered layouts and equations as above. Check anchors,
  controls, page breaks and numbering where applicable. For a local edit
  limit checks to the affected content and its dependencies.

## Standalone example

This synthetic pair illustrates cancellation. The measurements belong only
to this example. Replace them with verified inputs in a real report.
The MathML needs no script or network.

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>两次配对测量的平均误差变化</title>
  <style>
    body { margin: 0; color: #192735; background: white; font: 1.05rem/1.8 system-ui, sans-serif; }
    main { max-width: 36em; margin: auto; padding: 2em 1.2em; }
    h1 { font-size: 1.6em; line-height: 1.35; text-wrap: balance; }
    p { text-wrap: pretty; }
    h1 span, .unit { display: inline-block; }
    math[display="block"] { font-size: 1.22em; margin: 1.2em 0; break-inside: avoid; }
    @page { size: A4; margin: 18mm; }
    @media print { body { font-size: 11pt; } main { padding: 0; } }
  </style>
</head>
<body>
  <main>
    <small>教学示例 · 合成数据</small>
    <h1><span>误差一增一减，</span><span>平均差为零</span></h1>
    <p>两次测量中，方法 A 的绝对误差分别为 2 和 <span class="unit">4 毫米</span>，方法 B 均为 <span class="unit">3 毫米</span>。</p>
    <p>记绝对误差为 <math><mi>e</mi></math>，每次用 B 的误差减去 A 的误差。</p>
    <math display="block">
      <msub><mi>d</mi><mi>i</mi></msub><mo>=</mo>
      <msubsup><mi>e</mi><mi>i</mi><mi>B</mi></msubsup><mo>−</mo>
      <msubsup><mi>e</mi><mi>i</mi><mi>A</mi></msubsup><mo>,</mo><mspace width="0.5em"></mspace>
      <mi>i</mi><mo>∈</mo><mo>{</mo><mn>1</mn><mo>,</mo><mn>2</mn><mo>}</mo>
    </math>
    <p>上标表示方法，下标表示测量次序。差值和均值都以毫米计。</p>
    <math display="block">
      <mrow>
        <mo>[</mo><mtable>
          <mtr><mtd><msub><mi>d</mi><mn>1</mn></msub></mtd></mtr>
          <mtr><mtd><msub><mi>d</mi><mn>2</mn></msub></mtd></mtr>
        </mtable><mo>]</mo>
        <mo>=</mo>
        <mo>[</mo><mtable>
          <mtr><mtd><mn>3</mn><mo>−</mo><mn>2</mn></mtd></mtr>
          <mtr><mtd><mn>3</mn><mo>−</mo><mn>4</mn></mtd></mtr>
        </mtable><mo>]</mo>
        <mo>=</mo>
        <mo>[</mo><mtable>
          <mtr><mtd><mn>1</mn></mtd></mtr>
          <mtr><mtd><mo>−</mo><mn>1</mn></mtd></mtr>
        </mtable><mo>]</mo>
      </mrow>
    </math>
    <math display="block">
      <mover accent="true"><mi>d</mi><mo stretchy="true">‾</mo></mover><mo>=</mo>
      <mfrac>
        <mrow><msub><mi>d</mi><mn>1</mn></msub><mo>+</mo><msub><mi>d</mi><mn>2</mn></msub></mrow>
        <mn>2</mn>
      </mfrac><mo>=</mo><mn>0</mn>
    </math>
    <p>两个差值恰好抵消。仅凭这两次测量，无法判定两种方法等效。</p>
  </main>
</body>
</html>
```
