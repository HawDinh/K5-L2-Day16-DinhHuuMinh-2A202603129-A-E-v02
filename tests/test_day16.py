import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import lab_io
from coverage import compute_coverage
from grouping import assign_groups
from motion import align_distance, timestamp_seconds


class Day16Tests(unittest.TestCase):
    def test_quota_counts_per_cell_and_keeps_empty_cells(self):
        samples = {f"frame-{index:02d}" for index in range(10)}
        first = min(samples)
        groups = {
            sample: {"group_id": "verified:s1", "group_basis": "verified", "sha256": sample}
            for sample in samples
        }
        rows = {
            row["cell_id"]: row
            for row in compute_coverage(
                {"city": 1, "road": 2, "empty": 3},
                {"city": samples, "road": {first}, "unknown": {first}, "other": {first}},
                groups,
            )
        }
        self.assertEqual((rows["city"]["before"], rows["city"]["after"], rows["city"]["gap"]), (10, 1, 0))
        self.assertEqual((rows["road"]["after"], rows["road"]["gap"]), (1, 1))
        self.assertEqual((rows["empty"]["before"], rows["empty"]["after"], rows["empty"]["gap"]), (0, 0, 3))
        self.assertIsNone(rows["unknown"]["gap"])
        self.assertEqual(rows["other"]["scope"], "outside_quota")

    def test_estimates_are_bounded_and_verified_groups_stay_distinct(self):
        samples = {s: {"group_id": "drive"} for s in "abcde"}
        samples.update({s: {"group_id": "unknown"} for s in "fg"})
        matches = {("a", "b"): True, ("a", "c"): False, ("b", "c"): True}
        groups = assign_groups(samples, {"d": "s1", "e": "s2"}, set(samples), matches)
        self.assertEqual(groups["a"], groups["b"])
        self.assertNotEqual(groups["a"], groups["c"])
        self.assertNotEqual(groups["d"], groups["e"])
        self.assertEqual(groups["f"], ("", "unassigned"))
        self.assertEqual(groups["g"], ("", "unassigned"))

    def test_unassigned_makes_gap_incomplete(self):
        groups = {"a": {"group_id": "", "group_basis": "unassigned", "sha256": "hash"}}
        row, = compute_coverage({"city": 2}, {"city": {"a"}}, groups)
        self.assertEqual(row["unassigned"], 1)
        self.assertEqual(row["basis"], "incomplete")
        self.assertIsNone(row["after"])
        self.assertIsNone(row["gap"])
        self.assertEqual(row["scene_unknown_images"], 1)

    def test_motion_alignment_and_bounded_extrapolation(self):
        first = timestamp_seconds("2011-09-26 14:14:10.120000001")
        timeline = [first, first + Decimal("0.1")]
        self.assertEqual(align_distance(first + Decimal("0.05"), timeline, [0, 1]), (0.5, "interpolated"))
        self.assertEqual(align_distance(first - Decimal("0.07"), timeline, [0, 1]), (-0.7, "extrapolated"))
        self.assertEqual(align_distance(first - Decimal("0.11"), timeline, [0, 1]), (None, "unavailable"))

    def test_duplicate_observations_exclusions_and_unknown(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(lab_io, "ROOT", Path(directory)):
            (lab_io.ROOT / "data_manifest.csv").write_text(
                "sample_id,role,rights_status\na,pool,allowed\nb,excluded,allowed\nc,pool,review\nd,pool,allowed\n",
                encoding="utf-8",
            )
            (lab_io.ROOT / "evidence").mkdir()
            (lab_io.ROOT / "evidence/observations.csv").write_text(
                "sample_id,cell_id,scene_id\na,city,s1\na,city,s1\nb,city,s2\nc,city,s3\n",
                encoding="utf-8",
            )
            samples, cells, verified = lab_io.load_inputs()
            self.assertEqual(set(samples), {"a", "d"})
            self.assertEqual(cells, {"city": {"a"}, "unknown": {"d"}})
            self.assertEqual(verified, {"a": "s1"})


if __name__ == "__main__":
    unittest.main()
