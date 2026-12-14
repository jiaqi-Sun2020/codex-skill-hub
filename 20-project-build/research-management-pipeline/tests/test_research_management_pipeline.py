from __future__ import annotations

from pathlib import Path
import re
import unittest


class ResearchManagementIntegrationTests(unittest.TestCase):
    def test_log_and_evidence_routes_resolve_before_formal_workflow(self):
        # Navigation only: a Markdown link cannot test an agent's decision or a write.
        root = Path(__file__).resolve().parents[1]
        entry = (root / "SKILL.md").read_text(encoding="utf-8")
        lifecycle = root / "references" / "lifecycle-interface.md"
        contract = lifecycle.read_text(encoding="utf-8")
        before_steps, first_step, _ = entry.partition("\n1. ")
        self.assertTrue(first_step)
        routes = re.findall(r"\]\(([^)#]+)#([^)]+)\)", before_steps)
        headings = [h.lower().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", contract, re.M)]
        for anchor in ("research-log", "after-a-research-round"):
            with self.subTest(anchor=anchor):
                self.assertEqual([(root / path).resolve() for path, a in routes if a == anchor],
                                 [lifecycle.resolve()])
                self.assertEqual(headings.count(anchor), 1)
        template = lifecycle.with_name("research_log.md")
        self.assertTrue(template.is_file())
        links = re.findall(r"\]\(([^)#]+)\)", contract)
        self.assertEqual(sum((lifecycle.parent / p).resolve() == template for p in links), 1)

    def test_skill_is_an_orchestrator_without_a_duplicate_runtime(self):
        skill_root = Path(__file__).resolve().parents[1]
        text = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("validate_contract_registry.py", text)
        self.assertIn("experiment-protocol-audit", text)
        self.assertIn("Neat-Freak", text)
        self.assertIn("project-submission-audit", text)
        self.assertIn("project-agent-generator-skill", text)
        self.assertFalse((skill_root / "scripts").exists())

    def test_engineering_routing_contract_is_skill_local_and_has_no_executor(self):
        skill_root = Path(__file__).resolve().parents[1]
        operations = skill_root / "references" / "engineering-operations.md"
        lifecycle = skill_root / "references" / "lifecycle-interface.md"
        self.assertTrue(operations.is_file())
        self.assertTrue(lifecycle.is_file())
        operations_text = operations.read_text(encoding="utf-8")
        lifecycle_text = lifecycle.read_text(encoding="utf-8")
        self.assertIn("fast-forward", operations_text)
        self.assertIn("head_sha", operations_text)
        self.assertIn("repair:", lifecycle_text)
        self.assertIn("run:", lifecycle_text)


if __name__ == "__main__":
    unittest.main()
