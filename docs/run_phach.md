# Chạy lại phần Phách

Chạy từ thư mục repo trên PowerShell. Môi trường gốc của Phách là Python 3.12.10; Minh đã tích hợp bằng Python 3.13.5. Cần Python 3.11 trở lên; `requirements.txt` ghim thư viện đã chạy trên máy Minh, còn `outputs/run.json` ghi môi trường thực tế. Thay đường dẫn ZIP bằng vị trí tệp trên máy. Xem [DATA_SOURCE.md](../DATA_SOURCE.md) để biết quyền dùng và cách tải lại.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$kittiZip = 'C:\du-lieu\2011_09_26_drive_0017_extract.zip'
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe src/plot_coverage.py
.\.venv\Scripts\python.exe scripts/check_submission.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Script gộp đọc checksum trong manifest, timestamp riêng theo camera, OXTS, [cấu hình](../submission.json) và [biên bản kiểm đoạn đứng yên](../evidence/scene_review_phach.csv). Kết quả chạy tất định. Phiên bản thư viện và checksum ZIP được ghi trong [run.json](../outputs/run.json).

Script độ phủ dùng `quota.csv`, `observations.csv` và bảng nguồn `evidence/pair_review_vu.csv`. Khi Vũ kiểm một cặp, điền `near_duplicate=true` hoặc `false`, ghi bằng chứng ở `reference` và đặt `label_basis=visual` trong bảng nguồn. Giữ `label_basis=scene_context` cho ghi chú chỉ xác nhận cùng bối cảnh. Nếu chỉ cập nhật nhãn của cặp có sẵn, chạy lại `src/coverage.py` để xuất `evidence/pairs.csv`. Nếu thêm cặp hoặc cập nhật `scene_id`, chạy cả hai script theo thứ tự trên.

Bàn giao cho Minh và Phúc gồm [phương pháp và phân tích](grouping_method.md), [bảng độ phủ](../outputs/coverage.csv) và [tổng hợp kiểm cặp](../outputs/review_summary.json). Người xác nhận, ngày và kết quả kiểm bổ sung được ghi trong [biên bản của Vũ](../evidence/classification_verification_notes.md#ban-giao).

Minh đã ghép với báo cáo của Phúc và chuẩn bị [notebook tích hợp](../notebooks/01_tich_hop_de_D.ipynb). Xem [hướng dẫn chạy notebook và hồ sơ bàn giao](MINH_HANDOFF.md).
