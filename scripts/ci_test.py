"""CG01-CG08. Guardrails for the CI runner, no database or network required."""

import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts import ci_vee as gate


class Tests(unittest.TestCase):
    def test_cg01_mixed_and_renamed(self):
        paths = ["specs/change.md"]
        self.assertEqual(gate.scope(paths), ("G1",))
        self.assertEqual(gate.scope(paths + ["backend/old.py"]), gate.ALL)
        self.assertEqual(gate.scope([]), gate.ALL)

    def test_cg02_duplicates_missing_skips_and_empty(self):
        cases = [
            f"backend/tests/test_vee_or24.py::test_scenario[{key}]"
            for key in sorted(gate.EXPECTED)
        ]
        lock = gate.inventory(cases)
        for wrong in (
            [],
            cases[:-1],
            [*cases[1:], cases[1]],
            cases + ["test_x.py::test_x"],
        ):
            with self.assertRaises(ValueError):
                gate.check_inventory(wrong, lock)
        report = {"counts": {}, "groups": {}, "cases": []}
        results = gate.Results()
        results.nodes = cases
        results.events[cases[0]].append(("setup", "skipped", 0))
        with patch("builtins.print"):
            results.summarize(report)
        self.assertEqual(set(report["groups"].values()), {"BLOCKED"})

    def test_cg03_database_target_and_browser(self):
        env = {
            f"VETRA_TEST_{role.upper()}_URL": f"postgresql+psycopg://vetra_test_{role}:dummy@127.0.0.1:55432/vetra_test"
            for role in gate.ROLES
        }
        with patch.dict(os.environ, env):
            self.assertEqual(len(gate.preflight()), 4)
            key = "VETRA_TEST_APP_URL"
            for bad in (
                "",
                env[key].replace("_app", "_worker"),
                env[key][:-5],
                env[key].replace("55432", "5432"),
            ):
                os.environ[key] = bad
                with self.assertRaises(ValueError):
                    gate.preflight()

    def test_cg04_no_self_approval_or_stale_result(self):
        with (
            patch.object(gate, "APPROVED_ANSWERS", "candidate"),
            self.assertRaises(ValueError),
        ):
            gate.check_baseline()
        self.assertFalse(gate.verify({"sha": "old", "status": "PASS"}, "new"))

    def test_cg05_no_secrets_or_truncation(self):
        for bad in [
            {"text": "PRIVATE-008-CANARY"},
            {"prompt": "x"},
            {"note": "postgresql+psycopg://example"},
        ]:
            with self.assertRaisesRegex(ValueError, "^REDACTION_FAILED$"):
                gate.safe_json(bad)
        with (
            patch.object(gate, "LIMIT", 8),
            self.assertRaisesRegex(ValueError, "^REPORT_TOO_LARGE$"),
        ):
            gate.safe_json({"report": "long"})

    def test_cg05_browser_failure_only_keeps_codes(self):
        node = gate.G4[0] + "::test_vee_v2_website[simulated]"
        script = (gate.ROOT / "frontend/tests/vee-v2.mjs").as_uri()
        raw = (
            "PRIVATE-008-CANARY\nAssertionError [ERR_ASSERTION]\n"
            f"    at retryKeyboard ({script}:73:12)\n"
            f"    at async {script}:184:7\n"
            "  password: never-publish\n"
        )
        result = gate.Results()
        result.nodes = [node]
        for step in ("setup", "call", "teardown"):
            result.pytest_runtest_logreport(
                SimpleNamespace(
                    nodeid=node,
                    when=step,
                    duration=1,
                    capstderr=raw,
                    outcome="passed" if step == "setup" else "failed",
                )
            )
        report = {"counts": {}, "groups": {}, "cases": []}
        with patch("builtins.print"):
            result.summarize(report)
        self.assertEqual(report["groups"]["G4"], "FAIL")
        self.assertEqual(report["cases"][0]["reason"], "G4_VEE_ASSERT_L73_L184")
        self.assertNotIn(b"publish", gate.safe_json(report))
        self.assertNotIn("CANARY", repr(vars(result)))

    def test_cg05_browser_timeout_rejects_unknown_frames(self):
        node = gate.G4[0] + "::test_knowledge_workflow_website"
        path = gate.ROOT / "frontend/tests/knowledge-workflow.mjs"
        raw = f"    at {path}:90:11 {{\r\n  name: 'TimeoutError'\r\n}}"
        self.assertEqual(gate.browser_failure(node, raw), "G4_KB_TIMEOUT_L90")
        for bad in (
            "",
            raw.replace(":90:", ":999999:"),
            raw.replace("workflow", "else"),
            raw.replace("11", "11 text"),
        ):
            self.assertEqual(gate.browser_failure(node, bad), "ASSERTION_OR_TEARDOWN")
        self.assertEqual(gate.browser_failure("other", raw), "ASSERTION_OR_TEARDOWN")

    def test_cg06_no_averaging(self):
        ok = (160, 10000, 11000)
        outlier = (160, 10000, 11001)
        self.assertTrue(gate.check_p95([ok, ok, ok]))
        self.assertFalse(gate.check_p95([ok, outlier, ok]))
        self.assertFalse(gate.check_p95([ok, ok]))

    def test_cg07_correct_behavior_includes_expected_rejection(self):
        rows = gate.approved_rows(gate.Path(gate.OR24).read_text(encoding="utf8"))
        self.assertIn("FALLBACK", rows["F4"][-2])
        self.assertEqual(sum(int(value[-1]) for value in rows.values()), 9)
        result = {
            "sha": "this",
            "status": "PASS",
            "required": gate.ALL,
            "groups": dict.fromkeys(gate.ALL, "PASS"),
        }
        self.assertTrue(gate.verify(result, "this"))
        del result["groups"]["G3"]
        self.assertFalse(gate.verify(result, "this"))

    def test_cg08_d2_swapped_refs(self):
        from backend.app.vee import flex

        raw = flex.build(
            [
                {
                    "ref": "E1",
                    "kind": "OBSERVED",
                    "meaning": "SUPPORT_INTRO",
                    "required": True,
                },
                {
                    "ref": "U1",
                    "kind": "CONFIRMED",
                    "meaning": "SCREEN_REQUEST",
                    "required": True,
                },
            ]
        )
        output = flex.simulate(raw)
        self.assertEqual(len(flex.validate(raw, output)), 2)
        data = json.loads(output)
        a, b = data["sentences"]
        a["refs"], b["refs"] = b["refs"], a["refs"]
        with self.assertRaisesRegex(ValueError, "^INVALID_GROUNDING$"):
            flex.validate(raw, json.dumps(data).encode())
