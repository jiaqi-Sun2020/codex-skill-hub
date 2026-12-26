# Rendered Figure QA

Use this reference after creating or revising any submission-quality plot, diagram, multi-panel figure, table-as-figure, or image plate. The goal is to inspect the rendered artifact, not only the source code.

## QA Loop

1. Export or render a PNG preview at the intended final size.
   - For plot-to-PPT workflows, also render a 1000–1200 px downscaled slide and apply [plot-to-ppt-scale-contract.md](plot-to-ppt-scale-contract.md).
2. Inspect the preview visually with `view_image` or an equivalent image viewer.
3. Check vector/editable exports separately when SVG/PDF/DRAWIO outputs are required.
4. Fix layout, fonts, labels, colour, and export settings in the source.
5. Re-render and inspect again.
6. Stop after the figure passes or after three failed loops; if three loops fail, reconsider chart type, panel density, or figure scope.

Do this loop before calling the figure final. For data plots, run this after applying `data-visualization-advisor.md`.

## Reader checks

Use the checks that apply to each figure or affected region. Record specific
misreadings and retest the smallest repair in the actual output.

1. **Main comparison.** Squint at a thumbnail for about three seconds. What
   dominates, and where is the key change? Compare with the intended reading.
   If an inset or decoration wins, lower its emphasis. This diagnoses hierarchy,
   not detailed comprehension. Label a self-check simulated. Report a human
   response only if a reader actually gave one.
2. **Relationships.** At placement size, cover the long explanations. Can
   positions, links and marks still convey the comparison or process? Replace
   redundant prose boxes with aligned objects or direct labels. Retain the
   short labels, conditions and legend needed to decode the evidence.
3. **Operation.** Trace one input through the most ambiguous step against
   its definition. Check branch independence, operand order, dimensions and
   output. Preserve the difference between matrix and elementwise products,
   summation and concatenation. An exact equation can suffice.
4. **Color.** State what each color encodes and why it helps. Check comparable
   panels for consistent units, ranges and direction. Disclose necessary
   scale differences. Inspect a grayscale version and check color-vision
   accessibility separately. Retain group identity with labels, positions,
   shapes or line patterns. Never recolor measured signals to force agreement.
5. **Typesetting.** Inspect visible math in each delivered format, including
   SVG labels and the placed page when available. Compare signs, grouping,
   indices, fractions, matrix boundaries, transpose versus adjoint and
   conditions with the source. Repair raw TeX, missing glyphs and clipping
   in the editable original, then re-export. Author source is allowed.
   Text scans and valid XML cannot establish correct rendering.

### Check a complex figure against its inputs

A magnitude can answer “which exceed the threshold?” while hiding which
are overpredicted. If direction matters, keep the population view and consider
a signed detail with a zero line, both thresholds and an explicit subtraction
order. Select the case by the stated criterion, identify post-hoc selection
and trace the same entity through time. Missing observation, zero baseline
and positive reference can coexist. Distinguish them visually. Opposite signs
alone cannot establish transport or causation. Check labels against unrounded
values and use a redundant encoding for grayscale.

For a changed panel, select a case where two plausible interpretations
would give different answers. Trace a removed connection, a changed time
point or an extreme observation into the rendered marks. Recompute a
small supplied example when the evidence permits. Compare the element
itself with the source, including direction, local labels, units, missing
cases and uncertainty. A correct record may accompany an incorrect export.
Inspect the assembled page at the intended width as well as isolated
panels. Keep the relevant before/after views and note the check performed
in existing QA notes. If the source, placement or viewer is missing,
name the outstanding check. Do not infer reader feedback from a screenshot.

## Programmatic Checks

When Matplotlib or another script generated the figure, inspect what can be checked deterministically:

- missing source files, empty data, or failed plot panels;
- text overlap using bounding boxes when available;
- warnings about missing glyphs, font fallback, or layout failure;
- SVG text editability (`<text>` exists when editable text is expected);
- PDF font embedding when tooling is available;
- raster preview dimensions and DPI metadata;
- final physical size compared with target width/height;
- SVG viewBox versus final PPT object ratio, including scale-x/scale-y anisotropy;
- main data-axes width/height ratio, peer-panel aspect consistency, and explicit colorbar-width reservation;
- declared final-size font/stroke metrics from the shared layout contract,
  distinguished from measurements of actual SVG/PPTX objects and the render;
- colorbar existence for continuous color encodings;
- duplicate panel labels or missing panel labels;
- non-empty QA issue lists from bundled scripts.
- declared font family and role hierarchy in the shared layout contract;
- declared legend, marker, and direct-label policy when the plot contains those elements;
- visible PPT caption sections and panel-to-annotation mappings when detailed-caption mode is requested.

Treat programmatic warnings as unresolved until inspected, not as harmless console noise.

## Visual Inspection Checklist

Inspect the rendered preview at the intended final width, then answer:

- Are all labels, ticks, legends, arrows, scale bars, panel letters, and in-panel annotations readable?
- Are any labels clipped, wrapped badly, hidden behind axes, or outside the figure boundary?
- Are Chinese characters, minus signs, Greek symbols, superscripts, subscripts, and units rendered correctly?
- Does any legend, colorbar, inset, annotation, or panel label cover data?
- Does a complete legend repeat the same identities already written at every curve end?
- Do dense curves carry markers with no declared sample or event meaning?
- Do equivalent roles use inconsistent font family, size, weight, or alignment across peer panels?
- Are panel labels aligned consistently and placed at the visual start of each panel?
- Are axes, baselines, and comparable panels aligned?
- Does any line/scatter axes rectangle look unintentionally tall or narrow even though the outer SVG is not stretched?
- Does the detailed reading order support the main comparison identified in the thumbnail?
- Does the figure still work in grayscale or for common color-vision deficiencies?
- Are category colors consistent across panels?
- Are continuous color scales perceptually appropriate and labeled with units/meaning?
- Are image panels free from distorted aspect ratios, missing scale bars, or unexplained crops?
- Do pale context signals, open markers, error bars, and fine annotations remain visible after downscaling and in grayscale?
- Does any panel look like decorative filler rather than evidence for the figure argument?
- When visible detailed captions were requested, is every panel explained exactly once in display order, with axes and every visible encoding defined?
- Are visible explanations native editable text, unclipped, and consistent with `caption.md` and speaker notes?

## Common Fixes

| problem | preferred fix |
|---|---|
| missing CJK glyphs or square boxes | choose an installed CJK font, refresh font cache if needed, set Matplotlib `axes.unicode_minus = False` |
| clipped text | increase margins, shorten labels, rotate only when necessary, or export with tight bounding box |
| legend covers data | move legend outside axes, use a shared legend, or direct-label lines/regions |
| legend duplicates direct labels | keep one identity mechanism and remove the redundant one |
| dense repeated markers create noise | remove markers unless sample locations or declared events require them |
| peer fonts are inconsistent | restore the locked role hierarchy from the shared layout contract |
| detailed captions overflow a PPT page | split into additional native-text caption slides; do not shrink below the minimum |
| dense tick labels | reduce tick count, abbreviate labels, split panels, or use horizontal bars |
| panel labels drift | place labels with a shared helper or figure-level coordinates |
| colorbar crowds plot | allocate a dedicated colorbar axis or use a shared colorbar |
| color-only encoding fails grayscale | add marker shape, line style, hatch, direct labels, or faceting |
| too many categories | split into panels or choose a summary figure plus supplementary detail |
| small-n aggregate hides data | show individual points and use robust summaries |
| one figure carries multiple claims | split figures or remove panels that serve a different argument |

## Vector And Raster Verification

For SVG/PDF outputs:

- open or inspect the file when possible;
- confirm text remains editable unless the venue requires outlines;
- confirm strokes, arrows, markers, symbols, and labels survive export;
- confirm hidden/off-canvas objects are not present;
- apply [figure-caption-contract.md](figure-caption-contract.md#artwork-versus-caption) rather than blanket deletion of necessary scientific annotations.

For raster outputs:

- confirm source resolution is sufficient at final size;
- avoid JPEG for line art, plots, and text-heavy figures unless a portal explicitly requires it;
- confirm no compression artifacts damage axes, text, or data marks.

## QA Result Format

Report:

```text
Rendered preview:
Preview inspected: yes/no
Visual QA result by inspected output: pass/fail/unverified
Reading evidence: simulated check, actual reader feedback, or untested
Programmatic checks:
Vector/editability checks:
Issues fixed:
Remaining issues:
Next action:
```

If visual QA is not possible in the environment, say so and leave the figure as draft or unverified rather than submission-ready.
