# DRIVER V3 · 150 × 90 mm · Bản kiểm tra trên EasyEDA Pro

[PCB](DRIVER-V3.1.epro2) · [Top](Top.svg) · [Bottom](Bottom.svg) · [Kết nối từng mạng](connectivity.csv) · [Khoảng cách cần rà](gaps.csv)

Giữ BOM, 298 linh kiện, footprint MOSFET gốc, 2 lớp đồng. R16 giữ vị trí đã sửa. 40 điện trở và 12 tụ ở Bottom. Cụm lọc dòng B gần U15. GND điều khiển đi qua mặt dưới để tránh nhánh hồi công suất gần C25. Đường nối tại U5/C24 rộng 2,5 mm. Không thêm dây câu.

Tệp chứa 4.211 đoạn, 617 via, 36 vùng đồng đặc bổ sung. Kiểm tra hình học từ tệp xuất trên 1.033 pad xác nhận 213 mạng có tên đều liên tục khi tính cả vùng đồng và khi chỉ dùng đường dây, via và pad. Mô hình thu mỗi mép đồng 0,025 mm vẫn nối đủ. Không phát hiện chạm giữa hai mạng khác nhau. Mô hình dùng hình chữ nhật cho pad chữ nhật bo góc. Không mô phỏng quá trình ăn mòn, khoan, nhiệt hay nhiễu.

Tệp dành cho kiểm tra. Chưa chạy DRC EasyEDA trên V3. gaps.csv liệt kê 1.824 cặp dưới ngưỡng sàng lọc theo nhóm mạng, có thể nhiều cặp tại một vị trí. Các mã L/V đánh số từ 0 theo routes.txt. Bảng dùng hình bao chữ nhật bảo thủ. Khe pad MOSFET 0,54 mm chưa đạt 1,25 mm. Cần rà bề rộng cục bộ, dòng hồi, khoảng cách cao áp, nhiệt ở 6 A trung bình và thời lượng đỉnh 16 A trước chế tạo. Các vùng FILL là đồng cố định. Kiểm tra lại khi thay đổi đường dây. Số via cao hơn V2.2.

Từ gốc repo với Python 3 và Shapely 2, chạy theo thứ tự sau để tạo lại từ mốc đã đi dây. Các tệp trung gian của thuật toán tìm đường không dùng để sản xuất.

```sh
python v3/star.py
python v3/copper.py
python v3/export.py
python v3/check.py
python v3/audit.py
```
