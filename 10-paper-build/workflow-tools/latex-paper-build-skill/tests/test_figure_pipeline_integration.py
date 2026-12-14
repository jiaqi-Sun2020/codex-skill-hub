from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
HUB_DIR = SKILL_DIR.parent.parent
SCRIPT_PATH = SKILL_DIR / "scripts" / "create_paper_pipeline.py"
FIGURE_SKILL_DIR = HUB_DIR / "figures-and-reports" / "academic-figure-workflow"


def load_pipeline_module():
    spec = importlib.util.spec_from_file_location("create_paper_pipeline", SCRIPT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SCRIPT_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GraphicImportTests(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.root = Path(space.name)
        self.source = self.root / "source.tex"
        for folder in ("a", "b"):
            (self.root / folder).mkdir()
            (self.root / folder / "plot.pdf").write_bytes(b"identical bytes")

    def invoke(self, out, lines, *args, full=False, success=False):
        self.source.write_text("\\begin{document}\n" + "\n".join(lines) +
                               "\n\\end{document}", encoding="utf-8")
        cmd = ([SCRIPT_PATH, "--project", out, "--title", "Test", "--latex-source", self.source]
               if full else [SCRIPT_PATH.with_name("scaffold_latex_paper.py"),
                             "--source", self.source, "--out", out])
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", *cmd, *args],
                                cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stderr

    def test_global_collision_before_either_writer_even_with_force(self):
        out = self.root / "new"
        a, b = (r"\includegraphics{" + name + "/plot.pdf}" for name in ("a", "b"))
        for full in (False, True):
            for left, right in ((a, b), (b, a)):
                for middle in ([], [r"\section{Next}"], [r"\maketitle"],
                               [r"\bibliographystyle{plain}"]):
                    with self.subTest(full=full, left=left, split=middle):
                        msg = self.invoke(out, [left, *middle, right], "--copy-figures", full=full)
                        self.assertFalse(out.exists())
                        for fragment in ("a/plot.pdf", "b/plot.pdf", "figures/plot.pdf", "source.tex:"):
                            self.assertIn(fragment, msg.replace("\\", "/"))
        out = self.root / "existing"
        out.mkdir()
        (out / "keep").write_bytes(b"original")
        for full in (False, True):
            self.invoke(out, [a, b], "--copy-figures", "--force", full=full)
            self.assertEqual(list(out.iterdir()), [out / "keep"])
            self.assertEqual((out / "keep").read_bytes(), b"original")

    def test_alias_reuse_options_comments_and_case_collision(self):
        out = self.root / "out"
        (self.root / "b/PLOT.PDF").write_bytes(b"different")
        lines = [r"\includegraphics[width=3cm]{a/plot.pdf}", r"\includegraphics{b/PLOT.PDF}"]
        self.invoke(out, lines, "--copy-figures")
        self.assertFalse(out.exists())
        alias = "a/PLOT.PDF" if sys.platform == "win32" else "a/plot.pdf"
        self.invoke(out, [lines[0], "%" + lines[1], r"\includegraphics{a/../a/plot}",
                          r"\includegraphics{" + alias + "}"], "--copy-figures", success=True)
        self.assertEqual(len(list((out / "figures").iterdir())), 1)
        body = (out / "sections/01_body.tex").read_text()
        self.assertEqual(body.count("{figures/plot.pdf}"), 3)
        self.assertIn("[width=3cm]", body)
        self.assertIn("%" + lines[1], body)

    def test_ambiguous_missing_dynamic_and_no_copy(self):
        out = self.root / "out"
        (self.root / "a/plot.png").write_bytes(b"other")
        for name in ("a/plot", "missing", r"\folder/plot.pdf", "../escape"):
            line = r"\includegraphics{" + name + "}"
            self.invoke(out, [line], "--copy-figures")
            self.assertFalse(out.exists())
        self.invoke(out, [line], success=True)
        self.assertIn(line, (out / "sections/01_body.tex").read_text())
        self.assertFalse(list((out / "figures").iterdir()))

    @unittest.skipUnless(sys.platform == "win32", "Windows junction semantics")
    def test_graphic_junction_even_before_parent_alias_and_output_junction(self):
        link = self.root / "junction"
        created = subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link), str(self.root / "b")],
                                 text=True, capture_output=True)
        self.assertEqual(created.returncode, 0, created.stderr)
        for full in (False, True):
            for name in ("junction/plot.pdf", "junction/../a/plot.pdf"):
                out = self.root / "out"
                self.assertIn("reparse", self.invoke(out, [r"\includegraphics{" + name + "}"],
                                                     "--copy-figures", full=full))
                self.assertFalse(out.exists())
            self.assertIn("reparse", self.invoke(link, ["Body"], "--force", full=full))
            self.assertEqual(list((self.root / "b").iterdir()), [self.root / "b/plot.pdf"])

    def test_graphic_symlink_is_not_a_literal_source(self):
        try:
            (self.root / "link.pdf").symlink_to(self.root / "a/plot.pdf")
        except OSError as exc:
            self.skipTest(f"Native symlinks unavailable: {exc}")
        out = self.root / "out"
        self.assertIn("reparse", self.invoke(out, [r"\includegraphics{link.pdf}"], "--copy-figures"))
        self.assertFalse(out.exists())

    def test_source_destination_overlap_and_existing_non_directory(self):
        out = self.root / "out"
        (out / "figures").mkdir(parents=True)
        graphic = out / "figures/same.pdf"
        graphic.write_bytes(b"user input")
        self.invoke(out, [r"\includegraphics{out/figures/same.pdf}"], "--force", "--copy-figures")
        self.assertEqual(graphic.read_bytes(), b"user input")
        self.assertFalse((out / "main.tex").exists())
        out = self.root / "blocked"
        out.mkdir()
        (out / "sections").write_bytes(b"manual")
        self.invoke(out, ["Body"], "--force")
        self.assertFalse((out / "main.tex").exists())



class FigurePipelineIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pipeline = load_pipeline_module()

    def create_minimal_pipeline(self, root: Path) -> Path:
        project = root / "paper"
        args = self.pipeline.parse_args(
            [
                "--project",
                str(project),
                "--title",
                "Figure-free theory paper",
                "--no-template",
            ]
        )
        self.pipeline.create_pipeline(args)
        return project

    def test_legacy_cli_and_stage_numbering_are_preserved(self) -> None:
        self.assertEqual(
            self.pipeline.STAGE_DIRS,
            (
                "00_research_logic",
                "01_experiment_design",
                "02_training_code",
                "03_results",
                "04_reports",
                "05_manuscript_zh",
                "06_review_gate",
                "07_polished_submission",
            ),
        )
        with tempfile.TemporaryDirectory() as temporary:
            project = self.create_minimal_pipeline(Path(temporary))
            config = json.loads((project / "paper_config.json").read_text(encoding="utf-8"))
            self.assertEqual(config["schema_version"], 1)
            self.assertNotIn("figures", config)

    def test_figure_free_pipeline_creates_no_empty_figure_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = self.create_minimal_pipeline(Path(temporary))
            self.assertFalse((project / "figures").exists())
            self.assertFalse((project / "05_manuscript_zh" / "figures").exists())
            self.assertFalse(any(project.rglob("style_manifest.yaml")))
            self.assertFalse(any(project.rglob("*manifest.json")))

    def test_generated_context_routes_the_optional_figure_lane(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = self.create_minimal_pipeline(Path(temporary))
            context = (project / "pipeline_context.md").read_text(encoding="utf-8")
            self.assertIn("`data-analysis`", context)
            self.assertIn("`academic-figure-workflow`", context)
            self.assertIn("`05_manuscript_zh/figures/`", context)
            self.assertIn("N/A until activated", context)
            self.assertIn("Figure/package QA and scientific claim review remain separate", context)

    def test_experiment_plan_contains_a_non_executing_figure_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = self.create_minimal_pipeline(Path(temporary))
            plan = (project / "01_experiment_design" / "experiment_plan.md").read_text(encoding="utf-8")
            self.assertIn("## Optional Figure Evidence Plan", plan)
            self.assertIn("Evidence readiness", plan)
            self.assertIn("Statistics readiness", plan)
            self.assertIn("defines figure intent only", plan)

    def test_review_templates_keep_figure_and_claim_states_separate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = self.create_minimal_pipeline(Path(temporary))
            review = (project / "06_review_gate" / "author_review_checklist.md").read_text(encoding="utf-8")
            report = (project / "07_polished_submission" / "build_report.md").read_text(encoding="utf-8")
            self.assertIn("visual/package PASS has not been interpreted as scientific claim approval", review)
            self.assertIn("`N/A` with a reason", review)
            self.assertIn("Visual QA does not approve the scientific claim", report)
            for required in ("Editable figure sources", "Figure captions", "Figure evidence/source trace"):
                self.assertIn(required, report)

    def test_figure_contract_blocks_unreviewed_evidence_from_final_status(self) -> None:
        contract = (
            FIGURE_SKILL_DIR / "references" / "figure-argument-contract.md"
        ).read_text(encoding="utf-8")
        self.assertIn("unavailable | unreviewed | verified_for_figure", contract)
        self.assertIn("stop at a specification, storyboard, or clearly marked draft", contract)
        self.assertIn("Visual, packaging, or editability QA must not change", contract)
        self.assertIn("visually_and_structurally_verified", contract)
        self.assertNotIn("Figure status: specification | storyboard | draft | verified", contract)

    def test_figure_skill_retains_standalone_root_and_pipeline_root(self) -> None:
        skill = (FIGURE_SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("`05_manuscript_zh/figures/`", skill)
        self.assertIn("default to `<project>/figures/`", skill)
        self.assertIn("does not depend on the LaTeX", skill)

    def test_academic_figure_markdown_has_no_broken_local_links(self) -> None:
        broken: list[str] = []
        link_pattern = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
        for markdown in FIGURE_SKILL_DIR.rglob("*.md"):
            content = markdown.read_text(encoding="utf-8")
            for match in link_pattern.finditer(content):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                resolved = (markdown.parent / target).resolve()
                if not resolved.exists():
                    broken.append(f"{markdown.relative_to(FIGURE_SKILL_DIR)} -> {target}")
        self.assertEqual(broken, [])


if __name__ == "__main__":
    unittest.main()
