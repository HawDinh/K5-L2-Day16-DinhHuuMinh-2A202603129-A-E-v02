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


HASH_SIZE = 8
GROUP_COLUMNS = ["sample_id", "sha256", "phash", "group_id", "group_basis"]
PAIR_COLUMNS = ["left_id", "right_id", "hamming", "exact_match", "grouped", "left_group", "right_group"]


def digest_images(samples, source):
    rows = {}
    with ZipFile(source) as archive:
        for sample, row in sorted(samples.items()):
            member = PurePosixPath(row["source_item_id"])
            data = archive.read(str(member))
            sha256 = hashlib.sha256(data).hexdigest()
            if row["checksum"] and row["checksum"] != f"sha256:{sha256}":
                raise ValueError(f"SHA-256 mismatch for {sample}")
            with Image.open(io.BytesIO(data)) as image:
                phash = imagehash.phash(image, hash_size=HASH_SIZE)
            rows[sample] = {"sample_id": sample, "sha256": sha256, "phash": phash}
    return rows


def assign_groups(samples, verified, hashes, threshold):
    groups = {}
    drive_clusters = defaultdict(list)
    for sample, row in sorted(samples.items()):
        drive = row["group_id"]
        if sample in verified:
            groups[sample] = (f"verified:{verified[sample]}", "verified")
        elif drive in ("", "unknown") or sample not in hashes:
            groups[sample] = ("", "unassigned")
        else:
            clusters = drive_clusters[drive]
            for cluster in clusters:
                if all(hashes[sample] - hashes[other] <= threshold for other in cluster):
                    break
            else:
                cluster = []
                clusters.append(cluster)
            cluster.append(sample)
            groups[sample] = (f"estimate:{cluster[0]}", "estimate")
    return groups


def pair_metrics(digests, groups):
    for left, right in combinations(sorted(digests), 2):
        left_hash, right_hash = digests[left], digests[right]
        left_group, right_group = groups[left][0], groups[right][0]
        yield {
            "left_id": left,
            "right_id": right,
            "hamming": left_hash["phash"] - right_hash["phash"],
            "exact_match": str(left_hash["sha256"] == right_hash["sha256"]).lower(),
            "grouped": str(bool(left_group) and left_group == right_group).lower(),
            "left_group": left_group,
            "right_group": right_group,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path, help="Local KITTI archive")
    args = parser.parse_args()
    protocol = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))["protocol"]
    threshold = protocol["proposed"]["hamming_threshold"]
    if type(threshold) is not int or not 0 <= threshold <= HASH_SIZE ** 2:
        raise ValueError("Invalid Hamming threshold")
    samples, _, verified = load_inputs()
    digests = digest_images(samples, args.zip)
    groups = assign_groups(samples, verified, {s: d["phash"] for s, d in digests.items()}, threshold)
    with args.zip.open("rb") as handle:
        archive_sha256 = hashlib.file_digest(handle, "sha256").hexdigest()
    write_csv(OUTPUTS / "groups.csv", GROUP_COLUMNS, (
        dict(row, group_id=groups[sample][0], group_basis=groups[sample][1])
        for sample, row in digests.items()
    ))
    write_csv(OUTPUTS / "pair_metrics.csv", PAIR_COLUMNS, pair_metrics(digests, groups))
    metadata = {
        "pool": protocol["pool"],
        "hash_bits": HASH_SIZE ** 2,
        "hamming_threshold": threshold,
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
