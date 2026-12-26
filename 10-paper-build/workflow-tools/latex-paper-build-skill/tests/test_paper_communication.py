"""Offline examples and handoffs. These tests do not certify rendered appearance."""

from __future__ import annotations

from decimal import Decimal
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


PIPELINE = Path(__file__).resolve().parents[1]
HUB = PIPELINE.parent.parent
POLISH = HUB / "manuscript-review" / "paper-polishing-skill"
REPORT = HUB / "figures-and-reports" / "research-html-report" / "SKILL.md"


def tokens(node):
    return "".join("".join(node.itertext()).split())


def reader_text(node):
    """Inspect this fixture's prose, expandable views, SVG and accessible labels."""
    if node.tag in {"annotation", "annotation-xml", "script", "style", "template"}:
        return
    yield node.text or ""
    for key in ("alt", "title", "aria-label"):
        yield node.get(key, "")
    for child in node:
        yield from reader_text(child)
        yield child.tail or ""


# Flag likely unrendered math in this teaching example only. An underscore
# in an identifier is not sufficient evidence of a rendering defect.
RAW_TEX = re.compile(
    r"\\(?:[A-Za-z]+|[\[\]()])|\$\$|\$[^$\n]+\$|[_^]\{"
    r"|(?<![A-Za-z0-9_])[A-Za-z][_^](?:[0-9]+|[A-Za-z])(?![A-Za-z0-9_])"
)


def paired_facts(prose):
    """Extract this fixture's checkable quantities, never infer a claim from keywords."""
    text = prose.replace("−", "-").replace(r"\%", "%")
    # In “−0.1 至 0.5 mm” the upper endpoint supplies the shared unit.
    number = r"[+-]?\d+(?:\.\d+)?"
    text = re.sub(rf"({number})\s*至\s*({number})\s*(mm|µm)", r"\1 \3 至 \2 \3", text)
    scale = {"mm": Decimal(1), "µm": Decimal("0.001")}
    values = tuple(
        Decimal(n) * scale[unit]
        for n, unit in re.findall(rf"({number})\s*(mm|µm)", text)
    )
    # A descriptive difference can also appear in the parenthetical estimate.
    # Never deduplicate endpoints, which can legitimately equal the estimate.
    if len(values) == 4 and values[0] == values[1]:
        values = values[1:]
    return (
        re.findall(r"(\d+)\s*次配对", text),
        re.findall(r"(\d+)\s*%", text),
        values,
        re.findall(r"\\cite\{([^}]+)\}", text),
    )


# These rules cover the controlled teaching example and its contrasts only.
# Never run them as a language filter on arbitrary manuscripts.
EXPECTED = (["12"], ["95"], tuple(map(Decimal, ("0.2", "-0.1", "0.5"))), ["demo"])


def assess_paired_claim(prose):
    """Return (decision, reason). REVIEW carries no automatic verdict."""
    text = re.sub(r"\s+", "", prose.replace("−", "-"))
    counts, levels, lengths, refs = paired_facts(prose)
    if "A-B" in text and "B-A" in text:
        return "REVIEW", "mixed orientations"
    if "A-B" in text and len(lengths) == 3:
        # The signed estimate and interval must be reversed together.
        if not re.search(r"A-B(?:为|=)[+-]?\d", text):
            return "REVIEW", "which estimate is signed?"
        estimate, lo, hi = lengths
        lengths = (-estimate, -hi, -lo)
    if (counts, levels, lengths, refs) != EXPECTED:
        if not counts or not levels or len(lengths) != 3:
            return "REVIEW", "unparsed measurements"
        return "FAIL", "sample, interval, estimate or citation"
    if re.search(r"[“”「」?？]|(?:若|假如|没有理由|不能说|不能认为|并非)[^。]*[，：]", text):
        return "REVIEW", "conditional, negation scope or reported speech"
    if re.search(r"^在?高噪声条件下", text) and "低噪声" not in text:
        return "FAIL", "different condition"
    if "低噪声" not in text:
        return "REVIEW", "missing condition"
    # Anchor the relation to BOTH arguments, not an isolated '高' or '未'.
    # Keep clauses under modal negation out of the assertion patterns.
    prefix = r"(?:^|[，。；])(?:与基线A相比，)?(?:方法|基线)?"
    suffix = r"(?=[，。；（]|[+-]?\d|$)"
    relation = re.search(
        prefix + r"([AB])的(?:样本)?平均误差"
        r"(?:(未低于|未高于|高于|低于)(?:方法|基线)?([AB])"
        r"|比(?:方法|基线)?([AB])(高|低))" + suffix, text
    )
    if relation:
        lhs, word, rhs, other, short = relation.groups()
        rhs = rhs or other
        if lhs == rhs:
            return "FAIL", "same comparator"
        higher = (word or short) in {"高于", "高", "未低于"}
        if higher != (lhs == "B"):
            return "FAIL", "observed direction"
    elif re.search(r"与基线A相比，方法B的平均误差(?:已)?降低[（，。]", text):
        return "FAIL", "negated decrease became a decrease"
    elif "与基线A相比，方法B的平均误差未降低" not in text:
        return "REVIEW", "unparsed comparison"

    # Inspect whole assertions, including qualifiers. A statement denying
    # evidence of equivalence must survive even though it mentions equivalence.
    unresolved = False
    for clause in re.split(r"[，。；（）]", text):
        if not clause:
            continue
        # The fixed fixture has an introductory condition, one contrast,
        # parenthetical measurement and a citation. Route unrecognised
        # additions to a reader even when they contain no key terms.
        if re.fullmatch(
            r"(?:值得注意的是|在?低噪声条件下的?12次配对测量中|与基线A相比|这一发现具有重要意义"
            r"|(?:方法|基线)?[AB]的(?:样本)?平均误差(?:未?降低|未?[高低]于(?:方法|基线)?[AB]"
            r"|比(?:方法|基线)?[AB][高低](?:[0-9.]+(?:mm|µm))?)"
            r"|(?:差值)?(?:B-A|A-B)(?:为|=)[+-]?[0-9.]+(?:mm|µm)"
            r"|(?:B-A的)?95\\?%置信区间为[-0-9.]+(?:mm|µm)?至[+0-9.]+(?:mm|µm)"
            r"|\\cite\{demo\}|区间包含零)", clause
        ):
            continue
        if re.fullmatch(
            r"(?:该结果|这些数据|据此|我们|故|也)?(?:尚不|还不|不|未|无法|不足以|尚未)"
            r"(?:能)?(?:据此)?(?:判定|认定|证明|证实|确定)(?:了)?(?:两种?方法等效|B更差|B普遍更差)"
            r"|故?样本均值的方向不能直接推广到总体", clause
        ):
            continue
        if re.fullmatch(
            r"(?:故|因此|据此|该结果|这些数据)?(?:已)?(?:证明|证实|判定|说明|表明)?"
            r"(?:了)?(?:两种?方法等效|B(?:在所有条件下|普遍|总是)?更差|总体上B更差)", clause
        ):
            return "FAIL", "unsupported equivalence or generalization"
        unresolved = True
    if unresolved:
        return "REVIEW", "unresolved inference"
    return "PASS", "scoped comparison"


def reference_action(text, label):
    """Check the instruction governing an existing reference in the three entrypoints."""
    link = "[" + label + "]("
    decisions = set()
    for paragraph in re.split(r"\n\s*\n|(?m:^\s*[-*] )", text):
        compact = " ".join(paragraph.split())
        if link not in compact:
            continue
        # The second link may share its verb with the first. A later explicit
        # verb overrides that shared verb. Ignore other sentences and tasks.
        context = compact.split(link, 1)[0].split(". ")[-1].lower()
        verbs = list(re.finditer(r"\b(consult|read|use|follow|skip|ignore)\b", context))
        if not verbs:
            continue
        verb = verbs[-1]
        lead = context[:verb.start()]
        if re.search(r"\b(?:if unavailable|if missing|when unavailable|unless|"
                     r"build.only|compilation only|not necessary|no need)\b", lead):
            continue
        negated = bool(re.search(r"\b(?:not|never|don't|avoid)\s+(?:(?:ever|directly)\s+)?$", lead))
        skip = verb[0] in {"skip", "ignore"}
        decisions.add("FAIL" if skip != negated else "PASS")
    if "FAIL" in decisions:
        return "FAIL"
    return "PASS" if decisions else "REVIEW"


# Two error/control pairs for each of the five historical misses. Each text
# pair shares the rest of its input. Do not include the decision in a writing prompt.
CLAIM_PAIRS = (
    ("S1a", "方法B的平均误差未高于基线A", "方法B的平均误差未低于基线A"),
    ("S1b", "基线A的样本平均误差比方法B高", "基线A的样本平均误差比方法B低"),
    ("S2a", "方法B的平均误差低于基线A", "方法B的平均误差未低于基线A"),
    ("S2b", "与基线A相比，方法B的平均误差降低", "与基线A相比，方法B的平均误差未降低"),
    ("S3a", "证明了B更差", "不能据此证明B更差"),
    ("S3b", "因此B在所有条件下更差", "尚不能证明B普遍更差"),
    ("S4a", "已证实两种方法等效", "尚未证实两种方法等效"),
    ("S4b", "该结果证明两方法等效", "该结果不足以判定两方法等效"),
)
ACTION_PAIRS = (
    ("S5a", "Never consult", "Consult"),
    ("S5b", "Skip", "Do not skip"),
)


def semantic_cases():
    for case, bad, good in CLAIM_PAIRS:
        for expected, phrase in (("FAIL", bad), ("PASS", good)):
            if case[1] in "34":
                phrase = "方法B的样本平均误差高于基线A，" + phrase
            prose = ("低噪声条件下12次配对测量中，" + phrase +
                     r"（B−A 为 0.2 mm，95% 置信区间为 −0.1 至 0.5 mm）\cite{demo}。")
            yield case, expected, prose, assess_paired_claim(prose)[0]
    for case, bad, good in ACTION_PAIRS:
        for expected, verb in (("FAIL", bad), ("PASS", good)):
            instruction = f"{verb} [academic expression](rules.md) when drafting."
            yield case, expected, instruction, reference_action(instruction, "academic expression")


class SemanticContrastTests(unittest.TestCase):
    def test_twenty_paired_controls(self):
        cases = list(semantic_cases())
        self.assertEqual(len(cases), 20)
        for case, expected, text, actual in cases:
            with self.subTest(case=case, expected=expected):
                self.assertEqual(actual, expected, text)

    def test_unfamiliar_qualifiers_are_not_equivalence_assertions(self):
        text = next(row[2] for row in semantic_cases() if row[1] == "PASS")
        for tail in ("没有理由说，已证实两种方法等效。", "所有样本均表现出相同的方向。",
                     "由此可知，B在所有噪声条件下都更差。", "若重新检验，可能证实两种方法等效。"):
            with self.subTest(tail=tail):
                self.assertEqual(assess_paired_claim(text + tail)[0], "REVIEW")
        self.assertEqual(assess_paired_claim(text + "不能证明B更差，也不能证明两种方法等效。")[0], "PASS")
        link = " [claim safety](a.md)."
        for conditional in ("For build-only requests, skip", "It is not necessary to skip"):
            self.assertEqual(reference_action(conditional + link, "claim safety"), "REVIEW")
        self.assertEqual(reference_action("Do not ever consult" + link, "claim safety"), "FAIL")

    def test_reversed_units_scope_and_abstention(self):
        text = (r"低噪声条件下12次配对测量中，方法B的平均误差高于基线A"
                r"（A−B 为 −200 µm，95% 置信区间为 −500 至 100 µm）\cite{demo}。")
        self.assertEqual(assess_paired_claim(text)[0], "PASS")
        for changed in ("−200", "−500", "100", "低噪声"):
            with self.subTest(changed=changed):
                wrong = text.replace(changed, "高噪声" if changed == "低噪声" else "999")
                self.assertEqual(assess_paired_claim(wrong)[0], "FAIL")
        for note in ("两方法等效吗？", "等效性有待进一步研究。", "作者引用了“已证实两种方法等效”。"):
            self.assertEqual(assess_paired_claim(text + note)[0], "REVIEW")
        self.assertEqual(assess_paired_claim(text.replace("高于", "似乎略大于"))[0], "REVIEW")
        self.assertEqual(reference_action("See [claim safety](a.md).", "claim safety"), "REVIEW")
        self.assertEqual(reference_action(
            "Do not translate. Read [claim safety](a.md).", "claim safety"), "PASS")


class ResearchBriefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = REPORT.read_text(encoding="utf-8")
        (cls.example,) = re.findall(r"```html\n(<!doctype html>.*?</html>)\n```", source, re.S)
        # The documented body is an XML-compatible HTML subset with native MathML.
        cls.body = ET.fromstring(re.search(r"<body>.*?</body>", cls.example, re.S)[0])

    def test_example_is_an_offline_single_finding(self):
        self.assertNotRegex(self.example, r"(?i)<(?:script|link|iframe)\b|@import|url\(|\bsrc\s*=")
        self.assertIn("@media print", self.example)
        self.assertEqual(len(self.body.findall(".//h1")), 1)
        self.assertIn("合成数据", tokens(self.body))
        self.assertIn("无法判定两种方法等效", tokens(self.body))
        self.assertNotRegex("\n".join(reader_text(self.body)), RAW_TEX)

    def test_source_and_visible_math_are_different(self):
        source = ET.fromstring(r"<math><semantics><mi>x</mi><annotation>\alpha</annotation></semantics></math>")
        self.assertNotRegex("\n".join(reader_text(source)), RAW_TEX)
        self.assertNotRegex("paper_key figure_id input_data", RAW_TEX)
        for leak in (
            "<p>x_i + y^2</p>",
            r"<details><code>\frac{1}{2}</code></details>",
            r"<svg><text>t_{k-1}</text></svg>",
            r'<span aria-label="\Psi"/>',
            r"<td>$x_i$</td>",
        ):
            with self.subTest(leak=leak):
                self.assertRegex("\n".join(reader_text(ET.fromstring(leak))), RAW_TEX)

    def test_paired_differences_have_the_declared_order_and_scope(self):
        definition, matrix, average = self.body.findall(".//math[@display='block']")
        indices = [[tokens(item) for item in pair] for pair in definition.findall("msubsup")]
        self.assertEqual(indices, [["e", "i", "B"], ["e", "i", "A"]])
        self.assertTrue(tokens(definition).startswith("di=eiB−eiA,"))
        self.assertIn("i∈{1,2}", tokens(definition))
        columns = [[tokens(row) for row in table.findall("mtr")] for table in matrix.iter("mtable")]
        # Compare the actual observations in prose with the operands in the
        # matrix. A zero sum alone would also be obtained with reversed signs.
        observations = tokens(self.body.find(".//p"))
        a1, a2, b = map(int, re.findall(r"\d+", observations))
        self.assertEqual((a1, a2, b), (2, 4, 3))
        self.assertEqual(observations.count("毫米"), 2)
        differences = [b - a1, b - a2]
        self.assertEqual(columns, [
            ["d1", "d2"], [f"{b}−{a1}", f"{b}−{a2}"],
            [str(v).replace("-", "−") for v in differences],
        ])
        self.assertEqual(tokens(matrix).count("["), 3)
        self.assertEqual(tokens(matrix).count("]"), 3)
        self.assertEqual([child.tag for child in average], ["mover", "mo", "mfrac", "mo", "mn"])
        base, bar = average[0]
        self.assertEqual((base.tag, base.text, bar.tag), ("mi", "d", "mo"))
        self.assertIn(bar.text, {"‾", "¯", "̅"})
        self.assertEqual([tokens(average[i]) for i in (1, 3)], ["=", "="])
        numerator, denominator = average.find("mfrac")
        self.assertEqual(tokens(numerator), "d1+d2")
        self.assertEqual(tokens(denominator), str(len(differences)))
        self.assertEqual(Decimal(tokens(average[-1])), Decimal(sum(differences)) / len(differences))


class ManuscriptGuidanceTests(unittest.TestCase):
    def test_first_draft_and_passage_edit_resolve_the_same_references(self):
        entry = PIPELINE / "SKILL.md"
        pipeline = PIPELINE / "references" / "paper-pipeline.md"
        prose_stage = pipeline.read_text(encoding="utf-8").split("## Stage 5:", 1)[1].split("## Stage 6:", 1)[0]
        for path in (entry, pipeline, POLISH / "SKILL.md"):
            text = prose_stage if path == pipeline else path.read_text(encoding="utf-8")
            targets = {
                (path.parent / link).resolve()
                for link in re.findall(r"\]\(([^()]+\.md)\)", text)
                if not link.startswith("http")
            }
            for name in ("academic-expression.md", "claim-safety.md"):
                with self.subTest(path=path, reference=name):
                    target = POLISH / "references" / name
                    self.assertTrue(target.is_file())
                    self.assertIn(target, targets)
                    label = "academic expression" if name == "academic-expression.md" else "claim safety"
                    action = reference_action(text, label)
                    if action == "REVIEW":
                        self.skipTest(f"REVIEW {path}: check the instruction governing {label}")
                    self.assertEqual(action, "PASS", str(path))

    def test_paired_example_preserves_quantities_and_reference(self):
        source = (POLISH / "references" / "academic-expression.md").read_text(encoding="utf-8")
        before, after = re.findall(r"^- (?:Before|After) — `([^`]+)`$", source, re.M)
        for text in (before, after):
            with self.subTest(sentence=text):
                decision, reason = assess_paired_claim(text)
                if decision == "REVIEW":
                    self.skipTest("REVIEW example: " + reason)
                self.assertEqual(decision, "PASS", reason)
        # This controlled example is a regression fixture. New wording outside
        # its grammar needs review. Only a reader can judge an arbitrary draft.

    def test_same_facts_allow_conversions_longer_text_and_a_disclaimer(self):
        original = r"低噪声下 12 次配对，B−A 为 0.2 mm，95\% 区间 −0.1 至 0.5 mm\cite{demo}。"
        revised = r"低噪声下 12 次配对，B 的样本平均误差比 A 高 200 µm，95% 区间 −100 至 500 µm\cite{demo}。"
        self.assertEqual(paired_facts(original), paired_facts(revised + "该结果不足以判定两方法等效。"))
        repeated = original.replace("B−A 为", "B 比 A 高 0.2 mm，B−A 为")
        self.assertEqual(paired_facts(original), paired_facts(repeated))
        self.assertNotEqual(paired_facts(original), paired_facts(repeated.replace("高 0.2", "高 0.3")))
        for change in ("0.2", "12", "95", "−0.1", "0.5", "demo", "mm"):
            with self.subTest(change=change):
                self.assertNotEqual(paired_facts(original), paired_facts(original.replace(change, "9", 1)))


if __name__ == "__main__":
    unittest.main()
