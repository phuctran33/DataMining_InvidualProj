# Checklist theo đề

Nguồn: https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/

`[x]` đánh dấu phần đã triển khai/kiểm tra tương ứng. Phần bảng dùng notebook
00–03. Phần văn bản dùng notebook 00, 04, 06. `book/report.md` tổng hợp cả hai.

## Chung — 40%

- [x] Một nguồn book trong cùng project. Các chương phân tích là notebook và trang tổng hợp là `report.md` theo mẫu.
- [x] Python 3.11, requirements ghim phiên bản, hướng dẫn cài/build.
- [x] Notebook tải dữ liệu bằng helper và kiểm tra điều kiện phần (a) và (b).
- [x] .gitignore cho raw/processed/build/credentials; không push CSV gốc.
- [x] Workflow chạy notebook, build và deploy GitHub Pages sau khi kết nối repo.
- [x] Họ tên, MSSV, link repository và nguồn hai dataset trong README/book.
- [x] Phần bảng có bài toán, nhãn, metric, split/CV, seed, giới hạn chạy và chống leakage.
- [x] Mỗi nhóm kỹ thuật có Markdown lý thuyết/công thức, code và Markdown phân tích.
- [x] Các score và p-value dùng trong lập luận truy được từ biến Python và output hoặc bảng CSV do notebook sinh.
- [x] Báo cáo tổng hợp so sánh, thảo luận và nêu hạn chế dựa trên số liệu của hai phần.
- [x] Tài liệu tham khảo và ghi nhận hỗ trợ trong book.
- [x] Kiểm chứng từ bản sao nguồn và môi trường Python 3.11 tách riêng trên Windows x64 ngày 02/12/2026. Tải lại dữ liệu và tài nguyên bằng helper. 12 tests đạt, 6 notebook chạy từ đầu, 9 trang HTML qua kiểm tra liên kết và hình. Kết quả chính đối chiếu khớp với báo cáo.
- [x] Rà lại nội dung ngày 05/12/2026. Chạy lại 6 notebook, 12 tests và kiểm tra 9 trang HTML. 93 bảng đối chiếu khớp với lần chạy trước sau khi bỏ cột thời gian và loại các bảng nhật ký nguồn. Phép so sánh scaler mới ở chương 02 có đủ 20 lượt fit.
- [x] Đưa lịch sử commit chứa hai phần lên repository cá nhân.
- [x] [GitHub Pages](https://phuctran33.github.io/DataMining_InvidualProj/) đã xuất bản cả hai phần. Đã mở cả 9 trang công khai của bản deploy ngày 05/12/2026.
- [ ] Sinh viên đọc, chạy lại phần cần ôn và tự trình bày khi vấn đáp.
- [ ] Nộp một link Pages trên Moodle đúng hạn.

## Phần (a) — bảng, 30%

### Dữ liệu và EDA — notebook 00, 01

- [x] Kiểm tra ≥ 10 thuộc tính, ≥ 10.000 record, số + phân loại, ≥ 1 cột thiếu ≥ 5%.
- [x] Profile ban đầu, missing table/matrix, heatmap Pearson/Spearman.
- [x] Kiểm định từng cột số: Shapiro-Wilk với n ≤ 5.000, D'Agostino-Pearson với n > 5.000; n là số hữu hạn của từng cột.
- [x] Diễn giải p-value/underflow, Holm bổ sung, histogram/boxplot/Q–Q và khuyến nghị scaling chưa áp dụng.
- [x] Hai heatmap, n từng cặp, cặp |r| > 0,9, scatterplot, quan hệ tổng–thành phần và khuyến nghị dư thừa/leakage.
- [x] Little's MCAR test ML–EM: statistic, df, p-value, patterns, hội tụ và giới hạn MCAR/MAR/MNAR.
- [x] Kiểm chứng Little với airquality/naniar, nghiệm giải tích và đổi đơn vị; kiểm tra raw hash/tbd.
- [x] Bảng khuyến nghị dựa trên số liệu; nguồn, tài liệu đọc code và báo cáo Module 1.

### Tiền xử lý — notebook 02

- [x] Mean, median, mode, kNN với k ∈ {3,5,10}, MICE.
- [x] Cùng mask khoảng 10% MCAR bổ sung trên giá trị quan sát, RMSE và lựa chọn theo NRMSE.
- [x] Ngoại lai: IQR, Z-score, Isolation Forest contamination ∈ {0,01;0,05;0,1}.
- [x] LOF n_neighbors ∈ {10,20,50}, kiểm tra điểm trùng, DBSCAN và lý giải siêu tham số.
- [x] Tỉ lệ outlier từng phương pháp, Jaccard, KS trước/sau và giới hạn p-value.
- [x] Min-Max, Z-score, Robust, Quantile uniform và violin plot từng cột.
- [x] So sánh bốn scaler bằng F1-macro trên cùng 5 Group CV folds và báo số vòng tối ưu.
- [x] Brown–Forsythe (Levene dùng median) theo Genre và giải thích cách chọn nhóm.
- [x] One-Hot, Ordinal, Target Encoding dùng group CV, Binary cho cột > 20 giá trị, Frequency.
- [x] VIF cho từng cách encoding, xử lý hằng số/phụ thuộc tuyến tính.

### Đặc trưng và đánh giá — notebook 03

- [x] ANOVA F-test số, chi-square phân loại, Mutual Information.
- [x] Random Forest và Gradient Boosting feature importance, RFE theo block với CV.
- [x] PCA, t-SNE trên mẫu phân tầng development để trực quan.
- [x] Đánh giá 5-fold group CV F1-macro theo số đặc trưng, đồ thị và test riêng.
- [x] [Nâng cao] SMOTE, ADASYN, Random Under-sampling trong train fold, test giữ phân phối gốc.
- [x] [Nâng cao] Macro Precision, Recall, F1, AUC-ROC OvR và giải thích nguy cơ resampling trước split.

## Phần (b) — văn bản, 30%

### Dataset và EDA — notebook 00, 04

- [x] Chương 00 và 04 kiểm tra AG News, nguồn Hugging Face cố định, 14.000 mẫu sau lọc và 4 nhãn.
- [x] Mục 4.1 có độ dài từ/ký tự, ECDF, Mann–Whitney U từng cặp, Holm và rank-biserial.
- [x] Mục 4.2 có word cloud, top-50 từ mỗi lớp, TTR toàn lớp và TTR trên cùng số token.
- [x] Mục 4.3 có Zipf log-log, đường dốc −1 tham chiếu và độ dốc theo dải hạng.

### Tiền xử lý và tác động — notebook 06

- [x] Mục 6.1–6.2 kiểm tra dữ liệu gốc, thực hiện lowercase, HTML, URL, mention, hashtag, ký tự đặc biệt, số và whitespace.
- [x] Mục 6.2 đo thay đổi vocabulary, độ dài từ/ký tự và số dòng bị tác động sau từng bước.
- [x] Mục 6.3 so Word, Sentence, Character, BPE theo vocabulary size, OOV test và độ dài token.
- [x] Mục 6.4 đo vocabulary, MI từ–nhãn và Naive Bayes trước/sau bỏ stopwords.
- [x] Mục 6.5 so Porter, Snowball, WordNet theo collision rate và Logistic Regression 5-fold CV.
- [x] Mục 6.6 có BoW, TF-IDF đến n-gram bậc 1, 2, 3 và Word2Vec học trên train.
- [x] Mục 6.6 đo số chiều, sparsity, cosine cùng/khác lớp, t-SNE 2D và silhouette theo nhãn thật.
- [x] Mục 6.7 so sánh TF-IDF và Sentence Transformer bằng KMeans silhouette và Linear SVM trên cùng mẫu train/test.

Dòng vector hóa gồm silhouette và Sentence Transformer, chiếm 10% tổng
điểm. Đề không chia số điểm riêng cho từng kỹ thuật trong dòng đó.
So sánh nâng cao ở mục 6.7 dùng KMeans và Linear SVM trên cùng tập dữ liệu.
