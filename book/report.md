# Tổng hợp và thảo luận

## Dữ liệu bảng

| Câu hỏi | Kết quả trên Video Game Sales with Ratings | Lựa chọn và đánh đổi |
| --- | --- | --- |
| Điền khuyết | MICE đạt NRMSE trung bình 0,901 so với 0,970 của kNN k=10 và 1,038 của median trên ba mask. | MICE tốt nhất theo tiêu chí tái tạo giá trị quan sát bị che. Giữ median làm cấu hình cố định trong các phép so sánh F1. |
| Ngoại lai | IQR gắn cờ 4.408/13.371 dòng development và mọi dòng thuộc nhóm top 1% sales. KS D lớn nhất sau khi loại theo IQR là 0,184. | Giữ các bản ghi trong mô hình. LOF có 3.044 dòng trùng thêm trong không gian sau xử lý; Jaccard giữa hai cấu hình giữ và gộp điểm trùng nằm khoảng 0,62–0,75. |
| Scale | Ba phép affine giữ Levene W đến sai số số học. Quantile có thể đổi W và vẫn giữ các đỉnh do giá trị trùng. | Dùng z-score để cố định đơn vị số khi so sánh LR. So sánh Levene theo Genre đo độ phân tán sau biến đổi và điền median. |
| Encoding | Target OOF đạt F1-macro 0,358 trong CV và 0,387 trên test, với 53 chiều. One-Hot đủ biến đạt lần lượt 0,328 và 0,349. VIF hữu hạn lớn nhất của Target OOF khoảng 1.861. | Dùng Target OOF nếu ưu tiên F1 trong thiết kế này. Đọc hiệu năng dự đoán tách khỏi khả năng diễn giải từng hệ số vì mức đa cộng tuyến đã đo cao. |
| Chọn đặc trưng | RFE giữ 6/13 thuộc tính. F1-macro CV là 0,324 so với 0,328 của baseline đủ cột. Trên test hai điểm tương ứng là 0,3487 và 0,3491. | RFE bớt 7 thuộc tính nhưng chỉ giảm 7/187 chiều trên test vì giữ cả bốn block phân loại. Có thể dùng nếu thu thập ít thuộc tính là ưu tiên. |
| Mất cân bằng | Train gốc đạt F1-macro CV 0,328. SMOTE đứng đầu trong ba cách tái cân bằng với 0,323. Trên test, SMOTE tăng recall từ 0,337 lên 0,385 và F1 từ 0,349 lên 0,352, trong khi AUC giảm từ 0,826 xuống 0,820. | Giữ train gốc nếu chọn theo F1-macro CV. Mức tăng recall trên một tập test đi cùng giảm precision, nên quyết định triển khai tùy chi phí của hai dạng sai. |

Với cùng Logistic Regression, bốn cột phân loại trong nhánh chi-square đạt F1-macro CV khoảng 0,320, còn chín cột số trong nhánh ANOVA đạt khoảng 0,090. Chênh lệch phản ánh hai tập đầu vào và cách biểu diễn đang dùng. Các cột số vẫn có thể bổ sung tín hiệu khi kết hợp với mã hóa phân loại.

Nguồn bảng và biểu đồ do code sinh nằm trong [chương 02](02_preprocessing_tabular.ipynb) và [chương 03](03_feature_selection_tabular.ipynb).

## Hạn chế của phần bảng và khả năng tái lập

- **Dữ liệu thiếu.** Kết quả Little’s test phụ thuộc giả định và tập biến được đưa vào. Mask bổ sung chỉ chấm được các ô có giá trị thật trước khi che. Sai số trên ô thiếu gốc vẫn chưa quan sát được.
- **Ngoại lai.** KS D đo dịch chuyển khi bỏ phần dữ liệu do detector gắn cờ. P-value tham chiếu chịu ảnh hưởng vì mẫu sau là tập con và có nhiều giá trị trùng. Không có nhãn xác thực hàng sai.
- **Khả năng khái quát.** Tên game chuẩn hóa có thể gộp nhầm hoặc tách thiếu nhóm. Điểm review, số người chấm và doanh số chỉ hỗ trợ phân loại hồi cứu. Test cùng nguồn và thời kỳ, không đo hiệu năng trên thị trường hay thời kỳ khác.
- **Chi phí.** Chương 02 lưu thời gian chạy imputer/encoder và chương 03 lưu thời gian fit LR và resampling. Các thời gian này phụ thuộc máy. Seed 42, SHA-256 của CSV, phiên bản thư viện và chỉ mục fold được ghi trong notebook. Xem lệnh cài và build trong README của repository.

## Dữ liệu văn bản

AG News có bốn nhãn chủ đề. Bản phát hành được kiểm tra trên 120.000 tin train
và 7.600 tin test. Theo khóa văn bản đã chuẩn hóa, bước lọc bỏ 99 dòng train
thuộc nhóm có nhãn mâu thuẫn, 259 dòng train lặp lại, một dòng test lặp lại
và 30 dòng test có khóa đã gặp trong train. Sau đó lấy mẫu 3.000 tin train
và 500 tin test mỗi lớp. Các bài gần trùng về nội dung vẫn có thể tồn tại.
Xem bảng kiểm toán và cách lấy mẫu ở [chương 00](00_data_preparation.ipynb).

Trên mẫu train, median độ dài là 38–40 từ tùy chủ đề. Thử Mann–Whitney U
theo cả ký tự và từ, 10 trong 12 cặp phép thử còn ý nghĩa sau hiệu chỉnh Holm.
Chênh lệch thứ hạng lớn nhất ở độ dài ký tự của World và Sports, với
$\delta=0{,}233$. Mẫu lớn có thể cho p-value rất nhỏ dù mức tách còn hạn chế.
Độ dài một mình chưa được kiểm tra như đặc trưng dự báo.

Sci/Tech có TTR cao nhất trong phép lấy cùng 20.000 lượt từ mỗi nhãn, khoảng
0,255. Dốc Zipf trong dải hạng 10–2.000 nằm từ −0,990 đến −0,905. Kết quả
mô tả dải đã chọn. Đồ thị và bảng top-50 ở [chương 04](04_EDA_text.ipynb).

| Thí nghiệm | Quan sát | Cách đọc |
| --- | --- | --- |
| Làm sạch theo thứ tự | Vốn từ giảm từ 34.306 xuống 26.586 kiểu. Trong pipeline, HTML/entity đổi 3.484 tin, URL đổi 5 tin, mention/hashtag đổi 0 tin. | Lowercase là bước đổi vốn từ mạnh nhất. Xóa chữ số sẽ đổi thêm 5.204 tin. Phép đo này cho biết lượng dữ liệu bị tác động, còn ích lợi dự báo của việc giữ số chưa được đo. |
| Tokenization | Word có OOV test 2,865% và 38,69 token/tin. BPE có OOV 0% và 49,37 token/tin. Token câu có OOV 97,98%. | BPE có thể chia từ mới thành các mảnh đã biết nhờ học ghép và giữ đủ bảng byte. Đơn vị càng lớn, một thay đổi nhỏ càng dễ tạo đơn vị mới chưa gặp. OOV 0% chưa cho biết mô hình đọc đúng nghĩa. |
| Stopwords | Naive Bayes tăng F1-macro CV từ 0,8897 lên 0,8918. MI trung bình giảm từ 0,000442 xuống 0,000427 nat. | Bỏ từ làm thay đổi tập đặc trưng dùng để lấy trung bình MI. MI đo từng từ, còn F1 đo kết quả tổng thể của mô hình. Chênh lệch nhỏ được đọc kèm điểm từng fold. |
| Stemming và lemmatization | Snowball giảm khoảng 30,18% vốn từ và F1-macro CV đạt 0,8882. WordNet danh từ đạt 0,8884 so với 0,8868 trước xử lý. | Nếu ưu tiên từ vựng gọn, Snowball giảm nhiều kiểu hơn. Điểm WordNet cao hơn rất ít so với các biến thể stemming, nên kết quả chưa đủ để khái quát nó tốt hơn. |
| Vector hóa | TF-IDF mở rộng từ 15.100 chiều unigram lên 97.925 chiều khi gồm cả trigram. Word2Vec có 64 chiều, chênh lệch cosine cùng/khác lớp 0,042 và silhouette 0,127. | Word2Vec tách theo chủ đề rõ hơn trong phép đo cosine này, dù cosine trung bình của cặp khác lớp vẫn gần 0,797. Silhouette còn cách xa 1. Kết quả mô tả hình học của biểu diễn, chưa đo F1 phân loại của Word2Vec. |

Số liệu và hình trước/sau nằm trong [chương 06](06_text_preprocessing.ipynb).
Các phép so sánh dùng cùng mẫu trong từng thí nghiệm. CSV kết quả lưu revision
và checksum để tái lập. Biểu đồ t-SNE minh họa các điểm lân cận của 800 tin
train. Điểm silhouette dùng nhãn thật trên 800 tin test và tính trong không
gian trước khi vẽ t-SNE. Mục 6.7 đo thêm silhouette theo cụm KMeans và
hiệu năng Linear SVM trên cùng mẫu con để so sánh TF-IDF và MiniLM.

Trong so sánh nâng cao, MiniLM đạt F1-macro **0,8901**, so với **0,8761**
của TF-IDF unigram trên cùng 1.000 tin test. Silhouette KMeans tăng từ
0,0032 lên 0,0334, còn ARI so với nhãn thật tăng từ 0,447 lên 0,645.
MiniLM khớp chủ đề tốt hơn trong phép thử này, nhưng silhouette của
cả hai vẫn gần 0. Khoảng cách trung bình trong cụm và tới cụm gần nhất
có thể tương đương dù SVM dự đoán được phần lớn nhãn. Con số dùng 4.000 tin train
và một tập test cố định, nên chưa chọn mô hình theo lợi ích triển khai rộng hơn.

Trong ví dụ tự tạo về lợi nhuận tăng, cosine của hai cách diễn đạt là
0,675 với MiniLM và 0,033 với TF-IDF. TF-IDF cần token giống nhau để đóng
góp vào cosine, còn hai câu có thể có vector MiniLM gần nhau dù dùng
từ khác nhau. Không có tin nào trong mẫu so sánh bị cắt ở giới hạn 256
token. Hai nhánh dùng cùng bản tin và cấu hình KMeans/SVM. Corpus tiền
huấn luyện của MiniLM nằm ngoài phạm vi kiểm toán trùng lặp.

Khi vấn đáp, có thể bắt đầu bằng ba câu hỏi. Mẫu số của OOV là số lượt
token hay số loại token? Vì sao MI trung bình giảm trong khi F1 của Naive
Bayes tăng? Vì sao nhìn thấy các đám điểm trên t-SNE vẫn cần thêm điểm
silhouette? Chương 06 đặt các bảng liên quan ngay sau từng thí nghiệm.
