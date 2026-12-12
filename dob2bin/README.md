# DOB2BIN: ngày sinh qua UART → số nhị phân 16-bit trên FPGA

Người dùng gõ ngày sinh `DD/MM/YYYY` rồi Enter trên terminal. FPGA kiểm tra cú pháp và tính hợp lệ của ngày, ghép **DDMM** thành số thập phân rồi xuất ra dạng **binary 16-bit** trên 16 chân của header P2. Sau đó FPGA trả `Done!` (hoặc `Err!` nếu input sai).

Ví dụ: `20/10/2004` cho DDMM = 2010 = `0000 0111 1101 1010` (0x07DA).

| Mục | Giá trị |
|---|---|
| Board | Core Board 1A, Cyclone IV **EP4CE6E22C8**, clock 50 MHz (PIN_23) |
| Ngôn ngữ | Verilog-2001 tổng hợp được |
| Tool | Quartus Prime Lite 23.1std, Icarus Verilog 12, openFPGALoader + J-Link |
| UART | 115200 8N1, mức 3.3 V, adapter USB-TTL ngoài (đã test với CH340) |
| Trạng thái | RTL, mô phỏng RTL, mô phỏng gate-level, build và chạy thật trên kit qua UART: **đạt**. 16 chân GPIO trên P2: **chưa đo** |

Đặc tả đầy đủ và lý do thiết kế nằm trong [HANDOFF.md](HANDOFF.md).

---

## 1. Sơ đồ

### 1.1 Functional block diagram (Version 1)

![Functional block diagram](docs/dob2bin_arch_p1_functional_block.png)

### 1.2 Clock & reset tree

![Clock and reset](docs/dob2bin_arch_p2_clock_reset.png)

### 1.3 Control FSM U5

![Control FSM](docs/dob2bin_arch_p3_fsm.png)

### 1.4 Pin map

Tất cả chân dùng chuẩn **3.3-V LVTTL**. Bảng dưới khớp với `dob2bin.qsf` và đã đối chiếu với bảng chân sau fit `dob2bin.pin`.

**Header P2** (2×14, bước 2.54 mm). Đọc từ P2.7 tới P2.22 sẽ ra BIN[15] … BIN[0], MSB đứng trước:

| Header | Chân FPGA | Tín hiệu | Hướng | Ghi chú |
|---|---|---|---|---|
| P2.1 | | GND | | Nối GND của adapter |
| P2.2 | | 3V3 | | Không dùng |
| P2.3 | PIN_86 | uart_rx | in | Nối TXD của adapter USB-TTL. Có weak pull-up |
| P2.4 | PIN_85 | uart_tx | out | Nối RXD của adapter |
| P2.5 / P2.6 | PIN_84 / PIN_83 | (trống) | | Dự phòng |
| P2.7 | PIN_80 | gpio_bin[15] | out | Bit 15 (MSB) |
| P2.8 | PIN_77 | gpio_bin[14] | out | Bit 14 |
| P2.9 | PIN_76 | gpio_bin[13] | out | Bit 13 |
| P2.10 | PIN_75 | gpio_bin[12] | out | Bit 12 |
| P2.11 | PIN_74 | gpio_bin[11] | out | Bit 11 |
| P2.12 | PIN_73 | gpio_bin[10] | out | Bit 10 |
| P2.13 | PIN_72 | gpio_bin[9] | out | Bit 9 |
| P2.14 | PIN_71 | gpio_bin[8] | out | Bit 8 |
| P2.15 | PIN_70 | gpio_bin[7] | out | Bit 7 |
| P2.16 | PIN_69 | gpio_bin[6] | out | Bit 6 |
| P2.17 | PIN_68 | gpio_bin[5] | out | Bit 5 |
| P2.18 | PIN_67 | gpio_bin[4] | out | Bit 4 |
| P2.19 | PIN_66 | gpio_bin[3] | out | Bit 3 |
| P2.20 | PIN_65 | gpio_bin[2] | out | Bit 2 |
| P2.21 | PIN_64 | gpio_bin[1] | out | Bit 1 |
| P2.22 | PIN_60 | gpio_bin[0] | out | Bit 0 (LSB) |
| P2.23 / P2.24 | PIN_59 / PIN_58 | (trống) | | Dự phòng |
| P2.25 / P2.27 | | GND | | |
| P2.26 | | 3V3 | | |
| P2.28 | | **5V** | | ⚠ Không chạm vào |

**Chân trên board:**

| Tín hiệu | Chân FPGA | Hướng | Ghi chú |
|---|---|---|---|
| clk_50m | PIN_23 | in | Thạch anh X1 50 MHz |
| rst_btn_n | PIN_88 | in | Nút RESET, active-low |
| s1_n | PIN_24 | in | Nút S1, active-low, xoá GPIO về 0 và tắt LED2 |
| led_n[0] | PIN_98 | out | LED1, active-low: sáng ~200 ms mỗi lần Done |
| led_n[1] | PIN_87 | out | LED2, active-low: sáng sau Err |

**Đấu dây UART:** dùng 3 dây GND→P2.1, TXD→P2.3, RXD←P2.4. Adapter phải là loại **3.3 V** và không nối VCC của adapter. Nếu đang cắm module VGA/SD vào P2 thì phải rút ra.

Ảnh đấu dây gốc nằm ở [docs/p2_pinmap_wiring.png](docs/p2_pinmap_wiring.png). Bản đầy đủ (kèm bảng mức GPIO theo ngày sinh) nằm ở [docs/dob2bin_pinmap.xlsx](docs/dob2bin_pinmap.xlsx).

### 1.5 Ảnh chụp từ Quartus sau khi build (docs/impl/)

RTL Viewer:

![RTL Viewer](docs/impl/rtl_viewer.png)

Technology Map Viewer, Post-Fitting (netlist cổng sau place & route):

![Technology Map Post-Fitting](docs/impl/techmap_postfit.png)

State Machine Viewer, FSM điều khiển U5:

![FSM U5](docs/impl/fsm_ctrl_u5.png)

State Machine Viewer, FSM parser U2:

![FSM U2](docs/impl/fsm_parser_u2.png)

Chip Planner (ô xanh đậm là LAB đang dùng):

![Chip Planner](docs/impl/chip_planner.png)

---

## 2. Cấu trúc thư mục

```
dob2bin/
├── README.md                 file này
├── HANDOFF.md                đặc tả thiết kế (yêu cầu, giao thức, kiến trúc, pin map, test plan)
├── dob2bin.qpf               project Quartus (script `fpga` cần file này)
├── dob2bin.qsf               device, danh sách file RTL, gán chân, IO standard
├── dob2bin.sdc               ràng buộc timing: clock 50 MHz, false path cho I/O bất đồng bộ
├── rtl/                      mã nguồn Verilog tổng hợp được (12 file)
├── sim/                      testbench + Makefile mô phỏng (RTL và gate-level)
├── netlist/                  gate-level netlist sau fit, chép ra để review
├── docs/                     sơ đồ drawio/PNG, pin map xlsx, schematic board
│   ├── impl/                 ảnh chụp thật: Quartus (RTL, Technology Map, FSM, Chip Planner) và waveform GTKWave
│   ├── ref/                  schematic của board Core Board 1A (PDF)
│   └── src/                  script Python sinh sơ đồ và file pin map
│
│   (các mục dưới đây do tool sinh ra, nằm trong .gitignore)
├── db/, incremental_db/      database nội bộ của Quartus
├── simulation/questa/        output của quartus_eda (.vo, .sdo cho các corner)
├── *.rpt, *.summary          báo cáo map / fit / sta / asm
├── dob2bin.pin               bảng chân sau fit
├── dob2bin.sof / .rbf        bitstream (.rbf dùng cho openFPGALoader)
└── compile.log               log của `fpga build`
```

### 2.1 `rtl/`: các module

| ID | File | Chức năng |
|---|---|---|
| top | [dob2bin_top.v](rtl/dob2bin_top.v) | Ghép các module. Chứa luôn U6 (thanh ghi output 16-bit: reset về 0, S1 clear, load khi `load_en`) |
| U10 | [reset_sync.v](rtl/reset_sync.v) | Đồng bộ reset 2-FF: assert bất đồng bộ, de-assert đồng bộ |
| U11 | [baud_gen.v](rtl/baud_gen.v) | Clock enable `tick16` = 16× baud, chia 27 → 115 741 baud (+0.47 %) |
| U1 | [uart_rx.v](rtl/uart_rx.v) | UART RX 8N1, sync 2-FF, oversample 16×, lấy mẫu giữa bit, báo lỗi stop bit |
| U2 | [date_parser.v](rtl/date_parser.v) | FSM theo byte: `DD sep MM [sep YYYY] CR/LF` → BCD. Ký tự sai thì bỏ tới hết dòng rồi báo `syntax_err` một lần |
| U3 | [date_validator.v](rtl/date_validator.v) | Tổ hợp: tháng 01–12, ngày 01–days_in_month, 29/02 theo năm nhuận (năm tuỳ chọn) |
| U4 | [bcd2bin.v](rtl/bcd2bin.v) | `D1·1000 + D0·100 + M1·10 + M0` bằng shift-add |
| U5 | [ctrl_fsm.v](rtl/ctrl_fsm.v) | FSM Moore 7 trạng thái theo trang 3 của diagram |
| U7 | [resp_gen.v](rtl/resp_gen.v) | ROM message `Done!\r\n` / `Err!\r\n` (+ dòng VERBOSE) và bộ gửi từng byte |
| U8 | [uart_tx.v](rtl/uart_tx.v) | UART TX 8N1, LSB trước |
| U9 | [led_status.v](rtl/led_status.v) | LED1 sáng ~200 ms mỗi lần Done. LED2 sáng sau lỗi, tắt khi Done hoặc S1 |
| U12 | [debounce.v](rtl/debounce.v) | Sync + debounce 10 ms cho S1, xuất xung 1 clk |

Tham số của top: `CLK_HZ = 50_000_000`, `BAUD = 115_200`, `VERBOSE = 0`, `DB_CYC = CLK_HZ/100`, `LED_CYC = CLK_HZ/5`.

### 2.2 `sim/`

| File | Công dụng |
|---|---|
| [tb_units.v](sim/tb_units.v) | Unit test: `bcd2bin` quét mọi DDMM 0101…3112, `date_validator` so với reference model (16 000 tổ hợp ngày/tháng/năm) |
| [tb_dob2bin_top.v](sim/tb_dob2bin_top.v) | Testbench hệ thống: gửi chuỗi qua UART ở baud thật, đọc TX, kiểm tra GPIO và LED. Định nghĩa `GATE` thì chạy trên netlist sau fit |
| [Makefile](sim/Makefile) | `make units`, `make top`, `make gate`, `make wave` |
| [strip_pll.py](sim/strip_pll.py) | Bỏ model `cycloneive_pll` khỏi thư viện atom của Intel vì iverilog không elaborate được (design không dùng PLL) |

### 2.3 `netlist/`

| File | Công dụng |
|---|---|
| [dob2bin.vo](netlist/dob2bin.vo) | Gate-level Verilog sau place & route, gồm các primitive Cyclone IV (`cycloneive_lcell_comb`, `dffeas`, `cycloneive_io_ibuf/obuf`, `cycloneive_clkctrl`) |
| [dob2bin_v.sdo](netlist/dob2bin_v.sdo) | SDF delay của corner Slow 1200 mV 85 °C, dùng khi mô phỏng có timing (Questa) |

### 2.4 `docs/`

| File | Công dụng |
|---|---|
| `dob2bin_architecture.drawio` | Bản thiết kế chính, 3 trang: Functional Block, Clock & Reset, Control FSM (Version 1) |
| `dob2bin_arch_p*.png` | Ảnh xem nhanh của 3 trang trên |
| `dob2bin_pinmap.xlsx` | Pin map đầy đủ, cách đấu dây, bảng mức GPIO theo ngày sinh, dòng QSF |
| `p1_…`, `p2_pinmap_wiring.png`, `p3_…`, `dob2bin_p*.png`, `dob2bin_block_diagram.*`, `dob2bin_diagrams.drawio` | Các bản sơ đồ trước đó (system, wiring, parser FSM, nguồn) |
| `ref/ep4ce6_core_board_1A_schematic.pdf` | Schematic của board (sheet 6 là các header P1–P4) |
| `src/*.py` | Script sinh drawio/PNG và xlsx |

---

## 3. Kết quả triển khai

### 3.1 Mô phỏng RTL (Icarus Verilog 12)

| Testbench | Kết quả |
|---|---|
| `tb_units`: bcd2bin | 372/372 case đúng |
| `tb_units`: date_validator | 16 000 tổ hợp khớp reference model |
| `tb_dob2bin_top` | **19/19 case PASS** |

Các case hệ thống: `20/10/2004`, `01/01`, `31/12/1999`, `29/02/2024`, `29/02/2000` → Done. `29/02/2023`, `29/02/1900`, `31/04/2005`, `00/10`, `15/13`, `32/01`, `2a/10`, `20/10/20`, `20` → Err (GPIO giữ nguyên). `20-10-2004\r\n` → chỉ một Done. `05.09` → 0x01FD. Baud lệch +2 % và −2 % vẫn đúng. Có kiểm tra LED1 khi Done, LED2 khi Err rồi tắt ở Done kế tiếp, và S1 clear GPIO về 0.

Waveform trong GTKWave của case đầu `20/10/2004\r` (chụp từ `sim/tb_dob2bin_top.vcd`). Marker đỏ đặt tại 1553 µs, ngay sau khi testbench nhận xong `Done!\r\n` trên `tx`. Tại đây `gpio_bin` = **2010** (decimal) = **0000011111011010** (binary). Có thể thấy chuỗi xử lý: `rx_data` nhận từng ký tự, parser `st[3:0]` đi từ 0 tới A, FSM U5 `st[2:0]` chuyển sang WAIT_TX (101) rồi về IDLE (000) khi `resp_done`, LED1 (`led_n[0]`) sáng. Case thứ hai `01/01` cho 101.

![Waveform Done](docs/impl/waveform_done.png)

### 3.2 Build Quartus

| Mục | Giá trị |
|---|---|
| Kết quả | 0 error, **0 critical warning**, 7 warning thông tin (số CPU, LogicLock, I/O assignment chưa đủ, AN 447 cho 3.3 V) |
| Logic elements | 439 / 6 272 (7 %) |
| Thanh ghi | 232 |
| Chân | 23 / 92 |
| Memory, multiplier, PLL | 0 |
| Fmax (Slow 85 °C) | **65.36 MHz** so với yêu cầu 50 MHz |
| Setup slack | +4.699 ns (Slow 85 °C), +5.816 ns (Slow 0 °C), +13.478 ns (Fast 0 °C) |
| Hold slack | +0.453 ns (Slow 85 °C), +0.187 ns (Fast 0 °C) |

Tài nguyên theo module (từ `dob2bin.fit.rpt`, mục *Fitter Resource Utilization by Entity*):

| Module | LC | Thanh ghi |
|---|---:|---:|
| top (U6 + glue) | 18 | 16 |
| U7 resp_gen | 87 | 50 |
| U4 bcd2bin | 77 | 0 |
| U2 date_parser | 66 | 42 |
| U1 uart_rx | 49 | 30 |
| U3 date_validator | 37 | 0 |
| U9 led_status | 34 | 25 |
| U12 debounce | 32 | 24 |
| U8 uart_tx | 28 | 19 |
| U11 baud_gen | 26 | 17 |
| U5 ctrl_fsm | 9 | 7 |
| U10 reset_sync | 2 | 2 |
| **Tổng** | **439** | **232** |

Gán chân sau fit (từ `dob2bin.pin`) khớp hoàn toàn với HANDOFF: clk_50m 23, s1_n 24, rst_btn_n 88, uart_rx 86, uart_tx 85, led_n[0] 98, led_n[1] 87, gpio_bin[15:0] = 80, 77, 76, 75, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 60. Tất cả là 3.3-V LVTTL.

### 3.3 Gate-level netlist

Netlist [netlist/dob2bin.vo](netlist/dob2bin.vo) gồm:

| Primitive | Số lượng |
|---|---:|
| `cycloneive_lcell_comb` (LUT 4 input) | 428 |
| `dffeas` (thanh ghi) | 232 |
| `cycloneive_io_obuf` | 19 |
| `cycloneive_io_ibuf` | 4 |
| `cycloneive_clkctrl` (global clock/reset) | 3 |

Mô phỏng gate-level (`make gate`, zero-delay, chạy `tb_dob2bin_top` trên netlist này với thư viện atom của Quartus): **19/19 case PASS**, giống hệt kết quả RTL. Thời gian chạy khoảng 3.5 phút. Bản này dùng tham số thật (debounce 10 ms, LED 200 ms) vì netlist đã cố định tham số.

### 3.4 Chạy trên kit

Nạp SRAM bằng `openFPGALoader -c jlink` (J-Link đọc được idcode 0x020F10DD). Test qua adapter CH340 ở 115200:

| Gửi | Nhận |
|---|---|
| `20/10/2004` | `Done!` |
| `29/02/2023` | `Err!` |
| `01/01` | `Done!` |
| `2a/10` | `Err!` |
| `31/12/1999` | `Done!` |
| `20-10-2004` + CRLF | `Done!` (chỉ một lần) |

**Chưa làm:** đo 16 chân P2.7…P2.22 bằng LED hoặc logic analyzer, và ghi vào flash W25Q16.

---

## 4. Cách chạy lại

Build và nạp (từ thư mục `FPGA/`):

```bash
bin/fpga build dob2bin
```
```bash
bin/fpga sram dob2bin
```

Mô phỏng RTL:

```bash
make -C sim
```

Gate-level: xuất netlist rồi mô phỏng:

```bash
../../intelFPGA_lite/23.1std/quartus/bin/quartus_eda dob2bin --simulation --tool=modelsim --format=verilog
```
```bash
make -C sim gate
```

Không có `iverilog` trong PATH thì truyền `IVERILOG=... VVP=...` cho make.

Test trên board: nối GND→P2.1, TXD→P2.3, RXD←P2.4 (adapter **3.3 V**, không nối VCC), rồi mở terminal. Trên máy này adapter CH340 hiện ra ở `/dev/ttyUSB1`, máy khác có thể là `/dev/ttyUSB0`. Có thể dùng CuteCom thay picocom (115200 8N1, line end CR).

```bash
picocom -b 115200 --echo --omap crlf /dev/ttyUSB1
```

Gõ `20/10/2004` rồi Enter. Kết quả đúng là `Done!` và P2.7→P2.22 = `0000011111011010`.
