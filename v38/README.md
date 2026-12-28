# DRIVER V3.8 MCU · Bản kiểm tra GND

[EasyEDA Pro](DRIVER-V3.8-MCU.epro2) · [Hai mặt đồng](GND.pdf) · [Nguồn và RC](Review.pdf) · [So sánh đường dây](routes.csv) · [Kiểm tra khe hở](exceptions.csv)

**Chưa duyệt sản xuất hoặc cấp nguồn 85 V.** Giữ BOM, tên linh kiện, netlist, 150 × 90 mm và 2 lớp. Dịch U12 lên 0,35 mm để mở khe GND từ C32 sang U10. Giữ 10 bộ RC trên Top và bus +85 V danh định 4 mm qua C25, C26 như V3.7.

## Đường dòng hồi

- Dùng Solid FILL cố định trên Top và Bottom, 0 track GND, 86 via GND, 164 chân GND. Bỏ các đảo không thuộc hai vùng chính. Hai vùng cùng net GND, nối tại C24.2 trên Top. Khi cắt thử cầu nối tại C24 trong mô hình, 9 chân công suất tách khỏi 154 chân điều khiển còn lại.
- Để tạo thêm đường hồi song song trên Bottom giữa Q3, Q5, Q7 và Q9, thu phần mở rộng hai FILL của $2N95 sát cạnh trên đến Y = 3,90 mm. Giữ nguyên track pha. Tuyến GND trên Top qua U5/C25/C26/Q3 vẫn có chỗ thắt dưới 2,5 mm theo phép co biên. Cần kiểm tra lại vùng nguồn trước khi duyệt tải.
- Khi sửa linh kiện hoặc đi dây trong EasyEDA, phải cập nhật FILL và kiểm tra lại DRC. Vùng này không tự chạy lại theo chức năng Rebuild Copper Area. Không xóa FILL vì chúng mang toàn bộ kết nối GND. Kiểm tra lớp đồng thực tế trên Gerber trước khi chế tạo.
- Các net ngoài GND giảm từ 4.332 xuống 3.347 đoạn, 584 xuống 566 via, tổng chiều dài tim track từ 8.168,35 xuống 7.970,01 mm. Một số nhánh dài hơn một chút. Tổng via cả bo tăng từ 638 lên 652 do thêm via GND. Bottom dưới U1 vẫn bị chia bởi đường tín hiệu. Chưa xác nhận nhiễu, dòng hồi từng tín hiệu, nhiệt hoặc độ toàn vẹn tín hiệu.

## Giới hạn kiểm tra

Kiểm tra hình học file xuất và mô hình co biên 0,025 mm đều đủ 213 net, không phát hiện chập hoặc đồng rời. Đạt khe đồng khác net 0,18 mm theo mô hình. Chưa chạy DRC gốc EasyEDA Pro. Không dùng kiểm tra 0,18 mm thay cho tiêu chí riêng của từng net.

exceptions.csv liệt kê cặp đối tượng cần rà theo ngưỡng 0,80 mm và 1,25 mm cho hai pad khi có ít nhất một net trong danh sách cao áp, kể cả các cặp nội bộ khối bootstrap. Số cặp phụ thuộc cách chia đoạn và FILL. ID LINE/VIA/FILL là chỉ số nội bộ của trình kiểm tra. Chân MOSFET vẫn có khe 0,54 mm. 200VDET được kiểm tra theo danh sách cao áp nhưng khi đổ đồng đã áp khe chung ở ngõ ADC R12/C5/U1.9. Cần xác minh mức áp và bảo vệ ngõ này. Nếu thực sự có cao áp tại đây thì ngừng cấp nguồn và sửa schematic. Chưa xác nhận mọi yêu cầu trong DESIGN_RULES.md.

## Tạo lại

Từ thư mục gốc dùng Python với Shapely 2, NumPy, ReportLab và DejaVu Sans. solution là kết quả tối ưu trên lưới của optimize.cpp với tọa độ chân từ v37/prepare.py. fixed và moves.csv bao gồm hiệu chỉnh U12. File trung gian base.epro2 vẫn có track GND, chỉ dùng làm đầu vào cho pour.py.

```sh
export PYTHONPATH=v3
python v36/build.py --v38
python v38/pour.py
python v38/check.py
python v36/verify.py v38/DRIVER-V3.8-MCU.epro2 v3/sync/MCU/nets.csv
python v38/plot.py
```
