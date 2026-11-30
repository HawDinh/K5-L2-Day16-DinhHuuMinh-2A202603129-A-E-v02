"""Verify and extract the complete KITTI image pool outside this repository."""

import argparse
import csv
import hashlib
from pathlib import Path
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent
    output = args.output.resolve()
    if output == repo or repo in output.parents:
        parser.error("Hãy chọn thư mục đầu ra ngoài repo.")
    if output.exists():
        parser.error("Hãy chọn thư mục đầu ra chưa tồn tại.")
    with (repo / "data_manifest.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    paths = {row["source_item_id"] for row in rows}
    if len(rows) != 480 or len(paths) != 480:
        parser.error("Cần manifest đầy đủ 480 ảnh của chuyến 0017.")
    prefix = "2011_09_26/2011_09_26_drive_0017_extract/"
    with ZipFile(args.archive) as archive:
        members = archive.namelist()
        images = [name for name in members if name.lower().endswith(".png")]
        if len(images) != 480 or set(images) != paths:
            parser.error("Danh sách ảnh trong ZIP khác manifest.")
        for row in rows:
            path = Path(row["source_item_id"])
            if path.is_absolute() or ".." in path.parts:
                parser.error("Đường dẫn ảnh không hợp lệ.")
            data = archive.read(row["source_item_id"])
            checksum = "sha256:" + hashlib.sha256(data).hexdigest()
            if checksum != row["checksum"]:
                parser.error(f"Checksum không khớp: {path}")
        metadata = [
            name for name in members
            if name.startswith(prefix) and name.endswith(".txt")
            and ".." not in Path(name).parts
            and (
                name.startswith(prefix + "oxts/")
                or name in {
                    prefix + camera + "/timestamps.txt"
                    for camera in ("image_00", "image_01", "image_02", "image_03")
                }
            )
        ]
        output.mkdir(parents=True)
        for name in sorted(paths | set(metadata)):
            path = output / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(name))
    print(f"Đã xác minh và giải nén 480 ảnh cùng metadata vào {output}")


if __name__ == "__main__":
    main()
