"""Integration checks against copied handoffs; never mutate actual evidence."""
import csv
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.check_submission import audit


class MinhHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        names = ["submission.json", "README.md", "data_manifest.csv",
                 "evidence/observations.csv", "evidence/quota.csv", "evidence/pairs.csv",
                 "evidence/pair_review_vu.csv", "evidence/classification_verification_notes.md",
                 "outputs/groups.csv", "outputs/coverage.csv", "outputs/pair_metrics.csv",
                 "outputs/run.json", "outputs/review_summary.json"]
        for name in names:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)

    def rewrite(self, name, change):
        path = self.root / name
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            header, rows = reader.fieldnames, list(reader)
        change(rows)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=header)
            writer.writeheader()
            writer.writerows(rows)

    def test_completed_handoffs_are_consistent_and_have_no_pending_items(self):
        result = audit(self.root)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["pending"], [])
        self.assertEqual(result["facts"]["samples"], 480)
        self.assertEqual(result["facts"]["gap_occurrences"], 13)
        self.assertEqual(result["facts"]["grouped_but_not_near_duplicate"], 3)

    def test_double_counted_scenes_are_rejected(self):
        self.rewrite("outputs/coverage.csv", lambda rows: rows[0].update(after="480", gap="0"))
        self.assertTrue(any("coverage ngay_nang.after" in e for e in audit(self.root)["errors"]))

    def test_changed_visual_label_cannot_silently_replace_vu_review(self):
        self.rewrite("evidence/pairs.csv", lambda rows: rows[0].update(near_duplicate="false"))
        self.assertTrue(any("independent visual review" in e for e in audit(self.root)["errors"]))

    def test_estimate_cannot_be_promoted_to_verified_without_evidence(self):
        self.rewrite("outputs/groups.csv", lambda rows: rows[0].update(group_basis="verified"))
        self.assertTrue(any("unverified scene is verified" in e for e in audit(self.root)["errors"]))


if __name__ == "__main__":
    unittest.main()
