# Checklist theo đề — 24/10/2026

Nguồn: https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/

`[x]` chỉ đánh dấu phần đã có trong scaffold; các thí nghiệm chưa làm vẫn để `[ ]`.

## Chung — 40%

- [x] Một nguồn book trong cùng project, các chương phân tích/báo cáo là notebook.
- [x] Python 3.11, requirements ghim phiên bản, hướng dẫn cài/build.
- [x] Notebook tải dữ liệu bằng helper và kiểm tra điều kiện phần (a).
- [x] .gitignore cho raw/processed/build/credentials; không push CSV gốc.
- [x] Workflow chạy notebook, build và deploy GitHub Pages sau khi kết nối repo.
- [ ] Họ tên, MSSV, lớp, link repo và Pages thật trong README/book.
- [ ] Chốt bài toán, nhãn, metric, split/CV, seed, ngân sách chạy và chống leakage.
- [ ] Mỗi kỹ thuật: markdown lý thuyết/công thức → code → markdown phân tích.
- [ ] Mọi score/p-value có biến Python và output; hình/bảng sinh từ code.
- [ ] Hoàn thiện chương tổng hợp: so sánh, thảo luận, hạn chế, kết luận dựa trên số liệu.
- [ ] Trích dẫn nguồn, ghi nhận hỗ trợ; hiểu và giải thích được code khi vấn đáp.
- [ ] Lịch sử commit theo tiến độ; build sạch từ đầu trên môi trường mới.
- [ ] Pages public hoạt động ổn định; nộp một link Pages trên Moodle đúng hạn.

## Phần (a) — bảng, 30%

### Dữ liệu và EDA — notebook 00, 01

- [x] Kiểm tra ≥ 10 thuộc tính, ≥ 10.000 record, số + phân loại, ≥ 1 cột thiếu ≥ 5%.
- [x] Profile ban đầu, missing table/matrix, heatmap Pearson/Spearman.
- [x] Khung kiểm định từng cột số: Shapiro-Wilk với n ≤ 5.000, D'Agostino-Pearson với n > 5.000.
- [ ] Diễn giải p-value, kiểm tra phân phối bằng hình và đề xuất scaling.
- [ ] Chỉ ra cặp |r| > 0,9 và phương án xử lý đa cộng tuyến.
- [ ] Little's MCAR test: statistic, df, p-value, giả định và diễn giải MCAR/MAR/MNAR.

### Tiền xử lý — notebook 02

- [ ] Mean, median, mode, kNN với k ∈ {3,5,10}, MICE.
- [ ] Cùng mask 10% MCAR bổ sung trên giá trị quan sát; RMSE so sánh, chọn có lý giải.
- [ ] Ngoại lai: IQR, Z-score, Isolation Forest contamination ∈ {0,01;0,05;0,1}.
- [ ] LOF n_neighbors ∈ {10,20,50}, DBSCAN và lý giải siêu tham số.
- [ ] Tỉ lệ outlier từng phương pháp, giao nhau/Jaccard, KS trước/sau loại outlier.
- [ ] Min-Max, Z-score, Robust, Quantile Transform (uniform hoặc normal); violin plots.
- [ ] Levene test để đánh giá phương sai nếu phù hợp; giải thích cách chọn nhóm.
- [ ] One-Hot, Ordinal, Target Encoding dùng CV, Binary Encoding cho cột > 20 giá trị, Frequency Encoding.
- [ ] VIF cho từng cách encoding, xử lý hằng số/phụ thuộc tuyến tính.

### Đặc trưng và đánh giá — notebook 03

- [ ] ANOVA F-test số, chi-square phân loại, Mutual Information.
- [ ] Random Forest và Gradient Boosting feature importance; RFE với CV.
- [ ] PCA, t-SNE để trực quan; UMAP nếu phù hợp dữ liệu lớn.
- [ ] Đánh giá 5-fold CV F1-score theo số đặc trưng và biểu đồ so sánh.
- [ ] [Nâng cao] SMOTE, ADASYN, Random Under-sampling trong train fold; test giữ phân phối gốc.
- [ ] [Nâng cao] Precision, Recall, F1-macro, AUC-ROC; giải thích không resample trước split.

## Phần (b) — văn bản, 30%

### Dataset và EDA — notebook 00, 04

- [ ] Dataset ≥ 10.000 mẫu và ≥ 2 nhãn, nguồn công khai và mã tải trong notebook/helper.
- [ ] Độ dài từ/ký tự theo nhãn; Mann-Whitney U (nêu cách so sánh nếu nhiều lớp).
- [ ] Word cloud, top-50 từ mỗi lớp; TTR.
- [ ] Zipf log-log plot và nhận xét.

### Tiền xử lý và tác động — notebook 05

- [ ] Lowercase, HTML/URL/mention/hashtag, điều kiện bỏ ký tự đặc biệt/số, whitespace.
- [ ] Từng bước: thay đổi vocabulary và phân phối độ dài.
- [ ] Word, sentence, character, BPE; vocabulary size, test OOV, độ dài token trung bình.
- [ ] Stop words: vocabulary, MI trung bình từ–nhãn, Naive Bayes trước/sau.
- [ ] Porter, Snowball, WordNet; collision rate và Logistic Regression 5-fold CV.
- [ ] BoW, TF-IDF n-gram n ∈ {1,2,3}, Word2Vec học trên train.
- [ ] Số chiều/sparsity, cosine cùng/khác lớp, t-SNE 2D, silhouette score.
- [ ] [Nâng cao] Sentence Transformer vs TF-IDF: KMeans silhouette và Linear SVM.

Đề đánh dấu Sentence Transformer là nâng cao trong nội dung, nhưng rubric phần
văn bản cũng nhắc đến kỹ thuật này. Nên hỏi giảng viên cách chấm nếu bỏ phần đó.
