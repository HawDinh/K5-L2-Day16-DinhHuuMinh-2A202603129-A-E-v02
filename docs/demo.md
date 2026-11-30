# Chạy demo Đề D

## Chuẩn bị

Cài thư viện và chuẩn bị ZIP `2011_09_26_drive_0017_extract.zip` theo [hướng dẫn cài đặt](../README.md#chay-lai).

## Chạy bằng notebook hoặc PowerShell

Với notebook, thiết lập `local_config.json` theo [hướng dẫn của Minh](MINH_HANDOFF.md#cách-chạy-notebook), mở [notebook tích hợp](../notebooks/01_tich_hop_de_D.ipynb) và chạy tất cả ô code. Với PowerShell, đặt `$kittiZip` theo README và chạy từ thư mục repo:

```powershell
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe src/plot_coverage.py
.\.venv\Scripts\python.exe scripts/check_submission.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Đối chiếu đầu ra

- [Thông tin lần chạy](../outputs/run.json) ghi **480 ảnh**, **120 nhóm thời điểm đủ bốn camera** và **1 cụm ước lượng**. Nếu bước đọc ZIP báo lỗi, kiểm tra đường dẫn ZIP rồi chạy lại từ bước gộp.
- [Bảng độ phủ](../outputs/coverage.csv) và [biểu đồ gap](../outputs/coverage_gap.png) có **8 ô quota**. Riêng `ngay_nang` có quota 2, gap theo ảnh 0 và gap sau gộp **1 theo ước lượng**. Bảy ô trống thiếu thêm 12 lượt theo ô.
- [Bảng kiểm cặp](../evidence/pairs.csv) có **8 cặp**. Cặp `image_00/0` và `image_03/119` cùng cụm ngã tư, với `near_duplicate=false` theo Vũ do góc máy và xe ở tiền cảnh thay đổi. [Ghi chú kiểm trực quan](../evidence/classification_verification_notes.md#kiem-tra-thi-giac)
- Kiểm tra hồ sơ thành công và **13 kiểm thử đạt**. Kết quả tham chiếu dùng **0 cảnh xác minh** và chỉ có cặp trong cùng cụm. [Biên bản lần chạy tích hợp](../outputs/integration_verification.json)

### Đối chiếu cặp ảnh trong ZIP

Trong ZIP `0017`, tìm dưới `2011_09_26/2011_09_26_drive_0017_extract/`:

- `image_00/data/0000000000.png`
- `image_03/data/0000000119.png`
