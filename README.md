# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

**VinUniversity · AI20K L2–L3 · Nhóm 2A202603129**

Minh, Văn, Vũ, Phách, Phúc

Trên 12 ảnh KITTI, SHA-256 phân biệt cả 12 tệp. Sau gộp bằng pHash, ô City ban ngày còn **8 cụm ước lượng**, vừa bằng quota thử nghiệm. Năm ô còn lại thiếu **28 lượt cảnh theo ô** vì chưa có ảnh. Kết quả City ban ngày nhạy với ngưỡng gộp và cần mã cảnh xác minh để kết luận về độ phủ thực tế.

## 1. Vấn đề và nghiên cứu

Sau khi gộp ảnh gần trùng và đếm theo cảnh, điều kiện nào vẫn thiếu? Giả thuyết là các khung liên tiếp làm số ảnh cao hơn số cảnh, khiến phép đếm theo ảnh có thể báo đủ quota quá sớm.

Slide Day 16, trang 45 yêu cầu ma trận trước và sau khi gộp, trang 51 yêu cầu cố định quy tắc và kiểm độc lập, trang 53–54 mô tả PoC và bằng chứng, trang 57 giữ ô trống và đếm một cảnh tại mỗi ô mà cảnh xuất hiện.

pHash dùng đặc trưng tần số để tìm ứng viên tương tự. Trừ hai đối tượng hash cho khoảng cách Hamming. SHA-256 kiểm byte gốc và phát hiện tệp trùng hoàn toàn. Đếm theo ô dùng tập hợp ID, tương đương phép đếm duy nhất của `GroupBy.nunique()`, rồi duyệt mọi ô quota kể cả ô trống. [ImageHash](https://github.com/JohannesBuchner/imagehash) · [Python hashlib](https://docs.python.org/3/library/hashlib.html) · [Pandas GroupBy](https://pandas.pydata.org/docs/reference/groupby.html)

## 2. Dữ liệu và quyền sử dụng

Dùng 12 PNG nguyên byte từ camera màu trái `image_02`, chuyến `2011_09_26_drive_0048`, bản `unsynced+unrectified (extract)`. Manifest chọn các khung 0–3, 12–15 và 24–27. Hai phép đếm dùng cùng tập `pool` và quota. Toàn bộ ảnh thuộc một chuyến, nên thử nghiệm chưa có tập kiểm độc lập theo chuyến.

KITTI dùng giấy phép CC BY-NC-SA 3.0. Ghi công The KITTI Vision Benchmark Suite và Andreas Geiger, Philip Lenz, Christoph Stiller, Raquel Urtasun. Manifest ghi quyền dùng cho lab phi thương mại và `share_allowed=no`. ZIP và ảnh ở ngoài repo. Cả 12 tệp khớp SHA-256 trong manifest. [Nguồn và cách tải lại](DATA_SOURCE.md) · [Manifest](data_manifest.csv) · [Giấy phép KITTI](https://www.cvlibs.net/datasets/kitti/)

## 3. Cài đặt và chạy lại

Đã chạy với Python 3.12.10, ImageHash 4.3.2, Pillow 13.0.0 và Matplotlib 3.11.2. Chạy từ thư mục repo trên PowerShell và thay đường dẫn ZIP nếu cần. [Phiên bản thư viện](requirements.txt)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$kittiZip = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads\2011_09_26_drive_0048_extract.zip'
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Phương pháp ưu tiên mã cảnh đã xác minh. Với các ảnh chưa có mã, dùng pHash 64 bit, ngưỡng Hamming 5, duyệt ID tăng dần trong cùng chuyến. Một ảnh vào cụm đầu tiên mà khoảng cách với **mọi thành viên** đều không quá 5. Phương pháp tất định, seed `null`. [Cấu hình](submission.json) · [Chi tiết lần chạy](outputs/run.json)

## 4. Đối chứng và kết quả

`before` đếm ID ảnh phân biệt, `after` đếm nhóm và `gap = max(0, target - after)`. Hai phép đếm dùng cùng các ô loại tuyến × ngày/đêm. Quota thử nghiệm là 8 cảnh mỗi loại ban ngày và 4 mỗi loại ban đêm. Trục và quota là lựa chọn của PoC cần nhóm duyệt. [Tiêu chí điều kiện](docs/condition_notes.md) · [Quota](evidence/quota.csv)

| Ô | Quota | Ảnh trước gộp | SHA-256 khác nhau | Cảnh xác minh | Sau gộp | Thiếu trước → sau |
|---|---:|---:|---:|---:|---:|---:|
| City · ngày | 8 | 12 | 12 | 0 | 8 ước lượng | 0 → 0 ước lượng |
| Residential · ngày | 8 | 0 | 0 | 0 | 0 | 8 → 8 |
| Road · ngày | 8 | 0 | 0 | 0 | 0 | 8 → 8 |
| City · đêm | 4 | 0 | 0 | 0 | 0 | 4 → 4 |
| Residential · đêm | 4 | 0 | 0 | 0 | 0 | 4 → 4 |
| Road · đêm | 4 | 0 | 0 | 0 | 0 | 4 → 4 |

Ô `unknown` có 0 ảnh. Có 0 ảnh ngoài quota và 0 ảnh chưa được gán nhóm. Tổng thiếu 28 tính theo lượt cảnh trong từng ô. Số đơn vị đếm ở City ban ngày giảm **4/12 (33,3%)** sau gộp. Ở ngưỡng chính, việc gộp chưa làm xuất hiện ô thiếu mới.

![Biểu đồ số ảnh, số nhóm và quota theo ô](outputs/coverage.png)

[Quan sát gốc](evidence/observations.csv) · [Nhóm theo từng mẫu–ô](outputs/grouped_observations.csv) · [Bảng kết quả CSV](outputs/coverage.csv)

Codex đối chiếu trực quan **66/66 cặp** trước khi xem hash. Thuật toán gộp **5/15 cặp** được đánh dấu gần trùng và bỏ sót **10/15 cặp**. Cả **5/5 cặp** được gộp đều khớp nhãn trực quan. Có **0/66 cặp** gộp sai theo lượt kiểm này. Việc kiểm bởi một thành viên độc lập vẫn đang chờ. [Nhãn và bằng chứng](evidence/pairs.csv) · [Khoảng cách và nhóm](outputs/pair_metrics.csv) · [Tổng hợp nhãn](outputs/review_summary.json)

## 5. Phân tích lỗi và bước tiếp theo

- Khung **01/02** cách 2 bit và được gộp. Xe tải màu cam và bố cục đường vẫn tương tự. Khung **00/01** cũng gần trùng theo lượt xem, nhưng khoảng cách 6 vượt ngưỡng. Khung **26/27** cách 4 và vẫn tách vì **25/27** cách 8, vượt điều kiện mọi cặp trong cụm. [Ghi chú kiểm ảnh](docs/review_notes.md)
- Với cùng dữ liệu và quota, các ngưỡng **3, 5, 7, 9, 11** cho lần lượt **10, 8, 7, 6, 4** cụm ở City ban ngày. Gap tương ứng là **0, 0, 1, 2, 4**. Các ngưỡng phụ cho thấy phép đếm ảnh có thể che thiếu ở City ban ngày và kết luận phụ thuộc vào quy tắc gộp. Ngưỡng chính vẫn là 5. [Cách chạy phép thử độ nhạy](docs/demo.md#kiem-tra-do-nhay)
- Thu bù **8 cảnh Residential ban ngày** và **8 cảnh Road ban ngày** từ nhiều chuyến KITTI có metadata. Ba ô đêm cần **4 cảnh mỗi ô** từ bộ dữ liệu có cảnh đêm và quyền dùng phù hợp, hoặc dữ liệu nhóm được phép tự thu. Dùng timestamp, GPS nếu có và dấu mốc hiện trường để xác minh các đoạn tuyến độc lập. Với City ban ngày, xác minh cảnh hiện tại và bổ sung chuyến nếu số cảnh xác minh dưới 8.

## 6. Demo và đóng góp

Hai script đã được chạy trên ZIP gốc. Kịch bản demo trình bày một lần chạy lại và giải thích các cặp 01/02, 00/01, 26/27. [Kịch bản demo](docs/demo.md)

Văn được ghi nhận là người cung cấp ZIP theo [DATA_SOURCE.md](DATA_SOURCE.md). Codex triển khai mã, chạy đo, xem ảnh và soạn báo cáo. Phân công dự kiến trong đề là Minh tích hợp và nộp, Văn phụ trách nguồn, Vũ kiểm điều kiện và cặp ảnh, Phách xử lý và thống kê, Phúc tổng hợp và demo. Cần nhóm xác nhận phần đóng góp thực tế.

`submission.json` dùng trạng thái `partial` vì chưa có lượt kiểm của thành viên độc lập, chưa có mã cảnh xác minh và phạm vi hiện tại có 12 ảnh của một chuyến so với 60–200 ảnh được gợi ý trong hướng dẫn triển khai.
