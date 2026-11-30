# KITTI Raw · Day 16 đề D · Nhóm 2A202603129

Bộ nhẹ gồm **12 ảnh PNG (12,7 MiB)** lấy từ tệp `2011_09_26_drive_0017_extract.zip` do Văn cung cấp. ZIP có 120 khung từ camera màu trái `image_02`, kích thước 1392 × 512. Chọn các khung **0–3, 58–61 và 116–119** để có ba cụm ngắn cho bước kiểm tra ảnh gần trùng. Timestamp của camera cho thấy các khung liên tiếp cách nhau khoảng 0,104 giây. Cả 12 ảnh đã được giải mã và có SHA-256 riêng trong `data_manifest.csv`.

- **Loại bối cảnh:** City, ở cấp chuyến. Danh mục chuyến `0017` được đối chiếu với [bảng phân loại chuyến trong báo cáo TU Wien](https://www.cg.tuwien.ac.at/research/publications/2025/kozonits_marcel-2025-baa/kozonits_marcel-2025-baa-.pdf).
- **Phiên bản nguồn:** `unsynced+unrectified (extract)`. Phép lấy mẫu giữ nguyên byte PNG, nên `transformations=none`. Khi đối chiếu cảm biến, dùng timestamp riêng của từng luồng. [Tài liệu KITTI Raw](https://www.cvlibs.net/datasets/kitti/raw_data.php)
- **Định danh:** `group_id=2011_09_26_drive_0017` là mã chuyến. Mỗi `sample_id` gồm mã chuyến, bản `extract`, camera và chỉ số khung. `source_item_id` là đường dẫn nguyên gốc trong ZIP.
- **Giới hạn:** Một chuyến City với khoảng 12,33 giây từ khung đầu đến khung cuối. Residential và Road cần dữ liệu bổ sung nếu vẫn là ô mục tiêu của bài. Ba cụm khung là ứng viên để so sánh. Số cảnh và nhãn gần trùng cần được xác minh trong thí nghiệm.


## Bàn giao khi đổi dữ liệu ngày 2026-11-30

Bộ 0017 thay bộ 0048. Mọi thành viên dùng manifest hiện tại với 12 ID mới. Ba cụm khung là cách lấy mẫu đầu, giữa và cuối chuyến. Số cảnh cần kiểm chứng trực quan và đối chiếu timestamp.

Các tệp trong evidence/ hiện còn kết quả của 0048 và cần được Vũ, Phách kiểm lại trên ảnh 0017 trước khi Minh tích hợp. Vì ID đã đổi, các dòng evidence cũ chưa nối được với manifest mới. Phúc cần dùng kết quả kiểm lại cho báo cáo. submission.json cập nhật tên pool và giữ trạng thái partial.

ZIP bàn giao nội bộ ngoài repo gồm 12 PNG, manifest, tài liệu này, timestamp camera image_02/timestamps.txt và metadata OXTS trong gói nguồn. Với bản extract, chỉ số frame giữa các luồng có thể khác nhau, cần đối chiếu timestamp khi dùng OXTS.

## Quyền sử dụng

KITTI công bố giấy phép **CC BY-NC-SA 3.0**. Manifest ghi `allowed` cho lab phi thương mại và vai trò `pool`. Ghi công The KITTI Vision Benchmark Suite và Andreas Geiger, Philip Lenz, Christoph Stiller, Raquel Urtasun. `share_allowed=no` thể hiện quy định của nhóm về ảnh gốc. Giữ ZIP và PNG ngoài repo. [Giấy phép KITTI](https://www.cvlibs.net/datasets/kitti/) · [Bài báo mô tả dữ liệu](https://www.cvlibs.net/publications/Geiger2013IJRR.pdf)

## Tải lại và xác minh

1. Đăng nhập KITTI và khai mục đích lab. Trong [danh mục City](https://www.cvlibs.net/datasets/kitti/raw_data.php?type=city), chọn chuyến `2011_09_26_drive_0017` và liên kết **unsynced+unrectified data**. Lưu `2011_09_26_drive_0017_extract.zip` ngoài repo. ZIP được kiểm tra có SHA-256 `a2b16452cbf4254fce0d6947b0652eae45d946b835c8f83fe818d9b0e79a85ce`. Nếu ZIP được đóng gói lại, đối chiếu hash từng ảnh như bước dưới. [Chính sách tải KITTI](https://www.cvlibs.net/datasets/kitti/user_login.php)
2. Từ thư mục repo, chạy bằng Python 3. Thay hai đường dẫn cho đúng máy. Lệnh xác minh checksum của cả 12 ảnh trước khi ghi tệp, giữ nguyên đường dẫn trong ZIP và chỉ tạo ảnh trong thư mục ngoài repo.

```bash
python3 - /duong/dan/2011_09_26_drive_0017_extract.zip /duong/dan/ngoai/repo/kitti-12-anh <<'PY'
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

prefix = "2011_09_26/2011_09_26_drive_0017_extract/image_02/data"
if len(rows) != 12:
    raise SystemExit("Cần manifest 12 ảnh của chuyến 0017.")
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
