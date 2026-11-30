# Demo đề D

1. Nêu câu hỏi và mở [bảng kết quả](../outputs/coverage.csv). City ban ngày có 12 ảnh và 8 cụm ước lượng, còn năm ô trống thiếu 28 lượt cảnh theo ô.
2. Từ thư mục repo, chạy lại hai lệnh sau với `$kittiZip` đã đặt theo README.

   ```powershell
   .\.venv\Scripts\python.exe src/grouping.py --zip $kittiZip
   .\.venv\Scripts\python.exe src/coverage.py
   ```

3. Mở bảng khung ảnh để xem 01/02 và 26/27. Bảng được ghi ở thư mục tạm ngoài repo và chỉ hiện mã khung, để người kiểm có thể ghi nhận trước khi xem quyết định gộp.

   ```powershell
   $reviewSheet = .\.venv\Scripts\python.exe src/review_sheet.py --zip $kittiZip
   Invoke-Item -LiteralPath $reviewSheet
   ```

4. Mở [biểu đồ](../outputs/coverage.png) và nêu ưu tiên thu bù cho Residential và Road ban ngày, cùng nhu cầu bổ sung nguồn ảnh đêm. Giải thích số cụm pHash là ước lượng và City ban ngày nhạy với ngưỡng.

<a id="kiem-tra-do-nhay"></a>

## Kiểm tra độ nhạy

Chạy sau bước tạo `outputs/groups.csv`. Đo lại trên tập City ban ngày với các ngưỡng phụ. Kết quả chính và nhãn cặp được giữ nguyên trong các tệp của lần chạy ngưỡng 5.

```powershell
@'
import sys
sys.path.insert(0, "src")
from imagehash import hex_to_hash
from grouping import assign_groups
from lab_io import OUTPUTS, ROOT, load_inputs, read_csv

samples, cells, verified = load_inputs()
hashes = {r["sample_id"]: hex_to_hash(r["phash"]) for r in read_csv(OUTPUTS / "groups.csv")}
quota = {r["cell_id"]: int(r["target"]) for r in read_csv(ROOT / "evidence/quota.csv")}
print("threshold,after,gap")
for threshold in (3, 5, 7, 9, 11):
    groups = assign_groups(samples, verified, hashes, threshold)
    count = len({groups[s][0] for s in cells["city_day"] if groups[s][0]})
    print(f"{threshold},{count},{max(0, quota['city_day'] - count)}")
'@ | .\.venv\Scripts\python.exe -
```
