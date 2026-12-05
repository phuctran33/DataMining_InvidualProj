# Báo cáo triển khai Module 1 — EDA bảng

Ngày: 24/10/2026. Ngôn ngữ: tiếng Việt. Phạm vi: chỉ EDA theo prompt và đề chính thức.

Cập nhật 25/10/2026: mục 1.1 trình bày theo thứ tự raw → thử chuyển số chung →
bảng chênh lệch → liệt kê token gây lỗi trên mọi cột số → diễn giải theo ngữ nghĩa →
chốt bản phân tích. Giữ bảng token lỗi làm bằng chứng; sau khi diễn giải, sao chép
numeric_probe thành df. Đã bỏ whitelist/kiểm tra token lặp, bảng quét tbd trên mọi
cột và lần đọc lại CSV không cần thiết.

Mục 1.2 đã bỏ cột Lưu ý và các kết luận EDA xuất hiện sớm trong từ điển (đuôi dài,
nhiều số 0, quan hệ tổng–thành phần, độ lặp). Phân biệt metadata, quy ước thang đo
và các số liệu tính tại chỗ; giữ kết luận thực nghiệm sau bảng/hình tương ứng.

Đã rà tiếp toàn bộ 28 cell, cập nhật 23 cell về cách diễn đạt hoặc bằng chứng.
Chi tiết vấn đề và phạm vi kết luận có tại eda-review-notes.md. Bổ sung ví dụ tên–
nền tảng, kiểm tra tính nguyên, lưới ghi số/zero, đối chiếu thứ hạng, sai lệch tương
đối, số complete cases và đối chiếu Little với airquality chạy ngay trong notebook.
Các nguyên nhân chưa kiểm chứng đã bỏ hoặc ghi rõ là giả thuyết; p underflow không
tự động được gán một cận số nếu chưa tính riêng.

## Sản phẩm và file thay đổi

- book/01_EDA_tabular.ipynb: notebook EDA chính, đặt ngay dưới book/ theo mẫu đề.
  Có 6 mục học thuật, 28 ô (13 ô code); lưu outputs để đọc trực tiếp trong IDE.
- src/eda.py: thống kê mô tả, chọn normality test theo n hợp lệ, Holm bổ sung,
  định dạng p rất nhỏ, Pearson/Spearman và n từng cặp.
- src/mcar.py: Little's MCAR test với ước lượng ML–EM trên dữ liệu không đầy đủ,
  likelihood, hội tụ, condition, đóng góp theo missing pattern và bậc tự do.
- tests/test_eda_statistics.py và fixture airquality: kiểm chứng độc lập thống kê.
- scripts/run_eda.py: thực thi notebook, lưu outputs và đặt cache trong project.
- README, index, mục lục, tài liệu tham khảo, checklist và hướng dẫn đọc code cập nhật.
  scripts/check_template.py kiểm tra notebook đặt trực tiếp trong book/ và mục lục.
- Workflow thêm unittest trước build. Requirements giữ nguyên phiên bản thư viện;
  không thêm dependency thống kê ngoài danh sách đề cho phép.

Không sửa notebook phần (b), không triển khai kỹ thuật Module 2. Không commit/push
các thay đổi Module 1 trước khi sinh viên review.

## Yêu cầu EDA đã triển khai

- Kiểm tra số dòng/cột, kiểu số/phân loại, cột thiếu ≥5%, từ điển dữ liệu và thang đo.
- Kiểm toán tbd/NaN, trùng hoàn toàn và trùng khóa ứng viên; miền điểm/doanh số/năm.
- Count, mean, median, mode, std, variance, min/max, Q1/Q3, IQR, skewness, excess kurtosis.
- Histogram, boxplot, biểu đồ chi tiết và Q–Q; diễn giải riêng theo loại thuộc tính.
- Shapiro khi n≤5.000, D'Agostino–Pearson khi n>5.000; alpha=0,05, p và Holm bổ sung.
- Hai heatmap và bảng cặp |r|>0,9, số cặp đầy đủ, scatterplot, quan hệ tổng–thành phần.
- Missing table/rate chart, missingno matrix, thiếu đồng thời và mô tả nhóm theo platform/năm.
- MCAR/MAR/MNAR, Little's test chính và tập biến gọn để phân tích nhạy cảm, giả định/giới hạn.
- Bảng bằng chứng → tác động → khuyến nghị → trạng thái cần thí nghiệm.

## Kết quả thực tế trên CSV đã kiểm tra

Dataset: 16.719 dòng × 16 cột, đáp ứng bốn điều kiện đầu vào.
SHA-256: 4ad802a9e51792e7a96b84da4501e5f64c97484d937ede9441d2e1145c1d7b03.

- 2.425 giá trị tbd; User_Score thiếu 9.129/16.719 ≈54,60% sau diễn giải.
  Critic_Score thiếu 8.582/16.719 ≈51,33%.
- Không có dòng trùng hoàn toàn; có 5.155 lượt lặp Name sau lần đầu.
- Global_Sales mean≈0,534, median=0,17 triệu bản, lệch phải mạnh;
  User_Count median=24, max=10.665 người dùng đã cho điểm theo ý nghĩa nguồn.
  Cực trị chưa được xác minh ngoài CSV và không bị tự xóa.
- 10/10 cột số bác bỏ chuẩn, kể cả sau Holm; n hợp lệ đều >5.000 trên CSV này.
  Các p underflow được ghi rõ, không coi là xác suất bằng 0.
- Pearson NA–Global≈0,941, EU–Global≈0,901; Spearman không có cặp |r|>0,9.
  NA–JP có Pearson≈0,450 nhưng Spearman≈−0,231.
- Global trừ tổng khu vực có max sai lệch tuyệt đối≈0,02 triệu bản:
  max sai lệch tương đối=100%, Q95≈14,29%. Quan hệ gần tổng trong CSV cần xét trước
  khi chọn feature/target; không phải đẳng thức mọi dòng hoặc chứng minh cách nguồn tính.
- Little chính (9 biến, bỏ Global): chi-square≈2.259,630; df=43; 8 patterns;
  EM hội tụ 67 vòng; condition≈14,60. Survival function underflow; cận Chernoff
  cho log10(p tham chiếu)≤−444,34. Cận chỉ áp dụng phân phối chi-square tham chiếu.
- Tập gọn 4 biến: chi-square≈1.431,002; df=16; p≈3,516×10^−295. Hai tập biến cùng
  quyết định bác bỏ theo xấp xỉ của test, chưa xác nhận MAR/MNAR.
- Chỉ giữ dòng đủ toàn bộ cột còn 6.825/16.719 dòng; đủ bốn trường review có 7.017 dòng.
- Airquality tính ngay trong notebook: chi-square≈35,1062; df=14; p≈0,00141776;
  4 patterns, khớp độ làm tròn nguồn naniar. Đây là kiểm chứng tính toán.

Số liệu có thể đối chiếu trong notebook và outputs/tables/eda_audit.json.
Notebook sinh 34 bảng CSV và 15 hình PNG với nhãn giải thích bằng tiếng Việt.

## Kiểm chứng và lệnh thực thi

Chạy tại thư mục gốc project:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v
    .\.venv\Scripts\python.exe scripts/check_template.py
    .\.venv\Scripts\python.exe scripts/run_eda.py
    .\.venv\Scripts\python.exe -m pip check
    .\.venv\Scripts\jupyter-book.exe build book --all --warningiserror

- 6 unittest đã pass: kết quả airquality/naniar, bài toán hai biến có nghiệm giải tích,
  bất biến đổi đơn vị/dòng thiếu toàn bộ, đầu vào lỗi/chưa hội tụ, ranh giới n=5.000
  và 5.001, số cặp quan sát cho tương quan.
- Notebook đã chạy từ đầu đến cuối, không có error output. Hash CSV trước/sau bằng
  nhau; hai DataFrame giữ nguyên, tbd vẫn NaN và không loại dòng.
- pip check không phát hiện dependency hỏng.
- Build bản rà soát thành công với --all --warningiserror, thực thi lại cả 7 notebook.
  HTML EDA có 15 hình; đã kiểm tra liên kết trang/ảnh, các ô code đã thực thi và
  không có error output. Ảnh thứ hạng và miền sai lệch mới đã được kiểm tra trực quan.
  Kernel có một lần không phản hồi khi khởi động; chạy lại thành công, không còn
  blocker runtime. CSV và hai DataFrame giữ nguyên sau cả thực thi riêng và build.

## Giới hạn của đợt EDA

Little dùng mô hình chuẩn và chi-square tiệm cận; dữ liệu lệch mạnh, có pattern hiếm
4 dòng và khả năng phụ thuộc giữa game cùng tên. Kết quả là bằng chứng có điều kiện,
không chứng minh MAR/MNAR. Chỉ kiểm định nhóm biến số đã chọn, không trực tiếp bao
phủ thiếu categorical. Chưa xác minh ngoài CSV nguyên nhân năm 2017/2020 trong file
mang mốc 2016. Đây là giới hạn khoa học, không phải lỗi runtime.

Các thí nghiệm sau EDA dùng Genre và chia theo nhóm Name, được trình bày trong
[chương 02](../book/02_preprocessing_tabular.ipynb) và
[chương 03](../book/03_feature_selection_tabular.ipynb). EDA đã khảo sát toàn CSV,
nên đánh giá xác nhận nghiêm ngặt cần test giữ riêng từ đầu hoặc dữ liệu mới.
Xem [checklist](requirements-checklist.md) để theo dõi tiến độ của toàn đồ án.
