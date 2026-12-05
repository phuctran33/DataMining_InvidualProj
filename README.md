# Đồ án cá nhân — Tiền xử lý dữ liệu

| Thông tin | Nội dung |
| --- | --- |
| Họ tên | Trần Thiên Phúc |
| MSSV | 24127506 |
| GitHub repository | [phuctran33/DataMining_InvidualProj](https://github.com/phuctran33/DataMining_InvidualProj) |
| Jupyter Book | [phuctran33.github.io/DataMining_InvidualProj](https://phuctran33.github.io/DataMining_InvidualProj/) |
| Phần (a) | Dữ liệu bảng — Video Game Sales with Ratings |
| Phần (b) | Văn bản — AG News, 14.000 mẫu và 4 nhãn |

Đề bài: [Tiền xử lý dữ liệu — HCMUS](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/).
Sản phẩm nộp là **một link Jupyter Book trên GitHub Pages**, từ repository cá nhân
chứa cả code và nguồn book. Cả phần (a) và phần (b) đều bắt buộc.

Phần bảng khảo sát dữ liệu bán game và thử dùng thông tin đã có sau phát hành
để đoán thể loại. Các chương [EDA](book/01_EDA_tabular.ipynb),
[tiền xử lý](book/02_preprocessing_tabular.ipynb) và
[chọn đặc trưng](book/03_feature_selection_tabular.ipynb) giải thích các bước
từ đọc CSV đến chấm điểm trên test. Cross-validation chia theo nhóm tên game.

Phần văn bản dùng AG News để so sánh cách làm sạch, tách từ và biểu diễn tin.
Sau khi lọc trùng, bài lấy 12.000 tin train và 2.000 tin test, cân bằng bốn
chủ đề. Xem [EDA văn bản](book/04_EDA_text.ipynb),
[tiền xử lý và vector hóa](book/06_text_preprocessing.ipynb) và
[báo cáo tổng hợp](book/report.md).

## Cấu trúc

```text
dm_invi_proj/
├── README.md
├── requirements.txt                 # thư viện phần bảng, Python 3.11
├── requirements-text.txt            # môi trường đầy đủ cho cả hai phần
├── .github/workflows/book.yml       # build, chạy notebook và deploy Pages
├── book/
│   ├── _config.yml                  # Jupyter Book v1, thực thi notebook khi build
│   ├── _toc.yml
│   ├── index.md
│   ├── 00_data_preparation.ipynb
│   ├── 01_EDA_tabular.ipynb
│   ├── 02_preprocessing_tabular.ipynb
│   ├── 03_feature_selection_tabular.ipynb
│   ├── 04_EDA_text.ipynb
│   ├── 06_text_preprocessing.ipynb
│   ├── report.md
│   └── references.md
├── src/                             # helper Python dùng lại từ notebook
│   ├── paths.py
│   ├── data.py
│   ├── eda.py                       # thống kê, normality và correlation
│   ├── mcar.py                      # Little's test bằng ML–EM, có diagnostics
│   ├── tabular.py                   # bài toán Genre, group split và encoding
│   ├── preprocessing.py             # so sánh các kỹ thuật tiền xử lý
│   ├── feature_selection.py         # xếp hạng biến, CV và tái cân bằng
│   ├── text_data.py                 # tải AG News, lọc trùng và lấy mẫu
│   ├── text_preprocessing.py        # chuẩn hóa và tách từ
│   └── text_experiments.py          # tokenization, CV và vector hóa
├── tests/
│   ├── test_*.py                    # kiểm chứng thống kê và tiền xử lý
│   └── fixtures/                    # airquality nhỏ để đối chiếu kết quả công bố
├── data/
│   ├── raw/                         # CSV gốc; bỏ qua trong Git
│   └── processed/                   # dữ liệu đã xử lý; bỏ qua trong Git
├── outputs/
│   ├── figures/
│   └── tables/
├── docs/
│   ├── requirements-checklist.md
│   └── dataset-notes.md
└── scripts/
    ├── check_template.py            # kiểm tra notebook và mục lục
    ├── check_built_book.py          # kiểm tra liên kết và hình đã build
    └── run_eda.py                   # chạy EDA và lưu outputs để đọc trong IDE
```

## Cài môi trường trên Windows / PowerShell

Chạy tại thư mục gốc project. Dùng đường dẫn Python trực tiếp để không cần thay đổi
execution policy của PowerShell.

Trên máy hiện tại, lệnh `python` trỏ vào MSYS. Dùng CPython Windows 3.11 có sẵn
để tạo môi trường với các binary wheel tương thích (môi trường `.venv` đã được
chuẩn bị trong lần setup này):

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-text.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name python3 --display-name "Data Mining (.venv)"
```

Project cố định **Jupyter Book 1.0.4.post1**, dùng `_config.yml` và `_toc.yml`.
Giữ phiên bản trong requirements để các lệnh build dưới đây tương thích.
Trên máy Windows khác, có thể thay dòng tạo môi trường bằng
`py -3.11 -m venv .venv` nếu Python Launcher đã nhận Python 3.11.

File `requirements-text.txt` bao gồm môi trường bảng và PyTorch CPU để học
Word2Vec và chạy Sentence Transformer. Lần cài đầu cần tải wheel CPU.
Lần chạy đầu phần văn bản tự tải AG News, WordNet và MiniLM đã ghim vào
`data/raw/`. Riêng phép so MiniLM và TF-IDF dùng cùng 4.000 tin train và
1.000 tin test để giới hạn thời gian CPU.

## Chuẩn bị dữ liệu

Nguồn công khai: [Video Game Sales with Ratings — rush4ratio / Kaggle](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings).

```powershell
.\.venv\Scripts\python.exe -m src.data
```

Lệnh tải ZIP công khai, chỉ lấy CSV dự kiến và tạo manifest có SHA-256.
Notebook `00_data_preparation.ipynb` gọi cùng helper nên có thể chuẩn bị dữ liệu
tự động trên máy mới khi build. Nếu Kaggle yêu cầu đăng nhập hoặc endpoint thay đổi,
tải thủ công, giải nén và đặt file sau vào `data/raw/` rồi chạy lại:

```text
Video_Games_Sales_as_at_22_Dec_2016.csv
```

Có thể dùng ZIP tải sẵn:

```powershell
.\.venv\Scripts\python.exe -m src.data --archive "C:\path\archive.zip"
```

CSV kiểm tra ngày 24/10/2026 có **16.719 dòng, 16 cột**. Các cột như Critic_Score,
User_Score, Developer và Rating thiếu hơn 5%. Helper kiểm tra lại điều kiện mỗi
lần chạy; không coi số liệu ghi trong README là kết quả thay cho notebook.
Xem [ghi chú dataset](docs/dataset-notes.md) về `tbd`, đơn vị doanh số và leakage.

### AG News

[Dataset card AG News](https://huggingface.co/datasets/fancyzhx/ag_news) công bố
120.000 dòng train và 7.600 dòng test với bốn nhãn. Chương 00 kiểm tra dữ liệu
sau khi tải và cách lấy 14.000 mẫu. Chương 04 lưu audit, SHA-256 và chỉ mục gốc
của mẫu vào `outputs/tables/text_*`. Chương 06 lưu các bảng so sánh và hình
trong `outputs/figures/text_*`. Raw Parquet và WordNet nằm ngoài Git.

## Làm việc và build book

```powershell
.\.venv\Scripts\jupyter-lab.exe
```

Chọn kernel **Data Mining (.venv)**. Đọc các chương 00–06 theo mục lục.
Có thể chạy **Run All** riêng từng chương. Các notebook tự đọc dữ liệu và tái tạo
thiết kế thí nghiệm. Kết quả chương 02 và 03 được xuất vào
`outputs/tables/preprocessing_*`, `outputs/tables/features_*` và các file tương ứng
trong `outputs/figures/`. File `features_split_membership.csv` ghi nhóm, tập và fold
theo chỉ mục dòng CSV. Hai chương có thể mất vài phút do điền khuyết,
so sánh scaler và chạy CV.

Chạy riêng EDA và lưu outputs vào notebook để đọc trong IDE:

```powershell
.\.venv\Scripts\python.exe scripts/run_eda.py
```

Kiểm chứng thuật toán trước khi đọc kết luận:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Little's test tự cài bằng NumPy/SciPy, đối chiếu dataset `airquality` với kết quả
`naniar::mcar_test`, thêm nghiệm giải tích hai biến, bất biến đổi đơn vị và đầu vào
không hợp lệ. Không cần thêm thư viện ngoài requirements hiện có cho EDA.
Xem [báo cáo triển khai](docs/eda-implementation-report.md) và
[hướng dẫn đọc code](docs/eda-reading-guide.md).
Các nhận xét đã được rà toàn bộ theo thứ tự bằng chứng; xem
[báo cáo rà soát lập luận](docs/eda-review-notes.md) để biết nhận định nào được bỏ,
viết lại hoặc bổ sung phép đối chiếu và những gì vẫn chưa được chứng minh.

Các bảng/hình sinh ra nằm tại `outputs/tables/eda_*`, `outputs/figures/eda_*` và trong
notebook đã chạy. `eda_audit.json` ghi hash raw trước/sau, kích thước và kết quả chính.
Giá trị p bằng 0 do underflow được chú thích; không diễn giải là xác suất bằng 0.

```powershell
.\.venv\Scripts\python.exe scripts/check_template.py
.\.venv\Scripts\jupyter-book.exe build book --all --warningiserror
.\.venv\Scripts\python.exe scripts/check_built_book.py
.\.venv\Scripts\python.exe -m http.server 8000 --directory book/_build/html
```

Mở `http://localhost:8000`. Build thực thi lại notebook và dừng khi có lỗi.
Dừng server bằng Ctrl+C. Trên Linux x86-64 dùng `python`, `jupyter-book` và
`jupyter-lab` trong môi trường đã kích hoạt. File requirements dùng wheel
PyTorch CPU của Windows/Linux x86-64.

## Xuất bản và nộp bài

Repository cá nhân đã được tạo. Trong **Settings → Pages → Build and deployment**,
chọn nguồn **GitHub Actions**. Workflow kiểm tra notebook, chạy tests và build
HTML. Khi chạy trên nhánh `main`, workflow dùng chính bản HTML đó để deploy.
Nếu Pages được bật sau lần chạy đầu, chạy lại workflow **Build Jupyter Book**
trên `main`.

Sau khi deploy, mở link Pages và kiểm tra các chương 00–06 cùng trang báo cáo.
Nộp một link Pages trên Moodle và giữ link hoạt động đến hết kỳ chấm.
Xem [checklist](docs/requirements-checklist.md) để theo dõi xác minh và xuất bản.

## Tài nguyên ngoài

- [Đề bài và rubric](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- [Dataset bảng](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings)
- [Jupyter Book v1](https://jupyter-book.readthedocs.io/v1/intro.html)
- [Hướng dẫn GitHub Pages cho book](https://jupyter-book.readthedocs.io/v1/publish/gh-pages.html)
- [AG News — Hugging Face](https://huggingface.co/datasets/fancyzhx/ag_news)
- [Tài liệu tham khảo và ghi nhận hỗ trợ](book/references.md).
