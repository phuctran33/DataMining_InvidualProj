# Tài liệu tham khảo

Ghi rõ tài liệu, phương pháp, đoạn code hoặc mô hình đã tham khảo và vị trí sử dụng.

1. CS Teaching Assistants, HCMUS. [Đề đồ án tiền xử lý dữ liệu](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/).
2. Rush Kirubi (`rush4ratio`). [Video Game Sales with Ratings](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings). Kaggle. Ngày truy cập: 24/10/2026.
3. Jupyter Book. [Tài liệu phiên bản 1](https://jupyter-book.readthedocs.io/v1/intro.html) và [GitHub Pages](https://jupyter-book.readthedocs.io/v1/publish/gh-pages.html).
4. Little, R. J. A. (1988). [A Test of Missing Completely at Random for Multivariate Data with Missing Values](https://doi.org/10.1080/01621459.1988.10478722). JASA, 83(404), 1198–1202. Nguồn công thức thống kê và bậc tự do ở mục 5.4 của EDA.
5. Heiss, A. và nhóm naniar. [mcar_test](https://naniar.njtierney.com/reference/mcar_test.html) và [mã nguồn](https://github.com/njtierney/naniar/blob/master/R/mcar-test.R). Đối chiếu cách cộng thống kê từng pattern và kết quả airquality công bố. Hiện thực Python tại src/mcar.py tự viết, ước lượng ML bằng EM.
6. SciPy 1.15.2. [Shapiro–Wilk](https://docs.scipy.org/doc/scipy-1.15.2/reference/generated/scipy.stats.shapiro.html), [D’Agostino–Pearson](https://docs.scipy.org/doc/scipy-1.15.2/reference/generated/scipy.stats.normaltest.html), [Q–Q plot](https://docs.scipy.org/doc/scipy-1.15.2/reference/generated/scipy.stats.probplot.html). Sử dụng tại mục 3.
7. pandas 2.2.3. [DataFrame.corr](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.DataFrame.corr.html), [skew](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.DataFrame.skew.html), [kurt](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.DataFrame.kurt.html). Thống kê mô tả và pairwise correlation.
8. missingno. [Tài liệu và mã nguồn](https://github.com/ResidentMario/missingno). Ma trận thiếu mục 5.2.
9. R datasets. [airquality](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/airquality.html), CSV từ [Rdatasets](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/datasets/airquality.csv). Chỉ dùng kiểm chứng thuật toán, không phải dữ liệu đồ án.
10. Van Buuren, S. và Groothuis-Oudshoorn, K. (2011). [mice: Multivariate Imputation by Chained Equations in R](https://doi.org/10.18637/jss.v045.i03). Chương 02 áp dụng nguyên tắc chuỗi điều kiện với Bayesian Ridge và mẫu hậu nghiệm.
11. Zhang, X., Zhao, J. và LeCun, Y. (2015). [Character-level Convolutional Networks for Text Classification](https://proceedings.neurips.cc/paper/2015/hash/250cf8b51c773f3f8dc8b4be867a9a02-Abstract.html). Dùng [bản AG News trên Hugging Face](https://huggingface.co/datasets/fancyzhx/ag_news) đã ghim revision trong src/text_data.py.
12. Gregory Smith. [Video Game Sales — nguồn VGChartz gốc](https://www.kaggle.com/datasets/gregorut/videogamesales). Định nghĩa đơn vị triệu bản; không kế thừa số dòng/ngưỡng lọc của bản gốc sang CSV mở rộng.
13. Kaggle. Metadata công khai của [bản mở rộng](https://www.kaggle.com/api/v1/datasets/view/rush4ratio/video-game-sales-with-ratings) và [bản gốc](https://www.kaggle.com/api/v1/datasets/view/gregorut/videogamesales), đối chiếu ngày 25/10/2026. Tác giả bản mở rộng nêu nguồn Metacritic và giới hạn bao phủ nền tảng; đây không phải kiểm chứng nguyên nhân thiếu từng dòng.
14. Metacritic. [Ví dụ chính thức hiển thị tbd khi chưa có điểm](https://www.metacritic.com/game/score/). Hỗ trợ diễn giải token sau khi phát hiện ở mục 1.1; không dùng quy định hiện tại để suy ngược lịch sử thu thập của từng bản ghi năm 2016.
15. scikit-learn 1.6. [Target Encoder](https://scikit-learn.org/1.6/modules/generated/sklearn.preprocessing.TargetEncoder.html), [StratifiedGroupKFold](https://scikit-learn.org/1.6/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) và [Feature selection](https://scikit-learn.org/1.6/modules/feature_selection.html). Chương 02 và 03 dùng quy tắc cross-fitting theo nhóm và chọn đặc trưng trong từng fold.
16. imbalanced-learn. [User guide](https://imbalanced-learn.org/stable/user_guide.html). Cách tạo mẫu SMOTE, ADASYN và Random Under-sampling trong chương 03.
17. NLTK. [Tokenization](https://www.nltk.org/api/nltk.tokenize.html) và [stemming](https://www.nltk.org/api/nltk.stem.html). WordPunct, Punkt, Porter, Snowball và WordNet trong phần B.
18. Hugging Face. [Tokenizers components](https://huggingface.co/docs/tokenizers/components). Bộ tách ByteLevel và mô hình BPE trong chương 06.
19. Mikolov, T. và cộng sự (2013). [Distributed Representations of Words and Phrases and their Compositionality](https://papers.nips.cc/paper_files/paper/2013/hash/9aa42b31882ec039965f3c4923ce9018b-Abstract.html). Công thức Word2Vec skip-gram với negative sampling dùng trong chương 06.
20. Sentence Transformers. [Model card all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). Chương 06 dùng encoder tiền huấn luyện và tokenizer từ revision cố định, thực thi CPU.

## Ghi nhận hỗ trợ

Có sử dụng Codex để hỗ trợ viết code, tổ chức notebook và diễn giải ban đầu ở cả hai phần.
Các kiểm chứng tính toán được ghi tại tests/ và báo cáo triển khai. Sinh viên sẽ tự
đọc, chạy lại và rà soát cách giải thích; việc có kết quả chạy không thay thế trách
nhiệm hiểu và trình bày được phương pháp khi vấn đáp.
