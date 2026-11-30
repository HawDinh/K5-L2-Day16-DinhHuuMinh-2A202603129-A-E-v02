# Chạy lại và bàn giao phần Phách

Đã kiểm tra với Python 3.12.10, ImageHash 4.3.2, Pillow 13.0.0 và Matplotlib 3.11.2. Các phiên bản còn lại nằm trong [requirements.txt](../requirements.txt). Lần chạy tất định, seed `null`. [Cấu hình kiểm thử](../submission.json) · [Thông tin lần chạy](../outputs/run.json)

Chạy từ thư mục repo bằng PowerShell. Đặt đường dẫn tới bản KITTI Raw đã xác minh theo [DATA_SOURCE.md](../DATA_SOURCE.md).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$kittiZip = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads\2011_09_26_drive_0048_extract.zip'
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`grouping.py` kiểm checksum, đo các cặp và xuất mã cụm. `coverage.py` đọc quota, observations và nhãn gốc của Vũ trong `evidence/pair_review_vu.csv`. Nó tạo lại `evidence/pairs.csv` cùng báo cáo, nên nhãn bổ sung cần đưa vào bảng nhãn đầu vào để được giữ khi chạy lại. Cột `grouped` của tệp đầu ra lấy từ thuật toán. Tệp nhãn gốc của Vũ ghi 7 cặp cùng bối cảnh kiểm tra và được giữ theo bản đã nhận.

Khi kiểm độc lập, tạo bảng ảnh chỉ có ID trong thư mục tạm ngoài repo rồi ghi nhãn trước khi mở kết quả gộp:

```powershell
$reviewSheet = .\.venv\Scripts\python.exe src/review_sheet.py --zip $kittiZip
Invoke-Item -LiteralPath $reviewSheet
```

Bàn giao cho Minh và Phúc gồm **12 ảnh → 8 cụm ước lượng** ở ô `ngay_nang`, **12 lượt cảnh thiếu** ở bảy ô trống và **4 bất đồng trên 7 cặp** Vũ đã kiểm. Giữ trạng thái `partial` trong hồ sơ khi chưa xác nhận định nghĩa làm việc và chưa có lượt kiểm độc lập của Vũ cho các cặp được gộp. [Phương pháp và phân tích](grouping_method.md) · [Biểu đồ](../outputs/coverage.png)
