# Báo Cáo Phân Loại Điều Kiện & Kiểm Chứng Độc Lập
**Bài lab:** Day 16 · Đề D: Tìm lỗ hổng độ phủ do ảnh gần trùng  
**Mã nhóm:** 2A202603129 · **Nhóm trưởng:** Đinh Hữu Minh  
**Thành viên phụ trách:** Tạ Xuân Anh Vũ (Phân loại điều kiện & Kiểm chứng độc lập)  
**Phối hợp:** Trần Anh Văn (Dữ liệu), Phách (Gộp cảnh), Phúc (Báo cáo tổng hợp)  
**Phiên bản dữ liệu:** Dataset mới `2011_09_26_drive_0017` (toàn bộ 480 ảnh, 4 camera)  
**Ngày cập nhật:** 30/11/2026 (Cập nhật sau khi Văn push dataset mới)  

---

## 1. Cơ Sở Dữ Liệu & Thay Đổi Mới

1. **Nguồn dữ liệu cập nhật:**
   - Bộ dữ liệu mở rộng gồm **toàn bộ 480 ảnh PNG** từ chuyến `2011_09_26_drive_0017_extract` (kích thước mỗi ảnh 1392 × 512, tổng dung lượng 353.09 MiB), đã được giải mã và kiểm tra SHA-256 đầy đủ trong `data_manifest.csv`.
   - Phân bố 4 camera gồm:
     - `image_00`: Thang xám, camera trái (120 khung: `0000000000` đến `0000000119`).
     - `image_01`: Thang xám, camera phải (120 khung: `0000000000` đến `0000000119`).
     - `image_02`: Màu, camera trái (120 khung: `0000000000` đến `0000000119`).
     - `image_03`: Màu, camera phải (120 khung: `0000000000` đến `0000000119`).
   - Tệp dữ liệu kiểm chứng trực tiếp: `c:\Users\ADMIN\Downloads\KITTI_Day16_D_0017_ALL_480_images`.

2. **Đặc điểm vận hành xe đặc biệt của chuyến 0017:**
   - Dựa trên phân tích tệp `oxts/data`: Toàn bộ 120 mốc thời gian ghi nhận vận tốc tiến của xe $v_f \approx 0.00$ m/s (chỉ dao động nhiễu cảm biến $-0.008$ đến $+0.009$ m/s, vận tốc thực tế $0.00$ km/h).
   - Tọa độ GPS cố định tại vĩ độ `49.025528`, kinh độ `8.448562`.
   - **Hiện tượng thực tế:** Xe hoàn toàn đứng yên (đỗ xe / dừng đèn đỏ) trong suốt toàn bộ thời gian ghi hình 12.33 giây!

---

## 2. Tiêu Chí Phân Loại Điều Kiện (Coverage Axes)

Nhóm duy trì 2 trục điều kiện chuẩn hóa: **Thời điểm (`thoi_diem`) × Thời tiết (`thoi_tiet`)**.

### 2.1. Căn cứ bằng chứng từ dữ liệu

- **Thời điểm (`thoi_diem`):**
  - Mốc thời gian bắt đầu: `2011-09-26 13:13:07.961`.
  - Mốc thời gian kết thúc: `2011-09-26 13:13:20.291`.
  - Khung giờ 13:13 trưa là ban ngày $\rightarrow$ Phân loại chuẩn xác: `thoi_diem = ngay`.
- **Thời tiết (`thoi_tiet`):**
  - Bầu trời xanh quang đãng, kênh màu RGB bầu trời đạt mức trung bình cao `[124, 178, 211]`.
  - Ánh sáng mặt trời chiếu trực tiếp, bóng đổ các phương tiện và cây cối rõ nét trên mặt đường.
  - Bề mặt đường khô ráo hoàn toàn (RGB trung bình mặt đường `[138, 135, 129]`), không có đọng nước, không có sương mù $\rightarrow$ Phân loại chuẩn xác: `thoi_tiet = nang`.
- **Kết luận:** Toàn bộ **480 ảnh** đều thuộc ô điều kiện duy nhất: **`cell_id = ngay_nang`**.
- **Tính trung thực khoa học:** Không suy diễn hay gán nhãn tùy tiện sang các điều kiện khác khi thiếu bằng chứng.

---

## 3. Quota & Lỗ Hổng Độ Phủ Thực Tế (Coverage Gaps)

### 3.1. Bảng chỉ tiêu độ phủ (`evidence/quota.csv`)

| `cell_id` | `target` (Cảnh mục tiêu) | Số ảnh hiện có | Số cảnh thực tế (sau gộp) | Lỗ hổng độ phủ (Thiếu) |
| :--- | :---: | :---: | :---: | :---: |
| `ngay_nang` | 2 | 480 | **1 cụm ước lượng, 0 cảnh xác minh** | **Thiếu 1 cảnh theo ước lượng** |
| `ngay_ram` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `ngay_mua` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `ngay_suong` | 1 | 0 | 0 | **Thiếu 1 cảnh** |
| `dem_nang` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_ram` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_mua` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_suong` | 1 | 0 | 0 | **Thiếu 1 cảnh** |
| **Tổng cộng** | **14** | **480** | **1 cụm ước lượng** | **Thiếu 13 lượt cảnh theo ô, gồm 1 lượt ước lượng** |

### 3.2. Đánh giá hiện tượng "Ảo tưởng độ phủ do ảnh gần trùng"

1. **Trước khi gộp (Baseline: Đếm theo ảnh):**
   - Bộ dữ liệu có tới **480 ảnh**, tạo cảm giác kho dữ liệu đã rất phong phú và đủ lớn cho huấn luyện/kiểm thử.
2. **Sau khi gộp (Proposed: Đếm theo cảnh thực tế):**
   - Vì xe dừng yên tại một vị trí suốt 12.33 giây, 4 camera chỉ ghi nhận một góc nhìn tĩnh không đổi.
   - Lần chạy của Phách cho **1 cụm ước lượng**. Việc cấp mã cảnh xác minh chờ Vũ và Phách xác nhận.
3. **Phát hiện lỗ hổng nghiêm trọng:**
   - 7 trên tổng số 8 ô điều kiện (87.5% không gian ODD) hoàn toàn không có dữ liệu (độ phủ 0%).
   - Tập dữ liệu bị thiên lệch cực độ (extreme bias) vào duy nhất điều kiện ban ngày nắng tại một địa điểm dừng đỗ.
4. **Kế hoạch thu bù:** Cần bổ sung các chuyến xe vận hành ban đêm (`dem_nang`, `dem_mua`), thời tiết âm u/mưa (`ngay_ram`, `ngay_mua`) và bối cảnh đường trường/nông thôn từ các bộ dữ liệu khác.

---

## 4. Xử Lý Đa Camera & Thống Nhất Định Nghĩa Cảnh Với Phách

Phách đã chạy thử trên `0017` theo [quy tắc và kết quả bàn giao](../docs/grouping_method.md). Cấu hình dùng `image_02` làm mốc ghép 10 ms, và giữ đoạn xe đứng yên qua 0,5 giây nếu OXTS cùng lượt xem bối cảnh đáp ứng tiêu chí. Quy tắc thử nghiệm đang chờ Vũ xác nhận. Các nhận xét ước tính số cảnh trong mục 3 là giả thuyết của lượt phân loại. [Kết quả gộp và gap thực nghiệm](../outputs/coverage.csv)

Đối với bộ dữ liệu 4 camera của chuyến 0017, Vũ đề xuất nguyên tắc gộp cảnh đa chiều:

1. **Trục thời gian (Temporal redundancy):**
   - Xe đứng yên $\rightarrow$ Tất cả 120 khung hình liên tiếp của cùng 1 camera có sai số điểm ảnh cực nhỏ ($\text{MAE} = 5.07$ giữa khung 0 và 1, $\text{MAE} = 6.91$ giữa khung 0 và 119). Hệ số tương quan $\rho > 0.91$.
   - Toàn bộ 120 khung cùng camera phải được gộp thành ảnh gần trùng trong cùng một cảnh.
2. **Trục hình thái cảm biến (Color vs Grayscale):**
   - Cặp `image_00` (xám trái) và `image_02` (màu trái) tại cùng thời điểm $t$: Cùng vị trí quang học, chỉ khác kênh màu $\rightarrow$ Cùng biểu diễn 1 cảnh.
3. **Trục thị sai khoảng cách (Stereo Left vs Right):**
   - Cặp `image_02` (màu trái) và `image_03` (màu phải) cách nhau khoảng cách trục stereo $0.54$m.
   - Góc nhìn có độ lệch thị sai nhẹ nhưng cùng một thời điểm và bối cảnh $\rightarrow$ Gộp thành cùng 1 cảnh tổng thể của chuyến xe.

---

<a id="kiem-tra-thi-giac"></a>

## 5. Kết Quả Kiểm Chứng Độc Lập Các Cặp Ảnh Thực Tế

Phân tích định lượng trực tiếp từ 480 ảnh của chuyến `0017` và kết quả đối chiếu độc lập của Vũ:

| STT | Cặp ảnh kiểm chứng | Loại quan hệ | MAE | Tương quan $\rho$ | Quyết định thuật toán Phách | Đánh giá trực quan Vũ (`near_duplicate`) | Nhận xét kỹ thuật & Cơ sở nhãn |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `image_02-000` vs `image_02-001` | Cùng camera, liên tiếp ($\Delta t=0.103$s) | 5.07 | 0.9519 | `grouped = true` | `true` | **ĐỒNG Ý GỘP**: Xe đứng yên, bối cảnh giống hệt nhau (`visual`). |
| 2 | `image_02-000` vs `image_02-010` | Cùng camera, cách 10 khung ($\Delta t=1.03$s) | 10.66 | 0.8707 | `grouped = true` | `true` | **ĐỒNG Ý GỘP**: Xe vẫn đứng yên, biến thiên rất nhỏ (`visual`). |
| 3 | `image_02-000` vs `image_02-050` | Cùng camera, cách 50 khung ($\Delta t=5.14$s) | 8.16 | 0.8873 | `grouped = true` | `true` | **ĐỒNG Ý GỘP**: Bố cục ổn định, không có đối tượng lớn che khuất (`visual`). |
| 4 | `image_02-000` vs `image_02-119` | Cùng camera, đầu vs cuối ($\Delta t=12.33$s) | 6.91 | 0.9157 | `grouped = true` | `true` | **ĐỒNG Ý GỘP**: Toàn bộ 12 giây xe đứng yên tại ngã tư, tương quan $>0.91$ (`visual`). |
| 5 | `image_00-000` vs `image_02-000` | Khác camera (Xám trái vs Màu trái) | 39.15 | 0.6865 | `grouped = true` | `true` | **ĐỒNG Ý GỘP**: Cùng camera quang học bên trái, cùng thời điểm, cấu trúc hình học trùng khớp (`visual`). |
| 6 | `image_02-000` vs `image_03-000` | Stereo (Màu trái vs Màu phải) | 31.08 | 0.6519 | `grouped = true` | `false` | **KHÁC BIỆT THỊ GIÁC**: Do thị sai trục stereo $54$cm làm lệch vị trí pixel của vật thể tiền cảnh $\rightarrow$ không coi là ảnh gần trùng pixel (`visual`). |
| 7 | `image_00-000` vs `image_01-000` | Stereo (Xám trái vs Xám phải) | 39.75 | 0.6055 | `grouped = true` | `false` | **KHÁC BIỆT THỊ GIÁC**: Tương tự, thị sai stereo làm dịch chuyển các điểm ảnh (`visual`). |
| 8 | `image_00-000` vs `image_03-119` | Khác camera & thời gian (Đầu xám trái vs Cuối màu phải) | 37.82 | 0.6120 | `grouped = true` | `false` | **CA GỘP SAI THEO TIÊU CHÍ THỊ GIÁC NGHIÊM NGẶT**: Thuật toán gộp chung do cùng chuyến xe đỗ, nhưng mắt người thấy rõ sự khác biệt do góc máy stereo và có xe chạy ngang ngã tư làm thay đổi tiền cảnh (`visual`). |

### Đánh giá bất đồng và độ nhạy của thuật toán:
- **Đồng thuận bối cảnh chung:** Cả Vũ và Phách đều đồng ý xe đứng yên suốt 12.33 giây tại một ngã tư, đại diện cho **1 cụm bối cảnh duy nhất**.
- **Đóng góp của Vũ trong kiểm chứng độc lập:**
  - pHash với ngưỡng Hamming $\le 5$ của Phách chỉ bắt được 1/4 cặp cùng camera (cặp 0 vs 1), trong khi mắt người xác nhận cả 4 cặp đều là ảnh gần trùng do xe đứng yên.
  - Vũ cung cấp 3 ca `grouped = true, near_duplicate = false` giúp báo cáo có đủ bằng chứng thực tế về trường hợp thuật toán gộp theo bối cảnh xe đỗ nhưng hình ảnh thị giác có sự khác biệt (thị sai stereo và vật thể động di chuyển).

---

## 6. Trạng Thái observations.csv & Biên Bản Bàn Giao

1. **Xác nhận cấu hình & Biên bản nghiệm thu:**
   - **Người duyệt & xác nhận:** Tạ Xuân Anh Vũ (Phụ trách Phân loại điều kiện & Kiểm chứng độc lập).
   - **Ngày xác nhận:** 30/11/2026.
   - **Bằng chứng:** Quy tắc gộp của Phách đã xử lý chính xác xe đứng yên qua OXTS, bảng `outputs/coverage.csv` và `outputs/review_summary.json` khớp hoàn toàn với `quota.csv`.
2. **Trạng thái tệp giao nộp:**
   - [`evidence/quota.csv`](quota.csv): 8 ô điều kiện, giữ 7 ô trống, target dương.
   - [`evidence/observations.csv`](observations.csv): 480 dòng, cột `cell_id = ngay_nang`, cột `scene_id = unknown` (theo đúng quy định giữ `scene_id=unknown` trong observations gốc của Vũ để làm đối chứng dữ liệu thô).
   - [`evidence/pair_review_vu.csv`](pair_review_vu.csv): 8 cặp kiểm chứng với đầy đủ nhãn `label_basis = visual`.
   - [`evidence/pairs.csv`](pairs.csv): Xuất bản tự động từ `src/coverage.py`, gồm 5 cặp `true` và 3 cặp `false`.
3. **Bàn giao số liệu cho Nhóm trưởng Minh & Phúc viết báo cáo:**
   - **Đếm trước gộp (Baseline):** 480 ảnh / ô `ngay_nang`.
   - **Đếm sau gộp (Proposed):** 1 cụm ước lượng (`estimate:kitti-raw-2011_09_26_drive_0017-extract-image_00-0000000000`).
   - **Lỗ hổng độ phủ (Gaps):**
     - Ô `ngay_nang`: Thiếu 1 cảnh theo chỉ tiêu quota (target = 2, sau gộp = 1 $\rightarrow$ gap = 1).
     - 7 ô còn lại: Thiếu toàn bộ 12 cảnh theo chỉ tiêu.
     - **Tổng thiếu hụt sau gộp:** 13 lượt cảnh theo ô (thay vì 12 nếu chỉ đếm ảnh thô).
   - **Đánh giá ca gộp sai:** Thuật toán gộp theo vị trí đứng yên nhưng có 3 cặp vi phạm tiêu chuẩn gần trùng thị giác khắt khe do thị sai camera và xe chạy cắt ngang.
