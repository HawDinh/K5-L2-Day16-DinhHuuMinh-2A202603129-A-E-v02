"""Count coverage per quota cell and summarize the independent labels."""

import json
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


def summarize_review(reviews, predictions):
    counts = Counter(tp=0, fp=0, fn=0, tn=0, unreviewed=0)
    seen = set()
    for row in reviews:
        pair = tuple(sorted((row["left_id"], row["right_id"])))
        if pair in seen or pair not in predictions or row["grouped"] != predictions[pair]:
            raise ValueError(f"Unexpected pair or grouping decision in evidence: {pair}")
        seen.add(pair)
        label = row["near_duplicate"]
        if label not in ("true", "false", "") or (label and not row["reference"]):
            raise ValueError(f"Invalid review evidence: {pair}")
        if not label:
            counts["unreviewed"] += 1
        elif row["grouped"] == "true":
            counts["tp" if label == "true" else "fp"] += 1
        else:
            counts["fn" if label == "true" else "tn"] += 1
    counts["unreviewed"] += len(predictions) - len(seen)
    return dict(counts, reviewed=len(predictions) - counts["unreviewed"], eligible=len(predictions))


def plot(rows, path):
    quota_rows = [row for row in rows if row["scope"] == "quota"]
    positions = range(len(quota_rows))
    fig, ax = plt.subplots(figsize=(9, 4.2), layout="constrained")
    ax.bar([i - 0.18 for i in positions], [r["before"] for r in quota_rows],
           width=0.36, color="#526e84", label="Ảnh trước gộp")
    complete = [(i, row) for i, row in enumerate(quota_rows) if row["after"] is not None]
    ax.bar([i + 0.18 for i, _ in complete], [r["after"] for _, r in complete],
           width=0.36, color="#16847b", label="Nhóm sau gộp (gồm ước lượng)")
    ax.scatter(positions, [r["target"] for r in quota_rows], color="#ad5138",
               marker="_", s=270, linewidths=2.5, label="Chỉ tiêu cảnh", zorder=3)
    ax.set_xticks(list(positions), [r["cell_id"].replace("_", "\n") for r in quota_rows])
    ax.set_ylabel("Số ảnh hoặc số nhóm")
    ax.set_title("Độ phủ trước và sau khi gộp ảnh")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.savefig(path, dpi=150)
    plt.close(fig)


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

    predictions = {
        (row["left_id"], row["right_id"]): row["grouped"]
        for row in read_csv(OUTPUTS / "pair_metrics.csv")
    }
    reviews = {}
    for row in read_csv(ROOT / "evidence/pair_review_vu.csv", REVIEW_COLUMNS):
        pair = tuple(sorted((row["left_id"], row["right_id"])))
        if pair in reviews or pair not in predictions:
            raise ValueError(f"Invalid or repeated reviewed pair: {pair}")
        reviews[pair] = row
    evidence = [
        {"left_id": pair[0], "right_id": pair[1], "grouped": decision,
         "near_duplicate": reviews.get(pair, {}).get("near_duplicate", ""),
         "reference": reviews.get(pair, {}).get("reference", "")}
        for pair, decision in predictions.items()
    ]
    review = summarize_review(evidence, predictions)
    rows = list(compute_coverage(quota, cells, groups))
    write_csv(ROOT / "evidence/pairs.csv", REVIEW_COLUMNS, evidence)
    write_csv(OUTPUTS / "coverage.csv", COLUMNS, rows)
    write_csv(OUTPUTS / "grouped_observations.csv", ["sample_id", "cell_id", "group_id", "group_basis"], (
        {"sample_id": sample, "cell_id": cell, "group_id": groups[sample]["group_id"],
         "group_basis": groups[sample]["group_basis"]}
        for cell, ids in sorted(cells.items()) for sample in sorted(ids)
    ))
    (OUTPUTS / "review_summary.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    plot(rows, OUTPUTS / "coverage.png")
    print(f"Measured {len(quota)} quota cells and {review['reviewed']} reviewed pairs. Results: {OUTPUTS}")


if __name__ == "__main__":
    main()
