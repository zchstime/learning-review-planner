import csv
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

from learning_review_planner.__main__ import load, main


class ReviewExportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "cards.csv"
        self.output = Path(temp.name) / "updated.csv"
        self.source.write_text(
            'item,last_review,interval,ease,note\n'
            'Context managers,2026-09-01,3,2.5,"first\nsecond"\n'
            'SQL windows,2026-09-05,7,2.3,unchanged\n',
            encoding="utf-8",
        )

    def export(self, *extra, output=None):
        return main([
            str(self.source), "--review", "Context managers", "--quality", "5",
            "--date", "2026-09-07", "--output", str(output or self.output), *extra,
        ])

    def reject(self, expected, *args, **kwargs):
        stderr = io.StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit) as exc:
            self.export(*args, **kwargs)
        self.assertEqual(exc.exception.code, 2)
        self.assertIn(expected, stderr.getvalue())

    def read_rows(self):
        with self.output.open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def test_records_review_and_preserves_other_card_and_original(self):
        before = self.source.read_bytes()
        self.export()
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(self.read_rows(), [
            {"item": "Context managers", "last_review": "2026-09-07", "interval": "8",
             "ease": "2.6", "note": "first\nsecond", "quality": "5"},
            {"item": "SQL windows", "last_review": "2026-09-05", "interval": "7",
             "ease": "2.3", "note": "unchanged", "quality": ""},
        ])
        self.assertEqual(load(self.output)[0]["due"], date(2026, 9, 15))

    def test_review_with_zero_quality_restarts_interval(self):
        self.export("--quality", "0")
        self.assertEqual(self.read_rows()[0]["interval"], "1")
        self.assertEqual(self.read_rows()[0]["quality"], "0")

    def test_uses_defaults_when_interval_and_ease_are_missing(self):
        self.source.write_text(
            "item,last_review\nContext managers,2026-09-01\nSQL windows,2026-09-05\n",
            encoding="utf-8",
        )
        self.export()
        rows = load(self.output)
        self.assertEqual(rows[0]["interval"], 3)
        self.assertEqual(rows[1]["interval"], 1)
        self.assertEqual(rows[1]["ease"], 2.5)

    def test_refuses_to_overwrite_an_existing_file_or_its_input(self):
        before = self.source.read_bytes()
        self.output.write_bytes(b"keep this")
        for output in (self.source, self.output):
            with self.subTest(output=output.name):
                self.reject("already exists", output=output)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(self.output.read_bytes(), b"keep this")

    def test_refuses_an_ambiguous_or_missing_item_without_opening_output(self):
        self.reject("no item", "--review", "Other card")
        with self.source.open("a", encoding="utf-8") as file:
            file.write("Context managers,2026-09-03,2,2.5,duplicate\n")
        self.reject("multiple rows", "--review", "Context managers")
        self.assertFalse(self.output.exists())

    def test_refuses_bad_quality_and_a_backdated_review(self):
        self.reject("invalid choice", "--quality", "6")
        self.reject("before its last review", "--date", "2026-08-31")
        self.assertFalse(self.output.exists())

    def test_default_command_still_writes_markdown(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            main([str(self.source), "--date", "2026-09-07"])
        self.assertIn("# Learning Review Plan", stdout.getvalue())
        self.assertIn("Context managers", stdout.getvalue())
