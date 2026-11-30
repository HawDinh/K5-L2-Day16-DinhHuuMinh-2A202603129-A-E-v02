# Báo Cáo Phân Loại Điều Kiện & Kiểm Chứng Độc Lập
**Bài lab:** Day 16 · Đề D: Tìm lỗ hổng độ phủ do ảnh gần trùng  
**Mã nhóm:** 2A202603129 · **Nhóm trưởng:** Đinh Hữu Minh  
**Thành viên phụ trách:** Tạ Xuân Anh Vũ (Phân loại điều kiện & Kiểm chứng độc lập)  
**Phối hợp:** Trần Anh Văn (Dữ liệu), Phách (Gộp cảnh), Phúc (Báo cáo tổng hợp)  
**Ngày cập nhật:** 30/11/2026  

---

## 1. Cơ Sở Dữ Liệu & Nguyên Tắc Làm Việc

1. **Nguồn dữ liệu:**
   - Tập 12 ảnh PNG trích xuất từ KITTI Raw chuyến `2011_09_26_drive_0048_extract` (camera màu bên trái `image_02`), dung lượng 10.8 MiB, SHA-256 đã xác minh trong `data_manifest.csv`.
   - Ba cụm khung ảnh ứng viên gồm: Cụm 1 (khung `0000000000`–`0000000003`), Cụm 2 (`0000000012`–`0000000015`), Cụm 3 (`0000000024`–`0000000027`).
   - Tệp dữ liệu kiểm chứng trực tiếp: `c:\Users\ADMIN\Downloads\KITTI_Day16_D_12_images` và `c:\Users\ADMIN\Downloads\2011_09_26_drive_0048_extract`.

2. **Chỉ đạo trọng tâm của Nhóm trưởng:**
   - *Vũ và Phách đọc DATA_SOURCE.md, thống nhất định nghĩa cảnh rồi làm song song phần phân loại điều kiện và kiểm ảnh gần trùng.*
   - ***Chưa mặc định ba cụm ảnh là ba cảnh.*** Phải dựa trên bằng chứng dữ liệu thực tế và tiêu chuẩn định lượng.
   - *Không tự sửa mã ảnh hoặc mã cảnh dùng chung; không tạo số liệu giả.*

---

## 2. Tiêu Chí Phân Loại Điều Kiện (Coverage Axes & Criteria)

Nhóm thống nhất sử dụng 2 trục điều kiện chuẩn hóa: **Thời điểm (`thoi_diem`) × Thời tiết (`thoi_tiet`)**.

### 2.1. Quy chuẩn phân loại từng trục

* **Trục 1: Thời điểm (`thoi_diem`)**
  - `ngay` (Ban ngày): Căn cứ timestamp của camera và cảm biến OXTS nằm trong khung giờ 06:00:00 – 18:00:00 UTC/giờ địa phương, ánh sáng tự nhiên đầy đủ.
  - `dem` (Ban đêm): Căn cứ timestamp nằm trong khung giờ 18:00:00 – 06:00:00 hôm sau, điều kiện chiếu sáng phụ thuộc đèn đường hoặc đèn pha xe.
  - `unknown`: Khi thiếu tệp timestamp hoặc mốc thời gian không thể giải mã.

* **Trục 2: Thời tiết (`thoi_tiet`)**
  - `nang` (Nắng / Khô ráo / Quang mây): Bầu trời sáng, có bóng đổ sắc nét trên mặt đường, bề mặt lòng đường khô ráo, không có vệt giọt nước trên kính/ống kính, tầm nhìn xa rõ nét.
  - `ram` (Âm u / Nhiều mây): Bầu trời nhiều mây, ánh sáng khuếch tán không tạo bóng sắc, mặt đường khô, không mưa.
  - `mua` (Mưa / Ướt): Bề mặt đường có nước phản xạ bóng nước, hoặc quan sát thấy gạt mưa hoạt động/hạt mưa bám trên kính.
  - `suong` (Sương mù): Tầm nhìn xa bị hạn chế nghiêm trọng do tán xạ hơi sương, tương phản ảnh giảm mạnh.
  - `unknown`: Khi không đủ thông tin hoặc chất lượng ảnh bị hỏng không thể kết luận.

### 2.2. Kết quả phân loại 12 ảnh thực tế

Dựa trên dữ liệu kiểm tra từ `image_02/timestamps.txt` và dữ liệu ảnh trực tiếp:
- **Timestamp:** Tất cả 12 khung ảnh được chụp từ `2011-09-26 14:14:10.395` đến `2011-09-26 14:14:13.186`. Khung giờ 14:14 là ban ngày $\rightarrow$ `thoi_diem = ngay`.
- **Thị giác & Môi trường:** Bầu trời quang đãng, bóng nắng xe và cây cối in rõ nét trên mặt đường, mặt đường khô ráo hoàn toàn, không có nước mưa, không có sương mù $\rightarrow$ `thoi_tiet = nang`.
- **Kết luận ô điều kiện:** Toàn bộ 12 ảnh thuộc ô `cell_id = ngay_nang`.
- **Nguyên tắc không đoán mò:** Vì chuyến `0048` diễn ra liên tục trong ~2.8 giây buổi chiều nắng, không có bất kỳ ảnh nào được gán nhãn tùy tiện sang các điều kiện khác (như `dem_mua`, `ngay_ram`).

---

## 3. Thiết Lập Quota & Phân Tích Lỗ Hổng Độ Phủ

### 3.1. Bảng chỉ tiêu độ phủ (`evidence/quota.csv`)

Thiết lập không gian 8 ô điều kiện hoạt động tiêu chuẩn (Operational Design Domain - ODD):

| `cell_id` | `target` (Cảnh mục tiêu) | Số ảnh hiện có | Số cảnh hiện có (sau gộp) | Lỗ hổng độ phủ (Thiếu) |
| :--- | :---: | :---: | :---: | :---: |
| `ngay_nang` | 2 | 12 | 1 đến 3 (chờ Phách chốt) | **Đạt chỉ tiêu** (dư ảnh lặp) |
| `ngay_ram` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `ngay_mua` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `ngay_suong` | 1 | 0 | 0 | **Thiếu 1 cảnh** |
| `dem_nang` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_ram` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_mua` | 2 | 0 | 0 | **Thiếu 2 cảnh** |
| `dem_suong` | 1 | 0 | 0 | **Thiếu 1 cảnh** |
| **Tổng cộng** | **14** | **12** | **1 ~ 3** | **Thiếu 11 ~ 13 cảnh** |

### 3.2. Đánh giá lỗ hổng độ phủ (Coverage Gaps)

1. **Ảo tưởng độ phủ trước khi gộp ảnh:** Nếu chỉ đếm theo số lượng ảnh (`baseline: 12 ảnh`), người phát triển có thể lầm tưởng rằng dữ liệu đã khá dồi dào.
2. **Thực tế lỗ hổng sau khi gộp cảnh:** 
   - 12 ảnh này chỉ tập trung vào duy nhất **1 ô điều kiện** (`ngay_nang`).
   - Trong ô `ngay_nang`, 12 ảnh chỉ thuộc về 1 chuyến đi kéo dài 2.79 giây, biểu diễn tối đa từ 1 đến 3 cảnh phụ.
   - Toàn bộ 7 ô điều kiện còn lại (ban đêm, trời mưa, sương mù, trời âm u) có độ phủ bằng **0%**.
3. **Kế hoạch thu bù (Collection Plan):**
   - Đề xuất bổ sung dữ liệu từ các chuyến thu khác của KITTI Raw hoặc bộ dữ liệu ngoài có giấy phép phù hợp cho các ô còn thiếu (ví dụ các tập ban đêm / thời tiết xấu của nuScenes hoặc KAIST Day/Night).

---

## 4. Thống Nhất Định Nghĩa Cảnh & Tiêu Chuẩn Gộp Với Phách

Để thực hiện đúng yêu cầu của nhóm trưởng: *"Chưa mặc định ba cụm ảnh là ba cảnh"*, Vũ đề xuất khung tiêu chuẩn định lượng 3 tầng để Phách áp dụng gộp cảnh:

| Tiêu chí | Ngưỡng xác định Ảnh gần trùng (Cùng Cảnh) | Ngưỡng xác định Cảnh mới / Khác Cảnh |
| :--- | :--- | :--- |
| **1. Khoảng cách thời gian ($\Delta t$)** | $\Delta t \le 0.50$ giây | $\Delta t > 0.50$ giây |
| **2. Độ dịch chuyển vị trí ($\Delta s$)** | $\Delta s \le 2.0$ mét (tính từ vận tốc $v_f \approx 7.25$ m/s) | $\Delta s > 5.0$ mét |
| **3. Độ tương quan ảnh ($\rho$ / MAE)** | Tương quan $\rho \ge 0.80$, $\text{MAE} \le 30.0$ | Tương quan $\rho < 0.70$, $\text{MAE} > 40.0$ |

---

## 5. Kết Quả Kiểm Độc Lập Các Cặp Ảnh Thực Tế

Vũ đã trực tiếp chạy kiểm chứng định lượng trên 12 ảnh thực tế từ `image_02/data`:

| STT | Cặp ảnh kiểm chứng | $\Delta t$ (s) | $\Delta s$ (m) | MAE | Tương quan $\rho$ | Đánh giá độc lập | Lý do kỹ thuật |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | **(00, 01)** *(Cụm 1 kế tiếp)* | 0.103s | ~0.75m | 21.24 | 0.8779 | **ĐỒNG Ý GỘP** | Xe di chuyển rất ngắn (<1m), góc nhìn và các phương tiện trước mặt hầu như giữ nguyên. Cặp ảnh gần trùng rõ rệt (`grouped=true, near_duplicate=true`). |
| 2 | **(00, 03)** *(Đầu - cuối Cụm 1)* | 0.310s | ~2.25m | 30.02 | 0.8021 | **ĐỒNG Ý GỘP** | Xe tiến 2.25m, tương quan vẫn $\ge 0.80$, cùng một không gian quan sát cục bộ. |
| 3 | **(12, 13)** *(Cụm 2 kế tiếp)* | 0.103s | ~0.75m | 23.66 | 0.8366 | **ĐỒNG Ý GỘP** | Cùng cụm 2, ảnh gần trùng hợp lệ. |
| 4 | **(24, 25)** *(Cụm 3 kế tiếp)* | 0.104s | ~0.75m | 20.14 | 0.8822 | **ĐỒNG Ý GỘP** | Cùng cụm 3, ảnh gần trùng hợp lệ. |
| 5 | **(03, 12)** *(Giữa Cụm 1 & Cụm 2)* | 0.931s | ~6.75m | 41.18 | 0.6824 | **KHÔNG ĐỒNG Ý GỘP** *(Cảnh báo gộp sai)* | Khoảng cách 9 khung hình, xe tiến xa gần 7m. MAE vọt lên $41.18$, tương quan sụt giảm còn $0.68$. Các xe bên cạnh và lề đường thay đổi góc nhìn đáng kể. **Nếu Phách gộp cặp này thì là ca gộp sai** (`grouped=true, near_duplicate=false`). |
| 6 | **(15, 24)** *(Giữa Cụm 2 & Cụm 3)* | 0.931s | ~6.75m | 46.80 | 0.5658 | **KHÔNG ĐỒNG Ý GỘP** *(Cảnh báo gộp sai)* | Tương tự, độ dịch chuyển $>6.7$m, tương quan chỉ $0.57$. Đây là cảnh/vị trí quan sát tách biệt. |
| 7 | **(00, 27)** *(Đầu đến cuối 12 ảnh)* | 2.792s | ~20.2m | 50.79 | 0.5471 | **KHÔNG ĐỒNG Ý GỘP** | Toàn bộ hành trình dịch chuyển hơn 20m. Nếu coi cả 12 ảnh là 1 cảnh duy nhất chỉ vì cùng chuyến `0048` sẽ là gộp quá mức (over-grouping), làm mất chi tiết độ phủ. |

---

## 6. Trạng Thái observations.csv & Kế Hoạch Chuyển Giao

### 6.1. Nguyên tắc điền hiện tại trong `evidence/observations.csv`
- Cột `sample_id`: 12 mã mẫu đồng bộ tuyệt đối với `data_manifest.csv`.
- Cột `cell_id`: Điền chính xác `ngay_nang` dựa trên bằng chứng dữ liệu.
- Cột `scene_id`: Hiện tại để **`unknown`** (tuân thủ nguyên tắc trung thực khoa học, không đoán mò khi Phách chưa bàn giao mã cảnh chính thức).

### 6.2. Kế hoạch hành động tiếp theo
1. **Gửi tiêu chí này cho Phách:** Phách xem xét ngưỡng $\Delta s \le 2$m, $\Delta t \le 0.5$s để quyết định số cảnh thực tế (khuyến nghị phân thành 3 cảnh cục bộ: `scene_01` cho khung 0–3, `scene_02` cho khung 12–15, `scene_03` cho khung 24–27).
2. **Cập nhật tự động ngay khi Phách chốt:** Khi Phách xuất bản `evidence/pairs.csv`, Vũ sẽ chỉ cần chạy script 1 dòng để thay thế `unknown` bằng mã cảnh tương ứng.
3. **Bàn giao cho Phúc & Minh:** Chuyển bảng chỉ tiêu và kết quả đối chứng để Phúc viết báo cáo và Minh tích hợp vào `submission.json`.
