# Chạy lại phần Phách

Chạy từ thư mục repo trên PowerShell với Python 3.12.10. Thay đường dẫn ZIP bằng vị trí tệp trên máy. Xem [DATA_SOURCE.md](../DATA_SOURCE.md) để biết quyền dùng và cách tải lại.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$kittiZip = 'C:\du-lieu\2011_09_26_drive_0017_extract.zip'
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Script gộp đọc checksum trong manifest, timestamp riêng theo camera, OXTS, [cấu hình](../submission.json) và [biên bản kiểm đoạn đứng yên](../evidence/scene_review_phach.csv). Kết quả chạy tất định. Phiên bản thư viện và checksum ZIP được ghi trong [run.json](../outputs/run.json).

Script độ phủ dùng `quota.csv`, `observations.csv` và bản nguồn `evidence/pair_review_vu.csv`. Nó tạo lại `evidence/pairs.csv` từ quyết định thuật toán và nhãn kiểm phù hợp ở lần chạy này. Bốn cặp khác camera giữ tham chiếu để Vũ đối chiếu lại độ giống ảnh.

Bàn giao cho Minh và Phúc gồm [phương pháp và phân tích](grouping_method.md), [bảng độ phủ](../outputs/coverage.csv) và [tổng hợp kiểm cặp](../outputs/review_summary.json). Khi Vũ duyệt quy tắc và kiểm bổ sung, ghi người xác nhận, ngày và bằng chứng trong [ghi chú của Vũ](../evidence/classification_verification_notes.md).
