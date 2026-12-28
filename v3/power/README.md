# V3.4 TEST · Chỉ dùng để rà soát, chưa đạt 15 A liên tục mỗi pha

Bản thử giữ nguyên BOM, footprint, đường dây và 617 via của V3.3. Thêm 39 vùng đồng đặc cục bộ vào hai lớp 1 oz. Không dùng bản này để đặt sản xuất hoặc thử tải 85 V. Kiểm tra hình học 213 net không thấy hở, chập hoặc đồng rời. Chưa chạy DRC EasyEDA, mô phỏng nhiệt, đánh giá EMI hoặc xác nhận khả năng chịu dòng.

## Kết quả đo

[V3.3](V3.3.csv) và [bản thử](trial.csv) ghi mặt cắt có tổng chiều rộng đồng nhỏ nhất trong từng khoảng quét, bước 0,1 mm. X tính từ trái, Y tính từ trên. Mô hình cộng mọi giao tuyến cùng net trên cả hai mặt, gồm pad đặc chưa trừ lỗ và cả nhánh phụ. Đây là ước tính lạc quan về lượng đồng có mặt, không xác nhận chia đều dòng. Các đoạn xiên có thể cho giao tuyến dài hơn chiều rộng thực. Với IPC-2221, đồng ngoài 35 µm và giả định tăng 20 °C, tham khảo cho một đường đơn là 8,26 mm ở 15 A và 21,5 mm ở 30 A. Không áp trực tiếp công thức cho tổng hai mặt.

- Bus +85 V đoạn X 32–48 mm tăng từ 3,35 lên 4,79 mm ở mặt cắt hẹp nhất. 30 A là tình huống hai cầu cùng lấy 15 A từ nguồn. Phải xác định thêm PWM, dòng trả về nguồn, tải phụ, giới hạn nguồn và bảo vệ.
- Nhánh U9_VS ra CN5.4 và PM_B- ra CN5.1 còn 2 mm. Cần bố trí lại vùng công suất, ưu tiên các đường pha và đường hồi trước khi đi tín hiệu, kiểm tra cả lỗ mạ và cổ đồng ở pad. Không tính vào khả năng tải các vùng đồng chỉ nối một đầu.
- U5.1 là tiếp điểm duy nhất cấp +85 V. BOM thiếu mã đặt hàng U5. CN5 dùng X9357WV-2*02-N2SN. Cần xác nhận định mức cặp đầu nối, đầu cos, dây, nhiệt độ và số cực cùng tải. Nếu không đủ, tách nguồn công suất sang đầu nối riêng phù hợp dòng bus, chọn đầu ra đủ 15 A liên tục mỗi cực với cả bốn cực có tải.
- U10 và U15 dùng TMCS1101A3BQDR tại +5 V, đầu ra chân 7. Theo đặc tính danh định A3B 0,2 V/A, tâm 2,5 V, yêu cầu ±15 A sẽ vượt biên nguồn. Giới hạn lý tưởng ±12,5 A còn chưa trừ biên tuyến tính. Chia áp R36/R39 và R45/R46 nằm sau cảm biến nên không khắc phục bão hòa. Cân nhắc A2B 0,1 V/A với dải danh định 1–4 V tại ±15 A, kiểm tra lại datasheet, dải ADC, hệ số firmware, giới hạn nhiệt dòng sơ cấp và bảo vệ trước khi duyệt. Chưa tải được [datasheet TI](https://www.ti.com/lit/ds/symlink/tmcs1101.pdf) trong phiên này.
- Cần đánh giá tổn hao dẫn và chuyển mạch Q2–Q9 theo nhiệt độ, tản nhiệt chung, cách điện và dòng ripple tụ. Giữ nguyên lỗi khoảng cách pad 0,54 mm so với yêu cầu 1,25 mm. Chưa đổi BOM hoặc footprint.

## Tạo lại từ gốc kho với Shapely 2

```sh
PYTHONPATH=v3 python v3/power/review.py v3/mcu/DRIVER-V3.3.epro2 v3/mcu/nets.csv
python v3/audit.py v3/power/DRIVER-V3.4-TEST.epro2 v3/mcu/nets.csv
```
