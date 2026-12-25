# PCB Design Rules — Mạch Driver Động Cơ 2 Lớp (EasyEDA Pro & Fab House)

> **Dự án:** `DRIVER` (`ProPrj_DRIVER_2026-12-25_V4.epro2` — EasyEDA Pro v4.1.140)
> **Cấu hình chính:** `U1` (`TMS320F28032PAGT`, `TQFP-64 P0.50mm`) + 4× Half-Bridge `U9, U13, U18, U22` (`M81734FP`) + 8× MOSFET `Q2..Q9` (`2SK3555-01MR`, `TO-220F`) + 2× Hall Current Sensor `U10, U15` (`TMCS1101A3BQDR`) + 2× Buck `U24, U25` (`MC34063ADG`: `+24V -> +15V -> +5V`) + LDO `U29` (`AMS1117-3.3`) + Opto `U34` (`TLP291-4`)
> **Cấu trúc mạch:** **2 Lớp (2-Layer FR-4, 1.6mm, 1 oz)** — Toàn bộ tụ/trở SMD nhỏ nhất đã chuẩn hóa lên **`0603`** (riêng mạng trở kéo `0603-8P` pitch `0.80mm`, diode `SC-70-3` / `SOD-323`, IC mịn nhất `TQFP-64` pitch `0.50mm`).

---

## 0. Ghi Chú Cấu Trúc Dữ Liệu `ProPrj_DRIVER_2026-12-25_V4.epro2` (Dành Cho Người Vẽ & AI Agent / Codex)

1. **Trạng thái Netlist & Linh kiện trong `PCB1` (`uuid=596ea15666d2448e`):**
   - Đã biên dịch đầy đủ **298 linh kiện (`COMPONENT`)**, **214 mạng dây (`NET`)**, **0 lỗi trùng Designator**, **0 thiếu Footprint**, **0 mạng cụt 1 chân (0 single-pad nets)**.
   - Đơn vị tọa độ nội bộ trong `DRIVER.epru` (mục `PCB` và `FOOTPRINT`) là **`mil`** (`1 mm = 39.37007874 mil`), dù `CANVAS.unit` hiển thị `"mm"`.
   - **Lưu ý khung viền `BOARD_OUTLINE` (`POLY` `id=2d5f3ba6eb1ae348`):** Khung vẽ tạm hiện tại trong `PCB1` đang là `55118.11 × 29527.56 mil` (`1400 × 750 mm`). Khi xếp linh kiện thật (Placement), **phải thu khung `BOARD_OUTLINE` về đúng kích thước cơ khí thực tế của bo** (ví dụ `140 × 75 mm`..`160 × 110 mm` tùy vỏ hộp/thanh tản nhiệt), tuyệt đối không rải linh kiện trên khung `1400 × 750 mm`.
2. **Quy ước prefix đặc biệt giữ nguyên từ Schematic:**
   - `U5`: Connector nguồn đầu vào `MOLEX_5566-06A` (`Pin 1 = +85V`, `Pin 3 = +24V`, `Pin 4,6 = GND`, `Pin 2,5 = NC` cách điện).
   - `U6, U11, U16, U20`: Trở hạn dòng nạp bootstrap `100Ω` (`R1206`).
   - `U7, U12, U17, U21`: Diode xung bootstrap `D1FL20U` (`SMA`).
   - `U27, U28`: Cuộn cảm trụ đứng `SBC4-151-861` (`150µH`) của nguồn xung `MC34063` (đã mở lỗ khoan pad lên **`1.00 mm`** = `39.37 mil`, pitch `5.00 mm`; bỏ qua ký hiệu cực `+` trên silkscreen khi lắp).
   - `U30, U32`: Mạng trở kéo `4.7kΩ` (`0603-8P`).
   - Nếu đặt hàn PCBA tự động theo MPN cần đối chiếu lại mã MPN của `R89, R95` (`1.5K`), `R90, R96` (`1.8K`) và `RN2` (`7.5kΩ`).

---

## 1. Thông Số Đặt Mạch Nhà Máy (PCB Manufacturing Specs — 2 Lớp)

Do IC `U1` (`TMS320F28032PAGT`) dùng vỏ **`TQFP-64` pitch `0.50mm`** (khe hở giữa 2 pad chân IC chỉ `0.20mm`), **bắt buộc chọn đồng ngoài `1 oz`** ở quy trình đặt mạch 2 lớp tiêu chuẩn (nếu chọn `2 oz`, xưởng yêu cầu khe hở đồng tối thiểu `0.16–0.20mm` sẽ chạm giới hạn DRC chân `TQFP-64`).

| Hạng mục (Fab Parameter) | Giá trị khuyến nghị (Chuẩn không phụ phí) | Ghi chú kỹ thuật |
| :--- | :--- | :--- |
| **Base Material** | `FR-4` (TG135–TG140 tiêu chuẩn; khuyến nghị `TG150` nếu chạy tải liên tục > 5A) | Chịu nhiệt tốt quanh dàn 8× `TO-220F` (`Q2..Q9`) và 2× `MC34063` (`U24, U25`) |
| **Layers** | `2 Layers` (Top Layer + Bottom Layer) | Không có plane nội, bắt buộc ưu tiên mặt phẳng Ground ở Bottom Layer |
| **PCB Thickness** | `1.6 mm` | Đủ độ cứng cơ khí cho `MOLEX 5566` (`U5`, `CN5`), dàn 8× `TO-220F` & thanh tản nhiệt |
| **Outer Copper Weight** | **`1 oz` (35 µm)** *(Bắt buộc cho pitch `0.50mm` TQFP-64)* | Bù dòng cho nhánh `+85V` / `GND` công suất / `Motor Phase` bằng Polygon cả 2 lớp + Via Stitching + mở mặt nạ hàn đắp thiếc (Solder Mask Window) |
| **Min. Track / Spacing** | `0.15 mm / 0.15 mm` (~6 mil / 6 mil) *(Template JLCPCB 2-Layer hỗ trợ `5 mil = 0.127mm`)* | Không đi dây dưới `0.15mm` để đạt tỷ lệ thành công 100% ở mọi xưởng |
| **Min. Via Hole / Diameter** | Lỗ khoan `0.30 mm` (`11.8 mil`) / Đường kính pad `0.60 mm` (`23.6 mil`) | Chuẩn không tính phí micro-via tại JLCPCB / PCBWay |
| **Solder Mask Color** | **`Green` (Xanh lá)** *(Khuyến nghị số 1)* | Xanh lá giữ được vách ngăn phủ xanh (`≥ 0.08–0.10mm`) giữa các chân `0.50mm` của `U1`, chống bắc cầu thiếc. Đen nhám/Trắng thường bị bung vách ngăn này |
| **Surface Finish** | `HASL` / `LeadFree HASL` (tiết kiệm) hoặc **`ENIG` (Mạ vàng)** | Chọn **ENIG** nếu cần mặt pad `TQFP-64 0.5mm` phẳng tuyệt đối |
| **Via Covering** | `Tented Vias` (Phủ kín phủ xanh lên toàn bộ Via) | Đã bật sẵn `viaTopExpan: -1000` trong `RULE` của `PCB1` |

---

## 2. Bảng Thiết Lập DRC Toàn Cục Trong EasyEDA Pro (`Design -> Design Rule`)

`PCB1` hiện đang nạp template `JLCPCB Capability(Two Layers Board)` (cho phép tối thiểu фабрик `5 mil` track / `6 mil` clearance). Khi vẽ mạch thực tế, áp dụng ngưỡng thiết kế an toàn cao hơn dưới đây:

### 2.1. Thông số chung (Global Rules)

| Tham số EasyEDA Pro (Rule Name) | Giá trị đặt (`mm`) | Quy đổi (`mil`) | Lý do / Ràng buộc linh kiện |
| :--- | :---: | :---: | :--- |
| **Track Width (Min / Default / Max)** | `0.15` / `0.25` / `5.00` | `5.9` / `9.8` / `197` | `0.25mm` chuẩn cho logic; `0.18–0.20mm` cho breakout chân `U1`; công suất dùng Polygon/Track rộng |
| **Clearance (General Copper-to-Copper)** | `0.18` *(Min tuyệt đối: `0.15`)* | `7.1` *(Min: `5.9`)* | Phải `≤ 0.20mm` để không báo lỗi DRC giữa 2 pad kề nhau của `U1` (`TQFP-64 P0.50mm`, khe pad ~`0.20–0.22mm`) |
| **Via Diameter (Outer)** | `0.60` (Min) / `0.70` (Default) | `23.6` / `27.5` | Vòng đồng (annular ring) `≥ 0.15mm`, bền nhiệt khi hàn *(lưu ý nâng từ mặc định `0.15/0.30mm` của template lên `0.30/0.60mm` để không mất phụ phí khoan lỗ `< 0.3mm`)* |
| **Via Drill Diameter** | `0.30` (Min) / `0.35` (Default) | `11.8` / `13.8` | Chuẩn lỗ khoan cơ khí giá rẻ của JLCPCB / PCBWay |
| **Via-to-Via Clearance** | `0.25` (khác net) / `0.20` (cùng net) | `9.8` / `7.9` | An toàn cho khoan CNC không vỡ vách FR-4 |
| **Pad-to-Via / Track-to-Pad** | `0.18` | `7.1` | Phù hợp breakout chân `TQFP-64`, `TSSOP-20/28` (`P0.65mm`), `SC-70-3`, `0603` |
| **Copper-to-Board Outline** | `0.40` (Tín hiệu/GND) / `1.00` (Cao áp `+85V`) | `15.7` / `39.4` | Tránh lộ mép đồng khi phay V-cut / CNC Router |
| **Thru-Hole Drill to Copper** | `0.30` | `11.8` | Ngăn rách thành lỗ mạ xuyên (PTH) |
| **Solder Mask Expansion** | `0.05` | `2.0` | Giữ lại vách phủ xanh (solder mask dam) giữa các chân `P0.50mm` |
| **Paste Mask Expansion** | `0.00` | `0` | Chuẩn mở kem thiếc Stencil SMT |
| **Minimum Silkscreen Width / Height** | Width `0.15` / Height `0.80` | `6.0` / `31.5` | Chữ in lụa rõ nét; khoảng cách chữ tới Pad trần `≥ 0.15mm` |

### 2.2. Thông số Phủ Đồng (Copper Region / Pour Rules)

| Tham số Polygon | Vùng Logic / Tín hiệu (`GND` Khu Điều Khiển) | Vùng Công Suất (`GND` Khu Cầu H, `+85V`, Pha Động Cơ) |
| :--- | :--- | :--- |
| **Copper Clearance** | `0.25 mm` (~10 mil) | **`0.80 mm – 1.00 mm`** (so với mọi net khác áp) |
| **Pad Connection** | `Spoke / Thermal Relief` (`Width 0.30mm`, 4 tia) để dễ hàn `0603` & chân IC | **`Direct` (Nối thẳng toàn mặt)** cho pad SMD công suất và chân `1–4` của `U10, U15` (`TMCS1101`); chân xuyên lỗ (`Q2..Q9`, `U5`, `CN5`, tụ `C25, C29`) dùng `Direct` hoặc `Thermal 4 tia dày 0.70mm` |
| **Remove Islands (Dead Copper)** | **Bật (`Yes` / `isKeepIsland: false`)** — Xóa đảo đồng chết | **Bật (`Yes` / `isKeepIsland: false`)** |
| **Min. Neck Width** | `0.25 mm` | `0.80 mm` |

---

## 3. Phân Nhóm Net Classes (Ánh Xạ Chính Xác Tên Net Trong `PCB1`)

Bảng dưới đây liệt kê **chính xác tên `padNet` thực tế đã biên dịch trong `ProPrj_DRIVER_2026-12-25_V4.epro2`** (bao gồm cả các net tự động `$2N*`, `$3N*`) để thiết lập `Net Rules` hoặc lập trình script routing chính xác 100%:

| Net Class | Tên Net chính xác trong `PCB1` (`DRIVER.epru`) | Track Width (`mm`) | Clearance (`mm`) | Ghi chú đi dây trên mạch 2 lớp (`1 oz`) |
| :--- | :--- | :---: | :---: | :--- |
| **`HV_POWER`** | `+85V`, `PM_B+`, `PM_B-`, `$2N72` (`CN5.3` <-> `U10.3/4`), `$2N97` (`CN5.4` <-> `Q2.3/Q3.2`), `$2N95` (`Q4.3/Q5.2` <-> `U10.1/2`), `$2N96` (`Q8.3/Q9.2` <-> `U15.1/2`), và nhánh `GND` công suất nối `U5.4/6`, `C25.2`, `C26.2`, `C29.2`, `Q3.3, Q5.3, Q7.3, Q9.3` | **`≥ 2.50 – 5.00`** *(Ưu tiên Polygon Pour)* | **`0.80` (Phủ xanh)** / **`1.25` (Pad trần)** | Theo IPC-2221B (đỉnh xung `100–200V`): khe hở đồng tối thiểu `0.80mm` dưới phủ xanh và `≥ 1.25mm` giữa các pad trần của `Q2..Q9`, `U5`, `CN5`. Đắp Polygon cả Top+Bottom ghép song song bằng dàn Via `0.35/0.70mm` (hoặc chừa cửa sổ mở phủ xanh đắp thiếc nếu dòng pha `> 4A`). |
| **`HV_SW_BOOT`** | Chân `VB`: `$2N102, $2N103, $2N104, $2N105`; chân `HO`: `$2N98, $2N99, $2N100, $2N101`; Gate MOSFET trên: `$2N89, $2N90, $2N91, $2N92`; mạch nạp bootstrap quanh `U6/11/16/20` & `U7/12/17/21`; chuỗi trở `33kΩ` chia áp `+85V` (`$1N295, $1N296, $1N299`, `200VDET`) | `0.50 – 1.00` (`HO`, `VS` tới Gate/Source: `0.60 – 0.80`) | **`0.80`** | Node có `dv/dt` rất lớn (nhảy `0V <-> +85V`). Đi cực ngắn, **tuyệt đối không** phủ `GND` logic ngay sát bên dưới hoặc đi song song với dây ADC/Encoder. |
| **`GATE_LO`** | Chân `LO` của `U9, U13, U18, U22`: `$2N85, $2N86, $2N87, $2N88`; Gate MOSFET dưới (`Q3, Q5, Q7, Q9`): `$2N81, $2N82, $2N83, $2N84` (qua cụm trở `47Ω`/`270Ω` & diode `D6..D13`) | `0.50 – 0.80` | `0.30` (nhánh High-side giữ `0.80` với Low-side) | Xung dòng nạp/xả Gate đỉnh 0.5A–1A. Đi cặp sát nhau với đường hồi Source (`VS` cho High-side, `GND` chân Source cho Low-side) để giảm diện tích vòng lặp. |
| **`AUX_24V_SW`** | `+24V`, `+15V`, `+5V`; node xung Buck `U24` (`+24V -> +15V`): `$3N18` (`U24.2/D14.1/U27.1`), `$3N26` (`Ipk`); node xung Buck `U25` (`+15V -> +5V`): `$3N17` (`U25.2/D15.1/U28.1`), `$3N25` (`Ipk`); ngõ ra Darlington `Q1` -> `CN2, CN3` | `+24V` / `+5V`: `0.80 – 1.50`<br>`+15V`: `0.60 – 1.00`<br>`$3N17, $3N18`: `1.00 – 1.50` | `0.30` (`+24V`: `0.40`) | Vòng đóng cắt `MC34063` (Tụ Vin -> Pin 1/2 -> Diode `D14/D15` -> Cuộn cảm `U27/U28` -> Tụ Vout -> GND) phải cực gọn trên **Top Layer**. |
| **`PWR_3V3_ANA`** | `+3.3V` (từ `U29` `AMS1117-3.3`), lõi 1.8V `VDD` của `U1` (các chân `5, 43, 59` lọc bằng 6 tụ `2.2uF` `C0603`: `C10, C12, C14, C18, C20, C22`), `VDDA` (qua trở `0Ω` `R16, R22`) | `+3.3V`: `0.50 – 1.00`<br>Nhánh vào chân MCU: `0.25 – 0.30` | `0.20` | Tụ `2.2uF` và `100nF` đặt sát chân `U1` nhất có thể trên Top Layer. |
| **`ANALOG_SENSE`** | `CBD_A`, `CBD_B`, `$2N70` (`U10.7`), `$2N65` (`U15.7`), `COMP1A`, `COMP2A`, `ADCINA3`, `ADCINB3`, `AIO6, AIO10, AIO12, AIO14`, `DA_A`, `DA_B`, `TEM` (`TH1`), `24V` (ADC chân `U1.19`), `85V` (ADC chân `U1.18`), `A7` | `0.25 – 0.35` | **`0.30`** (cách dây số/PWM `≥ 0.60`) | *(Chú ý: Net `24V` và `85V` không dấu `+` là tín hiệu Analog sau chia áp vào chân 19 & 18 của `U1`, khác hoàn toàn nguồn `+24V` và `+85V`!)*. Luôn có mặt `GND` tĩnh bên dưới. |
| **`DIFF_RS422`** | Ngõ vào Encoder vi sai từ `CN8` qua Ferrite `L1..L4` & trở kết cuối vào `U26` (`AM26LV32EIDR`), dẫn về `MA`, `MB` | `0.25 – 0.30` | Giữa cặp `+`/`-`: `0.20`<br>Cách net khác: `0.45` | Đi song song từng cặp vi sai, lệch chiều dài trong cặp `≤ 1.0 mm`, đặt trở kết cuối sát chân `U26`. |
| **`DIGITAL_SIG`** | `EPWM1A..4B`, `PULSE`, `PULSE_PRE`, `DIR`, `DIR_PRE`, `CLK`, `CLK-`, `MOSI`, `MISO`, `MISO_PRE`, `ENA`, `RXD`, `TXD`, `RTS`, `CTS`, `TCK_RET`, `TDO`, `GPIO*`, các net số `38, 39, 50, 51, 53..56` | `0.20 – 0.25` *(Chân `U1` breakout: `0.18 – 0.20`)* | `0.18 – 0.20` | Ưu tiên đi trên **Top Layer**. Đoạn nhảy xuống **Bottom Layer** phải ngắn nhất (`< 5–8mm`) kèm 1 **GND Stitching Via** ngay cạnh điểm chuyển lớp. |

---

## 4. Chiến Lược Phân Lớp & Phân Vùng Trên PCB 2 Lớp (Floorplanning & Layer Strategy)

### 4.1. Vai trò của 2 lớp đồng
- **Top Layer (Lớp 1 — Component & Primary Routing):**
  - Đặt 100% IC SMD, toàn bộ tụ trở `0603`/`0805`/`1206`, dàn MOSFET `Q2..Q9` (`TO-220F`) và Connector.
  - Đi **≥ 80% đường dây tín hiệu** ở Top Layer.
  - Đổ Polygon công suất cục bộ (`+85V`, `$2N97`, `$2N95`, `$2N72`, `PM_B+`, `$2N96`, `PM_B-`, và `GND` khu công suất).
- **Bottom Layer (Lớp 2 — Solid Reference Ground & Power Mirror):**
  - **Vùng Điều Khiển & Analog:** Phủ nguyên một mặt phẳng **`GND` liền mạch (Unbroken Ground Plane)**. Tuyệt đối không kéo bus dây dài ở Bottom cắt ngang mặt `GND` dưới bụng `U1` (`TMS320F28032`), khối Op-amp (`U2, U4`) và đường về từ `U10, U15` (`TMCS1101`).
  - **Vùng Công Suất:** Phủ Polygon `GND` công suất và gương dòng cao áp (`+85V`, các pha động cơ) ghép song song với Top Layer qua dàn Via Stitching để nhân đôi tiết diện đồng lên tương đương `2 oz` (`70 µm`).

### 4.2. Phân vùng không gian trên Board (4 Khu Vực Rõ Ràng)

```text
+-----------------------------------------------------------------------+
|  [VÙNG 3: I/O & GIAO TIẾP NGOÀI]       |  [VÙNG 2: NGUỒN PHỤ DC-DC]   |
|  CN8 (Encoder RS422 + L1..L4 + U26)    |  +24V In -> U24 (+15V Buck)  |
|  CN10 (RS232 + U33 TRS3243)            |          -> U25 (+5V Buck)   |
|  Opto TLP291-4 (U34) + Input (CN9/11)  |          -> U29 (+3.3V LDO)  |
|  SPI (U35) / Darlington 24V (Q1,CN2/3) |                              |
+----------------------------------------+------------------------------+
|  [VÙNG 1: DSP C2000 & ANALOG]          |  [RÃNH CÁCH LY / BIÊN GIỚI]  |
|  CN1 (JTAG) -> U1 (TMS320F28032)       |  U8,14,19,23 -> U9,13,18,22  |
|  Op-Amp (U2, U4), Chia áp 200VDET      |  U10, U15 (TMCS1101 đặt kẹp  |
|  (Mặt GND sạch tuyệt đối ở Bottom)     |  trên ranh giới HV <-> 5V)   |
|                                        +------------------------------+
|                                        |  [VÙNG 4: CÔNG SUẤT +85V]    |
|                                        |  8× MOSFET Q2..Q9 (TO-220F)  |
|                                        |  Tụ Bulk 100V (C25, C26, C29)|
|                                        |  U5 (Power In) & CN5 (Motor) |
+----------------------------------------+------------------------------+
```

### 4.3. Kỹ Thuật Tách Vùng Phủ Đồng Cho Net `"GND"` Chung (`164 Pads`)
Trong `PCB1`, đất công suất (`PGND` cũ) và đất điều khiển đã được gộp chung vào **1 tên net duy nhất là `"GND"`** (`164 pads`). Vì vậy, **KHÔNG** vẽ 1 hình chữ nhật `Copper Region (GND)` trùm kín cả bo một cách mù quáng, mà phải chia làm **2 Polygon `GND` tách biệt nối nhau qua 1 cổ thắt (Star Neck)**:
1. **Polygon `GND_POWER` (Vùng 4):** Chỉ bao phủ chân `U5.4, U5.6`, cực âm tụ Bulk `C25.2, C26.2, C29.2`, và chân Source của 4 MOSFET dưới `Q3.3, Q5.3, Q7.3, Q9.3`.
2. **Polygon `GND_CONTROL` (Vùng 1, 2, 3):** Bao phủ toàn bộ khối `U1`, Analog (`U2, U4`), thứ cấp cảm biến dòng (`U10.5, U15.5`), chân `3 (GND)` của `M81734FP` (`U9, U13, U18, U22`), nguồn phụ (`U24, U25, U29`) và I/O.
3. **Điểm nối duy nhất (Star Point):** Nối `GND_POWER` và `GND_CONTROL` bằng một dải đồng rộng `2.5–3.5 mm` ngay tại cụm tụ lọc nguồn đầu vào gần `U5` / `C24`. Nhờ khe hở phân vùng (split slot rộng `1.0 mm`) ngăn giữa Vùng 4 và Vùng 1, dòng xung nhiều Ampe của cầu H sẽ quay thẳng về `C25/C29/U5` mà **không bao giờ chảy tạt qua dưới bụng vi điều khiển `U1`**.

---

## 5. Quy Tắc Layout Chi Tiết Cho Từng Khối Nhạy Cảm

### 5.1. Khối 4 Nhánh Cầu H (`U9, U13, U18, U22` — `M81734FP` + `Q2..Q9` — `2SK3555-01MR`)
- **Tụ Bootstrap (`C28, C34, C39, C44` — `10uF 1210`):** Đặt **sát nhất có thể (`≤ 3–5mm`)** ngay cạnh chân `8 (VB)` và chân `6 (VS)` của từng IC `M81734FP`. Tiếp theo mới đến diode bootstrap `D1FL20U` (`U7, U12, U17, U21`) và trở `100Ω 1206` (`U6, U11, U16, U20`).
- **Tụ Bypass `VCC` `+15V` (`100nF 0603`):** Đặt sát chân `1 (VCC)` và chân `3 (GND)` của từng `M81734FP` (`≤ 3mm`).
- **Mạch kích Gate (`270Ω` // `47Ω` + `1SS187` `D6..D13`):** Đặt sát chân Gate của từng MOSFET `Q2..Q9`. Đường từ `HO` -> trở Gate -> Gate MOSFET High-side đi song song sát cạnh đường `VS` -> Source MOSFET High-side.
- **Giảm cảm kháng ký sinh cầu H:** Tụ hóa cao áp `C25, C29` (`47uF 100V`) kèm tụ `C26` (`100nF`) đặt ngay sát đường `+85V` (Drain `Q2, Q4, Q6, Q8`) và `GND_POWER` (Source `Q3, Q5, Q7, Q9`).
- **Bố trí cơ khí 8× `TO-220F-3` (`Q2..Q9`):**
  - Xếp thẳng hàng sát một cạnh biên PCB (lưng nhựa `TO-220F` quay ra ngoài mép mạch hoặc áp chung vào 1 thanh nhôm tản nhiệt thẳng) để bắt ốc M3 dễ dàng.
  - Tâm lỗ ốc `TO-220F` cách đều nhau tối thiểu `11.5 mm – 12.5 mm` (khe hở giữa 2 thân MOSFET `≥ 1.3–2.3mm`).
  - Cảm biến nhiệt NTC `TH1` (`NCP18XV103E03RB` 0603) đặt sát khu vực chân dàn MOSFET/tản nhiệt (cách đồng `+85V` tối thiểu `1.5mm`).

### 5.2. Khối Cảm Biến Dòng Cách Ly Hall (`U10, U15` — `TMCS1101A3BQDR`, SOIC-8)
- Chân `1, 2 (IN+)` và chân `3, 4 (IN-)` mang toàn bộ dòng điện pha động cơ áp cao (`$2N95 -> $2N72` trên `U10`; `$2N96 -> PM_B-` trên `U15`), còn chân `5..8` là mạch Analog `+5V` cách ly.
- **Bắt buộc:**
  1. Nối chập cứng chân `1+2` thành dải đồng rộng (`≥ 2.0–3.0mm`) và chân `3+4` thành dải đồng rộng (`≥ 2.0–3.0mm`), dập thêm 3–4 via `0.35/0.70mm` sát pad nếu đi 2 mặt.
  2. **Vùng cấm phủ đồng (Keep-out Zone dưới bụng SOIC-8):** Tạo vùng cấm đồng (No Copper / Cutout cả Top và Bottom) rộng tối thiểu **`2.5 mm – 3.0 mm`** chạy dọc dưới bụng IC ngăn cách hoàn toàn phía chân `1–4` và phía chân `5–8`.
  3. Tụ lọc nguồn `100nF` đặt sát chân `8 (+5V)` và `5 (GND)` (`≤ 2.5mm`); mạch RC lọc ngõ ra (`R39/C33`, `R46/C37`) đặt gần phía đầu vào ADC của `U1`.

### 5.3. Khối Cách Ly Quang (`U34` — `TLP291-4(GB,E)`, SO-16)
- Tạo **rãnh cấm đồng cả 2 lớp (Top + Bottom Keep-out)** chạy dọc dưới bụng `U34` (khe trống không đồng giữa hai hàng chân sơ cấp và thứ cấp rộng **`≥ 3.5 mm – 4.0 mm`**). Không bất kỳ đường mạch hay mặt `GND` nào được đi xuyên qua dưới bụng Opto.

### 5.4. Khối Vi Điều Khiển `TMS320F28032PAGT` (`U1` — `TQFP-64`, Pitch `0.50mm`)
- **Tụ lọc lõi 1.8V (`VDD` — chân `5, 43, 59`):** 6 tụ `2.2uF 0603` (`C10, C12, C14, C18, C20, C22`) và các tụ `100nF 0603` đi kèm phải đặt **ngay sát chân `VDD` và `VSS` tương ứng (`≤ 2.5 mm`)** trên Top Layer.
- **Tụ lọc `VDDIO` (chân `28, 56`) & `VDDA` (chân `15`):** Mỗi chân nguồn có ít nhất 1 tụ `100nF 0603` đặt sát chân trước khi nối qua via xuống mặt `GND_CONTROL`.
- **Breakout chân `0.50mm`:** Đi dây thẳng vuông góc ra khỏi mũi pad `TQFP-64` tối thiểu `0.5mm` bằng track `0.18mm` hoặc `0.20mm` trước khi bẻ góc `45°`. Không đặt via lọt giữa 2 chân kề nhau.
- **Cổng nạp JTAG (`CN1` — `A2501WV-10P`):** Đặt gần `U1` (`≤ 25–30mm`), tránh đi dây JTAG gần khu vực `MC34063` (`U24, U25`) hoặc `M81734FP`.

### 5.5. Khối Nguồn Xung Buck `+24V -> +15V` (`U24`) & `+15V -> +5V` (`U25`)
- Đường hồi tiếp chia áp về chân `5` (`$3N14` cho `U24`, `$3N13` cho `U25`) phải lấy mẫu **sau tụ lọc đầu ra** (`C53, C55, C57`) và đi tránh xa bụng cuộn cảm `U27, U28` (`150uH`) cùng diode `D14, D15` (`MBRS130LT3G`) tối thiểu `5 mm`.
- Tụ định thời `470pF` (`C48, C49`) đặt sát chân `3` và chân `4 (GND)` của `U24, U25`.

---

## 6. Quy Tắc Cơ Khí, Lắp Ráp & Testability (DFM / DFA / DFT)

1. **Lỗ bắt vít định vị mạch (Mounting Holes):**
   - Bố trí **4 lỗ ốc M3** ở 4 góc board: lỗ khoan `3.2 mm`, vùng cấm linh kiện/đồng quanh tâm lỗ đường kính `≥ 6.5 mm`.
   - Lỗ bắt vít gần vùng công suất `+85V` để **Non-Plated / Không nối net** và cách vùng đồng `+85V` tối thiểu `2.5 mm`.
2. **Khoảng cách giữa các linh kiện (Component Courtyard Clearance):**
   - Giữa các tụ trở `0603`: khe hở pad-to-pad `≥ 0.35 mm` (thân cách thân `≥ 0.30 mm`).
   - Quanh dàn Connector cắm (`CN1..CN13`, `U5`): chừa trống `≥ 2.0 mm` quanh thân nhựa để thao tác cắm/rút giắc.
   - Quanh IC `TQFP-64` (`U1`): chừa hành lang `≥ 1.5–2.0 mm` từ đầu pad ra tới hàng tụ `0603` để dễ kiểm tra và sửa hàn.
3. **Điểm đo kiểm (`TP1..TP18` — `Test-Point-0.5mm`):**
   - Nếu còn chỗ, khuyến nghị mở rộng pad Test Point lên `1.0 mm` hoặc bổ sung 2 lỗ cắm cọc `GND` để kẹp mass que đo Oscilloscope an toàn.
4. **Góc đi dây & Teardrops:**
   - Chỉ bẻ góc dây **`45°`**, không đi góc vuông `90°` hay góc nhọn `< 90°`.
   - Sau khi đi dây xong 100%, chạy **`Tools -> Teardrops...`** cho toàn bộ Pad xuyên lỗ và Via.

---

## 7. Checklist Kiểm Tra Cuối Trước Khi Xuất Gerber Đặt Mạch

- [ ] Thu phóng khung **`Board Outline`** về đúng kích thước cơ khí thực tế (không để khung tạm `1400 × 750 mm`).
- [ ] Chạy `DRC Check` trong EasyEDA Pro: **`0 Errors`** và **`0 Unrouted Nets (Ratlines = 0)`**.
- [ ] Kiểm tra khe hở đồng của toàn bộ mạng `HV_POWER` (`+85V`, `PM_B±`, `$2N72, $2N95, $2N96, $2N97`) và `HV_SW_BOOT` đạt **`≥ 0.80 mm`** (dưới phủ xanh) và **`≥ 1.25 mm`** (giữa các pad trần) so với `GND` và tín hiệu thấp áp.
- [ ] Xác nhận Polygon `GND` đã được tách rãnh giữa vùng cầu H (`Q2..Q9`, `C25, C29`) và vùng điều khiển (`U1`), chỉ nối tại 1 cổ sao gần `U5`.
- [ ] Xác nhận vùng dưới bụng `U34` (`TLP291-4`) và `U10, U15` (`TMCS1101`) **không có đồng** ở cả Top và Bottom.
- [ ] Xác nhận mặt Bottom dưới `U1` (`TMS320F28032`) là mặt phẳng `GND` liền lạc, không bị cắt đứt bởi các bus dây dài.
- [ ] Đã bật **Tented Vias**, xóa **Dead Copper Islands**, thêm **Teardrops**, và kiểm tra chữ **Silkscreen** không đè lên bất kỳ Pad hàn nào.
- [ ] Đặt mạch với thông số: **2 Layers | FR-4 1.6mm | Outer Copper `1 oz` | Solder Mask `Green` | Min Track/Space `6/6 mil` | Min Hole `0.3mm`**.
