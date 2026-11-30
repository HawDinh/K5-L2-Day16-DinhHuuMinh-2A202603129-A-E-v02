"""Group KITTI 0017 observations by scene and score the selected review pairs."""

import argparse
import hashlib
import io
import json
import platform
from collections import defaultdict
from importlib.metadata import version
from itertools import pairwise
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import imagehash
from PIL import Image

from lab_io import OUTPUTS, ROOT, load_inputs, load_pair_reviews, read_csv, write_csv
from motion import Motion, NS, timestamps_ns


CAMERAS = ("image_00", "image_01", "image_02", "image_03")
PAIR_COLUMNS = [
    "left_id", "right_id", "delta_t_s", "hamming", "phash_candidate", "same_camera",
    "exact_match", "grouped", "left_group", "right_group",
]


def read_frames(archive, samples):
    by_camera = defaultdict(list)
    timelines = {}
    paths = {PurePosixPath(row["source_item_id"]).parents[2] for row in samples.values()}
    if len(paths) != 1:
        raise ValueError("This run requires the KITTI 0017 archive and its one-drive manifest")
    drive_path, = paths
    for sample, row in sorted(samples.items()):
        member = PurePosixPath(row["source_item_id"])
        camera = member.parents[1].name
        if camera not in CAMERAS:
            raise ValueError(f"Unexpected camera: {camera}")
        if camera not in timelines:
            timelines[camera] = timestamps_ns(archive, f"{member.parents[1]}/timestamps.txt")
        index = int(member.stem)
        timestamp = timelines[camera][index] if 0 <= index < len(timelines[camera]) else None
        data = archive.read(str(member))
        sha256 = hashlib.sha256(data).hexdigest()
        if row["checksum"] != f"sha256:{sha256}":
            raise ValueError(f"Manifest checksum mismatch: {sample}")
        with Image.open(io.BytesIO(data)) as image:
            phash = imagehash.phash(image, hash_size=8)
        by_camera[camera].append({
            "sample_id": sample, "camera": camera, "timestamp": timestamp,
            "sha256": sha256, "phash": phash,
        })
    return by_camera, drive_path


def match_cameras(by_camera, reference, tolerance_ns):
    available = {camera: sorted((f["timestamp"], f["sample_id"]) for f in by_camera[camera]
                                if f["timestamp"] is not None) for camera in CAMERAS}
    matches = {}
    for time, sample in available[reference]:
        members = {reference: (time, sample)}
        for camera in CAMERAS:
            candidates = available[camera]
            if camera == reference or not candidates:
                continue
            nearest = min(candidates, key=lambda item: (abs(item[0] - time), item[0], item[1]))
            if abs(nearest[0] - time) <= tolerance_ns:
                members[camera] = nearest
                candidates.remove(nearest)
        matches[sample] = (time, members)
    return matches


def scene_segments(matches, motion, settings, stable_ranges):
    ids = list(matches)
    indices = {sample: i for i, sample in enumerate(ids)}
    tolerance = round(settings["oxts_tolerance_ms"] * 1e6)
    stopped = {}
    covered = set()
    for first, last in stable_ranges:
        if first not in indices or last not in indices or indices[last] < indices[first]:
            raise ValueError(f"Invalid visual review interval: {first}, {last}")
        segment = ids[indices[first]:indices[last] + 1]
        if covered.intersection(segment):
            raise ValueError("Overlapping visual review intervals")
        covered.update(segment)
        reading = motion.interval(matches[first][0], matches[last][0], tolerance)
        if reading is not None and reading[0] < settings["stopped_speed_mps"]:
            stopped.update(dict.fromkeys(segment, first))

    groups = {}
    anchor = None
    previous = None
    for sample in ids:
        time, _ = matches[sample]
        if sample in stopped:
            anchor = None
            groups[sample] = (stopped[sample], "stationary_visual_review")
        elif motion.interval(time, time, tolerance) is None:
            anchor = None
            groups[sample] = ("", "missing_oxts")
        else:
            # Keep low-speed intervals without visual evidence unresolved.
            step = motion.interval(matches[previous][0], time, tolerance) if previous else None
            current = motion.interval(time, time, tolerance)
            if current[0] < settings["stopped_speed_mps"] and (
                step is None or step[0] < settings["stopped_speed_mps"]
            ):
                anchor = None
                groups[sample] = ("", "stationary_needs_visual_review")
            else:
                reading = motion.interval(matches[anchor][0], time, tolerance) if anchor else None
                if (reading is None or time - matches[anchor][0] > round(settings["moving_max_s"] * NS)
                        or reading[1] > settings["moving_max_m"]):
                    anchor = sample
                groups[sample] = (anchor, "moving_metadata_estimate")
        previous = sample
    return groups


def reconcile_verified_scenes(groups, verified):
    scenes_by_cluster = defaultdict(set)
    for sample, scene in verified.items():
        if groups[sample]["group_basis"] == "estimate":
            scenes_by_cluster[groups[sample]["group_id"]].add(scene)

    for sample, group in groups.items():
        if sample in verified:
            group.update(group_id=f"verified:{verified[sample]}",
                         group_basis="verified", reason="verified_scene_id")
        elif group["group_basis"] == "estimate":
            scenes = scenes_by_cluster[group["group_id"]]
            if len(scenes) == 1:
                scene, = scenes
                group.update(group_id=f"verified:{scene}", reason="estimated_link_to_verified_scene")
            elif len(scenes) > 1:
                group.update(group_id="", group_basis="unassigned", reason="conflicting_verified_scenes")


def measure_pairs(pairs, frames, groups, threshold):
    for left, right in pairs:
        a, b = frames[left], frames[right]
        left_group, right_group = groups[left]["group_id"], groups[right]["group_id"]
        hamming = a["phash"] - b["phash"]
        delta_t = (abs(a["timestamp"] - b["timestamp"]) / NS
                   if None not in (a["timestamp"], b["timestamp"]) else None)
        yield {
            "left_id": left, "right_id": right,
            "delta_t_s": f"{delta_t:.9f}" if delta_t is not None else "",
            "hamming": hamming, "phash_candidate": str(hamming <= threshold).lower(),
            "same_camera": str(a["camera"] == b["camera"]).lower(),
            "exact_match": str(a["sha256"] == b["sha256"]).lower(),
            "grouped": str(bool(left_group) and left_group == right_group).lower(),
            "left_group": left_group, "right_group": right_group,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path)
    args = parser.parse_args()
    protocol = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))["protocol"]
    settings = protocol["proposed"]["parameters"]
    samples, _, verified = load_inputs()
    with args.zip.open("rb") as handle:
        archive_hash = hashlib.file_digest(handle, "sha256").hexdigest()
    with ZipFile(args.zip) as archive:
        by_camera, drive_path = read_frames(archive, samples)
        motion = Motion.from_archive(archive, drive_path)
    frames = {f["sample_id"]: f for camera in by_camera.values() for f in camera}
    reference = settings["reference_camera"]
    matches = match_cameras(by_camera, reference, round(settings["camera_tolerance_ms"] * 1e6))
    reviews = read_csv(ROOT / "evidence/scene_review_phach.csv",
                       ["first_ref_id", "last_ref_id", "stable", "reviewer", "reference"])
    stable_ranges = [(r["first_ref_id"], r["last_ref_id"]) for r in reviews
                     if r["stable"] == "true" and r["reviewer"] and r["reference"]]
    by_ref = scene_segments(matches, motion, settings, stable_ranges)
    groups = {}
    for reference_id, (time, members) in matches.items():
        cluster, reason = by_ref[reference_id]
        for _, (timestamp, sample) in members.items():
            groups[sample] = {
                "group_id": f"estimate:{cluster}" if cluster else "",
                "group_basis": "estimate" if cluster else "unassigned",
                "observation_id": reference_id, "camera_offset_ms": f"{(timestamp - time) / 1e6:.6f}",
                "reason": reason,
            }
    for sample in frames:
        if sample not in groups:
            groups[sample] = {"group_id": "", "group_basis": "unassigned", "observation_id": "",
                              "camera_offset_ms": "", "reason": "unmatched_camera"}
    reconcile_verified_scenes(groups, verified)

    # The map above encodes the decision for any pair. Export the actual review set.
    pairs = load_pair_reviews(samples)
    measures = list(measure_pairs(pairs, frames, groups, settings["phash_threshold"]))
    columns = ["sample_id", "camera", "timestamp", "sha256", "phash", "group_id", "group_basis",
               "observation_id", "camera_offset_ms", "reason"]
    write_csv(OUTPUTS / "groups.csv", columns,
              (dict(frames[sample], **groups[sample]) for sample in sorted(frames)))
    write_csv(OUTPUTS / "pair_metrics.csv", PAIR_COLUMNS, measures)
    ordered_times = [time for time, _ in matches.values()]
    full_interval = motion.interval(ordered_times[0], ordered_times[-1],
                                    round(settings["oxts_tolerance_ms"] * 1e6)) if ordered_times else None
    metadata = {
        "pool": protocol["pool"], "archive_sha256": archive_hash, "parameters": settings,
        "python": platform.python_version(),
        "libraries": {name: version(name) for name in ("ImageHash", "Pillow", "numpy", "scipy", "PyWavelets")},
        "samples": len(samples), "unique_sha256": len({frame["sha256"] for frame in frames.values()}),
        "observations": len(matches),
        "complete_four_camera_observations": sum(len(members) == len(CAMERAS) for _, members in matches.values()),
        "max_abs_camera_offset_ms": {
            camera: max((abs(members[camera][0] - time) / 1e6
                         for time, members in matches.values() if camera in members), default=None)
            for camera in CAMERAS
        },
        "reference_span_s": (ordered_times[-1] - ordered_times[0]) / NS if ordered_times else None,
        "reference_span_max_oxts_speed_mps": full_interval[0] if full_interval is not None else None,
        "estimated_groups": len({r["group_id"] for r in groups.values()
                                 if r["group_basis"] == "estimate" and r["group_id"].startswith("estimate:")}),
        "pair_review_rows": len(measures),
    }
    (OUTPUTS / "run.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Grouped {len(frames)} frames in {len(matches)} timestamp observations.")


if __name__ == "__main__":
    main()
