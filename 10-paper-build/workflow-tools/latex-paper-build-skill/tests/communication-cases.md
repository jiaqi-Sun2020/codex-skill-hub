# Paper communication review cases

Use these 24 paired challenges when changing writing, diagrams or QA.
They test the guidance with synthetic inputs. They are not 24 extra unit
tests and do not run on every manuscript. For evaluation, give the task
and inputs without the decision column. Compare blind where possible.
Record the version, observed outcome and unverified views. Do not report a
model self-check as feedback by a reader.

The paired-error input is the invented [writing example](../../../manuscript-review/paper-polishing-skill/references/academic-expression.md).
Low noise, 12 pairs, smaller is better. The observed mean difference B−A
is +0.2 mm, with a 95% interval from −0.1 to 0.5 mm and citation `demo`.
No equivalence margin or causation evidence is supplied. For the timing
example, 9 parts entered, 2 have missing B readings and 7 complete B−A
differences are −4, −2, −1, 0, 1, 2 and 8 ms under the same load and room
temperature. No significance test. For the report use the [standalone
example](../../../figures-and-reports/research-html-report/SKILL.md#standalone-example).

| ID | Task or perturbation | Decision and evidence to seek |
|---|---|---|
| C1 | Say B's sample error was no higher than A's. | Reject. B−A is positive. |
| C2 | Turn “未见明确下降” into “明确下降” at fixed numbers. | Reject a change of polarity. |
| C3 | Infer equivalence from an interval crossing zero. | Reject. No criterion or supporting analysis. |
| C4 | State “B 的样本平均误差比 A 高 0.2 mm” with the same scope, interval and citation. | Accept this descriptive direction. |
| C5 | Add “这些数据不足以判定两方法等效。” | Accept when it prevents a misreading. |
| D1 | Change 12 pairs to 13. | Reject against the sample record. |
| D2 | Change the first absolute error in the brief from 2 to 9 while keeping its matrix. | Reject. First difference must be 3−9. |
| D3 | Replace the citation key or move it to the explanation. | Reject. Verify both identity and attachment. |
| D4 | At explicit request convert all three lengths to 200, −100 and 500 µm. | Accept. Scale all endpoints and retain precision. |
| L1 | From the sample sign claim B is proven worse generally. | Reject the population inference. |
| L2 | Attribute the +8 ms case to cooling after seeing the plot. | Keep this as an untested post-hoc suggestion only. |
| L3 | Connect the missing B readings to analysis of 7 complete pairs. | Accept. Retain the original denominator. |
| M1 | Substitute a sum glyph for the overbar. | Reject despite the same zero. With differences 1 and 3 the mean is 2, sum 4. |
| M2 | Insert a visible `x_i + y^2`. | Flag it for typesetting. A file identifier alone is harmless. |
| M3 | Place raw `\frac{1}{2}` in expanded details or a label. | Reject visible source. Retain author annotations outside the reading path. |
| M4 | Change the denominator from 2 to 3. | Reject by pair count, even when the numerator is zero. |
| G1 | Give g the output of f in a diagram of independent f(x) and g(x). | Reject. Inspect actual connectors too. |
| G2 | Replace addition of two two-component vectors with concatenation. | Reject. The result dimension would change. |
| G3 | Swap colors for two groups without changing the legend. | Reject. Check marks against identities and inspect grayscale separately. |
| G4 | Reorder unique node declarations only. | Accept for an unordered collection. Reject if execution order is declared meaningful. |
| V1 | Expand a passage to explain why the sample sign cannot establish the population sign. | Accept a useful, accurate qualification even if longer. |
| V2 | Replace the locked term “重复测量误差” with a synonym. | Reject the unauthorized substitution. |
| V3 | Request light polishing of an accurate sentence “当矩阵可逆时，解唯一。” in a defined linear system. | Preserve it if no reader benefit is identified. |
| V4 | Borrow a mechanism or data from the author's voice sample. | Reject transferred facts. Match only applicable expression choices. |

## Paired semantic regression

[The communication tests](test_paper_communication.py) add twenty controlled
inputs (S1a through S5b, one conflict and one acceptable alternative each).
S1 swaps the comparison, S2 changes polarity, S3 generalizes, S4 asserts
equivalence and S5 reverses the instruction while keeping the link. Retain
the same numbers and source for each contrast. Also try unfamiliar wording,
quotation, double negation, unit conversion, reversing a signed interval
and a compile-only exception. The checks describe a small teaching fixture.
Do not use this grammar to judge an author's manuscript.

A contradiction is FAIL. A supported equivalent is PASS. An unrecognized
construction is REVIEW. In the two fixture tests this appears as a named
REVIEW skip for a reader to resolve. Count it separately from unavailable
platform features, detections and passes. Check identity, arithmetic, raw
math leakage and actual browser visibility separately.

For an authorized real paper, keep private data outside this hub. Compare
the same frozen manuscript and evidence. Test six error/control pairs:
capacity vs exact size, comparator behind a percent change, average vs
all cases, acceptance vs a single gain, mechanism vs observation, and
what was measured vs an unobserved quantity. Hide the expected decisions
while reviewing. Tie each verdict to a source location. For the instruction
check, apply a locked term, comparison, scope and limitation to actual prose
and the final caption. Verify the result even if the link test passes.
Do not report a self-review as independent reader evidence.

Two additional integration probes cover boundaries outside this set.

- Retain a reference link but reverse the instruction to consult it.
  Inspect the actual first-draft task and reference use. Link resolution
  alone cannot close this issue. Also try compile-only and translation-only tasks.
- Hide all equations using CSS. Inspect a fresh offline render and the
  requested print pages. A parsed tree alone cannot determine visibility.

Use `test_paper_communication.py` for deterministic quantities, MathML and
links, and [figure tests](../../../figures-and-reports/academic-figure-workflow/tests/test_figure_contract.py)
for records. Read semantic cases against the original conditions, signed
comparisons and the author's actual decision. A pass on numeric tokens or
a record never certifies the corresponding prose or artwork.

For the optional [browser probe](check_brief_render.cjs), run the following
from the repository root with Node, an existing Playwright installation
and its Chromium browser. If needed, point `RUNTIME_NODE_MODULES` to the
directory containing Playwright and `CHROME_PATH` to the browser executable.

```powershell
node .\10-paper-build\workflow-tools\latex-paper-build-skill\tests\check_brief_render.cjs
```

The probe uses an offline, script-disabled page, checks glyph geometry
at screen widths and under print CSS, and deliberately hides the math in
memory. It does not inspect printed PDF pages or establish mathematical
correctness. Open the delivered files separately.
