# Day 16 · Đề D · Lỗ hổng độ phủ do ảnh gần trùng

**VinUniversity · AI20K L2–L3 · Nhóm 2A202603129**

Trong bộ KITTI Raw `0017`, **480 ảnh** tương ứng **120 nhóm thời điểm** và **1 cụm cảnh ước lượng**. Ô `ngay_nang` có quota 2. Đếm ảnh cho gap 0, còn đếm theo cụm cho **gap 1 theo ước lượng**. Bảy ô trống thiếu thêm **12 lượt cảnh theo ô**.

Minh đã tích hợp báo cáo của Phúc với code và minh chứng của nhóm. [Notebook chạy toàn bộ quy trình](notebooks/01_tich_hop_de_D.ipynb) · [Hướng dẫn tích hợp](docs/MINH_HANDOFF.md) · [Đề D gốc](docs/DE_D_GOC.md).

## 1. Vấn đề và nghiên cứu

Đề D hỏi điều kiện nào bị thiếu sau khi tính độ phủ theo cảnh. Các khung liên tiếp và nhiều góc nhìn có thể làm số ảnh tăng dù môi trường quan sát vẫn giống nhau. Nhóm so sánh hai cách đếm trên cùng bộ dữ liệu và cùng quota thời điểm × thời tiết.

SHA-256 dùng để kiểm tra byte gốc và đối chiếu tệp trùng tuyệt đối. pHash dựa trên nội dung ảnh theo độ sáng, nên nhóm dùng hash 64 bit với ngưỡng Hamming ≤ 5 để chọn cặp cần xem. Quy tắc gộp cảnh dùng timestamp, chuyển động OXTS và kiểm bối cảnh. Hai góc camera có thể cùng ghi một cảnh dù hình ảnh khác nhau. [Python hashlib](https://docs.python.org/3/library/hashlib.html) · [ImageHash](https://github.com/JohannesBuchner/imagehash) · [Phương pháp và quy tắc](docs/grouping_method.md)

## 2. Dữ liệu và quyền sử dụng

Toàn bộ 480 PNG thuộc chuyến KITTI Raw `2011_09_26_drive_0017_extract`, gồm 120 ảnh từ mỗi camera `image_00` đến `image_03`. Manifest có mã mẫu, đường dẫn gốc, SHA-256 và thông tin quyền. Cả 480 ảnh được phân vào `ngay_nang`. [Nguồn dữ liệu và cách tải lại](DATA_SOURCE.md) · [Manifest](data_manifest.csv) · [Quan sát](evidence/observations.csv)

Trong quota, mã kế thừa `dem_nang` được hiểu là **trời quang ban đêm**, như nhãn “Đêm · Quang” trên biểu đồ; không có nghĩa ánh nắng vào ban đêm. Giữ mã này thống nhất giữa các bảng; hiện ô này không có ảnh.

KITTI công bố giấy phép CC BY-NC-SA 3.0. Bộ này dùng cho lab phi thương mại, giữ ZIP và ảnh gốc ngoài repo. Ghi công The KITTI Vision Benchmark Suite và Andreas Geiger, Philip Lenz, Christoph Stiller, Raquel Urtasun. [Quyền sử dụng và nguồn trích dẫn](DATA_SOURCE.md#quyen-su-dung)

<a id="chay-lai"></a>

## 3. Cài đặt và chạy lại

Từ thư mục repo trên PowerShell, thay đường dẫn ZIP theo máy. Mã cần Python 3.11 trở lên. Lần tích hợp cuối đã chạy bằng **Python 3.13.5** với các phiên bản được ghim trong `requirements.txt`; môi trường ban đầu của Phách là Python 3.12.10. `outputs/run.json` ghi môi trường thực tế của lần chạy mới nhất.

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

Ghép một-một theo timestamp gần nhất trong 10 ms quanh `image_02`. Trong 12,330 giây quan sát, tốc độ ngang OXTS cao nhất khoảng 0,014 m/s. Quy tắc giữ đoạn xe đứng yên qua 0,5 giây nếu tốc độ dưới 0,1 m/s, dữ liệu cảm biến đáp ứng cửa sổ 50 ms và bối cảnh ổn định qua lượt kiểm ảnh. Vũ xác nhận cấu hình ngày 30/11/2026. Bộ kiểm thử gồm 9 tình huống của Phách và 4 kiểm tra tích hợp của Minh. [Thông số lần chạy](outputs/run.json) · [Biên bản xác nhận](evidence/classification_verification_notes.md#ban-giao)

Có thể chạy từ notebook thay cho các lệnh riêng: tạo `local_config.json` theo [hướng dẫn](docs/MINH_HANDOFF.md#cách-chạy-notebook), mở notebook bằng Jupyter hoặc trình hỗ trợ notebook và chọn cùng môi trường Python đã cài thư viện. Notebook chạy gộp, thống kê, tạo biểu đồ, kiểm tra bài nộp và kiểm thử; không nhúng ảnh gốc. [Biên bản lần chạy tích hợp](outputs/integration_verification.json).

## 4. Đối chứng và kết quả

Đối chứng đếm `sample_id` phân biệt. Sau gộp, đếm mã nhóm phân biệt và báo riêng mã cảnh xác minh. Gap mỗi ô bằng `max(0, quota − số đơn vị đếm)`. Gap theo ảnh chỉ dùng để đối chiếu với gap sau khi gộp theo cảnh.

| Ô điều kiện | Quota | Ảnh | Cảnh xác minh | Cụm ước lượng | Gap theo ảnh | Gap sau gộp |
|---|---:|---:|---:|---:|---:|---:|
| `ngay_nang` | 2 | 480 | 0 | 1 | 0 | **1*** |
| `ngay_ram` | 2 | 0 | 0 | 0 | 2 | 2 |
| `ngay_mua` | 2 | 0 | 0 | 0 | 2 | 2 |
| `ngay_suong` | 1 | 0 | 0 | 0 | 1 | 1 |
| `dem_nang` | 2 | 0 | 0 | 0 | 2 | 2 |
| `dem_ram` | 2 | 0 | 0 | 0 | 2 | 2 |
| `dem_mua` | 2 | 0 | 0 | 0 | 2 | 2 |
| `dem_suong` | 1 | 0 | 0 | 0 | 1 | 1 |
| **Tổng lượt theo ô** | **14** | **480** | **0** | **1** | **12** | **13*** |

\* Gap của `ngay_nang` dựa trên cụm ước lượng. Tổng gap 13 gồm 12 lượt ở ô trống và 1 lượt ước lượng. Trong bộ hiện tại có 0 ảnh chưa biết điều kiện, 0 ảnh ngoài quota và 480 ảnh chưa có mã cảnh xác minh. [Bảng độ phủ](outputs/coverage.csv) · [Quota](evidence/quota.csv)

![Biểu đồ gap theo ô: riêng ngay_nang tăng từ 0 lên 1 theo ước lượng sau gộp](outputs/coverage_gap.png)

## 5. Kiểm cặp, giới hạn và kế hoạch thu bù

Vũ kiểm trực quan **8 cặp được chọn**. Cả 8 cặp đều nằm trong cùng cụm bối cảnh, gồm **5 cặp gần trùng** và **3 cặp khác nhau về thị giác**. Với cặp `image_00/0` và `image_03/119`, hai khung vẫn cùng ghi nhận một ngã tư, nhưng góc máy và xe ở tiền cảnh thay đổi. Ba cặp khác biệt này cho thấy tiêu chí cùng cảnh không hoàn toàn trùng với độ giống ảnh. Tập kiểm hiện chưa có cặp thuộc hai cảnh khác nhau để đánh giá lỗi gộp qua ranh giới cảnh. [Nhãn và lý do kiểm](evidence/classification_verification_notes.md#kiem-tra-thi-giac) · [Minh chứng từng cặp](evidence/pairs.csv)

Trong bốn cặp cùng camera được Vũ đánh dấu gần trùng, pHash chỉ chọn **1/4**. Ba cặp `image_02` 0/10, 0/50 và 0/119 có Hamming 14, vượt ngưỡng 5. Đây là các cặp được chọn trong một chuyến xe đứng yên khoảng 12 giây, vì vậy chưa đủ đại diện cho các chuyến hoặc điều kiện khác. [Khoảng cách từng cặp](outputs/pair_metrics.csv)

| Ưu tiên | Ô cần bổ sung | Mục tiêu |
|---|---|---|
| 1 | `ngay_ram`, `ngay_mua`, `dem_nang`, `dem_ram`, `dem_mua` | Hai cảnh xác minh cho mỗi ô |
| 2 | `ngay_suong`, `dem_suong` | Một cảnh xác minh cho mỗi ô |
| 3 | `ngay_nang` | Xác minh cảnh hiện có và bổ sung đủ quota 2 |

Ưu tiên lấy nguồn từ các chuyến khác có quyền sử dụng phù hợp hoặc dữ liệu nhóm được phép tự thu ở các điều kiện còn thiếu. Mỗi ứng viên cần ghi nguồn, quyền, ID chuyến và timestamp. Trước khi tính lại gap, kiểm tra thời điểm, thời tiết và dấu mốc hiện trường để xác nhận đây là cảnh mới. Khi một ô có từ hai cảnh xác minh, lấy thêm cặp khác cảnh để kiểm lỗi gộp qua ranh giới.

## 6. Demo và đóng góp

Kịch bản demo 3 phút trình bày lần lượt câu hỏi nghiên cứu, lệnh chạy lại, cặp ảnh kiểm, biểu đồ gap và kế hoạch thu bù. [Kịch bản demo](docs/demo.md)

Minh đã chạy lại toàn bộ các ô code notebook và các lệnh tạo kết quả trên máy bằng ZIP 480 ảnh. Đây là kiểm tra quy trình chạy; không thay cho buổi trình bày trực tiếp của nhóm. Biên bản tích hợp ghi số kiểm thử và checksum các tệp kết quả, không lưu ảnh gốc.

| Thành viên | Phần bàn giao |
|---|---|
| Văn | Nguồn KITTI, manifest và hướng dẫn xác minh, giải nén |
| Vũ | Phân loại điều kiện, quota, nhãn 8 cặp và biên bản xác nhận quy tắc |
| Phách | Mã gộp cảnh, thống kê độ phủ, kiểm thử và hướng dẫn chạy lại |
| Phúc | Báo cáo, biểu đồ, kế hoạch thu bù và kịch bản demo |
| Minh | Ghép thay đổi, xử lý xung đột, notebook tích hợp, kiểm cấu trúc/minh chứng và chạy lại toàn bộ quy trình |

Hồ sơ có trạng thái `completed` cho phần thực nghiệm và tài liệu đã hoàn thiện. Kết quả hiện tại vẫn giữ cơ sở `estimate` và các giới hạn ở trên. Nhóm gửi link và trình bày theo thông báo của Lab Coach; việc hoàn thiện repo không có nghĩa đã gửi bài. [Hồ sơ nộp](submission.json)
