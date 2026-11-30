"""Check the integrated D handoff without changing evidence or outputs."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADERS = {
    "data_manifest.csv": "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id".split(","),
    "evidence/observations.csv": ["sample_id", "cell_id", "scene_id"],
    "evidence/quota.csv": ["cell_id", "target"],
    "evidence/pairs.csv": ["left_id", "right_id", "grouped", "near_duplicate", "reference"],
}


def audit(root: Path) -> dict:
    errors, pending = [], []
    tables = {}
    paths = [*HEADERS, "evidence/pair_review_vu.csv", "outputs/groups.csv",
             "outputs/coverage.csv", "outputs/pair_metrics.csv"]
    for name in paths:
        try:
            with (root / name).open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if name in HEADERS and reader.fieldnames != HEADERS[name]:
                    raise ValueError("header differs from official D template")
                rows = list(reader)
                if any(None in row or None in row.values() for row in rows):
                    raise ValueError("malformed CSV row")
                tables[name] = rows
        except (OSError, UnicodeError, ValueError, csv.Error) as exc:
            errors.append(f"{name}: {exc}")
    documents = {}
    for name in ("submission.json", "outputs/run.json", "outputs/review_summary.json"):
        try:
            value = json.loads((root / name).read_text(encoding="utf-8-sig"))
            if not isinstance(value, dict):
                raise ValueError("expected JSON object")
            documents[name] = value
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    result = {"errors": errors, "pending": pending, "facts": {}}
    if errors:
        return result
    submission = documents["submission.json"]
    if (submission.get("schema"), submission.get("track"), submission.get("group_id")) != (
        "day16-codex-v1", "D", "2A202603129"
    ):
        errors.append("submission: expected official schema, D and group 2A202603129")
    status = submission.get("status")
    if status not in {"draft", "partial", "completed"}:
        errors.append("submission: invalid status")
    if status != "completed":
        pending.append(f"submission.status={status}; manual final review still required")
    protocol = submission.get("protocol", {})
    if not isinstance(protocol, dict):
        errors.append("submission.protocol must be an object")
        return result
    for key in ("pool", "split_rule", "verification_rule", "grouping_rule", "coverage_axes"):
        if not protocol.get(key):
            pending.append(f"protocol.{key} missing")
    if protocol.get("evaluation_unit") != "scene" or protocol.get("scene_basis") not in {"estimate", "verified"}:
        errors.append("protocol: invalid evaluation unit or scene basis")
    for method in ("baseline", "proposed"):
        if not isinstance(protocol.get(method), dict) or not protocol[method].get("name"):
            pending.append(f"protocol.{method}.name missing")
    try:
        manifest = tables["data_manifest.csv"]
        samples = {r["sample_id"]: r for r in manifest if r["role"] == "pool" and r["rights_status"] == "allowed"}
        if len({r["sample_id"] for r in manifest}) != len(manifest) or any(not r["sample_id"] for r in manifest):
            errors.append("manifest: empty or duplicate sample ID")
        if not samples:
            errors.append("manifest: no eligible pool samples")
        for row in manifest:
            if row["rights_status"] not in {"allowed", "review", "blocked"}:
                errors.append(f"manifest: invalid rights status for {row['sample_id']}")
            if row["rights_status"] != "allowed" and row["role"] != "excluded":
                errors.append(f"manifest: unresolved usage rights require excluded: {row['sample_id']}")
            if row["share_allowed"] not in {"yes", "no", "review"}:
                errors.append(f"manifest: invalid share flag for {row['sample_id']}")
        quotas = {}
        for row in tables["evidence/quota.csv"]:
            cell, target = row["cell_id"], int(row["target"])
            if not cell or cell == "unknown" or cell in quotas or target <= 0:
                raise ValueError("invalid/repeated quota")
            quotas[cell] = target
        cells, known = defaultdict(set), {}
        seen = set()
        for row in tables["evidence/observations.csv"]:
            sid, cell, scene = row["sample_id"], row["cell_id"], row["scene_id"]
            if sid not in samples or not cell or not scene or (sid, cell) in seen:
                raise ValueError("invalid/repeated observation or sample outside eligible pool")
            if cell != "unknown" and cell not in quotas:
                raise ValueError(f"observation has undefined quota cell: {cell}")
            seen.add((sid, cell))
            cells[cell].add(sid)
            if scene != "unknown":
                if sid in known and known[sid] != scene:
                    raise ValueError("conflicting verified scene IDs")
                known[sid] = scene
        observed = set().union(*cells.values()) if cells else set()
        cells["unknown"].update(samples.keys() - observed)
        if len(observed) != len(samples):
            pending.append("some pool samples lack observations")
        group_rows = tables["outputs/groups.csv"]
        groups = {r["sample_id"]: r for r in group_rows}
        if len(groups) != len(group_rows) or groups.keys() != samples.keys():
            raise ValueError("groups must have exactly one row for every eligible sample")
        for sid, row in groups.items():
            if row["group_basis"] not in {"verified", "estimate", "unassigned"}:
                raise ValueError("invalid output group_basis")
            if "sha256:" + row["sha256"] != samples[sid]["checksum"]:
                raise ValueError(f"group output checksum differs from manifest: {sid}")
            if row["group_basis"] != "unassigned" and not row["group_id"]:
                raise ValueError("assigned output has empty group_id")
            if row["group_basis"] == "verified" and (
                sid not in known or row["group_id"] != "verified:" + known[sid]
            ):
                raise ValueError("output claims an unverified scene is verified")
        actual_coverage = {r["cell_id"]: r for r in tables["outputs/coverage.csv"]}
        if len(actual_coverage) != len(tables["outputs/coverage.csv"]) or actual_coverage.keys() != (quotas.keys() | cells.keys()):
            raise ValueError("coverage has stale/repeated/missing cells")
        for cell, row in actual_coverage.items():
            ids = cells.get(cell, set())
            selected = [groups[s] for s in ids]
            verified = {r["group_id"] for r in selected if r["group_basis"] == "verified"}
            estimated = {r["group_id"] for r in selected if r["group_basis"] == "estimate"} - verified
            unassigned = sum(r["group_basis"] == "unassigned" for r in selected)
            after, target = len(verified) + len(estimated), quotas.get(cell)
            expected = {
                "target": target, "before": len(ids), "unique_sha256": len({r["sha256"] for r in selected}),
                "verified": len(verified), "estimated": len(estimated),
                "scene_unknown_images": sum(r["group_basis"] != "verified" for r in selected),
                "unassigned": unassigned, "after": None if unassigned else after,
                "gap_before": max(0, target - len(ids)) if target is not None else None,
                "gap": max(0, target - after) if target is not None and not unassigned else None,
                "basis": "incomplete" if unassigned else "estimate" if estimated else "verified",
                "scope": "quota" if cell in quotas else "unknown" if cell == "unknown" else "outside_quota",
            }
            for key, value in expected.items():
                if row[key] != ("" if value is None else str(value)):
                    errors.append(f"coverage {cell}.{key}: stale or inconsistent value")
        def pair_map(name):
            mapped = {}
            for row in tables[name]:
                left, right = row["left_id"], row["right_id"]
                pair = tuple(sorted((left, right)))
                if left == right or left not in samples or right not in samples or pair in mapped:
                    raise ValueError(f"{name}: invalid/repeated unordered pair")
                mapped[pair] = row
            return mapped
        reviews = pair_map("evidence/pair_review_vu.csv")
        pairs = pair_map("evidence/pairs.csv")
        metrics = pair_map("outputs/pair_metrics.csv")
        if reviews.keys() != pairs.keys() or pairs.keys() != metrics.keys():
            raise ValueError("review/evidence/metrics pair lists differ")
        for pair, row in pairs.items():
            if row["near_duplicate"] not in {"true", "false"}:
                pending.append(f"pair {pair}: visual label pending")
            if row["grouped"] not in {"true", "false"}:
                raise ValueError("pair grouped flag must be true/false")
            same_group = bool(groups[pair[0]]["group_id"]) and groups[pair[0]]["group_id"] == groups[pair[1]]["group_id"]
            if row["grouped"] != str(same_group).lower() or row["grouped"] != metrics[pair]["grouped"]:
                raise ValueError("pair decision contradicts output groups/metrics")
            label = reviews[pair]["near_duplicate"] if reviews[pair].get("label_basis") == "visual" else ""
            if row["near_duplicate"] != label:
                raise ValueError("exported near_duplicate differs from independent visual review")
            reference = row["reference"].split("#", 1)[0]
            if not reference or not (root / reference).is_file():
                pending.append(f"pair {pair}: local evidence reference missing")
        run = documents["outputs/run.json"]
        if run.get("samples") != len(samples) or run.get("pool") != protocol.get("pool") or run.get("parameters") != protocol.get("proposed", {}).get("parameters"):
            errors.append("run metadata is inconsistent with manifest/protocol")
        if documents["outputs/review_summary.json"].get("compared_with_vu") != len(pairs):
            errors.append("review summary has stale pair count")
        result["facts"] = {
            "samples": len(samples), "quota_cells": len(quotas), "reviewed_pairs": len(pairs),
            "near_duplicate_true": sum(r["near_duplicate"] == "true" for r in pairs.values()),
            "grouped_but_not_near_duplicate": sum(r["grouped"] == "true" and r["near_duplicate"] == "false" for r in pairs.values()),
            "gap_occurrences": sum(int(r["gap"]) for r in actual_coverage.values() if r["scope"] == "quota" and r["gap"]),
        }
    except (KeyError, ValueError, TypeError) as exc:
        errors.append(f"handoff consistency: {exc}")
    report = (root / "README.md").read_text(encoding="utf-8-sig") if (root / "README.md").exists() else ""
    if len(report.splitlines()) < 20 or "CHỜ PHÚC" in report:
        pending.append("README report/demo/contributions still await Phuc and group review")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--allow-incomplete", action="store_true")
    args = parser.parse_args()
    result = audit(args.root)
    for kind in ("errors", "pending"):
        print(f"{kind.upper()}: {len(result[kind])}")
        for message in result[kind]:
            print(" -", message)
    print(json.dumps(result["facts"], ensure_ascii=False, indent=2))
    print("Manual review remains necessary for source rights, labels, report and demo.")
    return int(bool(result["errors"] or (result["pending"] and not args.allow_incomplete)))


if __name__ == "__main__":
    raise SystemExit(main())
