# PCB DRIVER 150 × 90 mm, 2 lớp, 1 oz

Thiết kế lại từ 3 sơ đồ `SCH_*.svg`, file BOM và `DESIGN_RULES.md`.
`ProPrj_DRIVER_2026-12-25_V4.epro2` chỉ dùng làm khung để xuất file EasyEDA (sơ đồ, footprint, số chân, tên net);
không lấy cách bố trí cũ. Không sử dụng `PROGRESS.md` và thư mục `layout/`.

## Mở bằng EasyEDA Pro

1. Mở `DRIVER_150x90_V3.epro2` như một dự án **mới**, không ghi đè dự án cũ. Mở `PCB1`.
2. Chạy `Design -> Check DRC`.
3. Vùng đồng được lưu dạng **Fill cố định**, không phải Copper Region. Nếu di chuyển linh kiện hoặc dây, phải sửa Fill hoặc vẽ lại vùng phủ đồng.

File đã được đọc ngược lại bằng một chương trình độc lập và kiểm tra (213 net liền mạch, khe hở đồng nhỏ nhất 0.18 mm,
danh sách net giống hệt dự án gốc), nhưng bản V3 này **chưa được chạy DRC trong EasyEDA Pro**.
Bản đầu mở được và EasyEDA chỉ báo 44 lỗi `Device to Device`; tự kiểm V3 theo cùng cách đo còn 0 lỗi.
Ngoài `PCB1`, chỉ footprint `TO-220F-3` thay đổi: pad 2.0 x 2.0 mm thành oval 1.6 x 2.6 mm để tăng khe hở cao áp từ 0.54 lên 0.94 mm.
Không bấm cập nhật footprint này từ thư viện.

| File | Nội dung |
| :--- | :--- |
| **`DRIVER_150x90_V3.epro2`** | Dự án EasyEDA Pro: sơ đồ gốc + PCB mới |
| `DRIVER_150x90.kicad_pcb` (+ `.kicad_pro`, `.kicad_dru`) | Bo mạch hoàn chỉnh, định dạng KiCad 7 |
| `DRIVER_150x90_gerber.zip` | Gerber + file khoan |
| `pick_place.csv`, `assembly_top.pdf` | Tọa độ gắn linh kiện, bản vẽ lắp ráp |
| `preview_top.png`, `preview_bottom.png`, `preview_placement.png` | Ảnh xem nhanh (mặt dưới nhìn xuyên từ trên) |
| `DRC_report.txt` | Báo cáo DRC |

## Yêu cầu và kết quả

| Yêu cầu | Kết quả |
| :--- | :--- |
| 150 × 90 mm | Đúng 150.0 × 90.0 mm, 4 lỗ M3 ở góc |
| 6 A trung bình, 12 A trong 0.1 s | Xem bảng dòng điện bên dưới |
| 8 MOSFET thẳng hàng | `Q7 Q6 Q9 Q8 Q5 Q4 Q3 Q2`, cùng y = 86.8 mm, cách đều 15 mm, lưng quay ra mép dưới |
| Connector ở một cạnh | 12/14 connector ở cạnh trên (2 hàng). `CN1` (JTAG) và `CN7` (PWM) ở cạnh trái vì tổng chiều dài connector khoảng 220 mm, dài hơn cạnh 150 mm |
| RC lọc gần chip | Tụ lọc cách chân IC 1.8–8.7 mm (tâm pad tới tâm pad), R nối tiếp và C xếp thành chữ L |
| Bo góc 45° | Mọi đoạn dây theo bội số 45°, không có góc gấp 90° |

## V3 so với V2 (đo trên file bo)

| Tiêu chí | V2 | V3 |
| :--- | ---: | ---: |
| Dây ADC gần PWM/clock dưới 3W (0.6 mm) | 3.6 % | **0 %** |
| Dây ADC gần PWM/clock dưới 5W (1.0 mm) | 12.1 % | **1.3 %** |
| Dây PWM/clock gần tín hiệu khác dưới 3W | 15 % | **6 %** |
| Via tín hiệu có via GND trong 2 mm | 26 % | **84 %** |
| Đồng GND liền dưới `U1` | 33 % | **72 %** |
| Dây tín hiệu ở mặt dưới | 1271 mm | **1022 mm** |
| Số điểm bẻ góc 45° | 1510 | **1328** |
| Bề rộng dây trên mỗi net nguồn | đổi liên tục 0.3–1.5 mm | **cố định** (3.3 V thu nhỏ một lần khi vào chân IC mịn) |
| Khoảng cách từ cực D MOSFET trên tới tụ hóa gần nhất | tới 68 mm | **tới 22.5 mm** |
| Số via tín hiệu | 315 | 401 |
| Tổng dây tín hiệu | 3927 mm | 4218 mm |

Số via và tổng dây tăng là cái giá của việc giãn linh kiện và chuyển dây khỏi mặt GND.

| Nhóm tín hiệu | Chiều dài từng dây (mm) | Lệch |
| :--- | :--- | ---: |
| Encoder `U26` → `U1` (MA, MB) | 19.6 / 18.7 | 0.9 |
| SPI `U35` → `CN13` | 6.8 / 5.9 / 5.9 | 0.9 |
| RS232 `U33` → `CN11` | 8.8 / 9.6 / 8.1 / 9.4 | 1.5 |
| Encoder `CN8` → ferrite | 7.0 / 6.9 và 3.7 / 3.9 | 0.2 trong cặp |
| Encoder ferrite → `U26` | 5.3 / 3.8 và 14.6 / 16.4 | 1.8 trong cặp |
| Đo dòng Hall → `U1` | 50.4 / 44.5 | 5.9 |
| PULSE, DIR `U34` → `U1` | 58.6 / 47.5 | 11.1 |
| SPI `U1` → `U35`/`U36` | 16.8 / 9.4 / 12.4 / 21.1 | 11.7 |
| RS232 `U1` → `U33` | 8.7 / 21.8 / 15.0 / 19.1 | 13.2 |

Không thêm đoạn uốn khúc để ép bằng nhau, vì ở các tốc độ này độ lệch vài cm không ảnh hưởng, còn uốn khúc làm dây dài và dễ nhiễu hơn.

## Khả năng chịu dòng (IPC-2221, lớp ngoài 1 oz, tính toán, chưa đo)

| Đoạn | Bề rộng | Tăng nhiệt ở 6 A liên tục | Thêm khi 12 A trong 0.1 s |
| :--- | ---: | ---: | ---: |
| Dải pha động cơ | 3.0 mm (chỗ hẹp nhất 2.8 mm) | 13–15 °C | khoảng 7 °C |
| Bus +85V dưới dàn MOSFET | 5.7 mm | 5 °C | 2 °C |
| Bus GND công suất | 6.3 mm | 4 °C | 2 °C |
| Cổ vào chân MOSFET (dài vài mm) | 1.9 mm | ≤ 28 °C | khoảng 16 °C |

12 A **liên tục** sẽ làm dải pha nóng thêm khoảng 65–70 °C, vì vậy phải giới hạn thời gian quá dòng trong firmware.

## Kiểm tra đã chạy

- DRC KiCad: 0 lỗi, 0 đường chưa nối (khoảng cách thân linh kiện kiểm theo cách đo của EasyEDA, không dùng courtyard KiCad).
- 955 chân đã nối khớp netlist đọc từ sơ đồ; 298 linh kiện, 164 pad GND (khớp `DESIGN_RULES.md`).
- Đồng của cả 213 net liền mạch về hình học, kể cả khi co mép đồng vào 0.09 mm.

## Bắt buộc xem lại trước khi đặt mạch

1. **Footprint** là footprint trong dự án EasyEDA của bạn. Vẫn nên in 1:1 và ướm linh kiện thật, nhất là `CN1–CN13`, `CN5`, `U5`, `SW1/SW2`, `U27/U28`.
2. **`U10/U15` TMCS1101A3 chỉ đo tới khoảng ±11.5 A** (200 mV/A, nguồn 5 V) nên sẽ bão hòa ở 12 A. Cân nhắc bản A2 (100 mV/A, khoảng ±23 A), cùng footprint; phải đổi hệ số trong firmware.
3. **`C25/C29` 47 µF/100 V**: điện áp dự trữ so với 85 V chỉ 15 % và khả năng chịu dòng gợn của tụ cỡ này nhỏ hơn nhiều so với 6 A. Nên có thêm tụ bulk ngoài và kiểm tra quá áp khi động cơ hãm.
4. **`U35`**: mã `TC74VHCT244AFT` theo cách đặt tên của Toshiba là TSSOP-20, trong khi BOM ghi SOP-20 5.3 mm. Bo đang dùng SOP-20 theo BOM. Đổi mã linh kiện hoặc đổi footprint.
5. **`C26`**: giá trị ghi 100 nF nhưng mã `DE2E3KY472` là 4.7 nF. Các mã `R89/R95`, `R90/R96`, `RN2` cũng không khớp giá trị.

## Sai khác so với DESIGN_RULES

- Pad trần chân MOSFET cách nhau 0.94 mm (rule 1.25 mm): bước chân TO-220 2.54 mm không cho phép hơn. Đồng cao áp ở nơi khác ≥ 0.8 mm.
- Trong mỗi nhánh cao, các net cùng nổi theo pha (VS/HO/VB/Gate) cách nhau tối thiểu 0.25 mm; chân NC cách net cao áp tối thiểu 0.3 mm (khai báo trong `.kicad_dru`).
- Mặt GND dưới bụng `U1` còn 72 % đồng liền với mặt GND chính, phần còn lại bị các đoạn nhảy ngắn chiếm chỗ.
- `CN2, CN3, CN4, CN6` nằm ngay sau hàng connector ngoài, khoảng hở tới connector khác nhỏ hơn 2 mm.
- Chưa thêm teardrop. Cặp RS422 lệch chiều dài tới 1.8 mm trong cặp (rule 1.0 mm).
