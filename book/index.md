# Tiền xử lý dữ liệu

**Sinh viên:** TODO: Họ tên · **MSSV:** TODO · **Lớp:** TODO

Đồ án cá nhân môn Khai thác dữ liệu và ứng dụng.

```{warning}
Đây là khung làm việc. Các ô TODO, bảng kết quả rỗng và phần (b) chưa chọn
dataset phải được hoàn thiện trước khi nộp. Build được template chưa có nghĩa
là đã hoàn thành các thí nghiệm của đề.
```

## Phạm vi

- **Phần (a):** dữ liệu bảng — Video Game Sales with Ratings từ Kaggle.
- **Phần (b):** văn bản — TODO: chọn dataset phù hợp (≥ 10.000 mẫu, ≥ 2 nhãn).
- **Sản phẩm:** một Jupyter Book, từ chính repository cá nhân, xuất bản trên GitHub Pages.

## Câu hỏi nghiên cứu

1. Các cơ chế thiếu dữ liệu và ngoại lai ảnh hưởng thế nào đến lựa chọn tiền xử lý?
2. Các chiến lược điền khuyết, chuẩn hóa, mã hóa và chọn đặc trưng khác nhau ra sao?
3. Những thay đổi đó tác động thế nào đến chất lượng mô hình trên cùng thiết kế đánh giá?

Mỗi kỹ thuật cần ba phần: lý thuyết và công thức, code và kết quả số,
sau cùng là phân tích dựa trên kết quả thực nghiệm. Điền nhận xét sau khi chạy;
không viết trước kết luận hoặc sao chép score vào markdown thay cho biến Python.

## Thiết kế tái lập

- Python 3.11, thư viện được ghim trong `requirements.txt`, seed mặc định 42.
- Notebook chuẩn bị dữ liệu tải CSV công khai và lưu SHA-256, kích thước, tỉ lệ thiếu.
- Các notebook tự đọc dữ liệu từ file, không dựa vào biến của notebook trước.
- Build thực thi lại code và dừng khi có lỗi runtime.
- Dữ liệu gốc nằm ngoài Git; nguồn và cách tải có trong README và notebook 00.

Đối chiếu tiến độ với `docs/requirements-checklist.md` trong repository.
