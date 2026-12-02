# Dữ liệu kiểm chứng Little's test

`airquality.csv` là bản CSV của dataset `datasets::airquality` trong R (153 dòng,
6 biến; quan trắc chất lượng không khí New York 1973). File nhỏ này chỉ dùng làm
fixture kiểm chứng thuật toán; không phải dataset của đồ án.

- [Mô tả của R](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/airquality.html).
- [Bản CSV từ Rdatasets](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/datasets/airquality.csv).
- [Kết quả tham chiếu naniar](https://naniar.njtierney.com/reference/mcar_test.html):
  chi-square ≈ 35,1; df = 14; p ≈ 0,00142; 4 missing patterns.

Kiểm tra dùng sai số phù hợp với độ làm tròn của kết quả công bố, đồng thời có
bài toán hai biến có nghiệm giải tích và kiểm tra bất biến đổi đơn vị trong unittest.
