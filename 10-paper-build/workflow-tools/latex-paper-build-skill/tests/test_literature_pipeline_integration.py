"""Offline integration checks; template structure is not interaction quality."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

PIPELINE = Path(__file__).resolve().parents[1]
HUB = PIPELINE.parent.parent
RESEARCH = HUB / "research-cycle"
REVIEW = RESEARCH / "literature-review"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ManuscriptImportTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.project = self.root / "workspace"
        self.source = self.root / "source.tex"
        self.cfg = self.root / "input.json"
        self.manuscript = self.project / "05_manuscript_zh"
        self.head = "\\documentclass{article}\n\\newcommand{\\Val}{42}\n\\begin{document}\n"
        self.front = ("\\title{Test}\\author{Owner}\\affiliation{Lab}\n"
                      "\\begin{abstract}Original\\end{abstract}\\maketitle\n")
        self.body = "\\section{Data}\\label{a} $\\Val$ \\ref{a} \\cite{x,y,z}\n"
        for name, key in zip(("one", "two", "three"), "xyz"):
            (self.root / (name + ".bib")).write_bytes(("@book{" + key + ",title={X}}\r\n").encode())

    def invoke(self, *flags, tail=None, split=False, error=None):
        if tail is not None:
            self.source.write_text(self.head + self.front + self.body + tail + "\n\\end{document}")
        cmd = ([PIPELINE / "scripts/scaffold_latex_paper.py", "--out", self.project,
                "--source", self.source] if split else
               [PIPELINE / "scripts/create_paper_pipeline.py", "--project", self.project,
                "--title", "Test"] + (["--latex-source", self.source] if tail is not None else []))
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None
                    for p in [self.project, *self.project.rglob("*")] if p.exists()}
        before = snapshot()
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", *cmd, *flags],
                                capture_output=True, encoding="utf-8", cwd=self.root)
        self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
        if error:
            self.assertIn(error.lower(), result.stderr.lower())
            self.assertEqual(snapshot(), before)

    def test_ordered_sources_and_original_tex(self):
        self.invoke(tail="% \\bibliography{ignored}\n\\bibliographystyle{plain}\n"
                         "\\bibliography {one,two,three}")
        final = "\n".join(p.read_text() for p in self.manuscript.rglob("*.tex"))
        for chunk in (self.head.splitlines()[1], self.front.strip(), self.body.strip(),
                      r"\bibliography {references/one,references/two,references/three}"):
            self.assertIn(chunk, final)
        for name in ("one.bib", "two.bib", "three.bib"):
            self.assertEqual((self.root / name).read_bytes(),
                             (self.manuscript / "references" / name).read_bytes())

    def test_bibliography_conflicts_stop_before_writing(self):
        (self.root / "other").mkdir()
        (self.root / "other/one.bib").write_text("@article{u,}")
        (self.root / "extra.bib").write_text("@article(x, title={B})")
        for split in (False, True):
            for names, error in (("one,absent,three", "absent"), ("one,extra", "duplicate"),
                                 ("one,other/one", "collision"), (r"\list", "manual")):
                with self.subTest(names=names, split=split):
                    self.invoke("--force", split=split, tail=r"\bibliography{" + names + "}", error=error)
            self.invoke("--bib", self.root / "one.bib", split=split,
                        tail=r"\bibliography{one,two}", error="--bib")
            for tail in (r"\bibliography{one}\bibliography{two}", r"\addbibresource{one.bib}"):
                self.invoke(split=split, tail=tail, error="manual")

    def test_no_nearby_substitution_or_implicit_database(self):
        sub = self.root / "draft"
        sub.mkdir()
        self.source = sub / "local.tex"
        (sub / "unrelated.bib").write_bytes(b"unused")
        self.invoke(tail=r"\bibliography{absent}", error="absent")
        self.invoke(tail=r"% \bibliography{absent}")
        self.assertFalse(list(self.project.rglob("*.bib")))
        self.assertNotIn(r"\bibliography{", (self.manuscript / "backmatter.tex").read_text())

    def test_explicit_external_single_database(self):
        sub = self.root / "draft"
        sub.mkdir()
        self.source = sub / "local.tex"
        self.invoke("--bib", self.root / "one.bib", split=True, tail=r"\bibliography{mapped}")
        self.assertIn(r"\bibliography{references/one}", (self.project / "backmatter.tex").read_text())

    def test_single_database_duplicate_keys_including_explicit_mapping(self):
        db = self.root / "one.bib"
        db.write_bytes(b"@article{xx,title={First}}\n@book(xx,title={Second})\n")
        for split in (False, True):
            for flags in ((), ("--bib", db)):
                with self.subTest(split=split, explicit=bool(flags)):
                    self.project = self.root / f"dup-{split}-{bool(flags)}"
                    self.invoke(*flags, split=split, tail=r"\bibliography{one}", error="duplicate")

    def test_single_database_ignores_comments_and_non_entries(self):
        db = self.root / "one.bib"
        content = (b"% @article{x,title={Inactive}}\n@comment{\n@book{x,title={Old}}\n}\n"
                   b'@string{pub = "Example"}\n@preamble{"Text"}\n'
                   b"@book{x,title={First}}\n@book(y,title={Second})\n@book{z,title={Third}}\n")
        db.write_bytes(content)
        self.invoke(tail=r"\bibliography{one}")
        self.assertEqual((self.manuscript / "references/one.bib").read_bytes(), content)

    def test_configuration_conflicts_and_byte_preservation(self):
        self.project.mkdir()
        dst = self.project / "paper_config.json"
        original = b'\xef\xbb\xbf{ "venue":"PRL", "title":"Test" }\r\n'
        dst.write_bytes(original)
        for config, error in (({"title": "New"}, "title"), ({"title": "Test", "venue": "PRA"}, "venue")):
            self.cfg.write_text(json.dumps(config))
            self.invoke("--paper-config", self.cfg, "--force", error=error)
        self.cfg.write_text('{"title":"Test","venue":"PRL"}')
        self.invoke("--paper-config", self.cfg, "--force")
        self.assertEqual(dst.read_bytes(), original)
        self.assertIn("aps,prl,", (self.manuscript / "preamble.tex").read_text())
        self.cfg.write_text('{"title":"Test"}')
        self.invoke("--paper-config", self.cfg, "--force")
        self.assertEqual(dst.read_bytes(), original)
        self.assertIn("aps,prl,", (self.manuscript / "preamble.tex").read_text())

    def test_title_author_and_abstract_disagreement(self):
        for config, field in (({"title": "Another"}, "title"), ({"authors": [{"name": "Other"}]}, "author"),
                              ({"abstract": "Replacement"}, "abstract")):
            self.cfg.write_text(json.dumps(config))
            self.invoke("--paper-config", self.cfg, tail="", error=field)
        self.front = r"\title{Different}\maketitle"
        self.invoke(tail="", error="title")

    def test_partial_workspace_date_and_reimport_guards(self):
        self.front += "\\date{2022}\n"
        self.cfg.write_text('{"date":"2019"}')
        self.invoke("--paper-config", self.cfg, tail="", error="date")
        self.manuscript.mkdir(parents=True)
        (self.manuscript / "frontmatter.tex").write_bytes(b"\\title{Old}")
        self.invoke(error="title")
        self.invoke("--force", error="frontmatter.tex")
        self.invoke("--force", tail="", error="frontmatter.tex")
        self.project = self.root / "imported"
        self.invoke(tail="")
        self.invoke("--force", error="import")

    def test_regular_template_force_refresh_and_unchanged_rerun(self):
        self.cfg.write_text('{"authors":[{"name":"Owner","affiliations":["Lab"]}]}')
        self.invoke("--paper-config", self.cfg)
        front = self.manuscript / "frontmatter.tex"
        original = front.read_bytes()
        self.assertIn(b"Owner", original)
        (self.project / "pipeline_context.md").write_text("manual notes")
        self.invoke()
        self.assertEqual((self.project / "pipeline_context.md").read_text(), "manual notes")
        self.invoke("--force")
        self.assertEqual(front.read_bytes(), original)
        self.assertIn("Title: Test", (self.project / "pipeline_context.md").read_text(encoding="utf-8"))

    def test_force_never_discards_edits_in_configured_draft(self):
        self.invoke()
        self.assertTrue((self.project / "paper_config.json").is_file())
        # This earlier output would change if the writer started before checking the manuscript.
        (self.project / "pipeline_context.md").write_bytes(b"manual notes")
        for name, edit in (
            ("frontmatter.tex", b"\\title{Changed}"),
            ("frontmatter.tex", b"\\author{Real Author}"),
            ("frontmatter.tex", b"\\begin{abstract}Results\\end{abstract}"),
            ("preamble.tex", b"\\newcommand{\\MyMacro}{42}"),
            ("sections/01_body.tex", b"% TODO\nUser result: 42."),
            ("backmatter.tex", b"\\bibliography{user}"),
            ("main.tex", b"\\input{custom}"),
        ):
            with self.subTest(name=name, edit=edit):
                target = self.manuscript / name
                original = target.read_bytes()
                target.write_bytes(original + edit + b"\r\n")
                self.invoke("--force", error=target.name)
                target.write_bytes(original)

    def test_reimport_preserves_user_edits_in_both_entrypoints(self):
        for split in (False, True):
            with self.subTest(split=split):
                self.project = self.root / ("split" if split else "full")
                out = self.project if split else self.project / "05_manuscript_zh"
                tail = r"\bibliography{one,two,three}"
                self.invoke(split=split, tail=tail)
                self.invoke("--force", split=split, tail=tail)
                body, = (out / "sections").glob("*.tex")
                for target in (body, out / "references/one.bib"):
                    original = target.read_bytes()
                    target.write_bytes(original + b"% Author addition.\n")
                    self.invoke("--force", split=split, tail=tail, error=target.name)
                    target.write_bytes(original)

    def test_force_without_template_does_not_reset_authored_body(self):
        self.invoke()
        body = self.manuscript / "sections/01_body.tex"
        content = b"Written by the author.\r\n"
        body.write_bytes(content)
        self.invoke("--no-template", "--force")
        self.assertEqual(body.read_bytes(), content)

    def test_revtex_venue_conflicts_with_spacing_and_comments(self):
        self.cfg.write_text('{"venue":"PRL"}')
        for index, declaration in enumerate((
            r"\documentclass [aps,pra]{revtex4-2}",
            r"\documentclass[aps,pra] {revtex4-2}",
            "\\documentclass\n[aps,pra]\n{revtex4-2}",
            "\\documentclass[\n aps,\n pra,\n reprint\n]{revtex4-2}",
            "\\documentclass\t[aps,% comment\npra]{revtex4-2}",
            r"\documentclass[aps,pra,prl]{revtex4-2}",
            r"\documentclass[aps,\myjournal]{revtex4-2}",
            r"\documentclass[aps,pra]{\myclass}",
        )):
            with self.subTest(declaration=declaration):
                self.project = self.root / f"venue-{index}"
                self.head = declaration + "\n\\begin{document}\n"
                self.invoke("--paper-config", self.cfg, tail="", error="venue")
        self.project = self.root / "unspecified"
        self.head = "\\documentclass[aps,pra,prl]{revtex4-2}\n\\begin{document}\n"
        self.invoke(tail="", error="venue")

    def test_matching_revtex_and_commented_old_declaration(self):
        for journal in ("pra", "prl"):
            with self.subTest(journal=journal):
                self.project = self.root / journal
                self.cfg.write_text(json.dumps({"venue": journal.upper()}))
                other = "pra" if journal == "prl" else "prl"
                self.head = (f"% \\documentclass[aps,{other}]{{revtex4-2}}\n"
                             f"\\documentclass \n[aps, {journal}, reprint] \t{{revtex4-2}}\n"
                             "\\begin{document}\n")
                self.invoke("--paper-config", self.cfg, tail="")
                actual = (self.project / "05_manuscript_zh/preamble.tex").read_text()
                self.assertIn(self.head.split(r"\begin{document}")[0].strip(), actual)

    def test_generic_or_explicit_journal(self):
        for i, venue in enumerate((None, "", "Nature", "未定", "unknown", "not-prl", "PRA", "PRL")):
            with self.subTest(venue=venue):
                self.project = self.root / str(i)
                self.cfg.write_text(json.dumps({"venue": venue}))
                self.invoke(*(["--paper-config", self.cfg] if venue is not None else []))
                text = "\n".join(p.read_text(encoding="utf-8") for p in self.project.rglob("*") if p.is_file())
                self.assertIn(r"\title{Test}", text)
                self.assertNotRegex(text.lower(), "author one|example.edu|quantum walk|tomography|sparse measurement")
                if venue in ("PRA", "PRL"):
                    self.assertIn("aps," + venue.lower() + ",", text)
                else:
                    self.assertIn(r"\documentclass{article}", text)
                    self.assertNotIn("revtex4-2", text)



class LiteraturePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.search = load("literature_search", REVIEW / "scripts/search_databases.py")
        cls.verify = load("literature_verify", REVIEW / "scripts/verify_citations.py")
        cls.pipeline = load("literature_pipeline", PIPELINE / "scripts/create_paper_pipeline.py")

    def test_optional_lane_is_lazy_and_legacy_contract_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "paper"
            args = self.pipeline.parse_args(["--project", str(root), "--title",
                                            "Qualitative theory", "--no-template"])
            self.pipeline.create_pipeline(args)
            self.assertFalse((root / "00_research_logic/literature").exists())
            self.assertFalse((root / ".research").exists())
            self.assertFalse((root / "05_manuscript_zh/figures").exists())
            self.assertEqual(json.loads((root / "paper_config.json").read_text())["schema_version"], 1)
            context = (root / "pipeline_context.md").read_text()
            self.assertIn("literature-review", context)
            self.assertIn("literature-triage-matrix", context)
            self.assertEqual(len(self.pipeline.STAGE_DIRS), 8)

    def test_duplicate_versions_preserve_counterevidence_without_mutating_input(self):
        records = [
            {"doi": "https://doi.org/10.1234/ABC", "title": "Initial",
             "year": 2020, "finding": "positive", "record_id": "R1"},
            {"doi": "doi:10.1234/abc", "title": "Correction",
             "year": 2025, "finding": "negative", "record_id": "R2"},
        ]
        before = json.dumps(records)
        grouped = self.search.deduplicate_results(records)
        self.assertEqual(len(grouped), 1)
        self.assertEqual(grouped[0]["triage_duplicate_records"][0]["finding"], "negative")
        self.assertEqual(grouped[0]["triage_duplicate_indices"], [1])
        self.assertEqual(json.dumps(records), before)
        filtered = self.search.filter_by_year(grouped, 2024, 2026)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["triage_year_state"], "pending_version_conflict")

    def test_identical_title_distinct_dois_are_not_one_study(self):
        records = [{"doi": "10.1234/a", "title": "Shared title"},
                   {"doi": "10.1234/b", "title": "Shared title"},
                   {"title": ""}, {"title": ""}]
        self.assertEqual(len(self.search.deduplicate_results(records)), 4)

    def test_unknown_year_retained_pending_not_eligible(self):
        records = [{"title": "Current", "year": 2025},
                   {"title": "Unknown", "year": None},
                   {"title": "Old", "year": 2020},
                   {"title": "Bad", "year": True}]
        result = self.search.filter_by_year(records, 2024, 2026)
        self.assertEqual([r["title"] for r in result], ["Current", "Unknown", "Bad"])
        self.assertEqual(result[1]["triage_year_state"], "pending")
        self.assertNotIn("triage_year_state", records[1])
        text = self.search.format_search_results(result, "markdown")
        self.assertEqual(text.count("**Year review**"), 2)

    def test_ordering_does_not_remove_low_or_missing_citation_records(self):
        records = [{"title": "Negative", "citations": 0},
                   {"title": "Unknown", "citations": None},
                   {"title": "Popular", "citations": 1000}]
        ranked = self.search.rank_results(records, "citations")
        self.assertEqual({r["title"] for r in ranked}, {r["title"] for r in records})
        self.assertEqual(len(ranked), 3)

    def record_cli(self, records, *options):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "records.json"
            source.write_text(json.dumps(records), encoding="utf-8")
            before = source.read_bytes()
            run = subprocess.run([sys.executable, "-X", "utf8", "-B",
                str(REVIEW / "scripts/search_databases.py"), str(source),
                "--format", "json", "--summary", *options], text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(list(Path(directory).iterdir()), [source])
            return json.loads(run.stdout), json.loads(run.stderr)

    def test_default_example_without_year_options_reports_pending_years(self):
        records = [{"title": "Undated", "year": None},
                   {"title": "Missing"}, {"title": "Dated", "year": "2025"}]
        result, summary = self.record_cli(records, "--deduplicate")
        self.assertEqual(summary["pending_years"], [0, 1])
        self.assertEqual([r["triage_year_information_state"] for r in result],
                         ["missing", "missing", "parsed"])
        self.assertTrue(all(r["triage_year_range_state"] == "not_requested" for r in result))
        self.assertNotIn("year", result[1])
        self.assertEqual(result[2]["year"], "2025")
        self.assertIn("**Year review**", self.search.format_search_results(result, "markdown"))

    def test_empty_and_invalid_year_values_default_to_pending_without_guessing(self):
        raw = [None, "", "  ", "unknown", "202X", True, 2025.0, 0, "0000",
               "2025-01-01", [2025], {"print": 2025}]
        result, summary = self.record_cli([{"year": y} for y in raw])
        self.assertEqual(summary["pending_years"], list(range(len(raw))))
        self.assertEqual([r["year"] for r in result], raw)
        self.assertTrue(all(r["triage_year_state"] == "pending" for r in result))
        self.assertEqual(result[0]["triage_year_information_state"], "missing")
        self.assertEqual(result[3]["triage_year_information_state"], "unparseable")

    def test_start_only_filter_retains_unknown_and_inclusive_boundary(self):
        result, summary = self.record_cli([
            {"year": 2023}, {"year": 2024}, {"year": None}, {"year": 9999}],
            "--year-start", "2024")
        self.assertEqual([r["year"] for r in result], [2024, None, 9999])
        self.assertEqual(summary["pending_years"], [2])
        self.assertEqual(result[1]["triage_year_range_state"], "pending_review")

    def test_end_only_filter_retains_unknown_and_inclusive_boundary(self):
        result, summary = self.record_cli([
            {"year": 1000}, {"year": 2026}, {"year": "bad"}, {"year": 2027}],
            "--year-end", "2026")
        self.assertEqual([r["year"] for r in result], [1000, 2026, "bad"])
        self.assertEqual(summary["pending_years"], [2])

    def test_full_range_filters_known_dates_only_and_keeps_original_indices(self):
        result, summary = self.record_cli([
            {"year": 2023}, {"year": 2024}, {"year": None},
            {"year": 2026}, {"year": 2027}, {"year": "bad"}],
            "--year-start", "2024", "--year-end", "2026", "--rank", "year")
        self.assertEqual({r["triage_source_index"] for r in result}, {1, 2, 3, 5})
        self.assertEqual(set(summary["pending_years"]), {2, 5})
        self.assertEqual(result[0]["year"], 2026)

    def test_calendar_bounds_are_parsed_without_filter_not_scientifically_verified(self):
        result, summary = self.record_cli([{"year": y} for y in ["0001", 1000, "9999", "0000"]])
        self.assertEqual(summary["pending_years"], [3])
        self.assertTrue(all(r["triage_year_state"] == "parsed_not_range_filtered" for r in result[:3]))
        self.assertTrue(all(r["triage_year_information_state"] == "parsed" for r in result[:3]))

    def test_conflicting_group_is_pending_with_and_without_range(self):
        records = [{"doi": "10.1234/a", "year": 2020, "source": "Export A"},
                   {"doi": "10.1234/a", "year": 2025, "source": "Export B"}]
        for options in [(), ("--year-start", "2024"), ("--year-end", "2021"),
                        ("--year-start", "2024", "--year-end", "2026")]:
            with self.subTest(options=options):
                result, summary = self.record_cli(records, "--deduplicate", *options)
                self.assertEqual(summary["pending_years"], [0])
                self.assertEqual(result[0]["triage_year_information_state"], "conflicting")
                self.assertEqual(result[0]["year"], 2020)
                self.assertEqual(result[0]["source"], "Export A")
                self.assertEqual(result[0]["triage_duplicate_records"], [records[1]])

    def test_same_parsed_year_does_not_invent_conflict_between_string_and_integer(self):
        result, summary = self.record_cli([
            {"doi": "10.1234/a", "year": 2025, "source": "A"},
            {"doi": "10.1234/a", "year": "2025", "source": "B"}], "--deduplicate")
        self.assertEqual(summary["pending_years"], [])
        self.assertEqual(result[0]["triage_year_information_state"], "parsed")
        self.assertEqual(result[0]["triage_duplicate_records"][0]["year"], "2025")
        self.assertEqual(result[0]["triage_duplicate_review"], "pending")

    def test_known_unknown_source_disagreement_does_not_silently_resolve_year(self):
        result, summary = self.record_cli([
            {"doi": "10.1234/a", "year": 2025, "source": "A"},
            {"doi": "10.1234/a", "year": None, "source": "B"}], "--deduplicate")
        self.assertEqual(summary["pending_years"], [0])
        self.assertEqual(result[0]["triage_year_state"], "pending_version_conflict")

    def test_empty_corpus_is_not_turned_into_literature_evidence(self):
        result, summary = self.record_cli([], "--deduplicate")
        self.assertEqual(result, [])
        self.assertEqual(summary["total_results"], 0)
        self.assertEqual(summary["pending_years"], [])

    def test_record_cli_preserves_raw_input_and_emits_uncertainty(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "records.json"
            source.write_text(json.dumps([
                {"doi": "10.1234/a", "year": None, "title": "Abstract lead"},
                {"doi": "10.1234/a", "year": None, "title": "Version B"}]), encoding="utf-8")
            before = source.read_bytes()
            result = subprocess.run([sys.executable, "-X", "utf8", "-B",
                str(REVIEW / "scripts/search_databases.py"), str(source),
                "--deduplicate", "--year-start", "2024", "--format", "json", "--summary"],
                text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)[0]["triage_year_state"], "pending")
            summary = json.loads(result.stderr)
            self.assertEqual(summary["pending_years"], [0])
            self.assertEqual(summary["duplicate_groups"][0]["duplicate_indices"], [1])
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(list(Path(directory).iterdir()), [source])

    def test_both_writers_refuse_existing_output_and_preserve_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "owner.txt"
            target.write_text("owner content", encoding="utf-8")
            for module in (self.search, self.verify):
                with self.subTest(module=module.__name__):
                    with self.assertRaises(FileExistsError):
                        module.write_new_output(target, "replacement")
                    self.assertEqual(target.read_text(), "owner content")
                    fresh = Path(directory) / (module.__name__ + ".json")
                    module.write_new_output(fresh, "{}")
                    self.assertEqual(fresh.read_text(), "{}")

    def test_both_writers_reject_reparse_flag(self):
        fake_info = types.SimpleNamespace(st_mode=0o040755, st_file_attributes=0x400)
        for module in (self.search, self.verify):
            with mock.patch.object(Path, "lstat", return_value=fake_info):
                with self.assertRaisesRegex(ValueError, "reparse"):
                    module.validate_output(Path("new-result.json"))

    def test_both_writers_reject_linked_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real = root / "real"
            real.mkdir()
            link = root / "link"
            try:
                link.symlink_to(real, target_is_directory=True)
            except OSError:
                self.skipTest("symlink creation unavailable on this platform")
            for module in (self.search, self.verify):
                with self.assertRaises(ValueError):
                    module.write_new_output(link / "result.json", "{}")
            self.assertFalse((real / "result.json").exists())

    def verifier(self):
        instance = self.verify.CitationVerifier.__new__(self.verify.CitationVerifier)
        instance.email = None
        instance.session = mock.Mock()
        return instance

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics")
    def test_both_writers_reject_actual_junction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real, link = root / "real", root / "junction"
            real.mkdir()
            creation = subprocess.run(["cmd", "/d", "/c", "mklink", "/J",
                                       str(link), str(real)], capture_output=True, text=True)
            self.assertEqual(creation.returncode, 0, creation.stderr)
            for module in (self.search, self.verify):
                with self.assertRaises(ValueError):
                    module.write_new_output(link / "result.json", "{}")
            self.assertFalse((real / "result.json").exists())

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics")
    def test_writers_reject_junction_even_with_parent_escape_component(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real, link = root / "real", root / "junction"
            real.mkdir()
            creation = subprocess.run(["cmd", "/d", "/c", "mklink", "/J",
                                       str(link), str(real)], capture_output=True, text=True)
            self.assertEqual(creation.returncode, 0, creation.stderr)
            for module in (self.search, self.verify):
                with self.assertRaises(ValueError):
                    module.write_new_output(link / ".." / "escaped.json", "{}")
            self.assertFalse((root / "escaped.json").exists())

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics")
    def test_generator_refuses_junction_root_and_stage_before_any_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root / "outside"
            outside.mkdir()
            for is_root in (True, False):
                with self.subTest(is_root=is_root):
                    project = root / ("alias" if is_root else "project")
                    if not is_root:
                        project.mkdir()
                    link = project if is_root else project / "00_research_logic"
                    creation = subprocess.run(["cmd", "/d", "/c", "mklink", "/J",
                        str(link), str(outside)], capture_output=True, text=True)
                    self.assertEqual(creation.returncode, 0, creation.stderr)
                    args = self.pipeline.parse_args(["--project", str(project), "--title", "Scope", "--no-template"])
                    with self.assertRaisesRegex(ValueError, "reparse"):
                        self.pipeline.create_pipeline(args)
                    self.assertEqual(list(outside.iterdir()), [])
                    self.assertFalse((project / "paper_config.json").exists())

    def test_generator_rerun_preserves_existing_frontmatter_without_force(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            args = self.pipeline.parse_args(["--project", str(project), "--title", "Scope"])
            with contextlib.redirect_stdout(io.StringIO()):
                self.pipeline.create_pipeline(args)
            manuscript = project / "05_manuscript_zh"
            self.assertIn(r"\title{Scope}", (manuscript / "frontmatter.tex").read_text(encoding="utf-8"))
            owner = {"frontmatter.tex": "owner frontmatter", "preamble.tex": "owner preamble"}
            for name, content in owner.items():
                (manuscript / name).write_text(content, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.pipeline.create_pipeline(args)
            for name, content in owner.items():
                self.assertEqual((manuscript / name).read_text(encoding="utf-8"), content)

    def test_generator_reparse_preflight_has_no_directory_side_effect(self):
        fake_info = types.SimpleNamespace(st_mode=0o040755, st_file_attributes=0x400)
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "new-project"
            args = self.pipeline.parse_args(["--project", str(project), "--title", "Scope", "--no-template"])
            with mock.patch.object(Path, "lstat", return_value=fake_info):
                with self.assertRaisesRegex(ValueError, "reparse"):
                    self.pipeline.create_pipeline(args)
            self.assertFalse(project.exists())

    def test_registered_doi_never_establishes_claim_support(self):
        instance = self.verifier()
        responses = [mock.Mock(status_code=200), mock.Mock(status_code=200)]
        responses[0].json.return_value = {"responseCode": 1, "handle": "10.1234/a"}
        responses[1].json.return_value = {"message": {"DOI": "10.1234/a",
                                                    "title": ["Unrelated study"]}}
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "review.md"
            paper.write_text("Claim supported? DOI 10.1234/a", encoding="utf-8")
            with mock.patch.object(instance, "_get", side_effect=responses), \
                 mock.patch.object(self.verify.time, "sleep"):
                report = instance.verify_citations_in_file(str(paper))
        self.assertEqual(report["outcome"], "registration_checked")
        self.assertEqual(report["verified"], ["10.1234/a"])
        self.assertEqual(report["claim_support_state"], "unassessed")
        self.assertIn("not claim support", report["verification_scope"])
        checks = report["citation_checks"]["10.1234/a"]
        self.assertEqual(checks["doi_registration_state"], "registered")
        self.assertEqual(checks["metadata_identity_state"], "matched_doi")
        for axis in ("metadata_match_state", "claim_support_state", "retraction_state",
                     "scientific_quality_state"):
            self.assertEqual(checks[axis], "unassessed")
            self.assertEqual(report[axis], "unassessed")

    def test_registered_doi_with_unavailable_metadata_keeps_report_incomplete(self):
        instance = self.verifier()
        response = mock.Mock(status_code=200)
        response.json.return_value = {"responseCode": 1, "handle": "10.1234/a"}
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "review.md"
            paper.write_text("10.1234/a", encoding="utf-8")
            with mock.patch.object(instance, "_get", side_effect=[response, mock.Mock(status_code=503)]), \
                 mock.patch.object(self.verify.time, "sleep"):
                report = instance.verify_citations_in_file(str(paper))
        self.assertEqual(report["outcome"], "incomplete")
        self.assertEqual(report["verified"], ["10.1234/a"])
        self.assertEqual(report["metadata_unavailable"], ["10.1234/a"])
        self.assertEqual(report["citation_checks"]["10.1234/a"]["metadata_match_state"], "unassessed")

    def test_network_failure_retains_incomplete_report_and_unassessed_axes(self):
        class RequestFailure(Exception):
            pass
        instance = self.verifier()
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "review.md"
            paper.write_text("10.1234/a", encoding="utf-8")
            with mock.patch.object(self.verify, "requests", types.SimpleNamespace(RequestException=RequestFailure)), \
                 mock.patch.object(instance, "_get", side_effect=RequestFailure("offline timeout")), \
                 mock.patch.object(self.verify.time, "sleep"):
                report = instance.verify_citations_in_file(str(paper))
        self.assertEqual(report["outcome"], "incomplete")
        self.assertEqual(report["inconclusive"], ["10.1234/a"])
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["citation_checks"]["10.1234/a"]["doi_registration_state"], "inconclusive")
        self.assertEqual(report["scientific_quality_state"], "unassessed")

    def test_record_cli_refuses_existing_output_before_processing(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / "records.json", Path(directory) / "owner.json"
            source.write_text('[{"year":null}]', encoding="utf-8")
            target.write_text("owner bytes", encoding="utf-8")
            run = subprocess.run([sys.executable, "-X", "utf8", "-B",
                str(REVIEW / "scripts/search_databases.py"), str(source), "--output", str(target)],
                text=True, capture_output=True)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(target.read_text(), "owner bytes")

    def test_both_writers_reject_dangling_symlink_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "link.json"
            missing = Path(directory) / "missing.json"
            try:
                target.symlink_to(missing)
            except OSError:
                self.skipTest("symlink creation unavailable on this platform")
            for module in (self.search, self.verify):
                with self.assertRaises(ValueError):
                    module.write_new_output(target, "{}")
            self.assertFalse(missing.exists())

    def test_both_writers_do_not_create_missing_parent_or_hide_io_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "missing" / "output.json"
            for module in (self.search, self.verify):
                with self.assertRaises(FileNotFoundError):
                    module.write_new_output(target, "{}")
            self.assertFalse(target.parent.exists())

    def test_mismatched_registered_identity_remains_unresolved(self):
        instance = self.verifier()
        response = mock.Mock(status_code=200)
        response.json.return_value = {"responseCode": 1, "handle": "10.1234/wrong"}
        with mock.patch.object(instance, "_get", return_value=response):
            registered, detail = instance.verify_doi("10.1234/a")
        self.assertFalse(registered)
        self.assertEqual(detail["status"], "inconclusive")

    def test_timeout_is_inconclusive_not_fabrication(self):
        class RequestFailure(Exception):
            pass
        instance = self.verifier()
        fake_requests = types.SimpleNamespace(RequestException=RequestFailure)
        with mock.patch.object(self.verify, "requests", fake_requests), \
             mock.patch.object(instance, "_get", side_effect=RequestFailure("timeout")):
            registered, detail = instance.verify_doi("10.1234/a")
        self.assertFalse(registered)
        self.assertEqual(detail["status"], "inconclusive")

    def test_missing_optional_dependency_preserves_offline_path(self):
        with mock.patch.object(self.verify, "requests", None):
            instance = self.verify.CitationVerifier()
            self.assertEqual(instance.extract_dois("10.1234/A"), ["10.1234/a"])
            registered, detail = instance.verify_doi("10.1234/a")
            self.assertFalse(registered)
            self.assertEqual(detail["reason"], "optional_requests_unavailable")

    def test_no_doi_cli_returns_incomplete_without_new_files(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "review.md"
            source.write_text("Historical archive with no DOI; verify manually.", encoding="utf-8")
            result = subprocess.run([sys.executable, "-X", "utf8", "-B",
                str(REVIEW / "scripts/verify_citations.py"), str(source)],
                text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            report = json.loads(result.stdout)
            self.assertEqual(report["outcome"], "incomplete")
            self.assertEqual(report["claim_support_state"], "unassessed")
            self.assertEqual(list(Path(directory).iterdir()), [source])

    def test_unsafe_output_is_rejected_before_network(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "review.md", Path(directory) / "owner.json"
            source.write_text("DOI 10.1234/a", encoding="utf-8")
            output.write_text("owner", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["verify", str(source), "--output", str(output)]), \
                 mock.patch.object(self.verify, "CitationVerifier") as verifier, \
                 contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    self.verify.main()
                self.assertEqual(raised.exception.code, 1)
                verifier.assert_not_called()
            self.assertEqual(output.read_text(), "owner")

    def test_markdown_routes_resolve_for_changed_skills_and_notices(self):
        roots = [REVIEW, RESEARCH / "literature-triage-matrix", RESEARCH / "research-logic-skill",
                 RESEARCH / "experiment-design-skill", RESEARCH / "data-analysis"]
        broken = []
        for root in roots:
            for file in root.rglob("*.md"):
                for target in re.findall(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)", file.read_text(encoding="utf-8")):
                    if target.startswith(("https://", "http://", "mailto:", "#")):
                        continue
                    if not (file.parent / target).exists():
                        broken.append((str(file), target))
        self.assertEqual(broken, [])

    def test_new_skill_layout_excludes_paid_and_pdf_generators(self):
        files = {p.name for p in (REVIEW / "scripts").glob("*.py")}
        self.assertEqual(files, {"search_databases.py", "verify_citations.py"})
        self.assertTrue((REVIEW / 'SKILL.md').is_file())


class GoalClarificationIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pipeline = load('goal_pipeline', PIPELINE / 'scripts/create_paper_pipeline.py')

    def test_goal_templates_use_existing_artifacts_without_extra_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'paper'
            args = self.pipeline.parse_args(['--project', str(root), '--title',
                                            'Qualitative theory', '--no-template'])
            with contextlib.redirect_stdout(io.StringIO()):
                self.pipeline.create_pipeline(args)
            files = {str(p.relative_to(root)).replace('\\', '/')
                     for p in root.rglob('*') if p.is_file()}
            self.assertEqual(files, {
                'paper_config.json', 'pipeline_context.md',
                '00_research_logic/intake.md', '00_research_logic/research_logic.md',
                '01_experiment_design/experiment_plan.md',
                '06_review_gate/author_review_checklist.md',
                '07_polished_submission/build_report.md'})
            intake = (root / '00_research_logic/intake.md').read_text(encoding='utf-8')
            context = (root / 'pipeline_context.md').read_text(encoding='utf-8')
            logic = (root / '00_research_logic/research_logic.md').read_text(encoding='utf-8')
            self.assertIn('## Work Goal and Decision Source', intake)
            self.assertNotIn('## Work Goal and Decision Source', context)
            self.assertNotIn('## Work Goal and Decision Source', logic)
            self.assertIn('references/goal-clarification.md', context)
            self.assertIn('## Focal Question and Mode', logic)
            self.assertEqual(json.loads((root / 'paper_config.json').read_text())['schema_version'], 1)

    def test_after_analysis_handoffs_resolve_to_one_stage_3_exit(self):
        # Exercise the real CLI and resolve its package-relative navigation outside
        # the repository. This checks wiring, not scientific route selection.
        contract = PIPELINE / 'references/paper-pipeline.md'
        anchor = 'after-analysis'
        with tempfile.TemporaryDirectory() as directory:
            # Run the paper entry from its own package, with no management package beside it.
            package = Path(directory) / PIPELINE.name
            shutil.copytree(PIPELINE, package, ignore=shutil.ignore_patterns('tests', '__pycache__'))
            root = Path(directory) / 'paper'
            result = root / '03_results' / 'curator-reviewed.md'
            result.parent.mkdir(parents=True)
            original = b'# Synthetic finding R2\r\nScope: reviewed shelf cards only.\r\n'
            result.write_bytes(original)
            run = subprocess.run([sys.executable, '-X', 'utf8', '-B',
                str(package / 'scripts/create_paper_pipeline.py'), '--project', str(root),
                '--title', 'Synthetic research round', '--no-template'],
                cwd=directory, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            context = (root / 'pipeline_context.md').read_text(encoding='utf-8')
            refs = re.findall(r'`([^`\n]+)#after-analysis`', context)
            local_contract = package / 'references/paper-pipeline.md'
            self.assertEqual([(package.parent / ref).resolve() for ref in refs], [local_contract.resolve()])
            self.assertEqual(local_contract.read_bytes(), contract.read_bytes())
            self.assertEqual({p.name for p in root.iterdir() if p.is_dir()},
                             set(self.pipeline.STAGE_DIRS))
            self.assertEqual(result.read_bytes(), original)
            self.assertEqual(list(result.parent.iterdir()), [result])
            self.assertEqual(list((root / '04_reports').iterdir()), [])
            self.assertEqual([p.name for p in (root / '06_review_gate').iterdir()],
                             ['author_review_checklist.md'])

        for entry in (PIPELINE / 'SKILL.md', RESEARCH / 'data-analysis/SKILL.md',
                      HUB / 'figures-and-reports/research-html-report/SKILL.md',
                      HUB / 'README.md', HUB / 'README.en.md'):
            with self.subTest(entry=entry):
                refs = re.findall(r'\]\(([^)#]+)#after-analysis\)', entry.read_text(encoding='utf-8'))
                self.assertEqual([(entry.parent / ref).resolve() for ref in refs], [contract])
        stage_3 = contract.read_text(encoding='utf-8').split('## Stage 3:', 1)[1].split('## Stage 4:', 1)[0]
        headings = re.findall(r'^### (.+)$', stage_3, re.M)
        self.assertEqual([h.lower().replace(' ', '-') for h in headings].count(anchor), 1)

    def test_legacy_goal_artifacts_preserve_raw_bytes_and_tree_without_force(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'paper'
            args = self.pipeline.parse_args(['--project', str(root), '--title',
                                            'Legacy paper', '--no-template'])
            with contextlib.redirect_stdout(io.StringIO()):
                self.pipeline.create_pipeline(args)
            for relative in ('pipeline_context.md', '00_research_logic/intake.md',
                             '00_research_logic/research_logic.md',
                             '01_experiment_design/experiment_plan.md',
                             '06_review_gate/author_review_checklist.md',
                             '07_polished_submission/build_report.md'):
                (root / relative).write_bytes(b'\xef\xbb\xbf# Owner legacy document\r\n\r\n'
                    + '只改语言，原审批保持；没有新目标字段。\r\n'.encode('utf-8'))
            before = {str(p.relative_to(root)): p.read_bytes()
                      for p in root.rglob('*') if p.is_file()}
            directories = {str(p.relative_to(root)) for p in root.rglob('*') if p.is_dir()}
            run = subprocess.run([sys.executable, '-X', 'utf8', '-B',
                str(PIPELINE / 'scripts/create_paper_pipeline.py'), '--project', str(root),
                '--title', 'Ignored replacement title', '--no-template'],
                text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual({str(p.relative_to(root)): p.read_bytes()
                              for p in root.rglob('*') if p.is_file()}, before)
            self.assertEqual({str(p.relative_to(root)) for p in root.rglob('*') if p.is_dir()}, directories)

    def test_new_review_handoff_has_goal_authority_and_nontext_change_checks(self):
        # These are template checks only, not proof of reviewer/agent behavior.
        review = self.pipeline.review_gate_template()
        report = self.pipeline.build_report_template()
        self.assertIn('method, data, source-evidence and figure-meaning changes', review)
        self.assertIn('Author approval is separate from action authority', review)
        self.assertIn('Post-outcome amendments', review)
        self.assertIn('Authority for the proposed next action', report)

    def test_changed_goal_documents_have_resolvable_local_links(self):
        paths = [PIPELINE / 'SKILL.md', PIPELINE / 'references/paper-pipeline.md',
                 PIPELINE / 'references/goal-clarification.md',
                 RESEARCH / 'research-logic-skill/SKILL.md', HUB / 'README.md',
                 HUB / 'README.en.md', HUB / 'THIRD_PARTY_NOTICES.md']
        broken = []
        for file in paths:
            for target in re.findall(r'\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)',
                                     file.read_text(encoding='utf-8')):
                if target.startswith(('https://', 'http://', 'mailto:', '#')):
                    continue
                if not (file.parent / target).exists():
                    broken.append((str(file), target))
        self.assertEqual(broken, [])

    def test_bilingual_navigation_keeps_counts_and_heading_levels_aligned(self):
        chinese = (HUB / 'README.md').read_text(encoding='utf-8')
        english = (HUB / 'README.en.md').read_text(encoding='utf-8')
        heading_levels = lambda text: [len(m) for m in re.findall(r'^(#+) ', text, re.M)]
        self.assertEqual(heading_levels(chinese), heading_levels(english))
        for text in (chinese, english):
            self.assertEqual(text.count('(workflow-tools/latex-paper-build-skill/references/goal-clarification.md)'), 1)


if __name__ == "__main__":
    unittest.main()
