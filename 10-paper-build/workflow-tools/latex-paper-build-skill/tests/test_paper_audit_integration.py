"""Structural/integration checks, not scientific or agent-behavior validation."""
from __future__ import annotations

from collections import Counter
import importlib.util
import json
import os
import re
import shutil
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote

PIPELINE = Path(__file__).resolve().parents[1]
HUB = PIPELINE.parent.parent
ROOT = HUB.parent
REVIEW = HUB / "manuscript-review"
AUDIT = REVIEW / "paper-audit"
SCRIPT = PIPELINE / "scripts" / "create_paper_pipeline.py"
# Inline code may wrap, but not across a blank line, fence or new heading.
INLINE = re.compile(
    r"\\[^\n]|(?<!`)(`+)(?!`)"
    r"(?:[^\n]|\n(?![ \t]*\n| {0,3}(?:`{3,}|~{3,}|#{1,6}\s)))*?"
    r"(?<!`)\1(?!`)"
    r"|<!--|\n"
)
ACTIVE_COUNT = 38


def load_pipeline():
    spec = importlib.util.spec_from_file_location("paper_audit_pipeline_test", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(str(SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def file_snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def prose_lines(text, *, hide_code=False):
    """Skip blocks and comments. Keep code labels for the index, not link scanning."""
    text = "\n".join(text.splitlines()) + "\n"
    fence = None
    block_start = True
    start = 0
    while start < len(text):
        end = text.index("\n", start)
        line = text[start:end]
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = None
        elif block_start and line.startswith(("    ", "\t")):
            pass
        elif match := re.match(r" {0,3}(`{3,}|~{3,})", line):
            fence = match[1]
        else:
            parts = []
            # Consume escapes and matching spans before interpreting comment openers.
            while token := INLINE.search(text, start):
                parts.append(text[start:token.start()])
                start = token.end()
                if token[0] == "\n":
                    break
                if token[0] == "<!--":
                    close = text.find("-->", start)
                    if close < 0:
                        raise AssertionError("Unclosed HTML comment: cannot determine visible Markdown")
                    start = close + 3
                else:
                    parts.append("code" if hide_code and token[1] else token[0])
            line = "".join(parts)
            yield line
            block_start = not line.strip()
            continue
        start = end + 1


def local_targets(markdown, root=ROOT):
    """Inline file destinations only; do not follow external paths or validate fragments."""
    text = "\n".join(prose_lines(markdown.read_text(encoding="utf-8-sig"), hide_code=True))
    links = r"""\[[^\]]*\]\(\s*(<[^>\n]+>|(?:[^()\s]|\([^()]*\))+)(?:\s+["'][^\n]*?["'])?\s*\)"""
    for match in re.finditer(links, text):
        target = match[1].strip("<>")
        if re.match(r"^[A-Za-z]:[/\\]", unquote(target)):
            raise AssertionError(f"Non-relative file link: {markdown} -> {target}")
        if re.match(r"^[a-zA-Z][\w+.-]*:|^//", target):
            continue
        path = unquote(re.split(r"[?#]", target, 1)[0])
        if not path:
            continue
        local = Path(path)
        if local.anchor or path.startswith("\\"):
            raise AssertionError(f"Non-relative file link: {markdown} -> {target}")
        current = root
        for part in (markdown.parent.relative_to(root) / local).parts:
            if part == "..":
                if current == root:
                    raise AssertionError(f"Out-of-tree link: {markdown} -> {target}")
                current = current.parent
                continue
            # Compare actual directory entries even on case-insensitive volumes.
            if part not in os.listdir(current):
                raise AssertionError(f"Missing or mis-cased path {part}: {markdown} -> {target}")
            current /= part
            metadata = current.lstat()
            if stat.S_ISLNK(metadata.st_mode) or (os.name == "nt" and
                    metadata.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise AssertionError(f"Linked path: {markdown} -> {target}")
        yield current


def skill_name(entry):
    text = entry.read_text(encoding="utf-8-sig")
    header = re.match(r"---[ \t]*\n(.*?)^---[ \t]*$", text, re.M | re.S)
    # Count keys before checking values: an empty second name is still a duplicate.
    key = r"""^(?:name|"name"|'name')[ \t]*:(.*)$"""
    fields = re.findall(key, header[1], re.M) if header else []
    if len(fields) != 1 or not fields[0].startswith((" ", "\t")):
        raise AssertionError(f"Missing or invalid frontmatter name: {entry}")
    name = re.fullmatch(r"""(['"]?)([a-z0-9]+(?:-[a-z0-9]+)*)\1(?:[ \t]+#.*)?""",
                        fields[0].strip())
    # A plain YAML boolean, null or integer is not a string name.
    if not name or len(name[2]) > 64 or (not name[1] and
            (name[2].isdigit() or name[2] in {"true", "false", "yes", "no", "on", "off", "null"})):
        raise AssertionError(f"Missing or invalid frontmatter name: {entry}")
    return name[2]


def index_names(text, expected_count=ACTIVE_COUNT):
    """Read just the Skill column of the root inventory table, not usage examples."""
    def cells(line):
        body = line.strip().removeprefix("|")
        # Consume escaped pairs first: only an even backslash run leaves a separator.
        columns = []
        start = 0
        for token in re.finditer(r"\\.|[|]", body):
            if token[0] == "|":
                columns.append(body[start:token.start()].strip())
                start = token.end()
        if start < len(body):
            columns.append(body[start:].strip())
        return columns

    lines = iter(prose_lines(text))
    headings = {f"## {expected_count} 个活动 Skill", f"## {expected_count} active Skills"}
    if expected_count == 37:
        headings.add("## Thirty-seven active Skills")
    if not any(line.rstrip() in headings for line in lines):
        raise AssertionError(f"Missing active Skill heading for {expected_count} entries")
    header = cells(next((line for line in lines if line.strip()), ""))
    if len(header) != 3 or header[0] not in {"分类", "Category"} or header[1] != "Skill":
        raise AssertionError("Missing active Skill table")
    rule = cells(next(lines, ""))
    if len(rule) != 3 or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in rule):
        raise AssertionError("Malformed active Skill table header")
    for row in lines:
        if not row.strip() or re.match(r"^#{1,6}\s", row):
            break
        columns = cells(row)
        item = re.fullmatch(r"`([^`]+)`", columns[1]) if len(columns) == 3 else None
        if not item:
            raise AssertionError(f"Malformed active Skill row: {row}")
        yield item[1]


class PaperAuditIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pipeline = load_pipeline()

    def create(self, root):
        project = root / "synthetic-paper"
        args = self.pipeline.parse_args(
            ["--project", str(project), "--title", "Synthetic review fixture", "--no-template"]
        )
        self.pipeline.create_pipeline(args)
        return project, args

    def test_package_is_small_and_self_contained(self):
        expected = {"SKILL.md", "LICENSE", "agents/openai.yaml",
                    "references/method-checks.md", "references/report-template.md",
                    "references/figure-review.md", "references/technical-consistency.md"}
        self.assertEqual(set(file_snapshot(AUDIT)), expected)
        with tempfile.TemporaryDirectory(prefix="paper-audit-package-") as temporary:
            isolated = Path(temporary) / "paper-audit"
            shutil.copytree(AUDIT, isolated)
            self.assertFalse((isolated.parent / "latex-paper-build-skill").exists())
            # On Windows hosted runners, TemporaryDirectory can expose an 8.3
            # path while Path.resolve() returns its long-name equivalent.
            # Compare normalized roots so a contained link is not misread as
            # escaping the standalone package.
            isolated_root = isolated.resolve()
            for markdown in isolated_root.rglob("*.md"):
                for target in local_targets(markdown, isolated_root):
                    self.assertTrue(target.is_relative_to(isolated_root), str(target))
                    self.assertTrue(target.is_file(), str(target))
            self.assertEqual(file_snapshot(isolated), file_snapshot(AUDIT))

    def test_metadata_declares_review_not_runtime_dependencies(self):
        skill = (AUDIT / "SKILL.md").read_text(encoding="utf-8")
        ui = (AUDIT / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertRegex(skill, r"(?m)^name: paper-audit$")
        self.assertIn("$paper-audit", ui)
        self.assertNotRegex(ui, r"(?m)^dependencies:")
        self.assertIn("Revision re-review", skill)

    def test_distribution_retains_exact_fixed_sources_and_license_scopes(self):
        license_text = (AUDIT / "LICENSE").read_text(encoding="utf-8")
        for sha in (
            "33ddc61ee5aaa1932210894ac62d4d7ac909c936",
            "6383d0ca3c1b6cec3e9c8d7fda75092d67857768",
            "ef30b0f9790eb419bbfe25906472b727dbd69de3",
            "c1637a89c7097d486ba1c6e755e34d01cbb24998",
            "8c307f367c91bd974002f10f2be2965d642c13df",
        ):
            self.assertIn(sha, license_text)
        for original_owner in ("Connor", "Yiran Wang", "Stephen D. Turner", "Siqi Chen"):
            self.assertIn(original_owner, license_text)
        self.assertIn("Apache License", license_text)
        self.assertIn("END OF TERMS AND CONDITIONS", license_text)
        self.assertIn("does not relicense", license_text)

    def test_real_generation_adds_navigation_not_review_artifacts(self):
        with tempfile.TemporaryDirectory(prefix="paper-audit-generation-") as temporary:
            project, _ = self.create(Path(temporary))
            self.assertEqual(set(file_snapshot(project)), {
                "paper_config.json", "pipeline_context.md",
                "00_research_logic/intake.md", "00_research_logic/research_logic.md",
                "01_experiment_design/experiment_plan.md",
                "06_review_gate/author_review_checklist.md",
                "07_polished_submission/build_report.md",
            })
            context = (project / "pipeline_context.md").read_text(encoding="utf-8")
            review = (project / "06_review_gate/author_review_checklist.md").read_text(encoding="utf-8")
            build = (project / "07_polished_submission/build_report.md").read_text(encoding="utf-8")
            self.assertIn("paper-audit", context)
            self.assertIn("paper-audit", review)
            self.assertIn("pre-review", build)
            self.assertFalse((project / "06_review_gate/paper_audit_report.md").exists())
            self.assertFalse(any(project.rglob("*ledger*")))

    def test_old_cli_configuration_and_eight_stages_still_work(self):
        with tempfile.TemporaryDirectory(prefix="paper-audit-legacy-cli-") as temporary:
            project, _ = self.create(Path(temporary))
            config = json.loads((project / "paper_config.json").read_text(encoding="utf-8"))
            self.assertEqual(config["schema_version"], 1)
            self.assertNotIn("paper_audit", config)
            self.assertEqual({p.name for p in project.iterdir() if p.is_dir()},
                             set(self.pipeline.STAGE_DIRS))
            self.assertEqual(len(self.pipeline.STAGE_DIRS), 8)

    def test_existing_user_files_and_nonstandard_report_remain_byte_identical(self):
        with tempfile.TemporaryDirectory(prefix="paper-audit-legacy-files-") as temporary:
            project, args = self.create(Path(temporary))
            (project / "pipeline_context.md").write_bytes(
                b"\xef\xbb\xbf# Owner navigation\r\nKeep custom decisions.\r\n")
            report = project / "06_review_gate" / "my-old-review.txt"
            report.write_bytes(b"PA-021: unresolved\r\nOriginal reviewer text.\r\n")
            before = file_snapshot(project)
            self.pipeline.create_pipeline(args)
            self.assertEqual(file_snapshot(project), before)
            self.assertFalse((report.parent / "paper_audit_report.md").exists())

    def test_minimal_initializer_view_is_still_only_two_entries(self):
        inputs = {
            "work_goal": "Inspect the draft", "acceptance": "Bounded review only",
            "formal_goal_ref": "", "goal_source": "synthetic request",
            "next_action": "Ask author for the missing figure", "references": [],
            "title": "Synthetic", "intake_ref": "00_research_logic/intake.md",
            "start_stage": "06_review_gate",
        }
        entries = self.pipeline.initialization_entries(inputs)
        self.assertEqual(set(entries), {"00_research_logic/intake.md", "pipeline_context.md"})
        self.assertNotIn("paper_audit_report.md", "\n".join(entries.values()))

    def test_all_final_entrances_link_the_same_handoff(self):
        for entrance in (
            PIPELINE / "SKILL.md",
            PIPELINE / "references/paper-pipeline.md",
            REVIEW / "paper-polishing-skill/SKILL.md",
            REVIEW / "prl-manuscript-polisher/SKILL.md",
        ):
            text = entrance.read_text(encoding="utf-8")
            with self.subTest(entrance=entrance):
                self.assertIn("paper-audit/SKILL.md#final-manuscript-handoff", text)
        self.assertIn("## Final-manuscript handoff",
                      (AUDIT / "SKILL.md").read_text(encoding="utf-8"))


class RepositoryNavigationTests(unittest.TestCase):
    """Shared by local discovery and the required CI integrity step."""

    def test_comments_hide_links_but_code_cannot_hide_later_links(self):
        source = AUDIT / "SKILL.md"
        text = ("[before](LICENSE) <!-- [old](missing.md) --> <!--\n[old](also-missing.md)\n"
                "--> [after](SKILL.md)\n`<!--`\n~~~\n<!--\n~~~\n\n    <!--\n\n[check](LICENSE)")
        with patch.object(Path, "read_text", return_value=text):
            self.assertEqual([p.name for p in local_targets(source)], ["LICENSE", "SKILL.md", "LICENSE"])

    def test_code_spans_and_escaped_comments_keep_real_links_visible(self):
        source = AUDIT / "SKILL.md"
        for prefix in ("Use `start\n<!-- end` here", r"Use \<!-- here",
                       "See ``a `\n[example](fake.md)``"):
            with self.subTest(prefix=prefix):
                text = prefix + "\n\n[实际链接](missing.md)"
                with patch.object(Path, "read_text", return_value=text):
                    with self.assertRaisesRegex(AssertionError, r"missing\.md"):
                        list(local_targets(source))
                with patch.object(Path, "read_text", return_value=text.replace("missing.md", "LICENSE")):
                    self.assertEqual(list(local_targets(source)), [AUDIT / "LICENSE"])
        for boundary in ("\n\n", "\n## "):
            text = f"`unmatched{boundary}[visible](LICENSE)\nend`"
            with self.subTest(boundary=boundary), patch.object(Path, "read_text", return_value=text):
                self.assertEqual(list(local_targets(source)), [AUDIT / "LICENSE"])

    def test_inventory_only_splits_unescaped_pipes(self):
        table = "## 1 active Skills\nCategory | Skill | Role\n---|---|---\nPaper | `data-analysis` | "
        for role in (r"Number \| String |", r"Number \\\| String", r"Number \|"):
            with self.subTest(role=role):
                self.assertEqual(list(index_names(table + role, 1)), ["data-analysis"])
        for role in (r"Number \\| String |", "Number | String", ""):
            with self.subTest(role=role), self.assertRaisesRegex(AssertionError, "Malformed active Skill row"):
                list(index_names(table + role, 1))

    def test_visible_inventory_heading_and_optional_outer_pipes(self):
        row = "Paper | `data-analysis` | Example"
        table = f"Category | Skill | Role\n---|---|---\n| {row} |\n{row}"
        for count, title, wrong in (
            (ACTIVE_COUNT, f"{ACTIVE_COUNT} 个活动 Skill", "37 个活动 Skill"),
            (ACTIVE_COUNT, f"{ACTIVE_COUNT} active Skills", "Thirty-seven active Skills"),
            (37, "Thirty-seven active Skills", "Thirty-six active Skills"),
        ):
            sample = f"## {title}\n\n{table}"
            self.assertEqual(list(index_names(sample, count)), ["data-analysis"] * 2)
            for invalid in (f"<!--\n{sample}\n-->", sample.replace(title, wrong),
                            sample + "\nCategory | malformed"):
                with self.subTest(title=title, invalid=invalid), self.assertRaises(AssertionError):
                    list(index_names(invalid, count))

    def test_empty_and_quoted_duplicate_name_keys(self):
        entry = AUDIT / "SKILL.md"
        for second in ("name:", "name:  ", '"name": other', "'name' : other", "name:no-space"):
            text = f"---\nname: paper-audit\n{second}\n---\n"
            with self.subTest(second=second), patch.object(Path, "read_text", return_value=text):
                with self.assertRaisesRegex(AssertionError, "frontmatter name"):
                    skill_name(entry)
        with patch.object(Path, "read_text", return_value='---\nname: "paper-audit"\n---\nname: example'):
            self.assertEqual(skill_name(entry), "paper-audit")

    def test_local_path_spelling_and_drive_rejection(self):
        entry = HUB / "research-cycle/data-analysis/SKILL.md"
        with patch.object(Path, "read_text", return_value="[ok](references/report-template.md#report)"):
            self.assertEqual(len(list(local_targets(entry))), 1)
        for path in ("References/report-template.md", "references/Report-Template.md", "References/../SKILL.md",
                     "Z:/outside.md", r"Z:\outside.md"):
            with self.subTest(path=path), patch.object(Path, "read_text", return_value=f"[x]({path})"):
                with self.assertRaisesRegex(AssertionError, "Non-relative|mis-cased"):
                    list(local_targets(entry))

    def active_entries(self):
        groups = {
            "workflow-tools": {"latex-paper-build-skill", "paper-project-initializer", "interactive-skill-builder"},
            "research-cycle": {"research-logic-skill", "literature-review", "literature-triage-matrix", "experiment-design-skill", "data-analysis"},
            "figures-and-reports": {"research-html-report", "academic-figure-workflow"},
            "manuscript-review": {"paper-audit", "paper-polishing-skill", "prl-manuscript-polisher"},
        }
        paper = []
        for group, directories in groups.items():
            entries = list((HUB / group).glob("*/SKILL.md"))
            self.assertEqual({p.parent.name for p in entries}, directories, group)
            for entry in entries:
                self.assertFalse((HUB / entry.parent.name).exists(), entry)
            paper.extend(entries)
        active = paper + [p for section in ("20-project-build", "50-core-utils", "60-visual-computing")
                  for p in (ROOT / section).glob("*/SKILL.md")
                  if section != "50-core-utils" or p.parent.name != "skill-registry"]
        self.assertEqual(len(active), ACTIVE_COUNT)
        self.assertEqual(len(paper), 13)
        return paper, active

    def test_changed_entrances_have_resolvable_local_links(self):
        _, active = self.active_entries()
        sections = ("", "10-paper-build", "20-project-build", "30-papertrace",
                    "40-skill-registry", "50-core-utils", "60-visual-computing",
                    "98-inbox", "99-archive")
        paths = set(active).union(AUDIT.rglob("*.md"), [PIPELINE / "references/paper-pipeline.md"])
        paths.update(ROOT / section / name for section in sections
                     for name in ("README.md", "README.en.md"))
        for markdown in sorted(paths):
            with self.subTest(document=markdown):
                for target in local_targets(markdown):
                    self.assertTrue(target.is_file() if target.suffix == ".md" else target.exists(),
                                    f"{markdown} -> {target}")

    def test_counts_and_bilingual_indexes_match_actual_active_skills(self):
        paper, active = self.active_entries()
        owners = {}
        for entry in active:
            name = skill_name(entry)
            if name in owners:
                self.fail(f"Duplicate Skill name {name}: {owners[name]} and {entry}")
            owners[name] = entry
        for root_name in ("README.md", "README.en.md"):
            root_doc = (ROOT / root_name).read_text(encoding="utf-8")
            paper_doc = (HUB / root_name).read_text(encoding="utf-8")
            with self.subTest(index=root_name):
                counts = Counter(index_names(root_doc, len(owners)))
                missing = sorted(owners.keys() - counts.keys())
                extra = sorted(counts.keys() - owners.keys())
                duplicates = sorted(k for k, n in counts.items() if n > 1)
                self.assertFalse(missing or extra or duplicates,
                                 f"{root_name}: missing={missing}, extra={extra}, duplicates={duplicates}")
                self.assertIn("13", paper_doc)
                self.assertIn("paper-audit", paper_doc)
                for entry in paper:
                    self.assertIn(f"({entry.relative_to(HUB).as_posix()})", paper_doc)


if __name__ == "__main__":
    result = unittest.main(exit=False).result
    raise SystemExit(0 if result.testsRun and result.wasSuccessful() else 1)
