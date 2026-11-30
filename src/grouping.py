"""Verify source images and group samples by verified scene or pHash."""

import argparse
import hashlib
import io
import json
import platform
from collections import defaultdict
from importlib.metadata import version
from itertools import combinations
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import imagehash
from PIL import Image

from lab_io import OUTPUTS, ROOT, load_inputs, write_csv
from motion import MAX_EXTRAPOLATION_S, align_distance, read_motion, timestamp_seconds


HASH_SIZE = 8
GROUP_COLUMNS = ["sample_id", "sha256", "phash", "timestamp", "oxts_path_m", "oxts_basis", "group_id", "group_basis"]
PAIR_COLUMNS = ["left_id", "right_id", "hamming", "delta_t_s", "delta_s_m", "exact_match",
                "passes_pair_rule", "grouped", "left_group", "right_group"]


def digest_images(samples, source):
    rows = {}
    timelines = {}
    motion = {}
    with ZipFile(source) as archive:
        for sample, row in sorted(samples.items()):
            member = PurePosixPath(row["source_item_id"])
            data = archive.read(str(member))
            sha256 = hashlib.sha256(data).hexdigest()
            if row["checksum"] and row["checksum"] != f"sha256:{sha256}":
                raise ValueError(f"SHA-256 mismatch for {sample}")
            with Image.open(io.BytesIO(data)) as image:
                phash = imagehash.phash(image, hash_size=HASH_SIZE)
            camera_path = member.parents[1]
            drive_path = member.parents[2]
            if camera_path not in timelines:
                timelines[camera_path] = archive.read(f"{camera_path}/timestamps.txt").decode().splitlines()
            if drive_path not in motion:
                motion[drive_path] = read_motion(archive, drive_path)
            stamp = timelines[camera_path][int(member.stem)]
            distance, basis = align_distance(timestamp_seconds(stamp), *motion[drive_path])
            rows[sample] = {"sample_id": sample, "sha256": sha256, "phash": phash,
                            "timestamp": stamp, "oxts_path_m": distance, "oxts_basis": basis}
    return rows


def assign_groups(samples, verified, assignable, passes_pair_rule):
    groups = {}
    drive_clusters = defaultdict(list)
    for sample, row in sorted(samples.items()):
        drive = row["group_id"]
        if sample in verified:
            groups[sample] = (f"verified:{verified[sample]}", "verified")
        elif drive in ("", "unknown") or sample not in assignable:
            groups[sample] = ("", "unassigned")
        else:
            clusters = drive_clusters[drive]
            for cluster in clusters:
                if all(passes_pair_rule[tuple(sorted((sample, other)))] for other in cluster):
                    break
            else:
                cluster = []
                clusters.append(cluster)
            cluster.append(sample)
            groups[sample] = (f"estimate:{cluster[0]}", "estimate")
    return groups


def measure_pairs(samples, digests, config):
    for left, right in combinations(sorted(digests), 2):
        left_hash, right_hash = digests[left], digests[right]
        drive = samples[left]["group_id"]
        same_drive = drive not in ("", "unknown") and drive == samples[right]["group_id"]
        delta_t = abs(timestamp_seconds(left_hash["timestamp"]) - timestamp_seconds(right_hash["timestamp"]))
        distances = (left_hash["oxts_path_m"], right_hash["oxts_path_m"])
        delta_s = abs(distances[0] - distances[1]) if same_drive and None not in distances else None
        hamming = left_hash["phash"] - right_hash["phash"]
        yield {
            "left_id": left,
            "right_id": right,
            "hamming": hamming,
            "delta_t_s": str(delta_t),
            "delta_s_m": f"{delta_s:.6f}" if delta_s is not None else "",
            "exact_match": str(left_hash["sha256"] == right_hash["sha256"]).lower(),
            "passes_pair_rule": (
                delta_s is not None and delta_s <= config["max_delta_s_m"]
                and delta_t <= config["max_delta_t_s"] and hamming <= config["hamming_threshold"]
            ),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path, help="Local KITTI archive")
    args = parser.parse_args()
    protocol = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))["protocol"]
    config = protocol["proposed"]
    threshold = config["hamming_threshold"]
    if type(threshold) is not int or not 0 <= threshold <= HASH_SIZE ** 2:
        raise ValueError("Invalid Hamming threshold")
    samples, _, verified = load_inputs()
    digests = digest_images(samples, args.zip)
    measures = list(measure_pairs(samples, digests, config))
    passes = {(r["left_id"], r["right_id"]): r["passes_pair_rule"] for r in measures}
    assignable = {sample for sample, row in digests.items() if row["oxts_path_m"] is not None}
    groups = assign_groups(samples, verified, assignable, passes)
    with args.zip.open("rb") as handle:
        archive_sha256 = hashlib.file_digest(handle, "sha256").hexdigest()
    write_csv(OUTPUTS / "groups.csv", GROUP_COLUMNS, (
        dict(row, group_id=groups[sample][0], group_basis=groups[sample][1])
        for sample, row in digests.items()
    ))
    for row in measures:
        left, right = groups[row["left_id"]][0], groups[row["right_id"]][0]
        row.update(left_group=left, right_group=right, grouped=str(bool(left) and left == right).lower(),
                   passes_pair_rule=str(row["passes_pair_rule"]).lower())
    write_csv(OUTPUTS / "pair_metrics.csv", PAIR_COLUMNS, measures)
    metadata = {
        "pool": protocol["pool"],
        "hash_bits": HASH_SIZE ** 2,
        "hamming_threshold": threshold,
        "max_delta_s_m": config["max_delta_s_m"],
        "max_delta_t_s": config["max_delta_t_s"],
        "max_oxts_extrapolation_s": MAX_EXTRAPOLATION_S,
        "extrapolated_frames": sum(row["oxts_basis"] == "extrapolated" for row in digests.values()),
        "seed": protocol["proposed"]["seed"],
        "python": platform.python_version(),
        "libraries": {name: version(name) for name in ("ImageHash", "Pillow", "numpy", "scipy", "matplotlib")},
        "archive_sha256": archive_sha256,
        "samples": len(samples),
        "unique_sha256": len({row["sha256"] for row in digests.values()}),
    }
    (OUTPUTS / "run.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Hashed {len(samples)} samples. Results: {OUTPUTS}")


if __name__ == "__main__":
    main()
