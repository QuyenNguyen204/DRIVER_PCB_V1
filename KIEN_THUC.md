# Kiến thức dự án DRIVER

Ghi lại những điều học được khi làm mạch. Mục mới thêm vào phần phù hợp và ghi một dòng ở **Nhật ký** cuối file.

Mức độ tin cậy: ✅ đã kiểm chứng · 🧮 tính toán, chưa đo · ❓ chưa chắc, cần kiểm tra

---

## 1. Mạch và linh kiện

- ✅ Netlist: 298 linh kiện, 213 net, 955 chân có nối, 164 pad GND.
- ✅ Số chân trong ảnh SVG của sơ đồ bị ẩn ở linh kiện 2 chân và mạng trở. Suy từ SVG bị **ngược** ở 62 điện trở/ferrite, `LED1`, `RA1`, `RA2`, `U30`, `U32`. Phải lấy số chân từ dự án EasyEDA.
- ✅ `LED1` trong thư viện EasyEDA này: chân 1 là anode (ngược với quy ước KiCad).
- ✅ Tên gây nhầm: `U6/U11/U16/U20` là điện trở 100 Ω, `U7/U12/U17/U21` là diode bootstrap, `U27/U28` là cuộn cảm 150 µH. Net `24V`, `85V` (không dấu `+`) là tín hiệu ADC, khác `+24V`, `+85V`.
- ❓ `U10/U15` TMCS1101**A3**: 200 mV/A, đo tới khoảng ±11.5 A ở nguồn 5 V nên bão hòa trước 12 A. Bản A2 (100 mV/A) khoảng ±23 A, cùng footprint, phải đổi hệ số firmware. Cần đối chiếu datasheet.
- ❓ `C25/C29` 47 µF/100 V: dự trữ áp so với 85 V chỉ 15 %, khả năng chịu dòng gợn có thể không đủ cho 6 A. Nên có tụ bulk ngoài và kiểm tra quá áp khi hãm.
- ✅ BOM ghi `U35` là SOP-20 và `C26` là 100 nF, nhưng ❓ mã `TC74VHCT244AFT` có vẻ là TSSOP-20 và `DE2E3KY472` có vẻ là 4.7 nF. Cần đối chiếu trước khi mua.

## 2. Bố trí (placement)

- Phân 13 nhóm chức năng, xem `pcb_150x90/phan_vung.png`.
- 8 MOSFET một hàng sát mép dưới, bước 15 mm, lưng quay ra mép để bắt chung thanh nhôm.
- Mỗi nửa cầu là một ô lặp lại rộng 30 mm: MOSFET, trở Gate, tụ bootstrap, IC driver.
- Tụ 85 V (`C25`, `C26`, `C29`) đặt ngay trên hàng MOSFET, chân + nằm trên bus +85V và chân − nằm trên bus GND, để vòng dòng đóng cắt ngắn.
- ❓ Điểm yếu của V2: hai tụ hóa đều ở nửa phải. Nửa cầu `Q7/Q6` cách `C26` khoảng 38 mm và cách tụ hóa gần nhất `C29` khoảng 68 mm (đo theo cực D của `Q6`). Nên đổi chỗ `C29` và `C26`, hoặc thêm một tụ gốm cao áp cho mỗi nửa cầu (phải sửa sơ đồ).
- Cảm biến Hall đặt ở ranh giới vùng công suất và vùng điều khiển; không có đồng dưới bụng IC.
- ✅ Tụ lọc RC cách chân IC 1.9–6.4 mm trên bản V2.
- ✅ Tổng chiều dài connector khoảng 220 mm nên không thể xếp hết một hàng trên cạnh 150 mm. Giải pháp: 2 hàng ở cạnh trên, `CN1` và `CN7` ở cạnh trái.

## 3. Đi dây và chịu dòng

- 🧮 IPC-2221, lớp ngoài 1 oz: dải 3.0 mm nóng thêm khoảng 13 °C ở 6 A liên tục, khoảng 64 °C ở 12 A liên tục. Xung 12 A trong 0.1 s chỉ thêm khoảng 7 °C.
- 🧮 Vì vậy 12 A phải được firmware giới hạn thời gian.
- Dải pha động cơ đi lớp dưới, +85V đi lớp trên; các pha xếp lồng nhau nên không cắt chéo.
- Khe hở cao áp giữ ≥ 0.8 mm. Pad MOSFET gốc 2.0 × 2.0 mm chỉ chừa 0.54 mm, đổi thành oval 1.6 × 2.6 mm để có 0.94 mm.
- GND công suất và GND điều khiển nối nhau tại một cổ 2.5 mm gần `U5`.
- "Không vuông góc" phải áp dụng cả ở điểm rẽ nhánh chữ T, không chỉ ở góc gấp.
- ✅ Trên bo 2 lớp mật độ này, mặt GND dưới `U1` không thể liền tuyệt đối; phạt chi phí lớp dưới quanh `U1` giúp giảm số đường cắt.

## 4. File EasyEDA Pro (`.epro2`)

- ✅ Là file ZIP gồm `project2.json`, thư mục `IMAGE/` và một file `.epru`.
- ✅ Mỗi dòng `.epru` có dạng `{thông tin}||{dữ liệu}|`; mỗi tài liệu bắt đầu bằng dòng `DOCHEAD`.
- ✅ Tọa độ tính bằng mil, trục y hướng lên (ngược với KiCad), dù giao diện hiện mm.
- ✅ Dây là `LINE`, via là `VIA`, mảng đồng cố định là `FILL` (đường bao đầu là biên ngoài, các đường sau là lỗ).
- ✅ File tạo theo cách này mở được trong EasyEDA Pro và chạy được DRC.
- `FILL` **không tự cập nhật** khi dời linh kiện, khác với Copper Region.
- ❓ Thông báo "image copy occupy" khi mở file: nghi do trùng mã dự án (`uuid` trong `project2.json`) với dự án gốc đang mở. Bản V2 đã đổi mã riêng, chưa có xác nhận.

## 5. DRC của EasyEDA Pro

- ✅ Lỗi **Device to Device** đo giữa hai **hình chữ nhật bao** của linh kiện, gồm pad, nét in lụa (lớp 3) và lớp tài liệu (lớp 13), có tính bề rộng nét. Ngưỡng 0.1 mm. Cách tính này tái tạo đúng 44/44 lỗi thật, không dư không thiếu.
- ✅ Với footprint của dự án này, hai tụ 0603 đặt song song cần bước tối thiểu 1.78 mm, hai điện trở 0603 cần 1.58 mm. Courtyard của KiCad nhỏ hơn nên KiCad không báo.
- ✅ Hình bao là chữ nhật nên hai linh kiện tròn hoặc vát góc vẫn có thể bị báo dù thân không chạm.

## 6. Bài học khi kiểm tra

- DRC 0 lỗi chưa đủ. Nên kiểm thêm bằng cách ghép hình đồng thật của từng net rồi co mép lại: cách này đã phát hiện net `EPWM2B` chỉ còn dính nhờ mép đồng chồng nhau.
- Cảnh báo "track dangling" của KiCad có thể là mối nối thật nằm giữa đường chéo; đừng xóa hàng loạt.
- Footprint cùng tên giữa KiCad và EasyEDA vẫn lệch pad tới 0.55 mm; phải đi dây theo pad của phần mềm sẽ xuất bản cuối.
- Sau khi chạy script phải xem mã lỗi, không chỉ vài dòng cuối: đã có lần dữ liệu pad cũ bị dùng lại vì script lỗi mà không thấy.

---

## Nhật ký

| Ngày | Nội dung |
| :--- | :--- |
| 2026-12-29 | Tạo file. Ghi kiến thức từ bản 150 × 90 mm, xuất `.epro2`, sửa 44 lỗi Device to Device (V2), ảnh phân vùng. |
| 2026-12-29 | Thêm lý do đặt tụ 85 V và điểm yếu phân bố tụ ở nửa cầu bên trái. |
