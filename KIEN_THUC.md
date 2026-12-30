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
- ✅ V2 dồn hai tụ hóa về nửa phải, cầu `Q7/Q6` cách tụ gần nhất 68 mm. V3 đặt `C25` giữa `Q6/Q9`, `C26` giữa hàng, `C29` giữa `Q4/Q3`: mỗi tụ hóa phục vụ hai nửa cầu, xa nhất 22.5 mm.
- ❓ Tốt hơn nữa là thêm tụ gốm ≥ 200 V cho từng nửa cầu, nhưng phải sửa sơ đồ.
- `TH1` chuyển sang cạnh `Q7` để nhường chỗ cho `C25`, vẫn sát thanh tản nhiệt.
- RC lọc xếp chữ L: R nằm dọc đường tín hiệu, C vuông góc tại chân ra của R, chân GND của C ở đầu xa.
- 🧮 Tần số cắt RC vào ADC: `R14/C6`, `R20/C15`, `R10/C3`, `R11/C4` khoảng 16 kHz; `R24/C16`, `R27/C27` khoảng 80 kHz; `R12/C5` 16 kHz; `R18/C7` 159 kHz. Ở dải này vài mm dây không đổi tác dụng lọc; điều quan trọng là C gần chân ADC, vòng GND ngắn và tránh xa PWM. V3 xa nhất: `C6` 8.7, `C4` 8.1, `C15` 7.8 mm.
- Chừa sẵn dải 0.95 mm cạnh mỗi linh kiện cho tên: vừa đủ chỗ in chữ 0.8 mm vừa giãn linh kiện.
- Giữ toàn bộ linh kiện ở mặt trên: đưa xuống mặt dưới sẽ cắt mặt GND và phải lắp ráp hai mặt.
- Cảm biến Hall đặt ở ranh giới vùng công suất và vùng điều khiển; không có đồng dưới bụng IC.
- ✅ Tụ lọc RC cách chân IC 1.8–8.7 mm trên V3 (V2: 1.9–6.4 mm, chen chúc hơn).
- ✅ Tổng chiều dài connector khoảng 220 mm nên không thể xếp hết một hàng trên cạnh 150 mm. Giải pháp: 2 hàng ở cạnh trên, `CN1` và `CN7` ở cạnh trái.

## 3. Đi dây và chịu dòng

- 🧮 IPC-2221, lớp ngoài 1 oz: dải 3.0 mm nóng thêm khoảng 13 °C ở 6 A liên tục, khoảng 64 °C ở 12 A liên tục. Xung 12 A trong 0.1 s chỉ thêm khoảng 7 °C.
- 🧮 Vì vậy 12 A phải được firmware giới hạn thời gian.
- Dải pha động cơ đi lớp dưới, +85V đi lớp trên; các pha xếp lồng nhau nên không cắt chéo.
- Khe hở cao áp giữ ≥ 0.8 mm. Pad MOSFET gốc 2.0 × 2.0 mm chỉ chừa 0.54 mm, đổi thành oval 1.6 × 2.6 mm để có 0.94 mm.
- GND công suất và GND điều khiển nối nhau tại một cổ 2.5 mm gần `U5`.
- "Không vuông góc" phải áp dụng cả ở điểm rẽ nhánh chữ T, không chỉ ở góc gấp.
- ✅ Mặt GND dưới `U1` không thể liền tuyệt đối trên bo 2 lớp này. Phạt nặng dây mặt dưới quanh `U1` nâng phần đồng liền từ 33 % (V2) lên 72 % (V3).
- ✅ Thứ tự đi dây hiệu quả: ADC và các nhóm cần đều nhau trước → cụm Gate/bootstrap theo mẫu cố định → tụ bypass → phần còn lại. ADC dưới 3W với PWM giảm từ 3.6 % xuống 0 %.
- Mỗi net một bề rộng: tín hiệu 0.2, ADC 0.25, 3.3/5/15 V 0.5, 24 V và nút đóng cắt 1.0, Gate 0.5 mm. Nới rộng dây tự động theo chỗ trống làm bề rộng đổi liên tục, không nên dùng.
- ✅ Via GND hồi dòng phải được giữ chỗ ngay trong lúc đi dây; thêm sau cùng chỉ đạt khoảng 60 %, giữ chỗ trước đạt 84 % (trong 2 mm).
- Độ dài đều nhau đạt được chủ yếu nhờ bố trí đối xứng, không cần uốn khúc.
- 🧮 Muốn GND liền hoàn toàn và ít via hơn thì nên dùng bo 4 lớp.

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

- ✅ DRC không phát hiện mặt GND bị chia mảnh: có bản DRC 0 lỗi nhưng GND dưới `U1` chỉ dính với mặt chính qua via. Phải đo riêng diện tích đồng GND liền.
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
| 2026-12-30 | V3: đổi vị trí tụ 85 V, RC chữ L, 3W/5W, via GND hồi dòng, bề rộng dây cố định, ghép độ dài; cách đo độ liền của GND. |
| 2026-12-30 | Thêm tần số cắt các mạch RC vào ADC và lý do không đặt RC ở mặt dưới. |
