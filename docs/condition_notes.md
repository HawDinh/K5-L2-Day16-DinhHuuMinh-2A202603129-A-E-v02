# Điều kiện và quota thử nghiệm

Trục `loai_tuyen` dùng ba nhóm của danh mục KITTI Raw. **City** là tuyến đô thị, **Residential** là tuyến dân cư và **Road** là nhóm đường ngoài hai loại trên theo phân loại của nguồn. Với dữ liệu bổ sung, lấy loại từ danh mục chuyến hoặc tiêu chí hiện trường đã đối chiếu. [Danh mục KITTI Raw](https://www.cvlibs.net/datasets/kitti/raw_data.php)

Trục `thoi_diem` dùng `day` khi có bằng chứng ánh sáng ban ngày hoặc metadata xác nhận và `night` khi có bằng chứng trời tối hoặc metadata xác nhận. Khi không đủ căn cứ cho một trong hai trục, ghi `cell_id=unknown`.

Chuyến 0048 thuộc City theo ghi nhận trong [DATA_SOURCE.md](../DATA_SOURCE.md). Cả 12 ảnh có trời sáng và bóng nắng trực tiếp nên vào `city_day`. Tất cả `scene_id` trong bảng quan sát gốc là `unknown`. Mã chuyến chỉ giới hạn phạm vi so pHash. Sau khi chạy, mã cụm và nguồn gán nhóm được lưu trong [grouped_observations.csv](../outputs/grouped_observations.csv).

Quota thí điểm là 8 cảnh cho mỗi loại ban ngày và 4 cảnh ban đêm. Mức này dùng để đo độ phủ trên lô hiện có, dành ưu tiên thu ở các ô ban ngày khi KITTI Raw hiện chỉ cung cấp bằng chứng ban ngày. Cần nhóm duyệt chỉ tiêu trước khi dùng cho một đợt thu chính thức. [Quota CSV](../evidence/quota.csv)
