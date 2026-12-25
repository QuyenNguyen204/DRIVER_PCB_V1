# DRIVER · Nhật ký PCB

Nguồn 8371a6e, bo 160 × 110 mm, FR-4 1,6 mm 1 oz. Có thể dùng cả hai mặt. Ưu tiên một cạnh giắc, một hàng 8 MOSFET chung thanh nhôm. Mỗi pha 6 A trung bình, đỉnh 16 A. Chưa xác định RMS, thời lượng và chu kỳ xung.

Mốc 1 đã đọc PCB1 và BOM. Khe đồng chân Q2–Q9 chỉ 0,54 mm (bước 2,54 mm, pad 2 mm), dưới yêu cầu 1,25 mm giữa pad trần. Chưa được duyệt chế tạo. Giữ nguyên nguồn.

## Mốc 2 · Bố trí thử

Chạy từ thư mục gốc bằng Python 3 với `python layout/build.py`. Sinh lại layout/DRIVER-placement.epro2, positions.csv và preview.svg. Đồ họa dùng hình bao ước tính nhìn từ trên, gốc trên trái, X sang phải, Y xuống. Không dùng CSV làm dữ liệu gắp đặt. Ảnh thu nhỏ trong gói vẫn là ảnh gốc.

- Đọc lại 298 tọa độ Top, so sánh nguyên bản các dòng PAD, NET, PAD_NET. Chưa thử nhập EasyEDA Pro. 18 TP dùng hình bao tạm. Kiểm tra khoảng cách bằng hình chữ nhật sơ bộ, chưa xét chồng chữ hoặc lắp giắc thực tế.
- Q2–Q9 từ X20 đến X132, Y4, bước 16 mm. Cần xác minh mặt áp nhôm và cao độ. 4 vòng cắt trong Ø3,2 mm tại X5/155 Y5/105, cần kiểm tra cách EasyEDA nhận đường bao và dung sai gia công. CN tín hiệu thành hai hàng phía dưới. U5 và CN5 ở vùng cầu H. MCU ở giữa phía dưới, nguồn bên trái, giao tiếp bên phải.
- Người dùng chọn giữ footprint gốc để thử. Chưa biết thời gian xung. Không phát hành Gerber. Thử nhập bản sao trong EasyEDA Pro 4.1.140, kiểm tra PCB1, đường bao, test point, nhãn, chân và liên kết schematic. Rà cụm gate (nhất là R33), tụ lọc, chiều giắc, Hall và footprint thực. Đối chiếu chân U1 với netlist vì mô tả nguồn trong mục 5.4 khác dữ liệu chân 15/16 và 28/29.
- Chưa đi dây hoặc đổ đồng. Cần giải quyết khe MOSFET, kiểm tra dòng RMS, dải đo Hall, dòng giắc và nhiệt trước khi chốt. Tiếp theo tối ưu vị trí, đi vòng chuyển mạch, pha và hồi dòng, nguồn, analog, logic theo DESIGN_RULES.md, xác minh DRC và kết nối trong EasyEDA.

## Mốc 3 · V2 150 × 90 mm

Đã lưu đủ 3 phương án được yêu cầu ở v2/. Đọc v2/README.md trước khi tiếp tục. V1 đã mở thành công theo ảnh người dùng. V2.2 là ứng viên để rà, còn 85 kết nối thiếu trên 62 mạng. Chưa xác nhận import LINE/VIA, mirror Bottom hay DRC. Rà trên EasyEDA trước khi quyết định vòng khác. Không xuất sản xuất.

## Mốc 4 · V2.2 sửa hướng điện trở Bottom

EasyEDA báo 99 lỗi từ 302 đến 400 trên 30 linh kiện. Mô hình cũ giả định phản chiếu theo X. Khi dùng X nguyên gốc cho góc 0°, 99 khoảng cách khớp báo cáo. Tệp v2/DRIVER-V2-2-padfix.epro2 chỉ xoay 40 điện trở Bottom 180° để khớp đường đã đi. Khoảng cách dự đoán của đúng 99 cặp đạt từ 0,3477 mm theo v2/drc302-400.csv. Đây là kiểm tra cục bộ với ngưỡng 0,152 mm. Cần chạy lại DRC EasyEDA, rà yêu cầu riêng cho cao áp và các mạng hở. Không dùng bản thử để sản xuất. v2/export.py xuất tên mới nhằm giữ các bản gốc.
