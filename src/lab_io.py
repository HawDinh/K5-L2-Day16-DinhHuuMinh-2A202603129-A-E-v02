"""Load the Day 16 evidence tables from repository-relative paths."""

import csv
from collections import defaultdict
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
PAIR_COLUMNS = ["left_id", "right_id", "grouped", "near_duplicate", "reference"]


def read_csv(path, columns=None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if columns is not None and reader.fieldnames != columns:
            raise ValueError(f"{path.name}: expected header {columns}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: malformed CSV row {reader.line_num}")
            yield row


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_pair_reviews(samples):
    reviews = {}
    for row in read_csv(ROOT / "evidence/pair_review_vu.csv"):
        if not set(PAIR_COLUMNS).issubset(row):
            raise ValueError("Invalid pair review header")
        left, right = sorted((row["left_id"], row["right_id"]))
        pair = (left, right)
        if left == right or left not in samples or right not in samples or pair in reviews:
            raise ValueError(f"Invalid or repeated review pair: {pair}")
        basis = row.get("label_basis")
        if basis is None:
            # Earlier tables used cross-camera labels to record scene context.
            cameras = {PurePosixPath(samples[s]["source_item_id"]).parents[1].name for s in pair}
            basis = "visual" if len(cameras) == 1 else "scene_context"
        label = row["near_duplicate"]
        if (basis not in ("visual", "scene_context", "") or label not in ("true", "false", "")
                or (label and (not basis or not row["reference"]))):
            raise ValueError(f"Invalid review label: {pair}")
        reviews[pair] = {
            "near_duplicate": label if basis == "visual" else "",
            "reference": row["reference"],
        }
    return reviews


def load_inputs():
    manifest = {}
    for row in read_csv(ROOT / "data_manifest.csv"):
        sample = row["sample_id"]
        if not sample or sample in manifest:
            raise ValueError(f"Empty or repeated manifest ID: {sample!r}")
        manifest[sample] = row
    included = {
        sample: row for sample, row in manifest.items()
        if row["role"] == "pool" and row["rights_status"] == "allowed"
    }
    cells = defaultdict(set)
    scenes = defaultdict(set)
    observed = set()
    for row in read_csv(
        ROOT / "evidence/observations.csv", ["sample_id", "cell_id", "scene_id"]
    ):
        sample = row["sample_id"]
        if sample not in manifest or not row["cell_id"] or not row["scene_id"]:
            raise ValueError(f"Invalid observation: {row}")
        if sample not in included:
            continue
        cells[row["cell_id"]].add(sample)
        observed.add(sample)
        if row["scene_id"] != "unknown":
            scenes[sample].add(row["scene_id"])
            if len(scenes[sample]) > 1:
                raise ValueError(f"Conflicting verified scene IDs for {sample}")
    cells["unknown"].update(included.keys() - observed)
    verified = {sample: next(iter(ids)) for sample, ids in scenes.items()}
    return included, cells, verified
