# Đồ án cá nhân — Tiền xử lý dữ liệu

| Thông tin | Nội dung |
| --- | --- |
| Họ tên | TODO |
| MSSV | TODO |
| Lớp | TODO |
| GitHub repository | [phuctran33/DataMining_InvidualProj](https://github.com/phuctran33/DataMining_InvidualProj) |
| Jupyter Book / GitHub Pages | TODO: cập nhật sau khi deploy |
| Phần (a) | Dữ liệu bảng — Video Game Sales with Ratings |
| Phần (b) | Văn bản — TODO: chọn dataset ≥ 10.000 mẫu, ≥ 2 nhãn |

Đề bài: [Tiền xử lý dữ liệu — HCMUS](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/).
Sản phẩm nộp là **một link Jupyter Book trên GitHub Pages**, từ repository cá nhân
chứa cả code và nguồn book. Cả phần (a) và phần (b) đều bắt buộc.

**Trạng thái:** bộ khung để bắt đầu làm. Notebook 00 tải và kiểm tra dữ liệu;
notebook 01 có các bước khảo sát ban đầu. Các bảng rỗng và ô TODO là phần cần tự
triển khai, chạy thí nghiệm và phân tích, không phải kết quả đã hoàn thành.

## Cấu trúc

```text
dm_invi_proj/
├── README.md
├── requirements.txt                 # môi trường chính, Python 3.11
├── requirements-text.txt            # thư viện bổ sung khi bắt đầu phần văn bản
├── .github/workflows/book.yml       # build, chạy notebook và deploy Pages
├── book/
│   ├── _config.yml                  # Jupyter Book v1, thực thi notebook khi build
│   ├── _toc.yml
│   ├── index.md
│   ├── references.md
│   └── notebooks/
│       ├── 00_data_preparation.ipynb
│       ├── 01_EDA_tabular.ipynb
│       ├── 02_preprocessing_tabular.ipynb
│       ├── 03_feature_selection_tabular.ipynb
│       ├── 04_EDA_text.ipynb
│       ├── 05_preprocessing_text.ipynb
│       └── 06_discussion.ipynb
├── src/                             # helper Python dùng lại từ notebook
│   ├── paths.py
│   └── data.py
├── data/
│   ├── raw/                         # CSV gốc; bỏ qua trong Git
│   └── processed/                   # dữ liệu đã xử lý; bỏ qua trong Git
├── outputs/
│   ├── figures/
│   └── tables/
├── docs/
│   ├── requirements-checklist.md
│   └── dataset-notes.md
└── scripts/check_template.py        # kiểm tra notebook và mục lục
```

## Cài môi trường trên Windows / PowerShell

Chạy tại thư mục gốc project. Dùng đường dẫn Python trực tiếp để không cần thay đổi
execution policy của PowerShell.

Trên máy hiện tại, lệnh `python` trỏ vào MSYS. Dùng CPython Windows 3.11 có sẵn
để tạo môi trường với các binary wheel tương thích (môi trường `.venv` đã được
chuẩn bị trong lần setup này):

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name python3 --display-name "Data Mining (.venv)"
```

Project cố định **Jupyter Book 1.0.4.post1**, dùng `_config.yml` và `_toc.yml`.
Giữ phiên bản trong requirements để các lệnh build dưới đây tương thích.
Trên máy Windows khác, có thể thay dòng tạo môi trường bằng
`py -3.11 -m venv .venv` nếu Python Launcher đã nhận Python 3.11.

Khi bắt đầu phần văn bản:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-text.txt
```

Sau đó bổ sung bước cài thư viện văn bản này vào workflow, và đặt code tải dataset,
NLTK resources hoặc model cần thiết vào notebook chuẩn bị dữ liệu/helper.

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

## Làm việc và build book

```powershell
.\.venv\Scripts\jupyter-lab.exe
```

Chọn kernel **Data Mining (.venv)** và làm theo thứ tự notebook 00 → 06.
Mỗi notebook tự đọc dữ liệu và khai báo biến của mình. Các hàm dùng lại đặt trong
`src/`; các chương phân tích và báo cáo vẫn là notebook.

```powershell
.\.venv\Scripts\python.exe scripts/check_template.py
.\.venv\Scripts\jupyter-book.exe build book --all --warningiserror
.\.venv\Scripts\python.exe -m http.server 8000 --directory book/_build/html
```

Mở `http://localhost:8000`. Build thực thi lại notebook, không cho phép bỏ qua lỗi
runtime. Dừng server bằng Ctrl+C. Trên Linux/macOS dùng `python`, `jupyter-book`
và `jupyter-lab` trong môi trường đã kích hoạt.

## Sau khi tạo GitHub repository

Tạo **repo public rỗng** (chưa thêm README hoặc .gitignore trên GitHub). Điền URL
thực tế vào lệnh bên dưới. Chỉ cần làm sau khi bạn đã tạo repo:

```powershell
git init -b main
git add .
git commit -m "Set up preprocessing project and Jupyter Book template"
git remote add origin https://github.com/phuctran33/DataMining_InvidualProj.git
git push -u origin main
```

Trong GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
Workflow build trên pull request; push vào `main` sẽ build và deploy Pages.
Nếu lần chạy đầu chưa bật Pages, bật xong rồi chạy lại workflow trong tab Actions.
Địa chỉ thường là `https://YOUR_USERNAME.github.io/YOUR_REPO/`.
Cập nhật README bằng link thật và duy trì lịch sử commit qua từng phần đồ án.

Trước khi nộp: hoàn thiện [checklist](docs/requirements-checklist.md), tìm các TODO
còn lại, build lại từ đầu, kiểm tra book đã xuất bản và nộp link Pages trên Moodle.

## Tài nguyên ngoài

- [Đề bài và rubric](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/)
- [Dataset bảng](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings)
- [Jupyter Book v1](https://jupyter-book.readthedocs.io/v1/intro.html)
- [Hướng dẫn GitHub Pages cho book](https://jupyter-book.readthedocs.io/v1/publish/gh-pages.html)
- Dataset văn bản: TODO
- Các nguồn công thức/code: bổ sung tại `book/references.md`.
