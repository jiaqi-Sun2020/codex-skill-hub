# Verify the source separately from the model

## Choose the evidence needed

- **Quick**: check options in one batch, then build a small proof (e.g. `--width 1024 --samples 8`). This is not a publication image.
- **Standard**: trace the source, verify the graph and saved model, render the requested final views, inspect each PNG at delivery size. Retain the source locator, input, key, report and actual scripts. Reuse successful views only when inputs and build identity match.
- **Strict, on request**: additionally compare an independently rebuilt scene/port table or perform relevant negative controls in fresh outputs. Running a full development suite is not a routine drawing step.

From the skill directory, on an existing Python 3.10+ installation:

```text
python -B scripts/semantics.py --constraints examples/splitter.constraints.json examples/splitter.json
python -B tests/semantics_test.py -v
```

Developer regression only: from this same directory, first build the splitter and relay examples with their respective keys, both styles, default beam radius, no pack. In a fresh background Blender with factory startup and disabled autoexec, use `--python-exit-code 1 -P tests/track_volume.py -- SPLITTER_BLEND RELAY_BLEND` with the two absolute scene paths. This exercises solver pairs, in-memory scene edits, a deliberately missing glyph and finite-volume controls without resaving either scene.

Multiple layouts may follow for the **same** key. One JSON record per layout; a mismatch exits nonzero. This fast path checks source predicates and internal semantic relationships only, not all ports, clearances, angles of incidence, meshes, rendering or physics. Use [Blender](runtime.md#run) for these drawings; pass `--constraints FILE` to build, verify and render. A build pins the exact external bytes by SHA-256. A missing or changed pinned file stops before delivery. Re-review and rebuild after legitimate changes. A digest detects drift, not truth, independence or tampering with both inputs.

## Author a small, independent key

Transcribe facts from an identified source, **not** the layout's own `expected` or solver output. Treat optical conventions, inferred geometry and unresolved details separately. If no trustworthy key is possible, use geometry-only mode; state what is unknown. Review [this example](../examples/splitter.constraints.json) with [its separate layout](../examples/splitter.json). Store UTF-8 JSON with `"version":1` and a nonempty `source` locator. Only include applicable nonempty sections. Unexpected section names are errors.

| Section | Meaning and example |
|---|---|
| `ports` / `parts` | Immediate destination by output, e.g. `{"X.T":"Y"}`; kind by ID, e.g. `{"Y":"lens"}`. Unlisted facts are not certified. |
| `reference_inputs` | For a two-input BS/PBS, independently specify which incoming **source port** defines T/R, e.g. `{"J":"M.R"}`. Compare the node's explicit `primary` (legacy default: first arrival); never reorder using the key. |
| `tracks` | Relay output to exact local route, e.g. `{"J.a":{"from":"M.R","in":0,"out":0.3}}`. A shared relay is not a crossbar. Paths and role transitions must respect this mapping. |
| `omissions` | Every intentionally unshown splitter output and every graphic cut needs a source entry, e.g. `{"S.R":"omitted","Boundary.end":"cut"}`. Without that evidence stop, even in partial mode. |
| `facts` / `relations` | Compare additional experiment-specific declarations as data only; see below. |
| `paths` | List of `{"nodes":["A","B"],"allow":[["hwp","qwp"],["qwp","qwp"]]}`. Contiguous in propagation direction, exact order; repeated kinds allowed. For optional devices or changed node identities choose a separate reviewed variant; no silent skipping. |
| `settings` | ID to rule (below). |
| `labels` / `unique_labels` | Accepted captions by ID, e.g. `{"X":["PD₃"]}`; list of scopes, e.g. `[["X","Y"],["P","Q"]]`. Compare index digits and whitespace canonically there. No global ban on repeated type labels. Give independent scopes for local numbering. |
| `channels` / `roles` / `wavelength_nm` | ID.port to display channel, experimental function, or positive wavelength respectively. Layout `beam_info` e.g. `{"L.out":{"role":"probe","wavelength_nm":635}}`. A color does not imply a role or wavelength. |
| `transitions` | List of `{"from":"L.out","to":"X.T","allow":[["probe","sample"]]}` for adjacent outputs with explicit roles. No blanket display-channel continuity. |
| `zones` | Label to `{"basis":"center","include":["X"],"exclude":["Y"]}`. Closed layout XY rectangle. Specify one or both lists. Membership in other/nested zones is unrestricted. Projected membership and full solids need separate review. |
| `bodies` | Name to two prism turn IDs, e.g. `{"turn":["U","V"]}`. Declare the matching `body` on both nodes. Check direct adjacency and local span × scale against center distance. Independent prisms have no implicit pairing. |

**Settings:** layout `angle` is degrees. A fixed rule `{"unit":"deg","values":[15,45],"tolerance":0.01}` permits only the listed alternatives within absolute tolerance (default zero). For radians use `rad` for values and tolerance; no implicit periodicity. A free `{"symbol":"φ/2"}` requires layout `"setting":"φ/2"` without a numeric angle. For an assigned symbol include `"bindings":{"φ":60}` in both the rule and node and `"angle":30` in the node. Bindings are degrees. Only a single identifier optionally divided by a positive numeric constant can be evaluated. Unsupported arithmetic must be reconciled manually, never executed. Give the free symbol a matching human-readable caption; use `labels` when exact display matters. Unspecified dial marks are illustrative, not inferred settings.

## Limit the scope explicitly

See the [independent relay key](../examples/relay.constraints.json). By default a key may cover only some values. Add `"strict":["ports","settings","wavelength_nm"]` to **the external key** for an exhaustive comparison of those fields. Supported scopes: `parts` (ID to kind), `ports`, `channels`, `roles`, `wavelength_nm`, `settings`, `reference_inputs`, `tracks`, `omissions`, `facts`. A strict field with no key entries allows **no** such values. This is distinct from commissioning a strict drawing review. Never fill a missing value by inference from the test layout.

- A missing expected value or conflict fails. An extra value fails only inside the closed scope (omissions always require evidence). Read `matched`, `missing`, `extra`, `mismatch` and `unverified` by field; errors such as invalid bindings or geometry can stop earlier. `unknown` identifies absent roles, wavelengths or dial settings, not evidence of their physical absence. Do not insert placeholders. On the layout only, mark deliberate illustrative values with e.g. `"illustrative":{"roles":["A.out"]}`; these are not certified and cannot overlap a sourced value or bypass strictness.
- Use the layout's `facts` map for user-named counts, mappings, visible scope or conditions. The key independently specifies exact JSON values (including lists/maps), `{"one_of":["full","detail"]}`, or `{"value":4,"unit":"mm","tolerance":0.02}` against layout `{"value":4,"unit":"mm"}`. Relations such as `[{"left":"gap","op":"lt","right":"limit"}]` require two same-unit quantities; only lt/le/eq/ge/gt. No expressions, unit inference or implicit physics. A relation alone does not certify either operand. A declared count, loss convention or label does not measure the actual pixels or prove experimental correctness: verify the underlying drawing separately. Bind routes to actual parts/ports/tracks when applicable.

## Read the result

Use `labels` to independently specify the permitted visible text for scientific settings and materials. Include any generated degree suffix. For example a model can say `setting: φ/2` while displaying the wrong formula. Checking the setting does not check the text. No requirement to label every part: report missing evidence instead. Keep source versions separate when a legacy illustration uses a different caption convention.

- `execution` describes the command: PASS, WARNING with review notes (including prism contacts), or FAIL. `source_checks` is independent: PASS only for named predicates, FAIL for rejected predicates, UNVERIFIED without evidence or when not reached. Read `coverage` and `not_checked`; partial sections are not blanket approval.
- `scope: partial` flags uncovered entries, including critical captions. Even a match for every listed field says nothing about omitted types of checks. Full port coverage does not verify component types. Check `parts` and `paths` independently. Source angles, assignments and wavelengths reject booleans; scientific tolerance is explicit.
- Schema 2 checks dial pose, hardware ownership and the evaluated beam core. A generated drum needs centered, noncollapsed ends joined by closed quad walls. Triangulation does not excuse displaced or collapsed rings or open seams. Unsupported topology goes in `unsupported_core_meshes` with `finite_mesh` UNVERIFIED even when basic extent checks pass. Do not certify arbitrary remeshing.
- New builds check each legend swatch's origin **and evaluated bounds center** against its slot. Check role and channel on the evaluated mesh's **used** faces, not the selected slot or a display name. Display material renames and palette changes are allowed. Older schema 2 scenes still check stored pointers; without independent material tags and swatch anchors, `channel_bindings` remains UNVERIFIED, as for schema 1.
- Require one enabled render layer containing the optical faces, paths, annotations and declared dial marks together. Stop on enabled material overrides or different viewport/render modifier switches on these objects: viewport evaluation cannot establish their rendered assignments. Viewport-only hiding is not render exclusion. Check camera flags and reject edge-on lettering under the generated orthographic camera. Clean images hide annotations **after** verification. Inspect final pixels separately for actual color, compositing, occlusion and legibility.
- New scenes: check actual FONT content/owner, slot, optical face ID/finish, indicated dial, prism geometry/parent, ray metadata and relay anchors. `obstruction` separates centerline, surface and containment against tagged hardware; pairs identify broad-phase candidates. A blocker stops the run; subsequent checks remain unverified. The closed convex polygonal core includes end caps. Plane separation within 1e-5 scene units treats tangency as contact, not penetration. Check reverse enclosure via oriented solid angle, not a convex hull of a bore. Open or ambiguous solids without proven intersections remain unverified. This excludes halos, optical surfaces, arbitrary untagged meshes, manufacturing tolerance and physical propagation. Legacy scenes have only partial checks.
- `pixel_review` samples the actual rendered PNG. Label rectangles report RGB range; paths compare centers to both sides, recording median, low samples and weakest point (pixel x,y from lower left). Add `{"pixel_review":{"alert_below":0.04}}` to an override for a task-specific 0–1 warning level; default alerts on flat/missing samples. Contrast may come from unrelated detail. Inspect every image for occlusion, text association and missing strokes. A fallback-outline check can flag missing symbols but does not prove typography.
- `visual_review` starts UNVERIFIED. Record human image findings separately: readability, shadow/glare, ownership and orientation of symbols, visibility of connections, label associations and projected zone membership. Do not convert a successful render, a source match or a negative control into scientific certification.

## V2 evidence and readback

See the synthetic keys for [merging](../examples/shared.constraints.json) and [incidence](../examples/incidence.constraints.json). Use `functions` for explicit functions, `specifications` for each listed part's complete declared map of stage, depth, aperture, ratio, material, loss and displacement (only present keys), and `notices` for exact scan/omission notes. Pin the actual `tracks` including any common exit arrivals, and each omitted shared branch as `part.exit.R` or `part.exit.T` → `omitted`. Pin membership via parts, ports and tracks, not label similarity. Declare only exhaustive scopes strict. Unknown means not supplied, not a numeric zero.

Both keys bind display channel names to output ports independently of roles and colors. Verify captions separately: missing references for shared blocks, splitters and compensators stay unverified. Splitter incidence defaults to `face: -1` on either side of comparison; this does not relax the byte lock on the source file.

The solver follows reachable **ports** through declared tracks, including merged arrivals. A shared housing cannot feed a disconnected lane. A fed loop is not itself an error. On reopen, native eight-corner rectangular optical blocks must retain a closed outward shell (quads or split triangles), not just the right bounds. This does not certify arbitrary replacement meshes or physical transmission.

On v2 native builds compare reopened child counts, ownership, evaluated local extents and surface/material signatures with the build record, in addition to the existing path, dial, caption and collision checks. This catches drift, not an originally wrong design, a forged record, every mesh edit or arbitrary shader graphs. Imported meshes are not native specifications. For regression use fresh v2 dual-view shared, incidence and atlas files, in that order, with Blender background `-P tests/scientific_v2.py -- SHARED.blend INCIDENCE.blend ATLAS.blend` (same security flags as in [runtime](runtime.md)). Run `python -B tests/semantics_test.py` separately. Do not treat atlas example angles or dimensions as source facts.

## Studio review

Part captions use the projected run and housing, not device order. An outward,
consistent side is a preference, never a reason to move optics, reorder ports,
omit text or cross a beam. Placement uses evaluated ink bounds; supply a suitable
font for unsupported characters. For Greek text without a requested face the
builder tries bundled math then mono outlines, scaling to the default cap height.
Check counters, subscripts, and mixed degree/symbol strings at the intended size.

Read back caption text, owner, slot, alignment and text offsets. Stop on
detected missing glyphs, identity drift, cropping, overlap or foreground
blockage. The orthographic ink test samples face
centers against geometry, not shader opacity or final contrast. Check both
views yourself. `annotation_check.placement_review` lists build-time side
changes and tight spacing for review, not proof of misattribution. Trace each
label to its own device, especially at bends and between parallel paths.

Compare the PNG at intended slide and paper sizes, including grayscale: check oblique rings against same-color beams, transparent edges, miniature identity and chemical subscripts. For a standalone atlas check the last row against the platform too. If names are too small or shapes indistinguishable, enlarge or show groups separately; do not rely on color alone. Atlas readback checks specimen and caption structure, not scientific identity or pixel readability.

Inspect a new build with `verify` as well as viewing the PNG. A camera-hidden optical face or a reversed, detached or missing required direction arrow stops verification. Readback compares the evaluated cone's narrow end with its actual propagation segment. No arrow is expected on internal relay spans, short spans or when disabled. Older files without segment markers are checked for visible contradictions but `arrow_bindings` stays UNVERIFIED: absence may be intentional. A graphic cut has no mechanical mount.

The studio compares projected miniature positions with their captions, effective saved pixel sizes and sample counts, shaft location, active shader connections and halo/core proportions. These are review signals, not physical measurements. A render override may change final pixels: check the per-view PNG dimensions and pixel samples separately. For developer regressions run `-P tests/studio_regression.py -- SPLITTER_BLEND` in a fresh background Blender on a newly generated default two-view splitter with arrows and type key.

Start from the source graph only. Both views share full-resolution hardware; vary illumination, platform and label contrast. Search oblique projections for readable faces, clearance between housings and unambiguous routes. User or project `yaw`, `elevation`, `height` or `ratio` overrides can flatten the image or waste space: compare a proof without that override before blaming geometry. The type key uses camera-space copies of real mesh data, not extra optical ports. It shows examples of form, not dial settings. Use `"component_legend":false` to omit those miniatures if the figure does not need them; `--clean` hides annotations after verification. Keep long titles and commentary outside the apparatus.

Read each view's `appearance` separately from the scientific checks. CHECKED means only that the generated studio passed the recorded structural heuristics. REVIEW calls for inspection, not a physics verdict; old scenes without markers remain UNVERIFIED. Inspect the actual PNG at reading size and close up: mounts touching ground and casting shadows, dimensional fittings, metal highlights distinct from glass, continuous paths even under reflections, clear glyphs and matching miniature ownership. Check group outlines, both styles' device scale and comparable detail. Reframe or relight when needed; do not imply an undeclared polarization, angle, connection or power through decoration.

These screens assume generated meshes and shaders. They sample the primary material, camera, render settings and key light/shadow switches before rendering. They do not measure actual optical throughput, typography, all node edits, every contact shadow, final pixel occlusion or the visual quality of arbitrary custom assets. An image retouched after rendering needs a new review.
