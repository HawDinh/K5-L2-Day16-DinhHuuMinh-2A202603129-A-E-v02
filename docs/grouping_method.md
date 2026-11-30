# Phách · Gộp cảnh và kiểm ảnh gần trùng trên KITTI 0017

Quy tắc dưới đây đã chạy trên ZIP gốc và được Vũ ghi nhận ngày 30/11/2026. Bảng quan sát giữ `scene_id=unknown`, nên kết quả độ phủ dùng cụm ước lượng. [Cấu hình lần chạy](../submission.json) · [Biên bản xác nhận](../evidence/classification_verification_notes.md#ban-giao)

## Quy tắc

1. Duyệt các khung `image_02` theo thời gian. Ghép tối đa một khung chưa dùng từ từng camera còn lại theo timestamp gần nhất trong **10 ms**. Nếu đồng hạng, lấy timestamp sớm hơn rồi ID nhỏ hơn. Báo riêng khung không ghép được. Mỗi nhóm thời điểm là một lần quan sát, có tối đa bốn góc nhìn.
2. Một cảnh là đoạn quan sát liên tục cùng vị trí, hướng nhìn và bối cảnh chính. Khi xe đứng yên, giữ đoạn dài hơn **0,5 s** nếu tốc độ ngang OXTS `sqrt(vf² + vl²)` duy trì dưới **0,1 m/s** và lượt kiểm ảnh cho thấy bối cảnh ổn định. Sai lệch OXTS ở hai đầu và khoảng hở nội bộ tối đa **50 ms**.
3. Với đoạn xe di chuyển, tạo cụm ứng viên theo giới hạn **0,5 s** và **2 m** tính từ đầu đoạn dựa trên OXTS. Các đoạn do metadata suy ra cần xem ảnh trước khi cấp mã cảnh. Nếu thiếu OXTS hoặc thiếu kiểm bối cảnh ở đoạn đứng yên, giữ mẫu chưa nhóm. Ưu tiên mã cảnh có bằng chứng trong observations. Cụm suy ra dùng `estimate:<sample_id mốc đầu>`.
4. Dùng pHash 64 bit với Hamming **≤ 5** để chọn ứng viên kiểm gần trùng. `near_duplicate` là nhãn trực quan về độ giống của hai ảnh. `grouped` lấy từ quyết định cùng cụm. Một cặp cùng cảnh có thể có khác biệt do góc camera hoặc vật thể di chuyển.

Nếu một cụm có đúng một mã cảnh đã xác minh, các ảnh còn lại dùng cùng mã nhóm với trạng thái thuộc cảnh theo ước lượng. Trong một ô có cả hai loại ảnh, cảnh đó được tính một lần. Nếu cụm chứa nhiều mã cảnh đã xác minh khác nhau, giữ các mã riêng và để các ảnh chưa xác minh ở trạng thái chưa nhóm, chờ kiểm lại.

<a id="kiem-boi-canh"></a>

## Kiểm bối cảnh

Minh đã rà soát lại bảng 20 khung ảnh gồm bốn camera tại các mốc **0, 30, 60, 90, 119** và xác nhận kết quả kiểm bối cảnh. Đèn giao thông, vạch đường, ngã tư và hàng cây giữ bố cục ổn định trong từng camera. Xe đi ngang làm thay đổi tiền cảnh, rõ nhất khi so ảnh đầu có xe tối màu qua ngã tư với ảnh cuối khi ngã tư trống. Dùng lượt xem mẫu này và OXTS để giữ một **cụm ước lượng** cho đoạn đứng yên. Tham chiếu ảnh qua `source_item_id` trong manifest. [Biên bản kiểm đoạn](../evidence/scene_review_phach.csv)

## Kết quả

- **480 ảnh có SHA-256 phân biệt**. Ghép được **120 nhóm thời điểm đầy đủ bốn camera**. Độ lệch lớn nhất là **8,846 ms**, thời lượng khoảng **12,330 giây**, tốc độ ngang OXTS cao nhất khoảng **0,014 m/s**. [Thông số lần chạy](../outputs/run.json) · [Mã cụm từng ảnh](../outputs/groups.csv)
- Ô `ngay_nang`: quota **2**, baseline **480 ảnh**, **0 cảnh xác minh**, **1 cụm ước lượng**, gap từ **0** theo đếm ảnh thành **1 ước lượng** sau gộp. Bảy ô trống thiếu thêm **12 lượt cảnh theo ô**. Tổng gap sau gộp là **13 theo ước lượng**. [Bảng độ phủ](../outputs/coverage.csv)
- Đối chiếu 8 cặp trong bảng Vũ và cả 8 có cùng mã cụm ước lượng. Trong 4 cặp cùng camera được Vũ đánh dấu gần trùng, pHash chọn **1/4**. Ba cặp `image_02` **0/10, 0/50, 0/119** đều có Hamming **14**. Chênh lệch này cho thấy pHash ngưỡng 5 bỏ qua một số cặp Vũ nhận là gần trùng ngay trong cùng một cảnh. [Khoảng cách từng cặp](../outputs/pair_metrics.csv) · [Tổng hợp kiểm cặp](../outputs/review_summary.json)

Vũ đã gán nhãn trực quan cho cả bốn cặp đa camera, gồm một cặp gần trùng và ba cặp khác biệt thị giác. Ví dụ khung `image_00` **0** và `image_03` **119** cùng bối cảnh ngã tư, tiền cảnh khác do xe đi ngang và góc máy khác. Cả 8 cặp hiện đều thuộc cùng một cụm, nên tập kiểm chưa có cặp khác cảnh để đánh giá lỗi gộp qua ranh giới cảnh. Từ **114.960 cặp có thể có**, lần này xuất quyết định và khoảng cách cho **8 cặp có bằng chứng kiểm**. Quyết định cùng nhóm của một cặp bất kỳ có thể tra bằng mã nhóm của hai ảnh. [Nhãn nguồn](../evidence/pair_review_vu.csv) · [Minh chứng đầu ra](../evidence/pairs.csv)

Ba cặp `grouped=true, near_duplicate=false` là bất đồng giữa gộp theo bối cảnh và tiêu chí gần trùng thị giác; không tự chứng minh có ba ranh giới cảnh thật bị gộp sai. Minh đã chạy lại trên gói 480 ảnh đóng lại và giữ nguyên `scene_basis=estimate`. [Biên bản tích hợp](../outputs/integration_verification.json).
