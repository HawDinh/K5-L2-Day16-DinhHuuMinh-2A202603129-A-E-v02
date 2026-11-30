# Kiểm trực quan cặp ảnh

Codex xem bảng 12 khung cùng kích thước, theo thứ tự khung và không hiển thị khoảng cách hay cụm. Nhãn cho 66 cặp dựa trên thành phần chính của ảnh, vị trí tương đối của các xe và thay đổi ở tiền cảnh. Các nhãn phản ánh mức gần trùng về mặt hình ảnh. Cả 12 khung vẫn có thể cùng thuộc một đoạn đường, nên cần thông tin thu để xác minh mã cảnh.

Mỗi mã hai chữ số dưới đây là phần cuối của tên khung camera `image_02`. Tệp gốc có thể tra bằng `source_item_id` trong manifest. Có thể tạo lại bảng ảnh trong thư mục tạm bằng lệnh ở [demo](demo.md). [Nhãn từng cặp](../evidence/pairs.csv)

<a id="bo-cuc-tuong-tu"></a>

## Bố cục tương tự

Các cặp trong 00–03, 13–15 hoặc 24–27 đều được đánh dấu gần trùng. Trong từng dải, cấu trúc đường, vật thể nổi bật và thứ tự xe ở tiền cảnh ổn định khi camera tiến tới. Cặp 01/02 có xe tải cam ở cùng vùng trái và được gộp ở khoảng cách 2. Cặp 00/01 chỉ thay đổi nhẹ vị trí các xe nhưng vượt ngưỡng ở khoảng cách 6.

Cặp 26/27 có khoảng cách 4. Khung 26 đã vào cụm của 25, còn 27 cách 25 tới 8 bit. Quy tắc kiểm mọi cặp ngăn 27 gia nhập cụm.

<a id="xe-cam-roi-khung"></a>

## Xe cam rời khung

Cặp 12/13, 12/14 và 12/15 được đánh dấu khác nhau rõ rệt. Ở khung 12, xe màu cam chiếm một mảng lớn mép trái. Từ khung 13, xe đã rời khung và để lộ xe bạc cùng mặt tiền. Cặp 12/13 có khoảng cách 10 và được tách.

<a id="tien-canh-thay-doi"></a>

## Tiền cảnh thay đổi

Các cặp thuộc hai dải thời gian khác nhau (00–03, 12–15, 24–27) có thay đổi rõ về xe và mặt tiền chiếm vùng gần camera. Ví dụ 03/24 đổi từ xe tải cam gần giữa trái và xe tối ở cạnh phải sang xe xanh và xe trắng nối đuôi bên trái. Vì dấu hiệu lớn ở tiền cảnh thay đổi, các cặp qua dải được đánh dấu khác nhau về hình ảnh.

## Kết quả và giới hạn

Kết quả là 5 cặp gộp khớp nhãn, 10 cặp bị tách dù nhãn gần trùng, 51 cặp tách khớp nhãn và 0 cặp gộp sai theo nhãn gần trùng. Chưa có lượt xác nhận của thành viên độc lập hoặc mã cảnh xác minh. Do tất cả cặp đến từ một chuyến, kết quả chưa kiểm được tỷ lệ gộp sai khi mở rộng dữ liệu. [Tổng hợp lần chạy](../outputs/review_summary.json)
