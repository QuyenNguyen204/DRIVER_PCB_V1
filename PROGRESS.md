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

## Mốc 5 · Đối chiếu 490 lỗi EasyEDA của V2.2 gốc

Tệp thử mới v2/DRIVER-V2-2-repair490.epro2 kế thừa padfix. Dời R16 từ X35,5 đến X36,8 mm, Y61 mm, dịch nhãn và chỉnh 5 đoạn nối trên Top để tăng khoảng cách với U29. Cần kiểm tra lại Device to Device trong EasyEDA.

- 1–301 gồm 222 pad SMD, 18 pad xuyên, 31 track và 30 via. Danh sách 110 mạng hở khớp mô phỏng trước sửa. Sau sửa dự kiến còn 62 mạng hở, 85 kết nối thiếu. Xem v2/connections301.csv. Số đối tượng DRC không tương đương số kết nối thiếu.
- 302–489 gồm 188 cặp pad và track Bottom trên 40 điện trở, 184 khoảng cách 0 mm. Sai lệch khi tái hiện tối đa 0,0003 mm. Mô hình đã sửa đạt ít nhất 0,2414 mm ở các cặp này. Xem v2/drc302-489.csv. 490 là U29/R16.
- Dùng Python 3 và Shapely 2 từ gốc repo. Chạy python v2/repair490.py từ padfix đã lưu. v2/replay.py nhận 10 tệp báo cáo làm đối số, mô phỏng thay đổi trên dữ liệu routes2, không đọc kết quả DRC mới. Còn một khe mô hình U34.1/L1370 khoảng 0,1794 mm dưới ngưỡng dự án 0,18 mm. Cần kiểm riêng clearance cao áp và cặp chân MOSFET, dòng, GND và các mục tồn tại V2. Chưa sản xuất hay cấp điện.

## Mốc 6 · V3 thử đi lại hai lớp

Từ repair490, giữ R16 tại X36,8 mm và hướng Bottom 180°. Đưa 12 tụ quanh U1 xuống mặt dưới. Di chuyển R45, R46, C37 về gần U15. Bộ tìm đường tháo nhánh tranh chấp, tăng chi phí qua vị trí đó và đi lại. Chưa phát hành. Các tệp tạm từ bộ giải có thể còn giao đồng, phải lọc và kiểm tra trước khi xuất.

## Mốc 7 · V3 nối đủ trong mô hình tệp xuất

Dùng v3/DRIVER-V3.epro2 và v3/README.md. Người dùng chọn giữ BOM, 2 lớp, không cầu dây, giữ footprint Q2–Q9 để kiểm tra. Đã sửa việc cắt đường quá sớm gần pad tròn, pad oval và TP. Kết quả v3/audit.py trên tệp xuất là 213 mạng nối đủ, 0 chập khác mạng, 0 đoạn rời. 617 via, 26 FILL. Chờ EasyEDA xác nhận kết nối V3 và kiểm tra các khoảng cách, đặc biệt vùng 85 V. Chưa phê duyệt sản xuất.

## Mốc 8 · V3.1 sửa 10 lỗi Physical Error

Đã khớp mã e4, e5, e6, e8, e10, e33, e43, e70, e87, e145. Giới hạn 10 track này ở 2,50 mm và bổ sung 10 FILL cùng net, cùng lớp để duy trì gần đủ tiết diện đồng. Không thay đổi giới hạn EasyEDA 0,127–2,54 mm. Đọc lại 4.211 track của DRIVER-V3.1.epro2, bề rộng 0,18–2,50 mm. 213 mạng liên tục cả khi bỏ qua FILL. Cần chạy lại DRC thực tế và kiểm tra riêng khoảng cách 85 V.

## Mốc 9 · V3.2 đổi tên theo chân tín hiệu

Mở v3/named/DRIVER-V3.2.epro2. Tra 155 tên đã đổi ở v3/named/nets.csv, toàn bộ 213 mạng ở v3/named/connectivity.csv. Ưu tiên tên chân nhận, thêm mã linh kiện để phân biệt các kênh. Khi không rõ hướng, dùng chân có tên hoặc mã linh kiện và số chân. Tách riêng U1_VDD_P5, U1_VDD_P43 và U1_VDD_P59 như sơ đồ gốc. Đã cập nhật 144 thuộc tính NET trên dây schematic (ẩn chữ để tránh đè lên hình) và 22 nhãn cổng. Không thay đổi hình học đồng. Từ thư mục gốc chạy `PYTHONPATH=v3 python v3/named/rename.py` rồi `python v3/audit.py v3/named/DRIVER-V3.2.epro2 v3/named/nets.csv` với Shapely 2. Kiểm tra hình học không thấy hở, chập hoặc đồng rời. Cần kiểm tra đồng bộ schematic và DRC trong EasyEDA Pro. Vẫn giữ footprint Q2–Q9 với khe 0,54 mm so với yêu cầu 1,25 mm.

## Mốc 10 · V3.3 đặt tên theo So_Do_Chan_MCU.xlsx

Dùng v3/mcu/DRIVER-V3.3.epro2. Cột “Chức năng sử dụng” xác định tên theo số chân U1. Đổi 45 net phía U1 và thêm _CN7 cho 9 net riêng phía đầu nối. Giữ nguyên các đường nguồn và GND. Bảng pins.csv ghi cả hai chức năng Vreflo và Vssa của chân 17. Hai cặp chân 11/21 và 12/13 vẫn nối chung từng cặp như V3.2. Đổi ngược tên khôi phục chính xác nội dung DRIVER.epru của V3.2. Đã kiểm tra 213 net liên tục, không thấy chập hay đồng rời. Chưa chạy DRC EasyEDA hoặc kiểm tra đồng bộ trong ứng dụng. Giữ nguyên giới hạn cơ khí và điện áp đã ghi ở mốc 9.

Tạo lại từ thư mục gốc với openpyxl và Shapely 2 bằng `python v3/mcu/update.py So_Do_Chan_MCU.xlsx` rồi `python v3/audit.py v3/mcu/DRIVER-V3.3.epro2 v3/mcu/nets.csv`.

## Mốc 11 · Mục tiêu 15 A liên tục mỗi pha

Xem v3/power/README.md và DRIVER-V3.4-TEST.epro2. Tăng đồng cục bộ chưa đạt yêu cầu. Chờ duyệt thay đổi BOM và footprint, đặc biệt cảm biến U10/U15, đầu nối U5/CN5 và pad Q2–Q9. Chưa được sản xuất.

## Mốc 12 · V3.5 giữ mã linh kiện gốc

Xem v3/sync/README.md. Đối chiếu đủ 298 mã và Unique ID, kiểm tra 213 net liên tục trên cả hai bản. Bản MCU giữ 54 thay đổi tên liên quan bảng tín hiệu và CN7, bản Original phục hồi toàn bộ tên gốc. Chưa có danh sách chênh lệch Import Changes của EasyEDA. Không đổi hình học V3.4 TEST. Mục tiêu tải hiện tại 6 A mỗi pha, đỉnh 15 A trong 100 ms, chưa biết chu kỳ lặp.

## Mốc 13 · V3.6 MCU

Dùng v36/DRIVER-V3.6-MCU.epro2. Đổi đường +85 V theo U5.1 → C25.1 → C26.1 → bus Top 4 mm. Đã đi lại 10 cặp RC về U1 trên Top. Xem v36/Review.pdf, RC.csv và README.md để biết giới hạn. Lời giải đã lưu trong v36/solution. Chưa duyệt sản xuất.

## Mốc 14 · V3.7 MCU

Dùng v37/DRIVER-V3.7-MCU.epro2 và v37/solution. Dịch D4, C2, P1 và đi lại dây. Mô hình đo D4–RA2 0,214 mm và P1–D1 0,2538 mm. Giữ vị trí CN1–CN13. Xem v37/Clearance.pdf và v37/README.md. Chờ xác nhận DRC EasyEDA, chưa duyệt sản xuất.

## Mốc 15 · V3.8 MCU

v38/DRIVER-V3.8-MCU.epro2 dùng FILL GND trên hai lớp, nối sao tại C24. Kiểm tra 213 net liên tục. Xem v38/README.md, GND.pdf và exceptions.csv. Còn vướng khoảng cách cao áp, cổ đồng GND, đường hồi dưới MCU và kiểm tra DRC EasyEDA. Chưa duyệt cấp điện hay sản xuất.
