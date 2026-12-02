# Rà soát căn cứ lập luận của notebook EDA

Ngày: 25/10/2026. Phạm vi: toàn bộ book/01_EDA_tabular.ipynb theo thứ tự đọc.
Đã giữ cấu trúc 28 cell, kiểm tra cả các hàm hỗ trợ thống kê.

## Quy tắc áp dụng

- Phân biệt metadata có nguồn, quy ước phân tích, quan sát từ CSV và giả thuyết.
- Nhận xét về dữ liệu phải đi sau bảng/hình tương ứng; số liệu được tính từ biến Python.
- Không coi kiểm tra tính toán là kiểm chứng giả định thống kê hoặc độ đúng của dữ liệu thực tế.
- Khuyến nghị xử lý chưa được thử phải ghi là cần đánh giá, không tuyên bố đã cải thiện mô hình.

## Những chỗ đã sửa hoặc bổ sung

| Mục | Vấn đề trong cách diễn đạt cũ | Sửa và căn cứ hiện tại |
| --- | --- | --- |
| Mở đầu | Không phân biệt đủ rõ nguồn, dữ liệu và kết luận | Ghi phạm vi theo file/hash và quy tắc đọc lập luận |
| 1.1 | Nguồn được dẫn nhưng ý nghĩa thuộc tính/giới hạn chưa truy vết cụ thể | Đối chiếu metadata Kaggle bản mở rộng và bản VGChartz gốc; không kế thừa bộ lọc/số dòng bản gốc |
| 1.1 | tbd có thể được xem như kết luận chỉ từ việc parse thất bại | Giữ bảng token trước diễn giải; thêm ví dụ Metacritic chính thức hỗ trợ ý nghĩa thiếu điểm, không suy nguyên nhân lịch sử |
| 1.2 | Lưu ý và loại thang đo lẫn với kết luận EDA | Từ điển không chứa kết luận về đuôi/tổng; điểm xấp xỉ khoảng ghi là quy ước; Count dùng số người theo mô tả nguồn |
| 1 | Tên lặp được hiểu quá nhanh là cùng game trên nhiều nền tảng | Thêm bảng ví dụ và đếm số chuỗi tên có nhiều platform; không coi chuỗi giống nhau là bằng chứng nhận diện thực thể |
| 1 | Chưa có kiểm tra để hỗ trợ mô tả năm/count là giá trị nguyên được ghi | Thêm n quan sát, số không nguyên và số âm cho năm/count |
| 1 | Nêu lịch phát hành dự kiến/lỗi cập nhật như lời giải thích | Bỏ suy đoán nguyên nhân năm sau 2016; chỉ yêu cầu đối chiếu nguồn từng dòng |
| 2 | Tên game phổ biến được dùng để hỗ trợ độ đúng của cực trị | Chỉ dùng tên để truy vết; chưa xác minh doanh số ngoài CSV |
| 2 | Số 0/độ chính xác ghi số được gán nguyên nhân làm tròn | Đếm số 0 và phần trăm trên lưới 0,01; không kết luận quy trình tạo số hoặc ý nghĩa mọi số 0 |
| 2 | So sánh điểm có thể bị đọc thành so cặp cùng game | Ghi rõ hai phân phối biên có nhóm quan sát khác nhau |
| 2 | Đuôi/mức lệch được nhận xét định tính | In mean/median, Q99, skewness, kurtosis và max trước nhận xét; giới hạn ở mô tả mẫu |
| 3 | Tất cả dùng một loại test được nói như mặc định | Hiển thị số test thực sự dùng và khoảng n hợp lệ của từng biến |
| 3 | P nhỏ/biến gần hình chuông có thể bị coi là mức lệch tương đương/đã chuẩn | Đọc cùng moment/Q–Q, tách kích thước lệch và quyết định kiểm định, nêu giả định độc lập/liên tục |
| 3 | Hàm hiển thị tự gán p=0 một cận số cụ thể | Chỉ báo underflow; log10(p) hoặc cận được tính riêng mới hỗ trợ phát biểu số học |
| 4 | Khác dấu Pearson/Spearman bị giải thích bằng cực trị/thị hiếu khi chưa tách tác động | Bỏ kết luận nguyên nhân; kiểm tra Pearson trên hạng khớp Spearman, bảng số 0 và hình mật độ hạng |
| 4 | Sai lệch tổng nhỏ tuyệt đối được hiểu là nhỏ mọi trường hợp | Tính cả median/Q95/max tương đối và n đối chiếu; vẽ toàn bộ miền sai lệch |
| 4 | Quan hệ gần tổng được gọi là đẳng thức/cách tác giả thu thập | Chỉ kết luận quan hệ đo được trong CSV; không xác nhận thuật toán nguồn hay nguyên nhân làm tròn |
| 5 | Score/count cùng thiếu có thể bị xem là đủ bác bỏ MCAR | Nêu rõ cùng thiếu vẫn có thể MCAR; bảng trạng thái không là kiểm định cơ chế |
| 5 | Chênh median giữa nhóm bị đọc thành khác biệt có ý nghĩa thống kê | Ghi là mô tả mẫu; không tuyên bố kiểm định hai nhóm khi chưa chạy |
| 5 | Không rõ mẫu số theo năm và ảnh hưởng ngưỡng nhóm | Hiển thị bảng năm/nền tảng, số dòng biết/thiếu năm; ngưỡng n chỉ dành cho hình |
| 5 | Complete-case deletion được nói chung chung | Đếm trực tiếp số dòng đủ mọi cột và đủ bốn trường review |
| 5.4 | Kiểm chứng Little chỉ được nêu bằng tài liệu/test bên ngoài | Chạy airquality trong notebook, in giá trị tính và giá trị công bố rồi đối chiếu |
| 5.4 | Cấu hình tập biến có thể bị hiểu là nghiên cứu đăng ký trước | Ghi lý do và phạm vi hai cấu hình, không tuyên bố đăng ký trước |
| 5.4 | Hội tụ EM/condition hoặc p cực nhỏ có thể bị coi là xác nhận mô hình | Tách chẩn đoán tính toán, đóng góp pattern và suy luận có điều kiện theo chi-square tham chiếu |
| 6 | “Bỏ complete cases” sai nghĩa, nguy cơ được trình bày như hiệu ứng mô hình đã xảy ra | Sửa thành chỉ giữ complete cases; mỗi khuyến nghị có vị trí bằng chứng và giới hạn |
| Kết luận | EDA toàn CSV có thể bị gọi là đánh giá trên test chưa thấy; thời gian bị gọi benchmark | Nêu giới hạn test sau khám phá và ý nghĩa thời gian trôi qua giữa hai cell |

## Điều vẫn chưa được chứng minh

- Nguyên nhân thiếu của từng bản ghi, MAR hay MNAR.
- Độ đúng ngoài CSV của doanh số cực lớn, năm sau mốc tên file và thực thể sau các tên trùng.
- Mẫu đại diện toàn thị trường hoặc mọi dòng độc lập.
- Làm tròn là nguyên nhân của số 0/sai lệch tổng.
- Nguyên nhân riêng làm Pearson và Spearman khác dấu.
- Kỹ thuật tiền xử lý nào cải thiện F1, scaler/encoder/imputer nào tốt nhất.

Đây là các giới hạn cần ghi nhận, không điền thêm một lời giải thích nghe hợp lý để thay cho bằng chứng.
Các lệnh kiểm chứng và kết quả thực thi cập nhật trong eda-implementation-report.md.
