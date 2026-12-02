# Tiền xử lý dữ liệu

**Sinh viên:** Trần Thiên Phúc · **MSSV:** 24127506

Đồ án cá nhân môn Khai thác dữ liệu và ứng dụng.

```{note}
Các chương 00 đến 03 trình bày thiết kế, EDA, tiền xử lý và đánh giá dữ liệu bảng.
Các chương 04 và 06 khảo sát và tiền xử lý văn bản AG News.
Trang báo cáo tổng hợp kết quả của hai phần.
```

## Phạm vi

- **Phần (a):** dữ liệu bảng — Video Game Sales with Ratings từ Kaggle.
- **Phần (b):** văn bản — AG News, dùng 14.000 tin tiếng Anh thuộc 4 chủ đề.
- **Nguồn:** [repository cá nhân](https://github.com/phuctran33/DataMining_InvidualProj) và [đề đồ án](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/).

## Câu hỏi nghiên cứu

1. Các cơ chế thiếu dữ liệu và ngoại lai ảnh hưởng thế nào đến lựa chọn tiền xử lý?
2. Các chiến lược điền khuyết, chuẩn hóa, mã hóa và chọn đặc trưng khác nhau ra sao?
3. Những thay đổi đó tác động thế nào đến chất lượng mô hình trên cùng thiết kế đánh giá?
4. Làm sạch, tokenization và vector hóa tin tức ảnh hưởng thế nào đến vốn từ, OOV và chất lượng phân loại?

Mỗi kỹ thuật đi từ lý thuyết và công thức đến code, kết quả số và nhận xét.
Trang [báo cáo](report.md) đối chiếu kết quả của hai phần và nêu giới hạn.

## Thiết kế tái lập

- Python 3.11, thư viện ghim trong `requirements-text.txt` và `requirements.txt`, seed mặc định 42.
- Chương 00 tải hai nguồn công khai, kiểm tra điều kiện và ghi SHA-256 để đối chiếu.
- Các notebook tự đọc dữ liệu từ file, không dựa vào biến của notebook trước.
- Build thực thi lại code và dừng khi có lỗi runtime.
- Dữ liệu gốc nằm ngoài Git; nguồn và cách tải có trong README và notebook 00.

Đối chiếu tiến độ với `docs/requirements-checklist.md` trong repository.
