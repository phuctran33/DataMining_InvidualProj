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

Chọn phân loại hồi cứu `Genre` trên game đã phát hành. Chương 00 nêu các cột
đầu vào, cách xử lý dòng thiếu nhãn và cách chia theo nhóm tên game. Dùng F1-macro
để mỗi thể loại có cùng trọng số. `Name` chỉ dùng để tạo nhóm.

EDA đo `Global_Sales` gần với tổng bốn vùng về sai lệch tuyệt đối và ghi rõ có
trường hợp sai lệch tương đối lớn. Bỏ cột toàn cầu khỏi mô hình vì thông tin
chồng lấp. Chương 02 đo VIF của các ma trận đầu vào sau mã hóa. Chương 03
dùng các cột doanh số khu vực và review như dữ liệu sau phát hành.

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

Dùng [AG News](https://huggingface.co/datasets/fancyzhx/ag_news) với bốn chủ đề.
Chương 00 ghi số dòng nguồn, số dòng lọc và cách lấy mẫu từ split chính thức.
Chọn 3.000 tin train và 500 tin test mỗi lớp với seed 42. Lọc khóa văn bản trùng
sau chuẩn hóa và loại khóa test đã xuất hiện trong nguồn train. Các bài gần
trùng theo ý nghĩa hoặc cùng tường thuật một sự kiện vẫn có thể còn.

Phần 04 làm EDA trên train. Phần 06 học vocabulary, BPE, IDF và Word2Vec từ train.
Các mô hình dùng CV học tham số trong từng train fold. Phép so sánh nâng cao
chạy TF-IDF và MiniLM trên cùng một mẫu con cân bằng, giữ split train/test.
