#!/usr/bin/env python3
"""DOB2BIN diagrams in the style of BlockDiagram_Ver1_FOX-M4 (hardware system block diagram)."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
BLUE, GREEN, MAG, BLACK, RED, ORANGE = "#0000FF", "#00CC00", "#CC00CC", "#000000", "#FF0000", "#FF8000"
FILL = {"fpga": "#DAE8FC", "power": "#FFCC99", "if": "#E5CCFF", "clk": "#FFF2CC", "io": "#CCFF99",
        "other": "#E2E2E2", "ctl": "#F8CECC"}

def q(s):
    return escape(s, {'"': "&quot;"})

class Page:
    def __init__(self, name, pid, w, h):
        self.name, self.pid, self.w, self.h, self.c, self.n = name, pid, w, h, [], 0
    def id(self):
        self.n += 1
        return f"{self.pid}{self.n}"
    def v(self, x, y, w, h, val, st):
        i = self.id()
        self.c.append(f'<mxCell id="{i}" value="{q(val)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i
    # ---- shapes
    def block(self, x, y, w, h, html, kind, align="center", valign="middle", sl=0, sr=0):
        return self.v(x, y, w, h, html, f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL[kind]};strokeColor=#000000;"
                                         f"fontColor=#000000;align={align};verticalAlign={valign};fontSize=11;"
                                         f"spacingLeft={sl};spacingRight={sr};")
    def port(self, x, y, w, label, h=20, size=11):
        return self.v(x, y, w, h, label, f"rounded=0;whiteSpace=wrap;html=1;fontStyle=1;fontSize={size};strokeColor=#000000;fillColor=#FFFFFF;")
    def text(self, x, y, w, h, html, color=BLACK, align="center", size=11, style=0):
        return self.v(x, y, w, h, html, f"text;html=1;align={align};verticalAlign=middle;whiteSpace=wrap;rounded=0;"
                                         f"fontColor={color};fontSize={size};fontStyle={style};")
    def line(self, pts, color=BLACK, width=2, end="classic", start="none", dashed=False):
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        st = (f"endArrow={end};startArrow={start};html=1;rounded=0;strokeWidth={width};strokeColor={color};"
              f"endFill=1;startFill=1;{'dashed=1;' if dashed else ''}")
        mid = "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts[1:-1])
        arr = f'<Array as="points">{mid}</Array>' if mid else ""
        i = self.id()
        self.c.append(f'<mxCell id="{i}" value="" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                      f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/>{arr}'
                      f'</mxGeometry></mxCell>')
    def sig(self, x1, x2, y, name, color=BLACK, width=2, end="classic", start="none", bus=None, lx=None):
        """horizontal signal from x1 to x2 at y, with name above the line and optional bus marker"""
        self.line([(x1, y), (x2, y)], color, width, end, start)
        lx = (x1 + x2) / 2 if lx is None else lx
        self.text(lx - 90, y - 17, 180, 14, name, color)
        if bus:
            bx = max(x1, x2) - 28
            self.line([(bx - 5, y + 6), (bx + 5, y - 6)], color, 1, "none")
            self.text(bx - 8, y + 5, 26, 12, f"x{bus}", color, size=10)
    def title(self, x, y, w, t1, t2="Version 1"):
        self.text(x, y, w, 90, f"<b><font style='font-size:32px'>{t1}</font></b><br><b><font style='font-size:32px'>{t2}</font></b>",
                  BLUE, align="right")
    def legend(self, x, y, parts, signals):
        h = 30 + 18 * max((len(parts) + 1) // 2, len(signals))
        self.v(x, y, 300, h, "", "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#FF8000;dashed=1;strokeWidth=2;")
        self.text(x + 8, y + 4, 140, 20, "<b>Part Definition</b>", align="left")
        for i, (k, lbl) in enumerate(parts):
            cx = x + 10 + (i % 2) * 145
            cy = y + 30 + (i // 2) * 18
            self.v(cx, cy + 3, 44, 10, "", f"rounded=0;html=1;fillColor={FILL[k]};strokeColor=#000000;strokeWidth=1;")
            self.text(cx + 50, cy, 90, 16, lbl, align="left", size=10)
        sx = x + 315
        self.v(sx, y, 130, h, "", "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#FF8000;dashed=1;strokeWidth=2;")
        self.text(sx + 8, y + 4, 120, 20, "<b>Signal Definition</b>", align="left")
        for i, (col, lbl) in enumerate(signals):
            cy = y + 26 + i * 18
            self.text(sx + 8, cy, 115, 14, lbl, col, align="left", size=10)
            self.line([(sx + 8, cy + 15), (sx + 120, cy + 15)], col, 2, "none")
    def xml(self):
        return (f'<diagram name="{q(self.name)}" id="{self.pid}"><mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" '
                f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" '
                f'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(self.c)}</root></mxGraphModel></diagram>')

def part(title, maker="", pn="", pkg="", pwr="", extra=""):
    s = f"<b>{title}</b>"
    if maker: s += f"<br>{maker}"
    if pn: s += f"<br><b>{pn}</b>"
    if pkg: s += f"<br>{pkg}"
    if extra: s += f"<br><i>{extra}</i>"
    if pwr: s += f"<br><b><font color='#FF0000'>{pwr}</font></b>"
    return s

SIGNALS = [(BLUE, "Interface signal"), (GREEN, "Reset / enable"), (MAG, "Clock signal"), (BLACK, "I/O signal"), (RED, "Power")]

# =====================================================================================
# PAGE 1 : SYSTEM BLOCK DIAGRAM (board level)
# =====================================================================================
p = Page("System Diagram", "sys", 1880, 840)
p.legend(20, 20, [("fpga", "FPGA"), ("clk", "Clock / config"), ("power", "Power part"), ("io", "I/O part"),
                  ("if", "Interface part"), ("other", "Other part")], SIGNALS)
p.title(1000, 20, 860, "DOB2BIN - SYSTEM BLOCK DIAGRAM")

FX, FY, FW, FH = 680, 170, 520, 630           # FPGA box
PW = 130                                       # port width
p.block(FX, FY, FW, FH,
        "<i><b><font style='font-size:26px'>FPGA</font></b></i><br><b>Intel Cyclone IV E</b><br><b>EP4CE6E22C8N</b><br>"
        "144-EQFP · 6 272 LE<br><font color='#FF0000'><b>+3V3 VCCIO · +2V5 VCCA · +1V2 VCCINT</b></font><br>"
        "<i>(top level: dob2bin_top)</i><br><i>(clk 50 MHz · UART 115200 8N1)</i>", "fpga", sl=135, sr=135)
L = FX            # left port x
R = FX + FW - PW  # right port x
# left ports
lp = {"clk": 200, "rst": 260, "s1": 290, "rx": 370, "tx": 400, "jtag": 480, "as": 570, "vio": 700, "va": 730, "vi": 760}
for k, lbl in [("clk", "CLK1 · PIN_23"), ("rst", "nRST · PIN_88"), ("s1", "S1 · PIN_24"), ("rx", "UART_RX · PIN_86"),
               ("tx", "UART_TX · PIN_85"), ("jtag", "JTAG[3:0]"), ("as", "AS_CFG[3:0]"), ("vio", "VCCIO[1:8]"),
               ("va", "VCCA[1:2]"), ("vi", "VCCINT")]:
    p.port(L, lp[k] - 10, PW, lbl)
# right ports
rp = {"gpio": 370, "led1": 480, "led2": 510}
for k, lbl in [("gpio", "GPIO_BIN[15:0]"), ("led1", "LED1 · PIN_98"), ("led2", "LED2 · PIN_87")]:
    p.port(R, rp[k] - 10, PW, lbl)

# ---- left parts (x 330..570), port boxes on their right edge
BX, BW, BPW = 280, 260, 70
BP = BX + BW - BPW
p.block(BX, 160, BW, 76, part("Oscillator X1", "On-board", "50 MHz", "SMD 5032", "+3V3"), "clk", sr=BPW)
p.port(BP, 190, BPW, "CLK")
p.sig(BX + BW, L, 200, "CLK_50M", MAG)

p.block(BX, 244, BW, 80, part("Push Buttons", "On-board tact switch", "RESET / S1", "10k pull-up, active-low", "+3V3"), "other", sr=BPW)
p.port(BP, 250, BPW, "RST#")
p.port(BP, 280, BPW, "S1#")
p.sig(BX + BW, L, 260, "RST_BTN#", GREEN)
p.sig(BX + BW, L, 290, "S1#", BLACK)

p.block(BX, 340, BW, 90, part("USB-UART Bridge", "Silicon Labs / WCH", "CP2102 or CH340", "External module", "+3V3 logic", ""), "if", sr=BPW)
p.port(BP, 360, BPW, "TXD")
p.port(BP, 390, BPW, "RXD")
p.sig(BX + BW, L, 370, "UART_RX (P2.3)", BLUE)
p.sig(L, BX + BW, 400, "UART_TX (P2.4)", BLUE)

p.block(BX, 455, BW, 60, part("JTAG Header", "On-board", "2x5, 2.54 mm", "", "+2V5"), "other", sr=BPW)
p.port(BP, 470, BPW, "JTAG")
p.sig(BX + BW, L, 480, "TCK/TMS/TDI/TDO", BLUE, 3, start="classic", bus=4)

p.block(BX, 535, BW, 80, part("Config Flash", "Winbond", "W25Q16", "SOIC-8, 16 Mbit", "+3V3"), "clk", sr=BPW)
p.port(BP, 560, BPW, "SPI")
p.sig(BX + BW, L, 570, "DCLK/DATA/nCS/ASDO", BLUE, 3, start="classic", bus=4)

p.block(BX, 670, BW, 120, part("Power", "+5V DC jack / USB mini-B", "LM1085-3.3 · 1117-2.5", "1117-1.2", "+5V_IN"), "power", sr=BPW)
p.port(BP, 690, BPW, "+3V3")
p.port(BP, 720, BPW, "+2V5")
p.port(BP, 750, BPW, "+1V2")
for k, n in [("vio", "+3V3"), ("va", "+2V5"), ("vi", "+1V2")]:
    p.sig(BX + BW, L, lp[k], n, RED)

# ---- far left: host side
HX, HW = 20, 190
p.block(HX, 345, HW, 80, part("Host PC", "Linux laptop", "Serial terminal", "picocom / PuTTY", "", "115200 8N1, local echo"), "other", sr=55)
p.port(HX + HW - 50, 375, 50, "USB")
p.sig(HX + HW, BX, 385, "USB 2.0", BLUE, 3, start="classic")
p.block(HX, 455, HW, 60, part("Programmer", "SEGGER", "J-Link", "", "", "openFPGALoader"), "other", sr=55)
p.port(HX + HW - 60, 470, 60, "JTAG")
p.sig(HX + HW, BX, 480, "JTAG", BLUE, 3, start="classic")

# ---- right parts
OX, OW, OPW = 1340, 250, 80
p.block(OX, 330, OW, 100, part("Header P2", "On-board", "2x14, 2.54 mm", "pins P2.7 … P2.22", "+3V3 LVTTL", "MSB = P2.7, LSB = P2.22"), "io", sl=OPW)
p.port(OX, 360, OPW, "P2[7:22]")
p.sig(FX + FW, OX, rp["gpio"], "GPIO_BIN[15:0]", BLACK, 3, bus=16)
p.block(OX, 460, OW, 70, part("Status LEDs", "On-board", "LED1 / LED2", "2k series, active-low", "+3V3"), "io", sl=OPW)
p.port(OX, 470, OPW, "LED1")
p.port(OX, 500, OPW, "LED2")
p.sig(FX + FW, OX, rp["led1"], "LED1# (activity)", BLACK)
p.sig(FX + FW, OX, rp["led2"], "LED2# (error)", BLACK)

p.block(1660, 330, 200, 100, part("Observer", "choose one", "16x LED + 330 Ω", "or logic analyzer", "", "read DDMM in binary"), "other", sl=60)
p.port(1660, 360, 60, "IN")
p.sig(OX + OW, 1660, 370, "P2.7 … P2.22", BLACK, 3, bus=16)

# notes
p.text(1340, 590, 520, 80,
       "<b>Example</b>: type <b>20/10/2004</b> + Enter → DDMM = <b>2010</b><br>"
       "GPIO_BIN[15:0] = <b>0000 0111 1101 1010</b> (0x07DA)<br>TX replies <b>\"Done!\"</b> · wrong input → <b>\"Err!\"</b>, GPIO unchanged",
       BLACK, align="left", size=12)
p.text(1340, 690, 520, 70,
       "<i>(1) USB-UART must be a 3.3 V module. Do not connect its VCC.<br>(2) I/O are 3.3 V LVTTL and NOT 5 V tolerant.<br>"
       "(3) Unplug the VGA/SD module from P2 before use.</i>", BLACK, align="left", size=11)

# =====================================================================================
# PAGE 2 : FPGA INTERNAL BLOCK DIAGRAM (RTL)
# =====================================================================================
f = Page("FPGA Internal", "rtl", 2380, 980)
f.legend(20, 20, [("if", "UART interface"), ("ctl", "Control / FSM"), ("io", "Datapath"), ("fpga", "Register"),
                  ("power", "Clock / reset"), ("other", "Top-level pin")], SIGNALS)
f.title(1300, 20, 1060, "DOB2BIN - FPGA INTERNAL DIAGRAM")
MW = 300                         # module width
PWm = 92                         # module port width
def mod(x, y, h, title, fname, kind, notes=""):
    html = f"<b><font style='font-size:13px'>{title}</font></b><br><i>{fname}</i>" + (f"<br>{notes}" if notes else "")
    return f.block(x, y, MW, h, html, kind, sl=PWm, sr=PWm)
def lport(x, y, lbl): f.port(x, y - 10, PWm, lbl, size=10)
def rport(x, y, lbl): f.port(x + MW - PWm, y - 10, PWm, lbl, size=10)

PINX, PINW = 30, 160
def pin(x, y, lbl): f.port(x, y - 12, PINW, lbl, h=24, size=10)

# top-level input pins (left)
pin(PINX, 230, "PIN_86 · uart_rx")
pin(PINX, 640, "PIN_85 · uart_tx")
pin(PINX, 830, "PIN_23 · clk_50m")
pin(PINX, 880, "PIN_88 · rst_btn_n")
pin(PINX, 160, "PIN_24 · s1_n")

# columns
C1, C2, C3, C4, C5 = 260, 640, 1020, 1400, 1780
# UART RX
mod(C1, 200, 150, "UART RX", "uart_rx.v", "if", "2-FF sync<br>16x oversample<br>8N1, LSB first")
lport(C1, 230, "rx")
rport(C1, 230, "data[7:0]")
rport(C1, 260, "valid")
f.sig(PINX + PINW, C1, 230, "uart_rx", BLUE)
# Parser
mod(C2, 200, 250, "Date Parser", "date_parser.v", "ctl", "ASCII → BCD<br>DD/MM[/YYYY] ⏎<br>sep = / - .")
lport(C2, 230, "rx_data[7:0]")
lport(C2, 260, "rx_valid")
rport(C2, 230, "day_bcd[7:0]")
rport(C2, 260, "mon_bcd[7:0]")
rport(C2, 290, "yr_bcd[15:0]")
rport(C2, 330, "frame_done")
rport(C2, 360, "syntax_err")
f.sig(C1 + MW, C2, 230, "rx_data", BLUE, 3, bus=8)
f.sig(C1 + MW, C2, 260, "rx_valid", BLACK)
# Validator (tall)
mod(C3, 200, 360, "Date Validator", "date_validator.v", "io", "month 01–12<br>day ≤ days in month<br>29/02 only in<br>leap years")
lport(C3, 230, "day_bcd")
lport(C3, 260, "mon_bcd")
lport(C3, 290, "yr_bcd")
lport(C3, 330, "frame_done")
lport(C3, 360, "syntax_err")
rport(C3, 230, "ddmm_bcd[15:0]")
rport(C3, 500, "check_ok")
rport(C3, 530, "check_err")
for y, n, b in [(230, "day_bcd", 8), (260, "mon_bcd", 8), (290, "yr_bcd", 16)]:
    f.sig(C2 + MW, C3, y, n, BLUE, 3, bus=b)
f.sig(C2 + MW, C3, 330, "frame_done", BLACK)
f.sig(C2 + MW, C3, 360, "syntax_err", BLACK)
# BCD -> BIN
mod(C4, 200, 120, "BCD → Binary", "bcd2bin.v", "io", "D1·1000 + D0·100<br>+ M1·10 + M0")
lport(C4, 230, "bcd[15:0]")
rport(C4, 230, "bin[15:0]")
f.sig(C3 + MW, C4, 230, "ddmm_bcd", BLUE, 3, bus=16)
# Output register
mod(C5, 200, 170, "Output Register", "dob2bin_top.v", "fpga", "16-bit<br>load-enable<br>reset 0x0000")
lport(C5, 230, "d[15:0]")
rport(C5, 230, "q[15:0]")
f.port(C5 + 104, 190, PWm, "clr", size=10)          # top port
f.port(C5 + 104, 360, PWm, "load_en", size=10)      # bottom port
f.sig(C4 + MW, C5, 230, "bin", BLUE, 3, bus=16)
# S1 -> clr (route above)
f.line([(PINX + PINW, 160), (C5 + 150, 160), (C5 + 150, 190)], GREEN, 2)
f.text(1100, 143, 300, 14, "s1_n → clr (sync + debounce)", GREEN)
# Control FSM
mod(C4, 470, 230, "Control FSM", "ctrl_fsm.v", "ctl", "IDLE → CHECK<br>→ LOAD + DONE<br>→ ERR")
lport(C4, 500, "check_ok")
lport(C4, 530, "check_err")
lport(C4, 600, "send")
lport(C4, 630, "msg_sel")
lport(C4, 660, "tx_done")
rport(C4, 500, "load_en")
rport(C4, 560, "err_flag")
f.sig(C3 + MW, C4, 500, "check_ok", BLACK)
f.sig(C3 + MW, C4, 530, "check_err", BLACK)
f.line([(C4 + MW, 500), (C5 + 150, 500), (C5 + 150, 380)], GREEN, 2)
f.text(C4 + MW + 10, 483, 120, 14, "load_en", GREEN, align="left")
# Response generator (left of control, below validator)
mod(C3, 580, 120, "Response Gen", "resp_gen.v", "ctl", "ROM:<br>Done!\\r\\n<br>Err!\\r\\n")
rport(C3, 600, "send")
rport(C3, 630, "msg_sel")
rport(C3, 660, "done")
lport(C3, 600, "tx_data[7:0]")
lport(C3, 630, "tx_start")
lport(C3, 660, "tx_busy")
f.sig(C4, C3 + MW, 600, "send", BLACK)
f.sig(C4, C3 + MW, 630, "msg_sel", BLACK)
f.sig(C3 + MW, C4, 660, "tx_done", BLACK)
# UART TX
mod(C2, 580, 120, "UART TX", "uart_tx.v", "if", "8N1, LSB first<br>idle = 1")
rport(C2, 600, "data[7:0]")
rport(C2, 630, "start")
rport(C2, 660, "busy")
lport(C2, 640, "tx")
f.sig(C3, C2 + MW, 600, "tx_data", BLUE, 3, bus=8)
f.sig(C3, C2 + MW, 630, "tx_start", BLACK)
f.sig(C2 + MW, C3, 660, "tx_busy", BLACK)
f.sig(C2, PINX + PINW, 640, "uart_tx", BLUE)
# Status LED
mod(C5, 530, 120, "Status LED", "led_status.v", "io", "LED1: rx (1)<br>LED2: error")
lport(C5, 560, "err_flag")
rport(C5, 560, "led_n[0]")
rport(C5, 590, "led_n[1]")
f.sig(C4 + MW, C5, 560, "err_flag", BLACK)
# right pins
RPX = 2160
for y, lbl in [(230, "PIN_80…60 · gpio_bin[15:0]"), (560, "PIN_98 · led_n[0]"), (590, "PIN_87 · led_n[1]")]:
    f.port(RPX, y - 12, 190, lbl, h=24, size=10)
f.sig(C5 + MW, RPX, 230, "gpio_bin", BLACK, 3, bus=16)
f.sig(C5 + MW, RPX, 560, "", BLACK)
f.sig(C5 + MW, RPX, 590, "", BLACK)
# clock & reset
mod(C1, 800, 120, "Reset Sync", "reset_sync.v", "power", "async assert<br>sync release")
lport(C1, 830, "clk")
lport(C1, 880, "rst_btn_n")
rport(C1, 830, "rst_n")
mod(C2, 800, 120, "Baud Gen", "baud_gen.v", "power", "÷27 → 16x tick<br>115 741 baud<br>(+0.47 %)")
lport(C2, 830, "clk")
rport(C2, 830, "tick16")
f.sig(PINX + PINW, C1, 830, "clk_50m", MAG)
f.sig(PINX + PINW, C1, 880, "rst_btn_n", GREEN)
f.line([(260, 830), (260, 790), (C2 - 12, 790), (C2 - 12, 830), (C2, 830)], MAG, 2)
f.v(256, 826, 8, 8, "", "ellipse;html=1;fillColor=#CC00CC;strokeColor=#CC00CC;")
f.sig(C1 + MW, C1 + MW + 30, 830, "", GREEN)
f.text(C1 + MW + 4, 846, 80, 14, "rst_n", GREEN, align="left")
f.sig(C2 + MW, C2 + MW + 70, 830, "", MAG)
f.text(C2 + MW + 4, 846, 80, 14, "tick16", MAG, align="left")
f.v(C2 + MW + 72, 810, 34, 44, "", "ellipse;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;")
f.text(C2 + MW + 110, 806, 170, 52, "<i>(1) clk_50m, rst_n and tick16<br>go to every block<br>(also rx_valid → LED1)</i>", BLACK,
       align="left", size=10)
f.text(1400, 800, 900, 90, "<b>Notes</b><br>• Single clock domain (clk_50m). All module outputs registered.<br>"
       "• ddmm_bcd = {day_bcd, mon_bcd}: 4 BCD digits D1 D0 M1 M0.<br>"
       "• On check_err the output register keeps its old value.", BLACK, align="left", size=11)

# =====================================================================================
# PAGE 3 : FSM
# =====================================================================================
s = Page("Parser FSM", "fsm", 1500, 620)
s.title(500, 10, 980, "DOB2BIN - PARSER FSM")
SW, SH = 170, 60
def st(x, y, name, sub, kind="fpga"):
    return s.block(x, y, SW, SH, f"<b><font style='font-size:13px'>{name}</font></b><br>{sub}", kind)
Y = 180
xs = [30, 260, 490, 720, 950, 1200]
st(xs[0], Y, "IDLE", "wait for digit", "other")
st(xs[1], Y, "READ_DAY", "2 digits (DD)", "fpga")
st(xs[2], Y, "READ_MONTH", "2 digits (MM)", "fpga")
st(xs[3], Y, "READ_YEAR", "4 digits (optional)", "fpga")
st(xs[4], Y, "CHECK", "date valid?", "ctl")
st(xs[5], Y, "LOAD + DONE", "GPIO ← DDMM, TX \"Done!\"", "io")
st(xs[4], 360, "SEND_ERR", "TX \"Err!\", GPIO kept", "power")
cy = Y + SH / 2
def hs(x1, x2, label, color=BLACK):
    s.sig(x1, x2, cy, label, color)
hs(xs[0] + SW, xs[1], "digit")
hs(xs[1] + SW, xs[2], "sep ( / - . )")
hs(xs[2] + SW, xs[3], "sep")
hs(xs[3] + SW, xs[4], "Enter")
hs(xs[4] + SW, xs[5], "ok", GREEN)
# skip year
s.line([(xs[2] + SW / 2, Y), (xs[2] + SW / 2, 130), (xs[4] + SW / 2, 130), (xs[4] + SW / 2, Y)], BLACK, 2)
s.text(xs[3] - 20, 113, 210, 14, "Enter (no year)")
# check -> err
s.line([(xs[4] + SW / 2, Y + SH), (xs[4] + SW / 2, 360)], RED, 2)
s.text(xs[4] + SW / 2 + 6, 300, 120, 14, "invalid date", RED, align="left")
# wrong character -> SEND_ERR (dashed red)
for cx in (xs[1] + SW / 2, xs[2] + SW / 2, xs[3] + SW / 2):
    s.line([(cx, Y + SH), (cx, 390)], RED, 2, end="none", dashed=True)
s.line([(xs[1] + SW / 2, 390), (xs[4], 390)], RED, 2, dashed=True)
s.text(xs[2] - 40, 373, 380, 14, "wrong character (letter, wrong separator, too many digits)", RED)
# returns to IDLE (green)
s.line([(xs[4] + SW / 2, 420), (xs[4] + SW / 2, 460), (xs[0] + SW - 40, 460), (xs[0] + SW - 40, Y + SH)], GREEN, 2)
s.text(560, 443, 300, 14, "tx done → back to IDLE", GREEN)
s.line([(xs[5] + SW / 2, Y + SH), (xs[5] + SW / 2, 500), (xs[0] + 40, 500), (xs[0] + 40, Y + SH)], GREEN, 2)
s.text(560, 483, 300, 14, "tx done → back to IDLE", GREEN)
s.text(30, 530, 1440, 50, "<i>Moore FSM, advances on rx_valid. Leading CR/LF/space in IDLE are ignored, so CR+LF gives one frame only. "
       "Example: \"20/10/2004⏎\" → IDLE → READ_DAY → READ_MONTH → READ_YEAR → CHECK → LOAD + DONE (GPIO = 0x07DA).</i>",
       BLACK, align="left", size=11)

# =====================================================================================
# PAGE 4 : POWER
# =====================================================================================
w = Page("Power Diagram", "pwr", 1500, 620)
w.title(20, 10, 700, "DOB2BIN - POWER DIAGRAM", "Version 1")
w.text(20, 112, 590, 34, "<i>From seller schematic 'Core Board 1A' sheet 1 and the board notes<br>(blue switch = DC jack only). Regulator ratings from their datasheets.</i>", BLACK,
       align="left", size=11)
def dot(x, y, c=RED):
    w.v(x - 4, y - 4, 8, 8, "", f"ellipse;html=1;fillColor={c};strokeColor={c};")
w.block(20, 180, 200, 60, "<b><i>DC jack 5.5 mm</i></b><br><b><font color='#FF0000'>+5V @ 1A</font></b>", "other")
w.block(20, 300, 200, 60, "<b><i>USB mini-B (power only)</i></b><br><b><font color='#FF0000'>+5V</font></b>", "other")
w.block(280, 180, 150, 60, "<b>Power switch</b><br>SW-DPDT (blue)<br><i>DC jack only</i>", "power")
w.line([(220, 210), (280, 210)], RED)
w.line([(430, 210), (560, 210)], RED, end="none")
w.line([(220, 330), (480, 330), (480, 210)], RED, end="none")
dot(480, 210); dot(560, 210)
w.text(470, 193, 90, 14, "+5V_IN", RED)
w.line([(560, 210), (560, 150), (640, 150)], RED)
w.line([(560, 210), (560, 490), (640, 490)], RED)
w.block(640, 110, 230, 80, "<b>LDO (<font color='#FF0000'>3A</font>)</b><br><b><i>LM1085-3.3</i></b><br>U1", "power")
w.text(645, 170, 110, 16, "<b><font color='#FF0000'>Vin +5V</font></b>", align="left")
w.text(755, 170, 110, 16, "<b><font color='#FF0000'>Vout +3V3</font></b>", align="right")
w.block(640, 290, 230, 80, "<b>LDO (<font color='#FF0000'>1A</font>)</b><br><b><i>1117-1.2</i></b><br>U3", "power")
w.text(645, 350, 110, 16, "<b><font color='#FF0000'>Vin +3V3</font></b>", align="left")
w.text(755, 350, 110, 16, "<b><font color='#FF0000'>Vout +1V2</font></b>", align="right")
w.block(640, 450, 230, 80, "<b>LDO (<font color='#FF0000'>1A</font>)</b><br><b><i>1117-2.5</i></b><br>U2", "power")
w.text(645, 510, 110, 16, "<b><font color='#FF0000'>Vin +5V</font></b>", align="left")
w.text(755, 510, 110, 16, "<b><font color='#FF0000'>Vout +2V5</font></b>", align="right")
# +3V3 rail
w.line([(870, 150), (1000, 150)], ORANGE, end="none")
dot(910, 150, ORANGE); dot(1000, 150, ORANGE)
w.text(920, 133, 70, 14, "+3V3", ORANGE)
w.line([(1000, 150), (1000, 90), (1100, 90)], ORANGE)
w.line([(1000, 150), (1100, 150)], ORANGE)
w.line([(1000, 150), (1000, 210), (1100, 210)], ORANGE)
w.line([(910, 150), (910, 250), (600, 250), (600, 330), (640, 330)], ORANGE)
w.block(1100, 62, 370, 55, "<b>FPGA EP4CE6E22C8</b> · VCCIO1…8<br><b><font color='#FF0000'>+3V3</font></b> (all I/O banks, UART, GPIO)", "fpga", align="left", sl=8)
w.block(1100, 125, 370, 50, "<b>Config flash W25Q16</b> · VCC<br><b><font color='#FF0000'>+3V3</font></b>", "clk", align="left", sl=8)
w.block(1100, 185, 370, 50, "<b>Oscillator 50 MHz · LEDs · button pull-ups</b><br><b><font color='#FF0000'>+3V3</font></b>", "other", align="left", sl=8)
# +1V2
w.line([(870, 330), (1100, 330)], GREEN)
w.text(940, 313, 100, 14, "+1V2", GREEN)
w.block(1100, 300, 370, 60, "<b>FPGA</b> · VCCINT, VCCD_PLL (core)<br><b><font color='#FF0000'>+1V2</font></b>", "fpga", align="left", sl=8)
# +2V5
w.line([(870, 490), (1100, 490)], MAG)
w.text(940, 473, 100, 14, "+2V5", MAG)
w.block(1100, 460, 370, 60, "<b>FPGA</b> · VCCA1…2 (PLL analog)<br><b><font color='#FF0000'>+2V5</font></b> · also JTAG pull-ups", "fpga", align="left", sl=8)
w.text(20, 560, 1440, 40, "<i>(1) The USB-UART adapter is powered from the PC; only GND is shared with the board. "
       "(2) Do not draw current from P2.28 (+5V) into any FPGA pin.</i>", BLACK, align="left", size=11)

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write('<mxfile host="Electron" agent="claude" version="29.7.9" pages="4">' + p.xml() + f.xml() + s.xml() + w.xml() + "</mxfile>")
print("written", OUT)
