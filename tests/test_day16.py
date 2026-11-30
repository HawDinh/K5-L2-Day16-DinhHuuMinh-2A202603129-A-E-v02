import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from imagehash import hex_to_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import lab_io
from coverage import compute_coverage
from grouping import assign_groups


class Day16Tests(unittest.TestCase):
    def test_quota_counts_per_cell_and_keeps_empty_cells(self):
        groups = {
            sample: {"group_id": "verified:s1", "group_basis": "verified", "sha256": sample}
            for sample in ("a", "b")
        }
        rows = {
            row["cell_id"]: row
            for row in compute_coverage(
                {"city": 1, "road": 2, "empty": 3},
                {"city": set(["a", "a", "b"]), "road": {"a"}, "unknown": {"b"}, "other": {"b"}},
                groups,
            )
        }
        self.assertEqual((rows["city"]["before"], rows["city"]["after"], rows["city"]["gap"]), (2, 1, 0))
        self.assertEqual((rows["road"]["after"], rows["road"]["gap"]), (1, 1))
        self.assertEqual((rows["empty"]["before"], rows["empty"]["after"], rows["empty"]["gap"]), (0, 0, 3))
        self.assertIsNone(rows["unknown"]["gap"])
        self.assertEqual(rows["other"]["scope"], "outside_quota")

    def test_estimates_are_bounded_and_verified_groups_stay_distinct(self):
        samples = {s: {"group_id": "drive"} for s in "abcde"}
        samples.update({s: {"group_id": "unknown"} for s in "fg"})
        values = dict.fromkeys("abcdefg", 0) | {"b": 0x0F, "c": 0xFF}
        hashes = {sample: hex_to_hash(f"{value:016x}") for sample, value in values.items()}
        groups = assign_groups(samples, {"d": "s1", "e": "s2"}, hashes, threshold=5)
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
