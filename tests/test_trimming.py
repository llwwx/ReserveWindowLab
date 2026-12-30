"""Regression cases for trimming."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import reservewindowlab as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="trimming"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class TrimmingTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("trimming.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "trimming.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_window_shortfall_and_retry(self):
        result = check()
        self.assertFalse(result["ok"])
        self.assertEqual(result["summary"]["window_shortfall"], 640)
        self.assertEqual(
            result["details"]["trim_plan"],
            {"drop_ids": ["old"], "freed_tokens": 800, "remaining_shortfall": 0, "fits": True},
        )
        self.assertTrue(
            check(
                input_parts=[p for p in load()["input_parts"] if p["id"] != "old"], trim_order=[]
            )["ok"]
        )

    def test_protected_parts_and_zero_length(self):
        parts = load()["input_parts"] + [{"id": "empty", "tokens": 0}]
        plan = check(input_parts=parts, trim_order=["empty"])["details"]["trim_plan"]
        self.assertFalse(plan["fits"])
        self.assertEqual(plan["remaining_shortfall"], 640)
        self.assertEqual(plan["drop_ids"], [])

    def test_cap_and_exact_fit(self):
        result = check(output_cap=1279)
        self.assertFalse(result["summary"]["fits_after_trim"])
        self.assertEqual(result["details"]["trim_plan"]["drop_ids"], [])
        self.assertTrue(check(window=4736, output_cap=1280)["ok"])

    def test_invalid_order(self):
        for order in ("old", ["old", "old"], [None], ["missing"], [[]]):
            with self.assertRaisesRegex(ValueError, "trim_order"):
                check(trim_order=order)
