# Đọc và tự kiểm tra Module 1

Notebook chính: `book/01_EDA_tabular.ipynb`. Đọc lần lượt 6 mục, chạy từ đầu,
đối chiếu các số trong nhận xét với bảng/hình ngay trước đó.

## Thứ tự đọc code

1. `src/data.py`: ưu tiên CSV sẵn có; tải khi thiếu; helper chuyển số theo schema
   bằng quy tắc chung, không dò/thay riêng một token. Trong mục 1.1, đọc raw rồi
   tạo `numeric_probe`, hiển thị chênh lệch NaN, liệt kê token không parse được
   trên mọi cột số, sau đó mới diễn giải `tbd` và chốt bản phân tích bằng bản sao
   của `numeric_probe`. Không quét lại token hoặc đọc lại CSV ở bước chốt dữ liệu.
   Không suy token cụ thể chỉ từ bảng chênh lệch; raw luôn giữ nguyên.
2. Mục 1 notebook: hash, schema, từ điển dữ liệu, kiểm tra điều kiện, trùng và miền giá trị.
   Từ điển chỉ gồm ý nghĩa/đơn vị, thang đo theo ngữ nghĩa và số liệu vừa tính.
   Điểm review xấp xỉ thang khoảng là quy ước phân tích. Nhận định về đuôi phân phối
   hoặc Global gần tổng khu vực chỉ nằm sau bằng chứng ở mục 2 và mục 4.
3. `src/eda.py`: descriptive dùng ddof=1; normality chọn test theo n hữu hạn của
   từng cột; correlation dùng pairwise complete và trả cả n từng cặp.
4. Mục 2–4: thống kê, histogram/boxplot/Q–Q, hai heatmap và scatterplot. Trục log
   hoặc zoom là trình bày, không có nghĩa dữ liệu được loại/biến đổi cho học máy.
5. Mục 5.1–5.3: mức thiếu, missingno, chỉ báo thiếu, nhóm nền tảng/năm và cơ chế thiếu.
6. `src/mcar.py`: đọc docstring, `_observed_loglik`, E-step, M-step, kiểm tra
   hội tụ, cộng thống kê pattern và tính df. Hàm không trả dữ liệu đã điền khuyết.
7. `tests/test_eda_statistics.py`: xem vì sao kết quả MCAR được tin cậy về tính toán:
   nghiệm tham chiếu công bố, nghiệm giải tích và tính bất biến.
8. Mục 6: khuyến nghị, kiểm tra raw/DataFrame không đổi và file audit.

Sau đợt rà soát toàn bộ, mỗi nhận xét cần đọc cùng bảng/hình ở phía trước.
Xem eda-review-notes.md để lần theo các điểm đã sửa. Đặc biệt phân biệt:
số 0 với nguyên nhân tạo số 0; cùng tên với cùng thực thể; thiếu đồng thời với MCAR;
sai lệch tuyệt đối với tương đối; khớp thuật toán tham chiếu với đúng giả định trên game.
Mục 5.4 có kết quả airquality chạy ngay trong notebook để đối chiếu nguồn công bố.

## Những điểm cần giải thích được

- `float64` và thang đo thống kê khác nhau ở đâu? Năm có được nhân/chia như doanh số không?
- Vì sao `tbd`, NaN và điểm số 0 khác nhau? Mean của review có thiếu nhiều mô tả nhóm nào?
- Vì sao p rất nhỏ không đo mức lệch chuẩn thực tế? Vì sao n lớn làm test nhạy?
- StandardScaler có đòi phân phối chuẩn không? Dựa vào p-value có chọn được scaler tốt nhất không?
- Pearson dương/Spearman âm trên cùng cặp doanh số có mâu thuẫn không?
- Tương quan cặp thấp có loại trừ đa cộng tuyến nhiều biến không?
- Vì sao không dùng covariance từ complete cases hoặc pairwise thay ML–EM?
- E-step khác điền mean thông thường: tại sao phải cộng covariance có điều kiện?
- Vì sao bỏ Global trong phép Little chính, nhưng không tự bỏ Global khỏi dataset?
- Từ chối MCAR không chứng minh MAR/MNAR; các giả định nào làm p-value chỉ xấp xỉ?
- Nếu chọn target là bán chạy từ Global, doanh số khu vực làm lộ nhãn thế nào?
- EDA đã nhìn toàn CSV: đánh giá xác nhận về sau cần giữ test thế nào để trung thực?

## Vị trí kết quả

- Outputs hiện trực tiếp trong notebook đã chạy; HTML ở `book/_build/html/01_EDA_tabular.html`.
- `outputs/tables/eda_*.csv`: bảng số; `eda_audit.json`: hash và thông số chính.
- `outputs/figures/eda_*.png`: hình gốc có thể xuất/chia sẻ.
- Chương 02 dùng các phát hiện EDA để thử điền khuyết, ngoại lai, scale và encoding.
  Chương 03 trình bày chọn đặc trưng. Phần văn bản nằm ở chương 04 và 06.
