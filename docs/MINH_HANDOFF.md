# Bàn giao tích hợp của Minh · 30/11/2026

Nhóm **2A202603129**, đề D. Phần này tích hợp các bảng của Văn/Vũ với code Phách; giữ nhãn và cấu hình thực nghiệm đã bàn giao. Không tự nâng cụm ước lượng thành cảnh xác minh.

Đã ghép báo cáo và demo của Phúc tại main `fc6fe14`, xử lý năm tệp sửa trùng và hoàn thiện notebook. Hồ sơ có trạng thái `completed` cho phần thực nghiệm/tài liệu. Gửi bài và trình bày trực tiếp là bước của nhóm theo thông báo Lab Coach.

## Dữ liệu và lần chạy trên máy Minh

- ZIP: `C:\VinUni\day16\KITTI_Day16_D_0017_ALL_480_images.zip`, nằm ngoài repo.
- SHA-256 ZIP đóng lại: `b169b029774e8c62dff200ba0d982fed9ee7ec5d4e14fa82c89144bb9dfd6d53`.
- Script của Phách đã đọc và kiểm **480/480 ảnh** theo checksum manifest, tính pHash và đối chiếu metadata camera/OXTS. Không cần giải nén để chạy notebook.
- Toàn bộ bảng kết quả và `evidence/pairs.csv` khớp bản bàn giao trên main `8acd847`. `outputs/run.json` được cập nhật đúng hash ZIP, Python và thư viện của máy Minh.
- Môi trường đã chạy: Python **3.13.5**, ImageHash **4.3.2**, Pillow **11.1.0**, numpy **2.1.3**, scipy **1.15.3**, PyWavelets **1.8.0**. `requirements.txt` ghim theo môi trường này. Cần Python 3.11 trở lên vì code dùng `hashlib.file_digest`.
- Bộ 12 ảnh chuyến 0048 và notebook cũ không dùng cho lần tích hợp này. Phần Minh cũ đã được lưu riêng trong Git stash; không áp lại toàn bộ lên main mới.

## Cách chạy notebook

1. Dùng môi trường Python có đủ thư viện trong `requirements.txt`; để mở notebook cần Jupyter hoặc trình mở notebook tương đương. Jupyter là công cụ mở notebook, không cần cho các lệnh CLI.
2. Mỗi thành viên tạo `local_config.json` tại thư mục gốc repo bằng trình soạn thảo, ví dụ:

```json
{
  "archive_path": "C:/VinUni/day16/KITTI_Day16_D_0017_ALL_480_images.zip"
}
```

3. Mở `notebooks/01_tich_hop_de_D.ipynb`, chọn đúng kernel và chạy tất cả ô từ trên xuống. Notebook tìm repo từ thư mục làm việc hiện tại hoặc thư mục cha. Nếu mở từ bên ngoài repo, chuyển thư mục làm việc vào repo trước.
4. Notebook gọi lần lượt grouping, coverage, tạo biểu đồ, kiểm bàn giao và kiểm thử. Mỗi lệnh thất bại sẽ dừng quy trình. Các output CSV/JSON là dữ liệu lần chạy thực tế, không lấy kết quả hard-code để thay thí nghiệm. Cuối notebook lưu số kiểm thử và checksum tệp vào `outputs/integration_verification.json`.

`local_config.json` chỉ chứa đường dẫn riêng và được Git bỏ qua. Notebook không nhúng PNG hoặc lưu ảnh minh họa vào output. Không cần đưa ZIP lên GitHub.

## Chạy bằng PowerShell

Từ thư mục gốc repo, sau khi đã cài thư viện vào môi trường riêng:

```powershell
python src/grouping.py --zip "C:\VinUni\day16\KITTI_Day16_D_0017_ALL_480_images.zip"
python src/coverage.py
python src/plot_coverage.py
python scripts/check_submission.py
python -m unittest discover -s tests -v
```

Kiểm trước nộp dùng `python scripts/check_submission.py`. Lệnh trả mã lỗi nếu dữ liệu/cấu hình mâu thuẫn hoặc còn phần đang chờ. Hiện báo cáo có đủ sáu mục và status là completed. Khi chạy notebook, biên bản tích hợp chỉ được ghi sau khi tất cả lệnh và kiểm thử thành công.

## Đọc kết quả đúng cách

| Nội dung | Kết quả tích hợp |
| --- | --- |
| Ảnh trong pool | 480 ảnh, checksum phân biệt |
| Nhóm thời điểm | 120, mỗi nhóm đủ bốn camera |
| Cảnh có nhãn xác minh | 0 |
| Cụm suy ra | 1, `scene_basis=estimate` |
| Ô có ảnh | `ngay_nang`, target 2, thiếu 1 theo ước lượng |
| Tổng thiếu theo tám ô | 13 lượt cảnh theo ô, dựa trên ước lượng |
| Cặp có kiểm bằng mắt | 8 trên 114.960 cặp có thể có |
| Nhãn gần trùng | 5 true, 3 false |
| Gộp nhưng không gần trùng thị giác | 3/8 cặp đã kiểm; không suy rộng thành tỷ lệ lỗi toàn kho |

`evidence/observations.csv` giữ scene_id gốc là unknown. `outputs/groups.csv` và `outputs/grouped_observations.csv` lưu kết quả suy ra. Số cảnh phải phân biệt verified/estimate/unassigned; không được tính tất cả unknown thành một cảnh.

Quyết định cùng bối cảnh khác với độ giống ảnh. Hai camera có thị sai và xe khác chạy ngang có thể tạo ảnh khác nhau trong cùng bối cảnh. Không gọi cụm ước lượng này là nhãn chuẩn hoặc dùng ba bất đồng để khẳng định có ba cảnh thật khác nhau.

## Các điểm đã thống nhất lại tài liệu

- Vũ đã có xác nhận ngày 30/11/2026 tại mục 6 của ghi chú kiểm chứng; cập nhật câu "chờ xác nhận" trong cấu hình và hướng dẫn gộp.
- Cả bốn cặp đa camera đã có nhãn `visual`; cập nhật đoạn cũ nói nhãn còn trống. Giữ nguyên nhãn nguồn và bằng chứng của Vũ.
- DATA_SOURCE đã chuyển sang bộ 0017; bổ sung hash gói đóng lại và trạng thái bàn giao hiện tại.
- Phần ghi chú Vũ có các đề xuất ở mục trước và kết luận cuối ở mục 6; dùng phần bàn giao cuối cùng khi tổng hợp, tránh trích trạng thái chờ cũ như tình trạng hiện tại.

## Kết quả duyệt tích hợp và bước gửi bài

**Phúc đã bàn giao:** README có đủ sáu mục báo cáo, bảng kết quả, giới hạn, kế hoạch thu bù, đóng góp và `docs/demo.md`. Báo cáo của Phúc được giữ làm bản chính khi giải quyết xung đột; Minh bổ sung notebook, môi trường và biên bản chạy lại.

**Đã làm rõ quota:** nhãn `dem_nang` là mã kế thừa cho trời quang ban đêm, thống nhất với nhãn “Đêm · Quang” trong code biểu đồ Phúc. README giải thích ý nghĩa và giữ nguyên ID để không làm sai liên kết. Không diễn giải thành ánh nắng vào ban đêm; ô này hiện không có ảnh. Báo cáo nêu rõ quy mô một chuyến đứng yên.

**Minh đã tích hợp:** cấu hình, báo cáo, môi trường thực tế, notebook, kiểm tra nhất quán và bộ kiểm thử. Notebook được chạy từ đầu; biểu đồ gap chỉ là thống kê, không chứa ảnh gốc. Manifest giữ `share_allowed=no` và ZIP/cấu hình máy riêng nằm ngoài Git. `completed` không thay đổi `scene_basis=estimate` hay khẳng định đã có nhãn chuẩn.

**Khi gửi bài:** dùng link repo hoặc notebook mà người chấm có quyền xem, theo kênh/hạn/ai gửi do Lab Coach thông báo. Chuẩn bị ZIP trên máy demo và tập nói theo `docs/demo.md`. Việc chạy lại notebook không được ghi thành đã trình bày trực tiếp trên lớp. Git stash giữ các bản dự phòng trước tích hợp; chưa tự push lên GitHub.
