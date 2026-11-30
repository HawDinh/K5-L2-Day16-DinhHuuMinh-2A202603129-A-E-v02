# KITTI Raw · Day 16 đề D · Nhóm 2A202603129

Bộ nhẹ gồm **12 ảnh PNG (10,8 MiB)** lấy từ tệp `2011_09_26_drive_0048_extract.zip` do Văn cung cấp. ZIP có 28 khung từ camera màu trái `image_02`, kích thước 1392 × 512. Chọn các khung **0–3, 12–15 và 24–27** để có ba cụm ngắn cho bước kiểm tra ảnh gần trùng. Timestamp của camera cho thấy các khung liên tiếp cách nhau khoảng 0,103 giây. Cả 12 ảnh đã được giải mã và có SHA-256 riêng trong `data_manifest.csv`.

- **Loại bối cảnh:** City, ở cấp chuyến. Danh mục chuyến `0048` được đối chiếu với [bảng phân loại chuyến trong báo cáo TU Wien](https://www.cg.tuwien.ac.at/research/publications/2025/kozonits_marcel-2025-baa/kozonits_marcel-2025-baa-.pdf).
- **Phiên bản nguồn:** `unsynced+unrectified (extract)`. Phép lấy mẫu giữ nguyên byte PNG, nên `transformations=none`. Khi đối chiếu cảm biến, dùng timestamp riêng của từng luồng. [Tài liệu KITTI Raw](https://www.cvlibs.net/datasets/kitti/raw_data.php)
- **Định danh:** `group_id=2011_09_26_drive_0048` là mã chuyến. Mỗi `sample_id` gồm mã chuyến, bản `extract`, camera và chỉ số khung. `source_item_id` là đường dẫn nguyên gốc trong ZIP.
- **Giới hạn:** Một chuyến City với chưa đầy 3 giây ảnh đã chọn. Residential và Road cần dữ liệu bổ sung nếu vẫn là ô mục tiêu của bài. Ba cụm khung là ứng viên để so sánh. Số cảnh và nhãn gần trùng cần được xác minh trong thí nghiệm.

## Quyền sử dụng

KITTI công bố giấy phép **CC BY-NC-SA 3.0**. Manifest ghi `allowed` cho lab phi thương mại và vai trò `pool`. Ghi công The KITTI Vision Benchmark Suite và Andreas Geiger, Philip Lenz, Christoph Stiller, Raquel Urtasun. `share_allowed=no` thể hiện quy định của nhóm về ảnh gốc. Giữ ZIP và PNG ngoài repo. [Giấy phép KITTI](https://www.cvlibs.net/datasets/kitti/) · [Bài báo mô tả dữ liệu](https://www.cvlibs.net/publications/Geiger2013IJRR.pdf)

## Tải lại và xác minh

1. Đăng nhập KITTI và khai mục đích lab. Trong [danh mục City](https://www.cvlibs.net/datasets/kitti/raw_data.php?type=city), chọn chuyến `2011_09_26_drive_0048` và liên kết **unsynced+unrectified data**. Lưu `2011_09_26_drive_0048_extract.zip` ngoài repo. ZIP được kiểm tra có SHA-256 `871f3ef40d04aebfabbf50e3c2b9e774c816aa8c53365a2037ef4d40849002a6`. Nếu ZIP được đóng gói lại, đối chiếu hash từng ảnh như bước dưới. [Chính sách tải KITTI](https://www.cvlibs.net/datasets/kitti/user_login.php)
2. Từ thư mục repo, chạy bằng Python 3. Thay hai đường dẫn cho đúng máy. Lệnh xác minh checksum của cả 12 ảnh trước khi ghi tệp, giữ nguyên đường dẫn trong ZIP và chỉ tạo ảnh trong thư mục ngoài repo.

```bash
python3 - /duong/dan/2011_09_26_drive_0048_extract.zip /duong/dan/ngoai/repo/kitti-12-anh <<'PY'
import csv
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

archive, output = (Path(arg).resolve() for arg in sys.argv[1:])
repo = Path.cwd().resolve()
if output == repo or repo in output.parents:
    raise SystemExit("Hãy chọn thư mục ảnh ngoài repo.")

with Path("data_manifest.csv").open(encoding="utf-8", newline="") as manifest:
    rows = [row for row in csv.DictReader(manifest) if row["role"] == "pool"]

prefix = "2011_09_26/2011_09_26_drive_0048_extract/image_02/data"
if len(rows) != 12:
    raise SystemExit("Cần manifest 12 ảnh của chuyến 0048.")
files = {}
with ZipFile(archive) as bundle:
    for row in rows:
        member = row["source_item_id"]
        path = Path(member)
        if path.parent.as_posix() != prefix or path.suffix != ".png":
            raise SystemExit(f"Đường dẫn ảnh ngoài danh sách: {member}")
        data = bundle.read(member)
        checksum = "sha256:" + hashlib.sha256(data).hexdigest()
        if checksum != row["checksum"]:
            raise SystemExit(f"Checksum không khớp: {member}")
        files[path] = data

output.mkdir(parents=True, exist_ok=False)
for member, data in files.items():
    path = output / member
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
print(f"Đã xác minh và giải nén {len(files)} ảnh vào {output}")
PY
```
