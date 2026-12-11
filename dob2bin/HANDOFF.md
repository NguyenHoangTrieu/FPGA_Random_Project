# DOB2BIN: chuyển ngày sinh sang số nhị phân 16-bit qua UART, chạy trên FPGA

**Trạng thái:** đã xong phần thiết kế, đang chờ review. Chưa có RTL.
**Ngày:** 2026-12-11 · **Rev:** A
**Người code tiếp:** thread mới (Sonnet). Đọc hết file này trước khi viết code. Tài liệu đi kèm:
- `docs/dob2bin_architecture.drawio`: 3 trang (Functional Block Diagram, Clock & Reset Tree kèm bảng tín hiệu và timing, Control FSM U5 kèm bảng output). Bố cục kiểu datasheet TI, màu và ký hiệu theo FOX-M4. Trang 2 là clock tree (PIN_23 → khối Clock Control có sẵn của Cyclone IV → mạng GCLK → mọi thanh ghi, không có buffer tự thêm) và reset tree (rst_n từ U10 fan-out thường). tick16 là clock enable, không phải clock riêng. Trang 3 là state diagram Moore chuẩn kèm bảng encoding/output và bảng chuyển trạng thái. PNG xem nhanh: `docs/dob2bin_arch_p1_functional_block.png`, `dob2bin_arch_p2_clock_reset.png`, `dob2bin_arch_p3_fsm.png`
- `docs/dob2bin_pinmap.xlsx`: pin map đầy đủ, header P2, cách đấu dây, bảng tính mức GPIO theo ngày sinh, các dòng QSF sinh sẵn

---

## 1. Mục tiêu

Đề gốc là bài Cadence: viết Decimal→Binary bằng Verilog-A, mô phỏng transient rồi đọc kết quả bằng marker. Ở đây bài toán được chuyển thành **một ứng dụng chạy thật trên FPGA**:

1. Người dùng gõ ngày sinh `DD/MM/YYYY` rồi Enter trên terminal của PC. Dữ liệu đi qua USB-UART vào **UART RX** của FPGA.
2. FPGA kiểm tra cú pháp và tính hợp lệ của ngày. Nếu hợp lệ, FPGA ghép **DDMM** (ngày + tháng) thành một số thập phân và chuyển sang **binary 16-bit**.
3. Giá trị 16-bit được xuất ra **16 GPIO nằm liền nhau trên header P2** và giữ nguyên cho tới lần nhập hợp lệ tiếp theo.
4. **UART TX** gửi lại `Done!\r\n`. Nếu input sai thì gửi `Err!\r\n` và GPIO giữ giá trị cũ.

Ví dụ: `20/10/2004⏎` cho DDMM = **2010**, tức `0000 0111 1101 1010` (0x07DA), và TX trả `Done!`.

> Lưu ý: code dùng **Verilog HDL tổng hợp được** (Verilog-2001), không phải Verilog-A. Phần "đọc marker" của đề gốc tương ứng với hai thứ: đặt cursor trên waveform GTKWave/Questa trong testbench, và đo trực tiếp 16 chân GPIO trên board.

## 2. Phần cứng

| Mục | Giá trị |
|---|---|
| Board | Core board Cyclone IV "OurFPGA 酷睿掌中宝 1A" (bán trên AliExpress) |
| FPGA | EP4CE6E22C8 (144-EQFP), 6 272 LE |
| Clock | X1 50 MHz, PIN_23 |
| I/O | VCCIO 3.3 V cho mọi bank (LM1085-3.3). **Không chịu được 5 V** |
| Nạp | J-Link + openFPGALoader qua script `bin/fpga` (`fpga sram dob2bin`) |
| UART | **Board không có USB-UART.** Cần module USB-TTL loại 3.3 V (CP2102 / CH340 / FT232), đặt jumper ở 3.3 V |

Nguồn pinout:
- `docs/ref/ep4ce6_core_board_1A_schematic.pdf` (schematic của người bán, sheet 6 là các header P1–P4)
- https://github.com/trozodejamon/ep4ce6CoreBoard

## 3. Pin map (header P2, 2×14, bước 2.54 mm). Bản đầy đủ nằm trong `docs/dob2bin_pinmap.xlsx`

Chọn P2 vì 24 chân I/O ở đây nằm liền nhau và không trùng LED hay nút nhấn. P1 thì chứa PIN_98/87 (LED on-board), còn P3/P4 để dành cho module SDRAM.
**Cần rút module VGA/SD ra** nếu đang cắm vào P2.

| Header | FPGA pin | Signal | Dir |
|---|---|---|---|
| P2.1 | n/a | GND | nối với GND của USB-UART |
| P2.2 | n/a | 3V3 | không dùng |
| P2.3 | PIN_86 | `uart_rx` | in (nối với TXD của adapter) |
| P2.4 | PIN_85 | `uart_tx` | out (nối với RXD của adapter) |
| P2.5 / P2.6 | PIN_84 / PIN_83 | spare | |
| P2.7 | PIN_80 | `gpio_bin[15]` (MSB) | out |
| P2.8 | PIN_77 | `gpio_bin[14]` | out |
| P2.9 | PIN_76 | `gpio_bin[13]` | out |
| P2.10 | PIN_75 | `gpio_bin[12]` | out |
| P2.11 | PIN_74 | `gpio_bin[11]` | out |
| P2.12 | PIN_73 | `gpio_bin[10]` | out |
| P2.13 | PIN_72 | `gpio_bin[9]` | out |
| P2.14 | PIN_71 | `gpio_bin[8]` | out |
| P2.15 | PIN_70 | `gpio_bin[7]` | out |
| P2.16 | PIN_69 | `gpio_bin[6]` | out |
| P2.17 | PIN_68 | `gpio_bin[5]` | out |
| P2.18 | PIN_67 | `gpio_bin[4]` | out |
| P2.19 | PIN_66 | `gpio_bin[3]` | out |
| P2.20 | PIN_65 | `gpio_bin[2]` | out |
| P2.21 | PIN_64 | `gpio_bin[1]` | out |
| P2.22 | PIN_60 | `gpio_bin[0]` (LSB) | out |
| P2.23 / P2.24 | PIN_59 / PIN_58 | spare | |
| P2.25 / P2.27 | n/a | GND | |
| P2.26 / P2.28 | n/a | 3V3 / **5V** | ⚠ không chạm vào 5V |

Các chân on-board:

| Signal | Pin | Ghi chú |
|---|---|---|
| `clk_50m` | PIN_23 | 50 MHz |
| `rst_btn_n` | PIN_88 | nút RESET, active-low, pull-up 10 k |
| `s1_n` | PIN_24 | nút S1, active-low, pull-up. Dùng để clear output (tuỳ chọn) |
| `led_n[0]` | PIN_98 | LED1, active-low |
| `led_n[1]` | PIN_87 | LED2, active-low |

Đọc header từ trái sang phải, từ trên xuống dưới, ở các hàng 4–11 (P2.7 → P2.22) sẽ ra đúng BIN[15] … BIN[0], tức MSB đứng trước.

## 4. Giao thức UART

- **115200 baud, 8N1**, không có flow control. Mức logic 3.3 V.
- Cú pháp input: `D D sep M M [ sep Y Y Y Y ] (CR | LF)`, với `sep ∈ { '/', '-', '.' }`.
  - Năm là **tuỳ chọn**. Nếu có năm thì nó chỉ được dùng để kiểm tra ngày 29/02.
  - Ở IDLE, FSM bỏ qua CR/LF và khoảng trắng đứng đầu, nên `CRLF` không sinh ra 2 frame.
  - Ngày và tháng **bắt buộc 2 chữ số** (`05/09`, không nhận `5/9`).
- Phản hồi:
  - Hợp lệ: nạp output rồi gửi `"Done!\r\n"` (7 byte).
  - Sai cú pháp hoặc ngày không tồn tại: gửi `"Err!\r\n"` (6 byte), output **giữ nguyên**.
- FPGA **không echo** ký tự. Người dùng cần bật *local echo* trên terminal (picocom `--echo`, PuTTY "Local echo: Force on").
- Tham số `VERBOSE` (mặc định 0). Khi bằng 1, sau `Done!` gửi thêm một dòng `2010 = 0000011111011010\r\n`.

## 5. Kiến trúc (xem trang "Functional Block Diagram" và "Clock & Reset" trong `docs/dob2bin_architecture.drawio`)

Toàn bộ thiết kế chạy trong **một clock domain** `clk_50m`. Reset là active-low, assert bất đồng bộ và de-assert đồng bộ.

| ID | Module (file) | Chức năng | Port chính |
|---|---|---|---|
| U10 | `reset_sync.v` | Đồng bộ reset 2-FF | `clk, rst_btn_n → rst_n` |
| U11 | `baud_gen.v` | Tạo tick 16× baud: chia cho `CLK_HZ/(BAUD*16)` = 27, thực tế 115 741 baud, lệch +0.47 % | `→ tick16` |
| U1 | `uart_rx.v` | Sync 2-FF, oversample 16×, lấy mẫu giữa bit (có thể vote 3 mẫu 7/8/9), báo lỗi stop bit | `rx → data[7:0], valid, frame_err` |
| U8 | `uart_tx.v` | 8N1, LSB trước, line idle ở mức 1 | `data[7:0], start → tx, busy` |
| U2 | `date_parser.v` | ASCII → BCD. FSM nội bộ theo byte: IDLE → READ_DAY (2 số) → sep → READ_MON (2 số) → ⏎ xong, hoặc sep → READ_YEAR (4 số) → ⏎ xong. Ký tự sai ở bất kỳ bước nào báo `syntax_err`. Được xoá về IDLE khi U5 về IDLE | `rx_data, rx_valid → day_bcd[7:0], mon_bcd[7:0], yr_bcd[15:0], has_year, frame_done, syntax_err` |
| U3 | `date_validator.v` | Kiểm tra tháng 01–12 và ngày 01–days_in_month. 29/02 chỉ hợp lệ khi năm nhuận hoặc không nhập năm | `→ date_ok, date_err` |
| U4 | `bcd2bin.v` | `DDMM = D1·1000 + D0·100 + M1·10 + M0`, dùng shift-add | `bcd[15:0] → bin[15:0]` |
| U5 | `ctrl_fsm.v` | FSM chính (trang 3): IDLE → CHECK → LOAD → SEND_DONE → WAIT_TX → IDLE. Lỗi: SEND_ERR → WAIT_TX. S1: IDLE → CLEAR → IDLE. Output Moore xem bảng trang 3 | `frame_done, syntax_err, date_ok, resp_done, s1_press → load_en, clr, msg_sel, send, led_ok, led_err` |
| U6 | (trong top) | Thanh ghi output 16-bit có load-enable, reset về 0, S1 clear | `→ gpio_bin[15:0]` |
| U7 | `resp_gen.v` | ROM chứa message và bộ sequencer gửi từng byte | `msg_sel, send, tx_busy → tx_data, tx_start, done` |
| U9 | `led_status.v` | LED1 sáng khoảng 200 ms mỗi lần Done (từ `led_ok`). LED2 sáng sau lỗi (`led_err`) và tắt ở lần Done kế tiếp | `led_ok, led_err → led_n[1:0]` |
| U12 | `debounce.v` | Sync + debounce khoảng 10 ms cho S1, xuất xung `s1_press` 1 clk vào U5 | `s1_n → s1_press` |
| top | `dob2bin_top.v` | Ghép các module | xem mục 3 |

Gợi ý tính toán:
- **bcd2bin:** `x*1000 = (x<<10) - (x<<4) - (x<<3)`, `x*100 = (x<<6) + (x<<5) + (x<<2)`, `x*10 = (x<<3) + (x<<1)`. Max 3112 < 2^12, nên dư bit cho 16-bit. Có thể để Quartus tự suy ra phép nhân hằng; cả hai cách đều chấp nhận được.
- **Năm nhuận với BCD** `Y3 Y2 Y1 Y0`: đặt `yy = 10*Y1+Y0` và `cc = 10*Y3+Y2`. Năm nhuận khi `(yy != 0 && yy % 4 == 0) || (yy == 0 && cc % 4 == 0)`. Mẹo: `yy % 4 == 0` ⇔ `(2*Y1 + Y0) % 4 == 0`.
- **days_in_month:** 31 cho tháng {1,3,5,7,8,10,12}, 30 cho {4,6,9,11}, tháng 2 là 28 hoặc 29.

Tham số của top: `CLK_HZ = 50_000_000`, `BAUD = 115_200`, `VERBOSE = 0`.

## 6. Cấu trúc thư mục cần tạo

```
projects/dob2bin/
├── HANDOFF.md                 (file này)
├── docs/                      (đã có: drawio, PNG preview, schematic)
├── dob2bin.qpf                PROJECT_REVISION = "dob2bin"   ← script `fpga` cần file này
├── dob2bin.qsf
├── dob2bin.sdc
├── rtl/*.v
└── sim/  tb_*.v, Makefile (iverilog + gtkwave)
```

Build và nạp bằng script có sẵn: `fpga build dob2bin`, `fpga sram dob2bin`, `fpga flash dob2bin`.

### QSF (thêm vào template của `fpga new`)

```tcl
set_global_assignment -name FAMILY "Cyclone IV E"
set_global_assignment -name DEVICE EP4CE6E22C8
set_global_assignment -name TOP_LEVEL_ENTITY dob2bin_top
set_global_assignment -name VERILOG_FILE rtl/dob2bin_top.v   # + các file rtl khác
set_global_assignment -name SDC_FILE dob2bin.sdc
set_global_assignment -name RESERVE_ALL_UNUSED_PINS "AS INPUT TRI-STATED WITH WEAK PULL-UP"
set_global_assignment -name STRATIX_DEVICE_IO_STANDARD "3.3-V LVTTL"
set_location_assignment PIN_23 -to clk_50m
set_location_assignment PIN_88 -to rst_btn_n
set_location_assignment PIN_24 -to s1_n
set_location_assignment PIN_86 -to uart_rx
set_location_assignment PIN_85 -to uart_tx
set_location_assignment PIN_98 -to led_n[0]
set_location_assignment PIN_87 -to led_n[1]
set_location_assignment PIN_80 -to gpio_bin[15]
set_location_assignment PIN_77 -to gpio_bin[14]
set_location_assignment PIN_76 -to gpio_bin[13]
set_location_assignment PIN_75 -to gpio_bin[12]
set_location_assignment PIN_74 -to gpio_bin[11]
set_location_assignment PIN_73 -to gpio_bin[10]
set_location_assignment PIN_72 -to gpio_bin[9]
set_location_assignment PIN_71 -to gpio_bin[8]
set_location_assignment PIN_70 -to gpio_bin[7]
set_location_assignment PIN_69 -to gpio_bin[6]
set_location_assignment PIN_68 -to gpio_bin[5]
set_location_assignment PIN_67 -to gpio_bin[4]
set_location_assignment PIN_66 -to gpio_bin[3]
set_location_assignment PIN_65 -to gpio_bin[2]
set_location_assignment PIN_64 -to gpio_bin[1]
set_location_assignment PIN_60 -to gpio_bin[0]
set_instance_assignment -name WEAK_PULL_UP_RESISTOR ON -to uart_rx   # line idle = 1 khi rút adapter
```

### SDC

```tcl
create_clock -name clk_50m -period 20.000 [get_ports clk_50m]
derive_clock_uncertainty
set_false_path -from [get_ports {uart_rx rst_btn_n s1_n}]
set_false_path -to   [get_ports {uart_tx gpio_bin[*] led_n[*]}]
```

Mục tiêu khi compile là **0 Critical Warning** (hai project blink/buttons trước đây có Critical Warning vì thiếu `derive_clock_uncertainty` hoặc thiếu file sdc).

## 7. Kiểm chứng

### 7.1 Mô phỏng (Icarus Verilog + GTKWave, hoặc Questa nếu có license)

Cần có testbench `tb_dob2bin_top.v`, trong đó có một task `uart_send_byte` (dùng đúng baud thật) và một UART monitor đọc TX. Các case cần chạy:

| Input | Kỳ vọng GPIO | TX |
|---|---|---|
| `20/10/2004\r` | 2010 = `0x07DA` | Done! |
| `01/01\r` | 101 = `0x0065` | Done! |
| `31/12/1999\r` | 3112 = `0x0C28` | Done! |
| `29/02/2024\r` | 2902 = `0x0B56` | Done! |
| `29/02/2000\r` | `0x0B56` | Done! (năm chia hết cho 400) |
| `29/02/2023\r` | giữ giá trị cũ | Err! |
| `29/02/1900\r` | giữ giá trị cũ | Err! (năm chia hết cho 100) |
| `31/04/2005\r` | giữ giá trị cũ | Err! |
| `00/10\r`, `15/13\r`, `32/01\r` | giữ giá trị cũ | Err! |
| `2a/10\r`, `20/10/20\r`, `20\r` | giữ giá trị cũ | Err! |
| `20-10-2004\r\n` | `0x07DA` | Done! (chỉ 1 lần, LF bị bỏ qua) |
| Baud lệch ±2 % | vẫn đúng | |

Ngoài ra cần unit test cho `bcd2bin` (quét toàn bộ 0101…3112) và cho `date_validator` (so sánh với một reference model viết trong testbench).

**Tương ứng với yêu cầu "marker" của đề gốc:** chụp waveform có cursor đặt sau `Done!`, hiển thị `gpio_bin` ở dạng binary và dạng unsigned decimal.

### 7.2 Trên board

1. Nối dây theo mục 3 (3 dây: GND, TXD→P2.3, RXD←P2.4). **Không nối VCC** của adapter.
2. Chạy `fpga sram dob2bin`, rồi mở terminal: `picocom -b 115200 --echo /dev/ttyUSB0`.
3. Gõ `20/10/2004` rồi Enter. Terminal phải in ra `Done!`.
4. Đo 16 chân P2.7–P2.22 bằng LED + 330 Ω hoặc logic analyzer. Kết quả phải là `0000011111011010`.

## 8. Các điểm cần review (chốt trước khi code)

1. Output là **DDMM** (chỉ ngày + tháng, đúng theo đề). Năm chỉ dùng để kiểm tra hợp lệ. → OK?
2. Text TX là `Done!\r\n` và `Err!\r\n`, có bật thêm chế độ `VERBOSE` (tuỳ chọn). → OK?
3. Gán MSB vào P2.7 (PIN_80) và LSB vào P2.22 (PIN_60). → OK, hay muốn đảo?
4. UART dùng P2.3/P2.4. Lý do là GND nằm ngay P2.1 nên đấu 3 dây rất gọn. → OK?
5. Nút S1 dùng để clear output về 0. → có cần không?
6. Byte nhận được lúc TX đang bận vẫn được parser xử lý. Nếu frame tiếp theo hoàn tất trước khi gửi xong thì phản hồi của frame đó bị bỏ, vì gõ tay thì không xảy ra trường hợp này. → OK?

## 9. Rủi ro và lưu ý

- Pinout lấy từ schematic người bán năm 2014 và repo cộng đồng. LED và clock đã được kiểm chứng bằng project `blink`. **Chân trên P2 chưa đo thật**, nên khi bring-up cần kiểm tra từng bit (gợi ý: build một bản test cho chạy một bit 1 lần lượt qua 16 chân).
- Board có thể là bản bán hiện nay, khác bản 2014. Hãy so silkscreen số chân in cạnh header P2 với bảng ở trên.
- Adapter USB-UART loại 5 V sẽ làm hỏng chân FPGA. Bắt buộc dùng loại 3.3 V.
