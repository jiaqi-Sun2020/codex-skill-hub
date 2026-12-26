# Visual computing

[中文](README.md) | [Repository overview](../README.en.md)

`60-visual-computing` contains reusable Skills for real-time web graphics and offline
Blender illustration. They cover 3D optical schematics, GSAP animation,
performance, and reproducible validation; they do not replace astronomy questions,
physical simulation, or a project's existing animation-library choice.

## Current Skill

| Skill | Purpose | Boundary |
|---|---|---|
| `blender-optics` | Reconstruct editable 3D beam paths from figures, sketches or text, check saved scenes and render light or bench views. | Requires local Blender; third-party assets are optional. Geometry checks cannot establish experimental results. |
| `celestial-body-formation-skill` | Build, improve, or audit real-time web visuals for planets, stars, neutron stars, black holes, their surfaces, and emitting structures from first principles of geometry, energy, time, and sampling. | Not for astronomy Q&A, and never present a visual approximation as a scientific simulation of celestial formation or evolution. |
| `gsap-core` | Use the GSAP core tween, easing, stagger, defaults, and responsive-animation APIs. | Use only where GSAP is chosen or needed; do not replace an existing animation library. |
| `gsap-timeline` | Sequence multi-step animation with timelines, position parameters, nesting, and playback. | Do not treat chained independent delays as reliable choreography. |
| `gsap-scrolltrigger` | Build scroll-triggered, pinned, scrubbed, and parallax-style animation. | It owns scroll interaction only; the host framework still owns unmount and layout-change handling. |
| `gsap-plugins` | Register and use interaction, SVG, text, physics, and easing plugins. | Do not generate private registries, `.npmrc`, or authentication tokens. |
| `gsap-utils` | Map, clamp, interpolate, randomize, snap, and handle collections with `gsap.utils`. | Utilities do not replace product state, accessibility, or interaction design. |
| `gsap-react` | Use `useGSAP`, refs, scope, and cleanup in React or Next.js. | Do not apply React lifecycle patterns to Vue or Svelte. |
| `gsap-performance` | Prefer transforms, batching, and bounded `will-change` to reduce jank. | Verify performance guidance on the target page and device. |
| `gsap-frameworks` | Manage mount, selector scope, and unmount cleanup in Vue, Svelte, and other non-React frameworks. | Use `gsap-react` for React. |

## Use and boundary

For optical diagrams, read [`blender-optics/SKILL.md`](blender-optics/SKILL.md) directly. Without independent source evidence, report only what was checked and leave source agreement unverified.

For celestial web visuals, read [`celestial-body-formation-skill/SKILL.md`](celestial-body-formation-skill/SKILL.md) first. It binds spatial, energy, temporal, and sampling relations to the actual entry point, device, and evidence. Visual approval, runtime evidence, and scientific conclusions remain independent facts.

The celestial Skill's public references describe general rendering choices and adversarial verification. The stellar-prominence and neutron-star material pages provide reusable rendering representations, generation order, and verification boundaries only; they do not turn a visual reference into a scientific model. The GSAP Skills route by core API, timeline, scroll, plugins, utilities, framework, and performance; they do not install dependencies, rewrite bundler configuration, or override the animation library selected by the user. Project-specific cases, machine paths, internal build records, and conversation material are intentionally excluded from this category and must not be restored to the public repository. Trace a particular project only inside its authorized workspace.

## Blender Optics examples

| Sample 1 | Scientific Light | Optical Bench |
|---|---|---|
| Synthetic beam path · 3200 × 1821 | ![Light optical schematic](blender-optics/examples/sample-01/optics/light.png) | ![Dark optical schematic](blender-optics/examples/sample-01/optics/bench.png) |
| Component atlas · 3840 × 2853 | ![Light component atlas](blender-optics/examples/sample-01/atlas/light.png) | ![Dark component atlas](blender-optics/examples/sample-01/atlas/bench.png) |

[Notes and constraint scope](blender-optics/examples/sample-01/index.md) · [Editable optical scene](blender-optics/examples/sample-01/optics/optics.blend) · [Editable atlas scene](blender-optics/examples/sample-01/atlas/atlas.blend). Both use native models and can be edited as separate copies in Blender 4.5 LTS. The atlas implies no connections; the synthetic diagram establishes no experimental or physical simulation result.

## Sources and license

The public `blender-optics` examples use native models and contain none of the optional Ryo Mizuta Graphics component pack. The optical scene packs Blender's bundled DejaVu Sans Mono, with font notices retained in a scene text block; see the example notes.

The celestial Skill was imported from a local Codex Skill at the user's direction.
Its `references/` cite [PBRT](https://www.pbr-book.org/) and the
[WGSL specification](https://www.w3.org/TR/WGSL/) as methodological sources;
neither implementation nor documentation was copied from them.

The eight GSAP Skills were imported with user confirmation from [GreenSock's
official `gsap-skills` project](https://github.com/greensock/gsap-skills); only
their `SKILL.md` execution contracts are retained. That upstream project declares
MIT, and this category retains its [MIT notice](GSAP_SKILLS_LICENSE). This does
not alter or replace the GSAP runtime's own license or dependency requirements.

Relicensable repository content is covered by the root [MIT License](../LICENSE);
external materials retain their own terms.

## Verification

Run from the repository root:

```powershell
$skills = @('blender-optics', 'celestial-body-formation-skill', 'gsap-core', 'gsap-timeline', 'gsap-scrolltrigger', 'gsap-plugins', 'gsap-utils', 'gsap-react', 'gsap-performance', 'gsap-frameworks')
foreach ($skill in $skills) {
  python -X utf8 -B "$env:CODEX_HOME\skills\.system\skill-creator\scripts\quick_validate.py" ".\60-visual-computing\$skill"
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
```

Run the Blender-independent semantic regression from the repository root:

```powershell
python -X utf8 -B ".\60-visual-computing\blender-optics\tests\semantics_test.py"
```

The Skill's runtime and validation references define Blender readback, rendering and developer regressions. Remote offline semantic checks do not replace Blender or image acceptance.
