# Phách · Gộp ảnh và thống kê độ phủ

## Định nghĩa làm việc

Một cảnh là một đoạn tuyến quan sát liên tục có vị trí, hướng nhìn và bố cục môi trường ổn định. Nhãn cảnh đã xác minh cần có mã liên kết với metadata hoặc bằng chứng kiểm tra. Mã chuyến trong manifest giúp giới hạn phạm vi so sánh. Cả 12 ảnh hiện chưa có mã cảnh xác minh, thể hiện bằng 12 dòng `scene_id=unknown` trong bảng quan sát.

Với ảnh chưa có mã cảnh, một cụm **ước lượng** chỉ chứa ảnh cùng chuyến và thỏa cả ba điều kiện ở mọi cặp trong cụm:

- Khoảng cách Hamming của pHash 64 bit không quá **5**.
- Chênh lệch timestamp camera không quá **0,5 giây**.
- Chênh lệch quãng đường tích lũy từ vị trí OXTS không quá **2 m**.

Giới hạn thời gian và quãng đường theo cấu hình hiện có của nhóm. Ngưỡng Hamming 5 lấy từ lần thử trên nhánh `test`. Ảnh được duyệt theo **sample ID tăng dần** và vào cụm đầu tiên phù hợp với mọi thành viên. Mã cụm có dạng `estimate:<sample_id đầu tiên>`. Với cảnh có mã xác minh, đầu ra giữ mã dưới dạng `verified:<scene_id>` và ưu tiên quy tắc này. `scene_01`, `scene_02`, `scene_03` trong ghi chú của Vũ vẫn là đề xuất.

SHA-256 kiểm byte gốc và dùng làm đối chứng trùng tệp. Timestamps của camera và OXTS được đọc từ hai luồng riêng. Quãng đường tích lũy là tổng khoảng cách mặt đất giữa các vị trí GPS OXTS, được nội suy theo timestamp camera. Kho lưu trữ có 3 dòng thời gian OXTS lặp lại với vị trí trùng nhau, nên mã sắp xếp theo thời gian và chỉ dùng mỗi timestamp một lần. Khung 00 đến trước mốc OXTS đầu khoảng 0,069 giây. Mã ngoại suy tuyến tính từ hai mốc đầu, trong giới hạn 0,1 giây đã cấu hình. Cột `oxts_basis` cho biết trường hợp này.

## Độ phủ

| Ô điều kiện | Quota | Ảnh | Cảnh xác minh | Cụm ước lượng | Thiếu sau gộp |
|---|---:|---:|---:|---:|---:|
| ngay_nang | 2 | 12 | 0 | 8 | 0 ước lượng |
| ngay_ram | 2 | 0 | 0 | 0 | 2 |
| ngay_mua | 2 | 0 | 0 | 0 | 2 |
| ngay_suong | 1 | 0 | 0 | 0 | 1 |
| dem_nang | 2 | 0 | 0 | 0 | 2 |
| dem_ram | 2 | 0 | 0 | 0 | 2 |
| dem_mua | 2 | 0 | 0 | 0 | 2 |
| dem_suong | 1 | 0 | 0 | 0 | 1 |

Cả **12/12 ảnh** có SHA-256 khác nhau. Đếm theo cụm giảm từ 12 xuống 8 ở `ngay_nang`. Cả hai cách đều báo đủ quota 2 theo đơn vị đếm của mình, nên lần chạy này chưa phát hiện thêm ô thiếu sau gộp. Bảy ô trống thiếu **12 lượt cảnh theo ô**. Có 0 ảnh chưa biết điều kiện, 0 ảnh ngoài quota và 12 ảnh chưa có mã cảnh xác minh. Giữ 12 dòng quan sát của Vũ để dữ liệu gốc có thể kiểm tra lại. [Bảng độ phủ](../outputs/coverage.csv) · [Mã cụm và SHA-256](../outputs/groups.csv)

## Kiểm chứng và phân tích bất đồng

Thuật toán gộp **5/66 cặp**. Đối chiếu **7/66 cặp** có nhãn độc lập từ Vũ cho thấy 3 cặp tách khớp và 4 cặp bị tách dù Vũ đánh dấu gần trùng. Cả 5 cặp thuật toán gộp đang chờ nhãn độc lập của Vũ, nên chưa có mẫu để đánh giá gộp sai. 59 cặp chưa có nhãn Vũ. [Nhãn gốc của Vũ](../evidence/pair_review_vu.csv) · [Bảng đối chiếu](../evidence/pairs.csv) · [Thống kê](../outputs/review_summary.json)

- **00/01 và 24/25** đều cách 6 bit và dịch chuyển dưới 1 m. Hai cặp đứng sát ngưỡng Hamming, Vũ đánh dấu gần trùng.
- **00/03** cách 10 bit và dịch chuyển khoảng 2,232 m. Cặp vượt cả ngưỡng Hamming và quãng đường.
- **12/13** cách 10 bit dù chỉ cách khoảng 0,103 giây và 0,806 m. Cặp này cho thấy tiêu chí độ giống ảnh ảnh hưởng tới kết quả ngay cả khi camera di chuyển ít.
- **01/02, 01/03, 02/03, 13/14, 25/26** là 5 cặp gộp cần ưu tiên kiểm tiếp. Quy tắc kiểm mọi cặp giúp tránh trường hợp hai ảnh vào cùng cụm chỉ qua một ảnh trung gian.

Bất đồng về gần trùng là tín hiệu cần xem lại cặp ảnh. Để kết luận sai cảnh cần thêm bằng chứng về vị trí và nội dung đoạn tuyến. [Khoảng cách và quyết định từng cặp](../outputs/pair_metrics.csv) · [Ghi chú kiểm độc lập](../evidence/classification_verification_notes.md)
