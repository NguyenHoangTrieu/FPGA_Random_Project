import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule

OUT = sys.argv[1]
F = "Arial"
HDR_FILL = PatternFill("solid", fgColor="34495E")
HDR_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
BLUE = Font(name=F, size=10, color="0000FF", bold=True)
thin = Side(style="thin", color="C8CED6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
FILL = {
    "Clock/Reset": "E7E8EA", "Button": "E7E8EA", "UART": "DCE3EC", "LED": "F3E3E3",
    "GPIO out": "E9E4EE", "Power": "D9D9D9", "Spare": "FFFFFF",
}
CENTER = Alignment(horizontal="center", vertical="center")
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)

def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = Font(name=F, size=14, bold=True, color="25272A")
    ws["A2"] = sub
    ws["A2"].font = Font(name=F, size=9, italic=True, color="6A6E6E")

def header(ws, row, cols):
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font, c.fill, c.alignment, c.border = HDR_FONT, HDR_FILL, CENTER, BORDER

wb = Workbook()

# ------------------------------------------------------------------ Pin map
ws = wb.active
ws.title = "Pin map"
title(ws, "DOB2BIN · Pin map (EP4CE6E22C8 core board)",
      "Top-level ports of dob2bin_top. Column J is generated from columns B and D; it can be pasted into dob2bin.qsf.")
cols = ["#", "Signal", "Dir", "FPGA pin", "Header pin", "Board label", "Group", "I/O standard", "Note", "QSF line"]
header(ws, 4, cols)
rows = [
    ("clk_50m", "in", "PIN_23", "-", "X1", "Clock/Reset", "50 MHz oscillator (CLK1)"),
    ("rst_btn_n", "in", "PIN_88", "-", "RESET", "Clock/Reset", "Push-button, active-low, 10 k pull-up"),
    ("s1_n", "in", "PIN_24", "-", "S1", "Button", "Optional: clear output. Active-low, pull-up"),
    ("uart_rx", "in", "PIN_86", "P2.3", "-", "UART", "Connect to TXD of USB-UART (3.3 V). Enable weak pull-up"),
    ("uart_tx", "out", "PIN_85", "P2.4", "-", "UART", "Connect to RXD of USB-UART (3.3 V)"),
    ("led_n[0]", "out", "PIN_98", "-", "LED1", "LED", "Active-low. Blinks on each received byte"),
    ("led_n[1]", "out", "PIN_87", "-", "LED2", "LED", "Active-low. On after an error"),
]
bitpins = [80, 77, 76, 75, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 60]
for k, p in enumerate(bitpins):
    b = 15 - k
    note = "MSB" if b == 15 else ("LSB" if b == 0 else "")
    rows.append((f"gpio_bin[{b}]", "out", f"PIN_{p}", f"P2.{7 + k}", "-", "GPIO out", note))
r0 = 5
for i, (sig, d, pin, hdr, lbl, grp, note) in enumerate(rows):
    r = r0 + i
    vals = [i + 1, sig, d, pin, hdr, lbl, grp, "3.3-V LVTTL", note,
            f'="set_location_assignment "&D{r}&" -to "&B{r}']
    for c, v in enumerate(vals, 1):
        cell = ws.cell(row=r, column=c, value=v)
        cell.font = BODY
        cell.border = BORDER
        cell.alignment = CENTER if c in (1, 3, 4, 5, 6, 8) else LEFT
        cell.fill = PatternFill("solid", fgColor=FILL[grp])
    ws.cell(row=r, column=2).font = BOLD
last = r0 + len(rows) - 1
ws.cell(row=last + 2, column=1, value="Source: seller schematic 'Core Board 1A' sheet 6 (docs/ref/ep4ce6_core_board_1A_schematic.pdf) "
        "and github.com/trozodejamon/ep4ce6CoreBoard. clk/LED pins verified on hardware (blink project); "
        "P2 pins not yet measured on the board.").font = Font(name=F, size=9, italic=True, color="6A6E6E")
for col, w in zip("ABCDEFGHIJ", [5, 16, 6, 10, 11, 12, 13, 13, 52, 48]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "C5"
ws.auto_filter.ref = f"A4:J{last}"

# ------------------------------------------------------------------ P2 header view
hv = wb.create_sheet("P2 header")
title(hv, "Header P2 (2×14, 2.54 mm) · top view",
      "Pin 1 = square pad, check the silkscreen. Odd pins on the left, even pins on the right. Unplug the VGA/SD module first.")
header(hv, 4, ["Signal", "FPGA pin", "Pin", "Pin", "FPGA pin", "Signal"])
p2 = {1: ("GND", "-", "Power"), 2: ("3V3", "-", "Power"), 3: ("uart_rx", "PIN_86", "UART"), 4: ("uart_tx", "PIN_85", "UART"),
      5: ("spare", "PIN_84", "Spare"), 6: ("spare", "PIN_83", "Spare"), 23: ("spare", "PIN_59", "Spare"),
      24: ("spare", "PIN_58", "Spare"), 25: ("GND", "-", "Power"), 26: ("3V3", "-", "Power"), 27: ("GND", "-", "Power"),
      28: ("5V (do not use)", "-", "Power")}
for k, p in enumerate(bitpins):
    p2[7 + k] = (f"gpio_bin[{15 - k}]", f"PIN_{p}", "GPIO out")
for row in range(14):
    r = 5 + row
    L, R = 2 * row + 1, 2 * row + 2
    for col, (v, grp) in enumerate([(p2[L][0], p2[L][2]), (p2[L][1], p2[L][2]), (L, None), (R, None),
                                     (p2[R][1], p2[R][2]), (p2[R][0], p2[R][2])], 1):
        c = hv.cell(row=r, column=col, value=v)
        c.border, c.alignment = BORDER, CENTER
        if grp is None:
            c.font = Font(name=F, size=10, bold=True)
            c.fill = PatternFill("solid", fgColor="E8C547")
        else:
            c.font = Font(name=F, size=10, bold=(col in (1, 6)), color="B85450" if "5V" in str(v) else "25272A")
            c.fill = PatternFill("solid", fgColor=FILL[grp])
    hv.row_dimensions[r].height = 20
for col, w in zip("ABCDEF", [20, 11, 6, 6, 11, 20]):
    hv.column_dimensions[col].width = w
# legend
hv["H4"] = "Legend"; hv["H4"].font = BOLD
for i, g in enumerate(["UART", "GPIO out", "Power", "Spare"]):
    c = hv.cell(row=5 + i, column=8, value=g)
    c.font, c.border = BODY, BORDER
    c.fill = PatternFill("solid", fgColor=FILL[g])
hv.column_dimensions["H"].width = 14
hv["H11"] = "Reading rows 4–11 left→right, top→bottom gives BIN[15] … BIN[0]."
hv["H11"].font = Font(name=F, size=9, italic=True, color="6A6E6E")

# ------------------------------------------------------------------ Wiring
wr = wb.create_sheet("Wiring")
title(wr, "USB-UART adapter → board", "Use a 3.3 V USB-TTL module (CP2102 / CH340 / FT232). The board has no on-board USB-UART.")
header(wr, 4, ["Adapter pin", "→", "Board pin", "FPGA pin", "Note"])
wiring = [("GND", "→", "P2.1 (GND)", "-", "Common ground, required"),
          ("TXD", "→", "P2.3", "PIN_86 (uart_rx)", "Data from PC to FPGA"),
          ("RXD", "←", "P2.4", "PIN_85 (uart_tx)", "Data from FPGA to PC (\"Done!\")"),
          ("VCC", "✕", "do not connect", "-", "Board is powered by its own USB / DC jack")]
for i, row in enumerate(wiring):
    for c, v in enumerate(row, 1):
        cell = wr.cell(row=5 + i, column=c, value=v)
        cell.font, cell.border = BODY, BORDER
        cell.alignment = CENTER if c < 5 else LEFT
        cell.fill = PatternFill("solid", fgColor="DCE3EC" if i < 3 else "F3E3E3")
wr["A11"] = "Terminal settings"; wr["A11"].font = BOLD
for i, (k, v) in enumerate([("Baud", "115200"), ("Format", "8N1, no flow control"), ("Local echo", "ON (the FPGA does not echo)"),
                            ("Example (Linux)", "picocom -b 115200 --echo /dev/ttyUSB0"), ("Input", "DD/MM/YYYY then Enter, e.g. 20/10/2004")]):
    wr.cell(row=12 + i, column=1, value=k).font = BODY
    wr.cell(row=12 + i, column=3, value=v).font = BODY
wr["A18"] = "Electrical"; wr["A18"].font = BOLD
for i, v in enumerate(["All FPGA I/O are 3.3 V LVTTL (VCCIO 3.3 V). Pins are NOT 5 V tolerant.",
                       "Input HIGH ≥ 2.0 V, LOW ≤ 0.8 V. Default drive 8 mA.",
                       "To watch the 16 outputs with LEDs: LED + ≥330 Ω series resistor from each pin to GND."]):
    wr.cell(row=19 + i, column=1, value="• " + v).font = BODY
for col, w in zip("ABCDE", [16, 5, 18, 18, 46]):
    wr.column_dimensions[col].width = w

# ------------------------------------------------------------------ DOB calculator
ex = wb.create_sheet("DOB example")
title(ex, "Expected GPIO levels for a date of birth",
      "Edit the blue cells (day and month). Everything else is calculated: DDMM = day×100 + month, then 16-bit binary.")
ex["A4"] = "Day (DD)"; ex["B4"] = 20
ex["A5"] = "Month (MM)"; ex["B5"] = 10
ex["A6"] = "DDMM (decimal)"; ex["B6"] = "=B4*100+B5"
ex["A7"] = "Hex"; ex["B7"] = '="0x"&DEC2HEX(B6,4)'
ex["A8"] = "Binary (b15 … b0)"
for a in range(4, 9):
    ex.cell(row=a, column=1).font = BOLD
    ex.cell(row=a, column=2).border = BORDER
ex["B4"].font = BLUE; ex["B5"].font = BLUE
ex["B4"].fill = PatternFill("solid", fgColor="FFFF00"); ex["B5"].fill = PatternFill("solid", fgColor="FFFF00")
ex["C4"] = "← input (01–31)"; ex["C5"] = "← input (01–12)"
for a in ("C4", "C5"):
    ex[a].font = Font(name=F, size=9, italic=True, color="6A6E6E")
ex["B6"].font = BOLD
header(ex, 10, ["Bit", "Weight", "Value", "Header pin", "FPGA pin", "Level"])
for k in range(16):
    b = 15 - k
    r = 11 + k
    vals = [f"b{b}", 2 ** b, f"=MOD(INT($B$6/B{r}),2)", f"P2.{7 + k}", f"PIN_{bitpins[k]}", f'=IF(C{r}=1,"3.3 V","0 V")']
    for c, v in enumerate(vals, 1):
        cell = ex.cell(row=r, column=c, value=v)
        cell.font, cell.border, cell.alignment = BODY, BORDER, CENTER
    ex.cell(row=r, column=2).number_format = "#,##0"
ex["B8"] = "=" + "&".join([f"C{11 + k}" for k in range(16)])
ex["B8"].font = Font(name="Consolas", size=10, bold=True)
ex["B8"].border = BORDER
ex.conditional_formatting.add("A11:F26", FormulaRule(formula=["$C11=1"], fill=PatternFill("solid", fgColor="5B4A6B"),
                                                     font=Font(name=F, color="FFFFFF", bold=True)))
ex["A28"] = "Check: sum of weights × values"; ex["A28"].font = BOLD
ex["B28"] = "=SUMPRODUCT(B11:B26,C11:C26)"
ex["C28"] = '=IF(B28=B6,"OK","MISMATCH")'
ex["C28"].font = BOLD
for col, w in zip("ABCDEF", [24, 20, 10, 11, 11, 9]):
    ex.column_dimensions[col].width = w

# ------------------------------------------------------------------ Sources
so = wb.create_sheet("Sources")
title(so, "Sources & assumptions", "")
lines = [
    "Board: OurFPGA 'Core Board 1A' (酷睿掌中宝1A), EP4CE6E22C8, schematic dated 2014-09-20 (seller PDF, sheet 6 = headers P1–P4).",
    "Community notes: https://github.com/trozodejamon/ep4ce6CoreBoard (LED1 98, LED2 87, S1 24, S2 25, CLK 23, RESET 88).",
    "Verified on the user's board: clk PIN_23 and LEDs 98/87 (projects/blink). Not yet verified: all P2 pins, S1, RESET.",
    "P2 chosen because its 22 I/O are contiguous and do not share pins with the on-board LEDs (P1) or the SDRAM module (P3/P4).",
    "Bit order chosen: MSB on P2.7 (PIN_80), LSB on P2.22 (PIN_60). Pending user review (HANDOFF.md §8).",
]
for i, l in enumerate(lines):
    so.cell(row=4 + i, column=1, value="• " + l).font = BODY
so.column_dimensions["A"].width = 140

wb.save(OUT)
print("saved", OUT)
