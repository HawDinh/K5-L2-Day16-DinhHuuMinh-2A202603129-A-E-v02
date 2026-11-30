import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import lab_io
from coverage import compute_coverage, summarize_review
from grouping import match_cameras, reconcile_verified_scenes, scene_segments
from motion import Motion, NS


class Day16Tests(unittest.TestCase):
    def test_partial_verification_counts_shared_scene_once(self):
        groups = {
            sample: {"group_id": "estimate:a", "group_basis": "estimate", "sha256": sample}
            for sample in ("a", "b")
        }
        reconcile_verified_scenes(groups, {"a": "s1"})
        self.assertEqual(groups["a"]["group_id"], groups["b"]["group_id"])
        self.assertEqual(groups["b"]["group_basis"], "estimate")
        rows = list(compute_coverage(
            {"city": 2, "other": 2}, {"city": {"a", "b"}, "other": {"b"}}, groups
        ))
        self.assertEqual(
            [(row["verified"], row["estimated"], row["after"], row["gap"]) for row in rows],
            [(1, 0, 1, 1), (0, 1, 1, 1)],
        )
        self.assertEqual(rows[0]["scene_unknown_images"], 1)

    def test_conflicting_verified_scenes_leave_other_samples_unassigned(self):
        groups = {
            sample: {"group_id": "estimate:a", "group_basis": "estimate", "sha256": sample}
            for sample in ("a", "b", "c")
        }
        reconcile_verified_scenes(groups, {"a": "s1", "b": "s2"})
        self.assertEqual(groups["a"]["group_id"], "verified:s1")
        self.assertEqual(groups["b"]["group_id"], "verified:s2")
        self.assertEqual(groups["c"]["group_id"], "")
        self.assertEqual(groups["c"]["reason"], "conflicting_verified_scenes")
        row, = compute_coverage({"city": 2}, {"city": set(groups)}, groups)
        self.assertEqual(row["unassigned"], 1)
        self.assertIsNone(row["gap"])

    def test_cross_camera_visual_label_takes_effect_after_scene_context_review(self):
        samples = {
            "a": {"source_item_id": "drive/image_00/data/000.png"},
            "b": {"source_item_id": "drive/image_01/data/000.png"},
        }
        pair = ("a", "b")
        metrics = {pair: {"left_id": "a", "right_id": "b", "same_camera": "false", "grouped": "true"}}
        with tempfile.TemporaryDirectory() as directory, patch.object(lab_io, "ROOT", Path(directory)):
            path = lab_io.ROOT / "evidence/pair_review_vu.csv"
            path.parent.mkdir()
            lab_io.write_csv(path, lab_io.PAIR_COLUMNS, [
                {"left_id": "a", "right_id": "b", "grouped": "true",
                 "near_duplicate": "true", "reference": "scene context"}
            ])
            source = lab_io.load_pair_reviews(samples)
            self.assertEqual(source[pair]["near_duplicate"], "")
            self.assertEqual(summarize_review(metrics, source, 2)["cross_camera_pending_strict_visual_relabel"], 1)
            lab_io.write_csv(path, lab_io.PAIR_COLUMNS + ["label_basis"], [
                {"left_id": "a", "right_id": "b", "grouped": "true", "near_duplicate": "false",
                 "reference": "independent visual review", "label_basis": "visual"}
            ])
            source = lab_io.load_pair_reviews(samples)
            self.assertEqual(source[pair]["near_duplicate"], "false")
            summary = summarize_review(metrics, source, 2)
            self.assertEqual(summary["cross_camera_with_visual_label"], 1)
            self.assertEqual(summary["cross_camera_pending_strict_visual_relabel"], 0)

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

    def test_camera_matching_is_one_to_one_with_stable_tie_break(self):
        def frame(sample, timestamp):
            return {"sample_id": sample, "timestamp": timestamp}

        frames = {"image_02": [frame("a", 10), frame("b", 14), frame("c", 100)],
                  "image_00": [frame("early", 8), frame("late", 12)],
                  "image_01": [frame("unknown", None)], "image_03": []}
        matches = match_cameras(frames, "image_02", 3)
        self.assertEqual(matches["a"][1]["image_00"], (8, "early"))
        self.assertEqual(matches["b"][1]["image_00"], (12, "late"))
        self.assertEqual(set(matches["c"][1]), {"image_02"})

    def test_stationary_review_can_span_limit_while_unreviewed_remains_unknown(self):
        times = list(range(0, NS + 1, NS // 100))
        config = {"oxts_tolerance_ms": 50, "stopped_speed_mps": 0.1,
                  "moving_max_s": 0.5, "moving_max_m": 2}
        observations = {"first": (0, {}), "last": (NS, {})}
        stopped = Motion(times, [0.01] * len(times), [0.0] * len(times))
        reviewed = scene_segments(observations, stopped, config, [("first", "last")])
        self.assertEqual(reviewed["last"], ("first", "stationary_visual_review"))
        unreviewed = scene_segments(observations, stopped, config, [])
        self.assertEqual(unreviewed["last"], ("", "stationary_needs_visual_review"))
        moving = Motion(times, [5.0] * len(times), [5 * t / NS for t in times])
        groups = scene_segments(observations, moving, config, [("first", "last")])
        self.assertEqual(groups["last"], ("last", "moving_metadata_estimate"))

    def test_unassigned_makes_gap_incomplete(self):
        groups = {"a": {"group_id": "", "group_basis": "unassigned", "sha256": "hash"}}
        row, = compute_coverage({"city": 2}, {"city": {"a"}}, groups)
        self.assertEqual(row["unassigned"], 1)
        self.assertEqual(row["basis"], "incomplete")
        self.assertIsNone(row["after"])
        self.assertIsNone(row["gap"])
        self.assertEqual(row["scene_unknown_images"], 1)

    def test_motion_rejects_missing_endpoint_or_internal_gap(self):
        motion = Motion([10, 20, 30, 80, 90], [0.01, 0.02, 0.03, 0.04, 0.05], [0, 1, 2, 7, 8])
        self.assertEqual(motion.interval(8, 30, 10), (0.03, 2))
        self.assertIsNone(motion.interval(-1, 30, 10))
        self.assertIsNone(motion.interval(30, 80, 10))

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
