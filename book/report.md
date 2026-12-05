# Tổng hợp và thảo luận

## Dữ liệu bảng

### Ô thiếu và các game bán chạy

Ở [chương 01](01_EDA_tabular.ipynb), tỉ lệ thiếu của User_Score lên 54,60%
sau khi tính 2.425 giá trị tbd. Trung vị doanh số toàn cầu là 0,28 triệu bản
trong nhóm có điểm và 0,11 triệu trong nhóm thiếu điểm. Hai nhóm có khác biệt
ngay ở một biến đang quan sát được, nên bỏ tất cả dòng thiếu review sẽ đổi
thành phần mẫu. Little’s test cũng bác bỏ MCAR theo xấp xỉ chi-square trên
hai nhóm biến đã thử. Kết quả đó chưa cho biết dữ liệu thiếu kiểu MAR hay
MNAR, và không cho biết một imputer sẽ điền tốt đến đâu.

Trong [thí nghiệm điền khuyết](02_preprocessing_tabular.ipynb), MICE có
NRMSE trung bình 0,901, thấp hơn kNN với k=10 (0,970) và median (1,038).
Các con số dựa trên ô bị che ngẫu nhiên có giá trị thật để chấm.
Thí nghiệm phân loại vẫn cố định median để có mô hình tham chiếu đơn giản
khi đổi từng bước khác.

IQR gắn cờ gần 33% tập phát triển và toàn bộ nhóm 1% bán nhiều nhất. Khi
bỏ các dòng IQR gắn cờ, số lượt chấm của người dùng dịch chuyển nhiều nhất.
KS D khoảng 0,184 và trung vị giảm từ 24 xuống 15. Chương 03 giữ các dòng này
vì doanh số cao chưa đủ để kết luận dữ liệu sai. Với LOF, đổi cách xử lý các
tọa độ bị trùng làm Jaccard của hai tập cờ chỉ còn khoảng 0,62–0,75, cho
thấy kết quả còn nhạy với biểu diễn số.

### Scale, mã hóa và số thuộc tính

Ba phép scale theo kiểu co giãn và tịnh tiến gần như giữ nguyên thống kê
Levene. Quantile có thể thay đổi hình dạng phân phối. Trong 5 fold ở chương
02, Quantile uniform đạt F1-macro trung bình 0,3324, cao hơn z-score
(0,3281) ở bốn fold và thấp hơn ở fold 1. Cả bốn scaler đều được thử với
cùng Logistic Regression và cùng các bước tiền xử lý còn lại. Mức chênh
0,0043 là kết quả của cấu hình đó. Bài giữ z-score để các phép so sánh
encoder và chọn thuộc tính dùng cùng một mốc.

Trong so sánh encoder với z-score làm tham chiếu, Target Encoding theo
nhóm đạt F1-macro 0,358 trên CV và 0,387 trên test, với 53 chiều. One-Hot
đủ thuộc tính đạt lần lượt 0,328 và 0,349. VIF lớn nhất của Target Encoding
là khoảng 1.861, nên cần thận trọng nếu định đọc riêng hệ số ứng với từng
cột. Để chọn cấu hình theo F1 trong các nhánh đã thử, Target Encoding có
lợi thế. Để phân tích việc bỏ từng nhóm thuộc tính, One-Hot dễ theo dõi
hơn vì mỗi nhóm cột chỉ báo vẫn gắn rõ với một thuộc tính gốc.

RFE giữ 6/13 thuộc tính. Điểm test 0,3487 gần mức 0,3491 của One-Hot đủ
thuộc tính. Tuy vậy, số chiều sau mã hóa chỉ giảm từ 187 xuống 180 vì RFE
vẫn giữ cả bốn nhóm biến phân loại. Phần giảm lớn nằm ở số thuộc tính phải
thu thập. Bài chưa đo một mô hình kết hợp RFE với Target Encoding.

SMOTE tăng macro recall trên test từ 0,337 lên 0,385, đồng thời giảm
precision từ 0,377 xuống 0,355 và AUC từ 0,826 xuống 0,820. Do tiêu chí chọn
đã đặt là F1-macro CV, train gốc vẫn được chọn trong thí nghiệm tái cân
bằng (0,328 so với 0,323 của SMOTE). Các điểm và độ dao động qua fold có
trong [chương 03](03_feature_selection_tabular.ipynb).

Phần bảng trả lời bài toán hồi cứu: các cột sales và review đã có sẵn.
Tên đã chuẩn hóa chỉ là khóa nhóm gần đúng. Test giữ riêng khi học mô
hình, nhưng vẫn cùng nguồn với tập phát triển và đã xuất hiện trong
khảo sát EDA. Muốn kết luận cách làm phù hợp cho một giai đoạn hay nguồn
khác thì cần đánh giá trên game từ nguồn đó.

## Dữ liệu văn bản

### Từ bản tin gốc đến các token

[Chương 00](00_data_preparation.ipynb) kiểm tra 120.000 tin train và 7.600
tin test. Trước khi lấy mẫu, bỏ 99 dòng train có khóa mâu thuẫn về nhãn,
259 dòng train và một dòng test lặp lại. Thêm 30 dòng test bị loại vì có
khóa đã gặp ở train. Khóa so khớp văn bản sau chuẩn hóa, nên hai tin viết
khác nhau về cùng sự kiện vẫn có thể còn. Mẫu cuối dùng 12.000 dòng train
và 2.000 dòng test, chia đều cho bốn chủ đề.

Trên train, median độ dài chỉ dao động từ 38 đến 40 từ theo chủ đề.
World và Sports chênh rõ nhất nếu đếm ký tự, với rank-biserial 0,233.
Mười trong mười hai phép Mann–Whitney U có p hiệu chỉnh Holm dưới 0,05.
Khi lấy cùng 20.000 lượt từ để so TTR, Sci/Tech đạt khoảng 0,255, cao nhất
trong bốn nhóm. Độ dốc Zipf nằm giữa −0,990 và −0,905 trong dải hạng
10–2.000, còn phần đuôi có nhiều bậc do các từ xuất hiện một lần.
[Chương 04](04_EDA_text.ipynb) giữ hình và bảng tần suất để đối chiếu.

Qua các bước làm sạch, vốn từ giảm từ 34.306 xuống 26.586 kiểu. Chuẩn
Unicode và đưa về chữ thường tạo thay đổi lớn nhất. Trong chuỗi xử lý,
HTML/entity làm đổi 3.484 tin, bước URL làm đổi 5 tin, còn mention/hashtag
không gặp dòng nào khớp quy tắc. Nhánh bỏ chữ số làm đổi thêm 5.204 tin.
Bài giữ chữ số vì số tiền và tỷ số có thể hữu ích. Phép đo này chỉ cho
biết lượng văn bản thay đổi, chưa đo riêng lợi ích dự đoán của chữ số.

Word gặp OOV 2,865% và dùng trung bình 38,69 token mỗi tin test. BPE dùng
khoảng 49,37 token mà không gặp OOV trên cùng tập, vì còn cách ghép từ
các byte đã biết. Dùng câu làm token thì gần 98% lượt câu chưa gặp trong
train. Các tỉ lệ đó phụ thuộc vào việc chọn một đơn vị là từ, mảnh từ,
ký tự hay cả câu.

Bỏ stopwords làm Naive Bayes tăng F1-macro từ 0,8897 lên 0,8918 qua 5 fold,
dù MI trung bình giảm nhẹ. MI được lấy trung bình trên tập từ còn lại,
còn F1 đo cách mô hình dùng các từ đó cùng nhau. Snowball giảm 30,18% vốn
từ. WordNet danh từ có F1 nhỉnh hơn Snowball khoảng 0,0002, quá nhỏ để
xếp hạng chắc chắn từ một lần CV. [Chương 06](06_text_preprocessing.ipynb)
ghi điểm từng fold thay vì chỉ nêu thứ hạng trung bình.

### Khi hai tin dùng từ khác nhau

Thêm bigram và trigram làm số chiều TF-IDF tăng từ 15.100 lên 97.925.
Word2Vec chỉ có 64 chiều và cho silhouette theo nhãn thật khoảng 0,127
trong phép so sánh trên 800 tin test, tốt nhất trong năm biểu diễn đã thử.
Cosine trung bình là 0,839 cho cặp cùng chủ đề và 0,797 cho cặp khác chủ đề.
Chênh lệch 0,042 giữa hai số trung bình đi cùng mức tách lớp còn hạn chế
theo silhouette. t-SNE minh họa lân cận trên 800 tin train. Các điểm
silhouette được tính riêng ở không gian trước khi chiếu hai chiều.

Trong ví dụ tự tạo, hai câu nói lợi nhuận tăng dùng “earnings” và “profits”.
Cosine là 0,033 với TF-IDF và 0,675 với MiniLM. Trên cùng 4.000 tin train
và 1.000 tin test, Linear SVM đạt **0,8901** F1-macro với MiniLM, so với
**0,8761** với TF-IDF unigram. KMeans cho silhouette tăng từ 0,0032 lên
0,0334 và ARI từ 0,447 lên 0,645. Dù nhãn cụm trùng với chủ đề nhiều hơn,
silhouette gần 0 cho thấy mỗi tin vẫn có thể nằm gần cụm khác. Phép phân
loại và phép gom cụm đánh giá hai mục tiêu khác nhau. Đây là kết quả trên
một mẫu cố định; bài chưa đối chiếu phần dữ liệu tiền huấn luyện của
MiniLM với AG News.

Các chương 00, 03 và 06 ghi seed, phiên bản thư viện, revision hoặc
SHA-256 và chỉ mục mẫu để chạy lại. Lệnh cài và build có trong README.
