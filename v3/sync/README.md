# V3.5 · Kiểm tra đồng bộ EasyEDA Pro

Mở từng bản thành project riêng. Cả hai giữ nguyên mã và Unique ID của 298 linh kiện, BOM, footprint, bố trí và đồng V3.4 TEST. U4 có hai phần, U34 có bốn phần trong schematic. Xem [bảng đối chiếu mã](designators.csv).

1. Thử [MCU](MCU/DRIVER-V3.5-MCU.epro2) trước. So với project gốc, chỉ cập nhật tên 45 net tín hiệu MCU và 9 net phía CN7 để tránh trùng tên. Schematic dùng 102 trường tên có sẵn. Các tên tự sinh ngoài nhóm này được phục hồi.
2. Nếu Import Changes vẫn liệt kê khác biệt, mở [Original](Original/DRIVER-V3.5-Original.epro2) để so sánh. Bản này giữ nguyên dữ liệu schematic, NET và PAD_NET gốc. Không áp dụng thay đổi hàng loạt khi chưa xác định chênh lệch.
3. Nếu chỉ MCU báo lỗi, so sánh các tên trong [nets.csv](MCU/nets.csv). Nếu cả hai báo lỗi, kiểm tra các dòng khác biệt về linh kiện, chân, footprint và net trong Import Changes của bản Original trước.

Chạy từ gốc kho với Python và Shapely 2.

```sh
PYTHONPATH=v3 python v3/sync/restore.py
for d in MCU Original; do
  python v3/audit.py v3/sync/$d/*.epro2 v3/sync/$d/nets.csv
done
```

Kiểm tra tệp không thay thế biên dịch và DRC EasyEDA. Chưa xác nhận lỗi Import Changes đã hết. Bản kiểm tra chưa dùng sản xuất, vẫn còn các điểm hẹp 2 mm và khoảng cách pad Q2–Q9 cần xử lý.
