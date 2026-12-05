# Tiền xử lý dữ liệu

**Sinh viên:** Trần Thiên Phúc · **MSSV:** 24127506

Đồ án cá nhân môn Khai thác dữ liệu và ứng dụng, HCMUS.

Nếu xóa tất cả game thiếu review thì tập dữ liệu còn lại có thay đổi nhiều không?
Nếu hai bản tin nói cùng một việc bằng những từ khác nhau thì cách biểu diễn nào
nhìn ra điểm giống nhau? Hai phần của đồ án lấy những câu hỏi này làm điểm bắt đầu.

- **Dữ liệu bảng.** Video Game Sales with Ratings có 16.719 bản ghi. Chương 01 xem
  phân phối, tương quan và ô thiếu. Chương 02–03 thử các cách xử lý và đánh giá
  bài toán phân loại thể loại game đã phát hành.
- **Văn bản.** AG News cung cấp tin tiếng Anh theo bốn chủ đề. Chương 04 khảo sát
  độ dài và tần suất từ. Chương 06 xem mỗi bước làm sạch tác động đến dữ liệu ra sao,
  rồi so tokenization và cách biểu diễn.

[Chương chuẩn bị dữ liệu](00_data_preparation.ipynb) giải thích cách lấy mẫu và
chia tập. [Báo cáo](report.md) đặt các kết quả cạnh nhau để xem lựa chọn nào phù
hợp với từng mục tiêu. [Repository](https://github.com/phuctran33/DataMining_InvidualProj)
· [Đề đồ án](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/preprocessing/).

## Thiết kế tái lập

- Python 3.11, thư viện ghim trong `requirements-text.txt` và `requirements.txt`, seed mặc định 42.
- Chương 00 tải hai nguồn công khai, kiểm tra điều kiện và lưu SHA-256 để đối chiếu dữ liệu.
- Các notebook tự đọc dữ liệu từ file, không dựa vào biến của notebook trước.
- Build thực thi lại code và dừng khi có lỗi runtime.
- Dữ liệu gốc nằm ngoài Git; nguồn và cách tải có trong README và notebook 00.

Đối chiếu tiến độ với `docs/requirements-checklist.md` trong repository.
