# Dataset và thiết kế thí nghiệm

## Video Game Sales with Ratings

- Nguồn: https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings
- File: `Video_Games_Sales_as_at_22_Dec_2016.csv`.
- Bản đã kiểm tra ngày 24/10/2026: 16.719 dòng × 16 cột.
- Đây là dữ liệu bảng; cột năm phát hành không biến nó thành chuỗi doanh số hằng ngày.
- Cần bổ sung mô tả cách nguồn thu thập, giới hạn bao phủ, giấy phép hiển thị trên
  Kaggle và ngày tải trong phần giới thiệu. Chưa xác minh giấy phép để tái phân phối;
  scaffold dẫn nguồn và tải từ Kaggle, không đưa CSV vào Git.

## Từ điển thuộc tính ban đầu

| Cột | Vai trò / lưu ý |
| --- | --- |
| Name | Tên game; có thể lặp giữa các platform; kiểm tra trước khi chia tập |
| Platform | Nền tảng, phân loại |
| Year_of_Release | Năm phát hành, dạng số nhưng rời rạc |
| Genre | Thể loại; có thể làm nhãn phân loại nếu chọn bài toán này |
| Publisher | Nhà phát hành; kiểm tra cardinality |
| NA_Sales, EU_Sales, JP_Sales, Other_Sales | Số bản bán ở từng khu vực, đơn vị triệu bản; đối chiếu mô tả nguồn |
| Global_Sales | Số bản bán toàn cầu, đơn vị triệu bản; không phải doanh thu tiền tệ |
| Critic_Score | Điểm chuyên gia, thang 0–100; thiếu nhiều |
| Critic_Count | Số đánh giá chuyên gia |
| User_Score | Điểm người dùng, thang 0–10; có chuỗi `tbd` |
| User_Count | Số đánh giá người dùng |
| Developer | Nhà phát triển, phân loại |
| Rating | Phân loại độ tuổi, phân loại |

Helper giữ nguyên CSV; bản DataFrame phân tích chuyển các cột số bằng
`pd.to_numeric(errors="coerce")`, nên `tbd` trở thành NaN. Đối chiếu raw trước/sau
chuyển kiểu để biết số giá trị bị chuyển thành thiếu. Không điền khuyết ngay khi tải.

## Chọn nhãn trước các thí nghiệm có giám sát

Chưa chốt bài toán. Hai phương án để cân nhắc:

1. Phân loại `Genre`: bỏ cột nhãn khỏi X, loại các dòng không có nhãn có giải thích,
   dùng F1-macro cho nhiều lớp. Kiểm tra game cùng tên giữa các platform và dùng
   cách chia có nhóm nếu mục tiêu là đánh giá trên game chưa từng thấy.
2. Phân loại mức bán chạy: định nghĩa ngưỡng `Global_Sales` có cơ sở, tạo nhãn,
   **loại Global_Sales và toàn bộ doanh số khu vực khỏi X** vì chúng cấu thành nhãn.
   Điểm review không chắc có sẵn trước phát hành; giới hạn phát biểu dự báo tương ứng.

Global_Sales gần bằng tổng doanh số khu vực do cách định nghĩa và làm tròn. Nếu
dùng các cột này đồng thời, kiểm tra tương quan/VIF và giải thích quan hệ cấu thành.
Không đưa `Name` vào mô hình chỉ để nhận diện bản ghi mà không có lý giải.

## Nguyên tắc so sánh

- Chốt train/test, nhãn, seed, metric và cách chia trước khi chọn pipeline.
- Fit imputer/scaler/encoder/feature selector trên train bên trong mỗi fold.
- Dùng cùng một mask bổ sung 10% MCAR trên các ô số vốn quan sát được để so sánh
  imputation. Lưu mask, đánh giá đúng các ô bị che; báo cáo RMSE từng cột do khác thang đo.
- Mask tự tạo MCAR không chứng minh dữ liệu thiếu gốc là MCAR.
- Không bác bỏ Little's test không chứng minh MCAR; test này không phân biệt MAR/MNAR.
  Ghi giả định phân phối, biến được đưa vào, xử lý categorical và giới hạn của test.
- Các phương pháp phát hiện ngoại lai có thể đánh dấu game bán rất chạy nhưng hợp lệ.
  So sánh tác động trước khi quyết định bỏ; kiểm định KS với mẫu trước/sau phụ thuộc
  cần được diễn giải kèm giới hạn.
- Nếu dùng MICE, phân biệt một lần IterativeImputer với multiple imputation:
  cần nhiều lần nội suy ngẫu nhiên, seed và cách tổng hợp kết quả có giải thích.
- Target Encoding cần giá trị out-of-fold cho train; thống kê train dùng cho test.
- Với RFE/CV, lựa chọn đặc trưng nằm trong CV; test cuối chỉ đánh giá sau khi chốt.
- PCA/t-SNE là công cụ trực quan hóa; vị trí cụm không tự chứng minh mô hình tốt hơn.

## Phần (b): văn bản

TODO: chọn dataset công khai trên Kaggle/Hugging Face có ≥ 10.000 mẫu và ≥ 2 nhãn.
Tải, kiểm tra số mẫu và nhãn, thống kê trùng lặp rồi đặt cách chia train/test trước
khi học vocabulary, BPE, Word2Vec hay chọn tham số. Không dùng tên game ngắn trong
CSV thay cho corpus văn bản mà chưa chứng minh đáp ứng mục tiêu phân tích của đề.
