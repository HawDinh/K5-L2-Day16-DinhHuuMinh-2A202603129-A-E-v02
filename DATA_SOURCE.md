# KITTI Raw · Day 16 đề D · Nhóm 2A202603129

Dùng **toàn bộ 480 ảnh PNG** trong tệp **2011_09_26_drive_0017_extract.zip** Văn cung cấp. Tổng kích thước ảnh gốc là **370.239.030 byte (353,09 MiB)**. Mỗi camera có đủ các khung 0000000000–0000000119, kích thước 1392 × 512. Toàn bộ ảnh đã được giải mã và tính SHA-256 ngày 2026-11-30.

| Camera | Loại ảnh | Số ảnh | MiB |
| --- | --- | ---: | ---: |
| image_00 | Thang xám, trái | 120 | 51,49 |
| image_01 | Thang xám, phải | 120 | 50,90 |
| image_02 | Màu, trái | 120 | 127,65 |
| image_03 | Màu, phải | 120 | 123,04 |
| Tổng | Bốn camera | 480 | 353,09 |

Mỗi camera có 120 timestamp tương ứng. Thời gian từ ảnh đầu đến ảnh cuối khoảng 12,33 giây. Phiên bản nguồn là **unsynced+unrectified (extract)**. Khi đối chiếu các luồng camera và OXTS, dùng timestamp riêng của từng luồng. [Tài liệu KITTI Raw](https://www.cvlibs.net/datasets/kitti/raw_data.php)

## Định danh và phạm vi

Manifest giữ đúng 16 cột và thứ tự của mẫu D. Mỗi dòng là một ảnh gốc. sample_id có dạng kitti-raw-2011_09_26_drive_0017-extract-image_XX-NNNNNNNNNN. source_item_id giữ nguyên đường dẫn trong ZIP. ID của 12 ảnh đã dùng ở bộ 0017 trước đó vẫn được giữ khi mở rộng lên 480 ảnh.

group_id là **2011_09_26_drive_0017**, lấy từ mã chuyến trong gói. Cả 480 ảnh cùng một chuyến. Số cảnh cần được xác minh bằng ảnh, timestamp và dữ liệu cảm biến. Các góc nhìn trái/phải và ảnh màu/thang xám có thể quan sát cùng một cảnh. Việc đếm độ phủ cần xử lý quan hệ này.

Loại bối cảnh chuyến là City theo [bảng phân loại chuyến trong báo cáo TU Wien](https://www.cg.tuwien.ac.at/research/publications/2025/kozonits_marcel-2025-baa/kozonits_marcel-2025-baa-.pdf). Residential và Road còn thiếu nếu vẫn là ô mục tiêu của bài. Điều kiện ánh sáng, thời tiết và scene_id cần được nhóm kiểm chứng trên bộ hiện tại.

<a id="quyen-su-dung"></a>

## Quyền sử dụng

KITTI công bố **CC BY-NC-SA 3.0**. Manifest ghi allowed cho mục đích lab phi thương mại và vai trò pool. Ghi công The KITTI Vision Benchmark Suite và Andreas Geiger, Philip Lenz, Christoph Stiller, Raquel Urtasun. Ngày kiểm quyền là 2026-11-30, người rà soát và xác nhận quyền là Minh. transformations=none vì giữ nguyên byte ảnh phát hành. share_allowed=no ghi quy định của nhóm về ảnh gốc trong bàn giao repo. ZIP và ảnh được cất ngoài GitHub. [Giấy phép KITTI](https://www.cvlibs.net/datasets/kitti/) · [Bài báo nguồn](https://www.cvlibs.net/publications/Geiger2013IJRR.pdf)

## Tải lại và kiểm tra

1. Đăng nhập KITTI và khai mục đích lab. Trong danh mục City, tìm chuyến 2011_09_26_drive_0017 và lấy **unsynced+unrectified data**. Lưu ZIP ngoài repo. [Trang City](https://www.cvlibs.net/datasets/kitti/raw_data.php?type=city) · [Chính sách tải](https://www.cvlibs.net/datasets/kitti/user_login.php)
2. ZIP gốc đã kiểm có SHA-256 **a2b16452cbf4254fce0d6947b0652eae45d946b835c8f83fe818d9b0e79a85ce**. Tên tệp là 2011_09_26_drive_0017_extract.zip.
3. Từ thư mục repo, chạy bằng Python 3. Đường dẫn đầu ra cần chưa tồn tại và nằm ngoài repo.

```bash
python3 extract_kitti_images.py \
  /duong/dan/2011_09_26_drive_0017_extract.zip \
  /duong/dan/ngoai/repo/kitti-0017-all-images
```

Lệnh đọc manifest đi cùng mã, kiểm tra danh sách đủ 480 ảnh và đối chiếu mọi checksum trước khi giải nén. Đầu ra giữ nguyên cấu trúc nguồn, kèm timestamp của bốn camera và metadata OXTS. Khi ZIP được đóng gói lại, checksum từng ảnh vẫn là căn cứ đối chiếu nội dung.

Gói bàn giao nội bộ gồm toàn bộ 480 PNG, metadata TXT, data_manifest.csv, DATA_SOURCE.md và extract_kitti_images.py. Gói gốc còn có dữ liệu cảm biến dạng khác, có thể lấy trực tiếp từ ZIP nguồn khi cần. Lệnh trên tập trung vào ảnh và metadata phục vụ đối chiếu.

## Tích hợp với phần của nhóm

Phạm vi hiện tại là 480 ảnh từ bốn camera của chuyến `0017`. Vũ đã phân loại điều kiện, kiểm tám cặp và ghi xác nhận quy tắc gộp. Phách xuất 120 nhóm thời điểm và một cụm cảnh ước lượng. Run hiện có 0 cảnh xác minh. [Báo cáo tổng hợp](README.md) · [Biên bản bàn giao](evidence/classification_verification_notes.md#ban-giao)

Minh đã chạy lại gói bàn giao `KITTI_Day16_D_0017_ALL_480_images.zip`, SHA-256 `b169b029774e8c62dff200ba0d982fed9ee7ec5d4e14fa82c89144bb9dfd6d53`. Hash ZIP khác gói nguồn vì được đóng lại; toàn bộ 480 PNG vẫn khớp checksum manifest. `outputs/run.json` ghi hash và môi trường chạy thực tế. [Notebook và hướng dẫn tích hợp](docs/MINH_HANDOFF.md).
