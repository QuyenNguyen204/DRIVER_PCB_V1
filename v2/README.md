# DRIVER V2 · 150 × 90 mm · Bản đi dây thử

**Cả ba bản còn hở mạch, chưa được phép sản xuất hoặc cấp điện.** V1 đã mở trong EasyEDA Pro. V2 thêm đối tượng LINE, VIA và linh kiện Bottom, chưa kiểm tra được bằng trình biên tập.

| Bản | Ưu tiên sau công suất và gate | Mạng còn hở / 213 | Nối còn thiếu | Via | Cặp hình học cần rà |
|---|---|---:|---:|---:|---:|
| [V2.1](DRIVER-V2-1.epro2) | Nguồn phụ rồi analog, số, GND | 58 | 108 | 493 | 1163 |
| [V2.2](DRIVER-V2-2.epro2) | Đường dưới 8 mm trước, tăng chi phí đổi lớp | 62 | 85 | 435 | 1404 |
| [V2.3](DRIVER-V2-3.epro2) | Đường công suất dài trước, analog và GND sớm | 74 | 109 | 510 | 1277 |

| Bản | Xem từ mặt trên | Báo cáo |
|---|---|---|
| 1 | [Top](1-Top.svg) · [Bottom](1-Bottom.svg) | [Chân còn hở](open1.csv) · [Khe đồng](gaps1.csv) |
| 2 | [Top](2-Top.svg) · [Bottom](2-Bottom.svg) | [Chân còn hở](open2.csv) · [Khe đồng](gaps2.csv) |
| 3 | [Top](3-Top.svg) · [Bottom](3-Bottom.svg) | [Chân còn hở](open3.csv) · [Khe đồng](gaps3.csv) |

## Cách đọc bản thử

- Đỏ là +85 V từ U5.1 qua tụ và các chân Drain Q2, Q4, Q6, Q8. Cam là các pha. Theo dõi Q4.3/Q5.2 qua U10 đến CN5.3 và Q8.3/Q9.2 qua U15 đến CN5.1. Xám là GND. Màu trong SVG phục vụ đối chiếu, cả hai lớp cùng góc nhìn.
- Tám MOSFET bước 16 mm. Giữ footprint gốc theo yêu cầu. Đặt 40 điện trở ở Bottom, gồm U6/U11/U16/U20, điện trở gate, đầu vào driver, chia áp và nguồn buck. Danh sách trong placement.csv, lớp 2. Giắc tín hiệu ở hai hàng dưới. U5 và CN5 gần vùng công suất.
- Bộ tìm đường dùng lưới 0,1 mm, đoạn 45° hoặc vuông góc. Ghép các chân song song của cảm biến trước. Ưu tiên đường công suất 2,5 mm, thử giảm bề rộng khi bí, có đoạn xuống 0,8 mm và cầu nối chân Hall 0,75 mm. Các nhánh lấy mẫu và bootstrap có thể hẹp hơn. Tín hiệu có thể thu đến 0,18 mm. Via dự kiến 0,35/0,70 mm. Chưa đổ polygon, chưa bảo đảm hồi dòng hình sao, độ rộng, vùng cách ly, tải 6 A trung bình hoặc đỉnh 16 A. Cần biết RMS, thời gian và chu kỳ xung để tính nhiệt.
- Trong open*.csv dấu | phân nhóm chân chưa nối với nhau. Mỗi mạng chia thành k nhóm cần tối thiểu k−1 nối. Kiểm tra bằng giao hình học đoạn đồng, via và pad chữ nhật trên từng lớp. Không thấy giao đồng khác mạng trong mô hình. TP dùng hình bao ước tính, Bottom giả định lật trục X. gaps*.csv liệt kê từng cặp dưới khoảng cách sàng lọc, có thể đếm nhiều lần một vị trí. L và V đánh số từ 0 theo dòng routes*.txt. Đây chưa phải DRC. Quy tắc riêng 1,25 mm giữa pad trần MOSFET chưa được kiểm tự động, khe hiện chỉ 0,54 mm.
- Ưu tiên rà V2.2 vì ít kết nối thiếu và ít via nhất. Kiểm tra GND U23.7, +3.3V, +5V, các chân MCU và JTAG. V2.2 có nhiều cảnh báo khe nhất. V2.1 ít mạng hở hơn nhưng GND thiếu 37 nối. V2.3 chưa nối đủ hồi công suất.
- Import mỗi tệp vào dự án riêng. Kiểm tra 298 linh kiện, 40 Bottom, hướng pad R33, 4 lỗ, số via, net của track, sau đó DRC. V2.2 dự kiến 3425 đoạn và 435 via. Ảnh thu nhỏ trong gói vẫn là ảnh gốc. Nếu đối tượng nhập sai, cần một tệp mẫu xuất lại có đường Top, via, đường Bottom và điện trở lật để đối chiếu.

## Tạo lại từ thư mục gốc

Dùng Python 3 và Shapely 2. Chạy `python v2/check.py` và `python v2/export.py 2` (hoặc 1, 3) từ dữ liệu đã lưu. Để tái tạo đường đi, dùng `python v2/data.py`, `g++ -O2 -std=c++17 v2/router.cpp -o /tmp/v2route`, rồi `/tmp/v2route 2 </tmp/pins >v2/routes2.txt`. Tệp routes dùng đơn vị 0,1 mm cho tọa độ và mm cho bề rộng. place.py sinh lại placement.csv nếu cần.
