"""Count coverage per quota cell and summarize the independent labels."""

import json

from lab_io import OUTPUTS, ROOT, load_inputs, read_csv, write_csv


COLUMNS = [
    "cell_id", "target", "before", "unique_sha256", "verified", "estimated",
    "scene_unknown_images", "unassigned", "after", "gap_before", "gap", "basis", "scope",
]
REVIEW_COLUMNS = ["left_id", "right_id", "grouped", "near_duplicate", "reference"]


def compute_coverage(quota, cells, groups):
    for cell in [*quota, *sorted(cells.keys() - quota.keys())]:
        target = quota.get(cell)
        samples = cells.get(cell, set())
        grouped = [groups[sample] for sample in samples]
        unique = {
            basis: {row["group_id"] for row in grouped if row["group_basis"] == basis}
            for basis in ("verified", "estimate")
        }
        before = len(samples)
        verified = len(unique["verified"])
        estimated = len(unique["estimate"])
        unassigned = sum(row["group_basis"] == "unassigned" for row in grouped)
        after = verified + estimated
        basis = "incomplete" if unassigned else "estimate" if estimated else "verified"
        yield {
            "cell_id": cell, "target": target, "before": before,
            "unique_sha256": len({row["sha256"] for row in grouped}),
            "verified": verified, "estimated": estimated,
            "scene_unknown_images": sum(row["group_basis"] != "verified" for row in grouped),
            "unassigned": unassigned,
            "after": after if not unassigned else None,
            "gap_before": max(0, target - before) if target is not None else None,
            "gap": max(0, target - after) if target is not None and not unassigned else None,
            "basis": basis,
            "scope": "quota" if cell in quota else "unknown" if cell == "unknown" else "outside_quota",
        }


def summarize_review(metrics, reviews, frame_count):
    same_camera = [row for pair, row in metrics.items() if row["same_camera"] == "true"
                   and reviews[pair]["near_duplicate"]]
    cross_camera = [row for row in metrics.values() if row["same_camera"] == "false"]
    return {
        "possible_pairs": frame_count * (frame_count - 1) // 2,
        "compared_with_vu": len(metrics),
        "estimated_same_scene": sum(row["grouped"] == "true" for row in metrics.values()),
        "same_camera_with_visual_label": len(same_camera),
        "same_camera_phash_agreement": sum(
            row["phash_candidate"] == reviews[row["left_id"], row["right_id"]]["near_duplicate"]
            for row in same_camera
        ),
        "cross_camera_pending_strict_visual_relabel": len(cross_camera),
    }


def main():
    samples, cells, verified = load_inputs()
    quota = {}
    for row in read_csv(ROOT / "evidence/quota.csv", ["cell_id", "target"]):
        cell = row["cell_id"]
        target = int(row["target"])
        if not cell or cell == "unknown" or cell in quota or target <= 0:
            raise ValueError(f"Invalid or repeated quota: {row}")
        quota[cell] = target

    groups = {}
    for row in read_csv(OUTPUTS / "groups.csv"):
        sample = row["sample_id"]
        if sample in groups:
            raise ValueError(f"Repeated output ID: {sample}")
        groups[sample] = row
    if groups.keys() != samples.keys() or any(
        groups[sample]["group_basis"] != "verified"
        or groups[sample]["group_id"] != f"verified:{scene}"
        for sample, scene in verified.items()
    ) or any(
        row["group_basis"] == "verified" and sample not in verified
        for sample, row in groups.items()
    ):
        raise ValueError("Group output is stale. Run grouping.py again.")

    metrics = {
        (row["left_id"], row["right_id"]): row
        for row in read_csv(OUTPUTS / "pair_metrics.csv")
    }
    reviews = {}
    for row in read_csv(ROOT / "evidence/pair_review_vu.csv", REVIEW_COLUMNS):
        pair = tuple(sorted((row["left_id"], row["right_id"])))
        if pair in reviews or pair not in metrics:
            raise ValueError(f"Invalid or repeated reviewed pair: {pair}")
        if row["near_duplicate"] not in ("true", "false", "") or (row["near_duplicate"] and not row["reference"]):
            raise ValueError(f"Invalid review label: {pair}")
        reviews[pair] = row
    if reviews.keys() != metrics.keys():
        raise ValueError("Pair metrics are stale. Run grouping.py again.")
    evidence = [
        {"left_id": pair[0], "right_id": pair[1], "grouped": metric["grouped"],
         "near_duplicate": reviews[pair]["near_duplicate"] if metric["same_camera"] == "true" else "",
         "reference": reviews[pair]["reference"]}
        for pair, metric in metrics.items()
    ]
    review = summarize_review(metrics, reviews, len(samples))
    rows = list(compute_coverage(quota, cells, groups))
    write_csv(ROOT / "evidence/pairs.csv", REVIEW_COLUMNS, evidence)
    write_csv(OUTPUTS / "coverage.csv", COLUMNS, rows)
    write_csv(OUTPUTS / "grouped_observations.csv", ["sample_id", "cell_id", "group_id", "group_basis"], (
        {"sample_id": sample, "cell_id": cell, "group_id": groups[sample]["group_id"],
         "group_basis": groups[sample]["group_basis"]}
        for cell, ids in sorted(cells.items()) for sample in sorted(ids)
    ))
    (OUTPUTS / "review_summary.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    print(f"Measured {len(quota)} quota cells and {review['compared_with_vu']} selected pairs.")


if __name__ == "__main__":
    main()
