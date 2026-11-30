# Demo Đề D · 3 phút

## Chuẩn bị

Cài thư viện trước và đặt biến `$kittiZip` theo [README](../README.md#chay-lai). Mở sẵn [bảng độ phủ](../outputs/coverage.csv), [biểu đồ gap](../outputs/coverage_gap.png) và [biên bản của Vũ](../evidence/classification_verification_notes.md#kiem-tra-thi-giac). Nếu chiếu ảnh minh họa trong buổi lab, mở hai ảnh từ ZIP hoặc bản giải nén cục bộ theo quyền sử dụng của nhóm.

Có thể chạy [notebook tích hợp của Minh](../notebooks/01_tich_hop_de_D.ipynb) thay cho các lệnh rời. Lần tích hợp dùng Python 3.13.5 và 13 kiểm thử; xem [biên bản chạy](../outputs/integration_verification.json). Không coi một cụm ước lượng là một cảnh đã có nhãn chuẩn. Mã quota `dem_nang` được hiển thị là trời quang ban đêm, không phải ánh nắng ban đêm.

| Thời gian | Thao tác và lời dẫn |
|---|---|
| **0:00–0:30** | Nêu câu hỏi. “Nếu mỗi camera ghi nhiều khung của cùng một bối cảnh thì số ảnh có thể làm một ô trông như đã đủ độ phủ.” |
| **0:30–1:05** | Chạy lại gộp và thống kê. Chỉ ra 480 ảnh, 120 nhóm thời điểm đủ bốn camera và 1 cụm ước lượng của đoạn xe đứng yên. |
| **1:05–1:45** | Mở cặp `image_00/0` và `image_03/119`. “Thuật toán giữ cùng cụm ngã tư. Vũ gán `near_duplicate=false` vì góc máy và xe ở tiền cảnh thay đổi.” |
| **1:45–2:30** | Chỉ vào `ngay_nang` trên biểu đồ. Quota 2, gap theo ảnh 0, gap sau gộp 1 theo ước lượng. Bảy ô trống thiếu 12 lượt. |
| **2:30–3:00** | Nêu giới hạn một chuyến, 0 cảnh xác minh và chưa có cặp khác cảnh. Kết thúc bằng kế hoạch thu bù: ưu tiên các ô có gap 2, sau đó đối chiếu nguồn, điều kiện và mã cảnh trước khi đếm. |

### Lệnh trên sân khấu

```powershell
.\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
.\.venv\Scripts\python.exe src/coverage.py
.\.venv\Scripts\python.exe src/plot_coverage.py
```

Nếu máy demo gặp lỗi đọc ZIP, trình bày từ các bảng đã lưu, ghi rõ demo đang dùng kết quả lần chạy trước. [Thông tin lần chạy](../outputs/run.json)

### Checklist bàn giao của Phúc

Trước khi trình bày, kiểm tra ba điểm chính: biểu đồ `coverage_gap.png` hiển thị gap của từng ô; phần kết luận phân biệt kết quả theo ảnh với kết quả sau khi gộp cảnh; và phần giới hạn nêu rõ hiện mới có một cụm cảnh ước lượng, chưa có cảnh xác minh độc lập. Khi kết thúc, nhấn mạnh thứ tự ưu tiên bổ sung các ô đang thiếu hai cảnh trước.

### Tìm đúng ảnh của cặp minh họa

Trong ZIP `0017`, tìm dưới `2011_09_26/2011_09_26_drive_0017_extract/`:

- `image_00/data/0000000000.png`
- `image_03/data/0000000119.png`

Nếu được hỏi “vì sao pHash bỏ sót ảnh gần trùng”, dùng cặp `image_02/0` và `image_02/10`. Vũ gán `true` nhưng Hamming là 14, vượt ngưỡng 5. [Bảng khoảng cách](../outputs/pair_metrics.csv)
