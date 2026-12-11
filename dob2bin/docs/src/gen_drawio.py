#!/usr/bin/env python3
"""Generate docs/dob2bin_architecture.drawio (3 pages) for the DOB->binary UART project."""
import base64, sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
SCH_PNG = sys.argv[2]

# ---------- palette ----------
C = {
    "io":   ("#1F4E79", "#DCE8F5"),   # UART / interface
    "ctl":  ("#9C5700", "#FDF0D9"),   # control / FSM
    "dp":   ("#2E6B30", "#E3F1E1"),   # datapath
    "reg":  ("#5B3F8C", "#ECE5F5"),   # storage / register
    "clk":  ("#4D4D4D", "#F0F0F0"),   # clock & reset
    "ext":  ("#333333", "#FFFFFF"),   # external
}
FONT = "fontFamily=Helvetica;"

class Page:
    def __init__(self, name, pid, w, h):
        self.name, self.pid, self.w, self.h = name, pid, w, h
        self.cells = []
        self.n = 0
    def nid(self, p="c"):
        self.n += 1
        return f"{self.pid}-{p}{self.n}"
    def raw(self, xml):
        self.cells.append(xml)
    def box(self, x, y, w, h, value="", style="", parent="1", cid=None):
        cid = cid or self.nid()
        self.raw(f'<mxCell id="{cid}" value="{escape(value, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="{parent}">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return cid
    def text(self, x, y, w, h, html, size=11, align="left", color="#222222", bold=False, extra="", parent="1"):
        st = (f"text;html=1;whiteSpace=wrap;{FONT}fontSize={size};align={align};verticalAlign=top;"
              f"fontColor={color};spacing=2;{'fontStyle=1;' if bold else ''}{extra}")
        return self.box(x, y, w, h, html, st, parent)
    def block(self, x, y, w, h, title, body, kind, tag=None):
        stroke, fill = C[kind]
        st = (f"swimlane;html=1;startSize=28;rounded=1;arcSize=6;absoluteArcSize=1;{FONT}fontSize=13;fontStyle=1;"
              f"fillColor={stroke};strokeColor={stroke};fontColor=#FFFFFF;swimlaneFillColor={fill};"
              f"strokeWidth=1.5;shadow=0;collapsible=0;swimlaneLine=0;")
        cid = self.box(x, y, w, h, title, st)
        self.text(8, 32, w - 16, h - 36, body, size=11, color="#1A1A1A", parent=cid)
        if tag:
            self.box(w - 34, 4, 28, 20, tag,
                     f"rounded=1;arcSize=30;html=1;{FONT}fontSize=10;fontStyle=1;fillColor=#FFFFFF;"
                     f"strokeColor=none;fontColor={stroke};", parent=cid)
        return cid
    def edge(self, src, dst, label="", bus=False, color="#333333", exit=None, entry=None, pts=None,
             dashed=False, end="block"):
        st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;{FONT}fontSize=10;fontColor=#333333;"
              f"strokeColor={color};strokeWidth={3 if bus else 1.5};endArrow={end};endFill=1;endSize={5 if bus else 6};"
              f"labelBackgroundColor=#FFFFFF;{'dashed=1;' if dashed else ''}jumpStyle=arc;")
        if exit:  st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        cid = self.nid("e")
        geo = '<mxGeometry relative="1" as="geometry">'
        if pts:
            geo += '<Array as="points">' + "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + '</Array>'
        geo += '</mxGeometry>'
        self.raw(f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" edge="1" parent="1" '
                 f'source="{src}" target="{dst}">{geo}</mxCell>')
        return cid
    def xml(self):
        body = "".join(self.cells)
        return (f'<diagram name="{escape(self.name)}" id="{self.pid}"><mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" '
                f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" '
                f'pageHeight="{self.h}" background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                f'{body}</root></mxGraphModel></diagram>')

def header_bar(p, title, subtitle):
    p.box(30, 20, p.w - 60, 64, "", "rounded=0;html=1;fillColor=#1B2A3A;strokeColor=none;")
    p.text(50, 28, p.w - 400, 30, title, size=22, color="#FFFFFF", bold=True)
    p.text(50, 56, p.w - 400, 24, subtitle, size=12, color="#C9D6E3")
    p.text(p.w - 360, 36, 310, 34, "DOB2BIN · Rev A · 2026-12-11", size=12, align="right", color="#C9D6E3")

def title_block(p, x, y, sheet):
    st = f"shape=table;html=1;startSize=0;container=1;collapsible=0;childLayout=tableLayout;{FONT}fontSize=10;strokeColor=#555555;"
    rows = [("Project", "DOB → 16-bit Binary over UART (FPGA)"),
            ("Target", "EP4CE6E22C8 core board (OurFPGA 1A)"),
            ("Author", "Nguyễn Hoàng Triều"),
            ("Sheet", sheet),
            ("Status", "Design for review — no RTL yet")]
    t = p.box(x, y, 380, 22 * len(rows), "", st)
    for i, (k, v) in enumerate(rows):
        r = p.box(0, 22 * i, 380, 22, "", "shape=tableRow;horizontal=0;startSize=0;html=1;collapsible=0;"
                  "fillColor=none;strokeColor=inherit;top=0;left=0;bottom=0;right=0;", parent=t)
        p.box(0, 0, 90, 22, k, f"shape=partialRectangle;html=1;whiteSpace=wrap;connectable=0;{FONT}fontSize=10;"
              "fontStyle=1;fillColor=#EEF2F6;strokeColor=inherit;overflow=hidden;align=left;spacingLeft=6;", parent=r)
        p.box(90, 0, 290, 22, v, f"shape=partialRectangle;html=1;whiteSpace=wrap;connectable=0;{FONT}fontSize=10;"
              "fillColor=none;strokeColor=inherit;overflow=hidden;align=left;spacingLeft=6;", parent=r)

def legend(p, x, y):
    p.box(x, y, 520, 92, "", "rounded=1;arcSize=4;absoluteArcSize=1;html=1;fillColor=#FAFAFA;strokeColor=#BBBBBB;")
    p.text(x + 10, y + 4, 200, 18, "LEGEND", size=10, bold=True, color="#555555")
    items = [("io", "Serial interface"), ("ctl", "Control / FSM"), ("dp", "Datapath"),
             ("reg", "Register / storage"), ("clk", "Clock &amp; reset"), ("ext", "Off-chip / board")]
    for i, (k, lbl) in enumerate(items):
        cx = x + 12 + (i % 3) * 168
        cy = y + 26 + (i // 3) * 22
        s, f = C[k]
        p.box(cx, cy, 22, 14, "", f"rounded=1;html=1;fillColor={f};strokeColor={s};strokeWidth=2;")
        p.text(cx + 28, cy - 2, 135, 18, lbl, size=10, color="#333333")
    # line styles
    p.box(x + 12, y + 77, 40, 1, "", "line;strokeWidth=3;html=1;strokeColor=#333333;")
    p.text(x + 56, y + 68, 110, 18, "bus [n:0]", size=10)
    p.box(x + 180, y + 77, 40, 1, "", "line;strokeWidth=1.5;html=1;strokeColor=#333333;")
    p.text(x + 224, y + 68, 110, 18, "1-bit control", size=10)
    p.box(x + 348, y + 77, 40, 1, "", "line;strokeWidth=1.5;dashed=1;html=1;strokeColor=#777777;")
    p.text(x + 392, y + 68, 120, 18, "board / off-chip", size=10)

def pin_chip(p, x, y, label, kind="io"):
    s, f = C[kind]
    return p.box(x, y, 118, 24, label, f"rounded=0;html=1;{FONT}fontSize=10;fontStyle=1;fillColor={f};strokeColor={s};")

# ======================================================================
# PAGE 1 : system block diagram
# ======================================================================
p1 = Page("1 · System block diagram", "sys", 1880, 1400)
header_bar(p1, "DOB → 16-bit Binary Converter over UART — System Architecture",
           "Cyclone IV E EP4CE6E22C8 · clk 50 MHz · UART 115200 8N1 · I/O 3.3 V LVTTL · output = 16 GPIO on header P2")

X1, X2, X3, X4 = 370, 660, 970, 1260
W1, W2, W3, W4 = 210, 230, 210, 210
R1, R2, R3 = 200, 450, 700
fpga = p1.box(330, 120, 1180, 940, "",
              "rounded=1;arcSize=2;absoluteArcSize=1;html=1;fillColor=#FBFCFE;strokeColor=#1B2A3A;strokeWidth=2;dashed=1;dashPattern=8 4;")
p1.text(345, 128, 700, 24, "FPGA  ·  EP4CE6E22C8 (144-EQFP)  ·  top: <b>dob2bin_top</b>", size=13, color="#1B2A3A")
p1.text(1150, 128, 345, 24, "single clock domain: clk_50m", size=11, align="right", color="#666666")

# --- external, left ---
pc = p1.block(30, 170, 230, 110, "Host PC",
              "Serial terminal (PuTTY / minicom)<br>115200 baud, 8N1, no flow ctrl<br>Types: <b>DD/MM/YYYY ⏎</b>", "ext")
usb = p1.block(30, 330, 230, 140, "USB-UART bridge (3.3 V)",
               "CP2102 / CH340 / FT232<br><b>Jumper set to 3.3 V</b><br>TXD→P2.3 · RXD←P2.4 · GND→P2.1<br><i>Board has no on-board USB-UART</i>", "ext")
osc = p1.block(30, 800, 230, 70, "X1 · 50 MHz oscillator", "On-board · PIN_23 (CLK1)", "ext")
rstk = p1.block(30, 890, 230, 80, "RESET key", "On-board push-button<br>PIN_88 · active-low · 10 k pull-up", "ext")
s1k = p1.block(30, 990, 230, 70, "S1 key (optional)", "PIN_24 · active-low · clear output", "ext")

# --- FPGA internal ---
rx = p1.block(X1, R1, W1, 170, "UART_RX", "• 2-FF synchronizer on rx pin<br>• 16× oversampling, mid-bit vote<br>• 8N1, LSB first<br>• frame-error on bad stop bit<br>• out: rx_data[7:0], rx_valid", "io", "U1")
par = p1.block(X2, R1, W2, 170, "Input Parser FSM", "• ASCII '0'–'9' → BCD nibble<br>• separator: '/' '-' '.'<br>• terminator: CR or LF<br>• accepts DD/MM or DD/MM/YYYY<br>• out: day/mon/yr BCD, has_year,<br>&nbsp;&nbsp;frame_done, syntax_err", "ctl", "U2")
val = p1.block(X3, R1, W3, 170, "Date Validator", "• month 01–12<br>• day 01–days_in_month(mm)<br>• 29/02 only if leap(yyyy)<br>&nbsp;&nbsp;(or no year given)<br>• out: date_ok, date_err", "dp", "U3")
cvt = p1.block(X4, R1, W4, 170, "BCD → Binary core", "<b>DDMM = D1·1000 + D0·100<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ M1·10 + M0</b><br>• shift-add constant mult.<br>• combinational + 1 reg stage<br>• range 0101…3112 → 16 bit", "dp", "U4")

ctl = p1.block(X3, R2, W3, 170, "Main Control FSM", "IDLE → WAIT_FRAME → CHECK<br>&nbsp;ok&nbsp; → LOAD + SEND_DONE<br>&nbsp;err → SEND_ERR<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(GPIO keeps old value)<br>• RX ignored while TX busy", "ctl", "U5")
oreg = p1.block(X4, R2, W4, 170, "Output Register", "• 16-bit, load-enable<br>• holds value until next<br>&nbsp;&nbsp;valid date or S1 clear<br>• reset value 0x0000<br>• drives gpio_bin[15:0]", "reg", "U6")

msg = p1.block(X3, R3, W3, 150, "Response Generator", "• message ROM (ASCII)<br>&nbsp;&nbsp;MSG0 = \"Done!\\r\\n\"<br>&nbsp;&nbsp;MSG1 = \"Err!\\r\\n\"<br>• byte sequencer → tx_start", "ctl", "U7")
tx = p1.block(X2, R3, W2, 150, "UART_TX", "• 8N1, LSB first<br>• in: tx_data[7:0], tx_start<br>• out: tx pin, tx_busy<br>• idle line = 1", "io", "U8")
led = p1.block(X4, R3, W4, 150, "Status LED driver", "• LED1: blink on rx byte<br>&nbsp;&nbsp;(~50 ms pulse stretch)<br>• LED2: on after error,<br>&nbsp;&nbsp;off after next Done<br>• active-low outputs", "reg", "U9")

cr = p1.box(360, 900, 1120, 115, "", "rounded=1;arcSize=4;absoluteArcSize=1;html=1;fillColor=#F6F6F6;strokeColor=#9A9A9A;dashed=1;")
p1.text(372, 904, 300, 18, "CLOCK &amp; RESET", size=10, bold=True, color="#555555")
rsync = p1.block(X1, 925, W1, 82, "Reset Sync", "async assert / sync de-assert<br>out: rst_n → all blocks", "clk", "U10")
baud = p1.block(X2, 925, W2, 82, "Baud Tick Gen", "÷27 → 16× oversample tick<br>baud err +0.47 % (OK &lt; 2 %)", "clk", "U11")
p1.text(X3, 935, 480, 60, "clk_50m and rst_n go to every synchronous block;<br>baud_tick16 goes to UART_RX and UART_TX<br>(wires omitted for clarity).", size=10, color="#666666")

# --- right side: board outputs ---
RX_ = 1570
p2h = p1.block(RX_, 300, 270, 300, "Header P2 · 16 GPIO",
               "P2.7&nbsp; PIN_80 → BIN[15] (MSB)<br>P2.8&nbsp; PIN_77 → BIN[14]<br>P2.9&nbsp; PIN_76 → BIN[13]<br>P2.10 PIN_75 → BIN[12]<br>"
               "P2.11 PIN_74 → BIN[11]<br>P2.12 PIN_73 → BIN[10]<br>P2.13 PIN_72 → BIN[9]<br>P2.14 PIN_71 → BIN[8]<br>"
               "P2.15 PIN_70 → BIN[7]<br>P2.16 PIN_69 → BIN[6]<br>P2.17 PIN_68 → BIN[5]<br>P2.18 PIN_67 → BIN[4]<br>"
               "P2.19 PIN_66 → BIN[3]<br>P2.20 PIN_65 → BIN[2]<br>P2.21 PIN_64 → BIN[1]<br>P2.22 PIN_60 → BIN[0] (LSB)", "ext")
ledb = p1.block(RX_, 720, 270, 90, "On-board LEDs", "LED1 · PIN_98 · active-low<br>LED2 · PIN_87 · active-low", "ext")
probe = p1.block(RX_, 860, 270, 110, "Observer (choose one)", "• 16× LED + 330 Ω to GND<br>• logic analyzer / scope probes<br>• multimeter per pin (3.3 V = 1)", "ext")

# --- edges ---
GAP = lambda a, w: a + w + 40   # x of the middle of the gap right of a block
p1.edge(pc, usb, "USB", color="#777777", dashed=True)
p1.edge(usb, rx, "uart_rx<br>P2.3 · PIN_86", color="#1F4E79", exit=(1, 0.35), entry=(0, 0.5), pts=[(305, 379), (305, 285)])
p1.edge(tx, usb, "uart_tx<br>P2.4 · PIN_85", color="#1F4E79", exit=(0, 0.5), entry=(1, 0.8), pts=[(290, 775), (290, 442)])
p1.edge(rx, par, "rx_data<br>[7:0]", bus=True, exit=(1, 0.35), entry=(0, 0.35))
p1.edge(rx, par, "rx_valid", exit=(1, 0.75), entry=(0, 0.75))
p1.edge(par, val, "BCD<br>dd/mm/yy", bus=True, exit=(1, 0.35), entry=(0, 0.35))
p1.edge(par, val, "frame<br>_done", exit=(1, 0.75), entry=(0, 0.75))
p1.edge(val, cvt, "BCD<br>[15:0]", bus=True, exit=(1, 0.35), entry=(0, 0.35))
p1.edge(val, ctl, "date_ok / date_err", exit=(0.5, 1), entry=(0.5, 0))
p1.edge(par, ctl, "syntax_err", exit=(0.5, 1), entry=(0, 0.3), pts=[(775, 501)])
p1.edge(cvt, oreg, "bin[15:0]", bus=True, exit=(0.5, 1), entry=(0.5, 0))
p1.edge(ctl, oreg, "load_en", exit=(1, 0.3), entry=(0, 0.3))
p1.edge(ctl, msg, "msg_sel, send", exit=(0.5, 1), entry=(0.5, 0))
p1.edge(msg, tx, "tx_data[7:0]<br>tx_start", bus=True, exit=(0, 0.35), entry=(1, 0.35))
p1.edge(tx, msg, "tx_busy", exit=(1, 0.8), entry=(0, 0.8))
p1.edge(ctl, led, "err_flag", exit=(1, 0.85), entry=(0, 0.25), pts=[(1220, 594), (1220, 737)])
p1.edge(rx, led, "rx_valid (activity)", color="#777777", exit=(0.5, 0), entry=(1, 0.25),
        pts=[(475, 175), (1495, 175), (1495, 737)], dashed=True)
p1.edge(oreg, p2h, "gpio_bin[15:0]", bus=True, color="#5B3F8C", exit=(1, 0.5), entry=(0, 0.6))
p1.edge(led, ledb, "led_n[1:0]", exit=(1, 0.6), entry=(0, 0.5))
p1.edge(p2h, probe, "", color="#777777", dashed=True, exit=(0.9, 1), entry=(0.9, 0))
p1.edge(osc, rsync, "clk_50m", color="#4D4D4D", exit=(1, 0.5), entry=(0, 0.3), pts=[(320, 835), (320, 950)])
p1.edge(rstk, rsync, "rst_btn_n", color="#4D4D4D", exit=(1, 0.5), entry=(0, 0.75))
p1.edge(s1k, oreg, "s1_n → clear (2-FF sync + debounce)", color="#777777", dashed=True, exit=(1, 0.5), entry=(1, 0.85),
        pts=[(1535, 1035), (1535, 594)])

# --- worked example strip ---
ex_y = 1085
p1.box(330, ex_y, 1180, 145, "", "rounded=1;arcSize=4;absoluteArcSize=1;html=1;fillColor=#FFFFFF;strokeColor=#BBBBBB;")
p1.text(345, ex_y + 6, 400, 18, "WORKED EXAMPLE · DoB 20/10/2004", size=10, bold=True, color="#555555")
steps = [("UART RX", "\"20/10/2004\\r\""), ("Parse + validate", "DD=20 · MM=10 · YYYY=2004 ✓"), ("Convert", "DDMM = 2010 (dec) = 0x07DA"), ("UART TX", "\"Done!\\r\\n\"")]
sx = 345
for i, (k, v) in enumerate(steps):
    p1.box(sx, ex_y + 30, 250, 40, f"<b>{k}</b><br>{v}",
           f"rounded=1;html=1;{FONT}fontSize=10;fillColor=#EEF2F6;strokeColor=#8DA2B8;")
    if i:
        p1.box(sx - 30, ex_y + 44, 22, 12, "", "shape=singleArrow;html=1;fillColor=#8DA2B8;strokeColor=none;arrowWidth=0.5;arrowSize=0.5;")
    sx += 288
bits = "0000011111011010"
p1.text(345, ex_y + 88, 160, 40, "<b>GPIO on P2</b><br>BIN[15:0]", size=10, color="#333333")
for i, b in enumerate(bits):
    bx = 470 + i * 60 + (i // 4) * 10
    on = b == "1"
    p1.box(bx, ex_y + 84, 54, 46, f"<b>{b}</b><br><font style='font-size:8px'>b{15 - i} · P2.{7 + i}</font>",
           f"rounded=1;html=1;{FONT}fontSize=13;fillColor={'#5B3F8C' if on else '#FFFFFF'};"
           f"fontColor={'#FFFFFF' if on else '#5B3F8C'};strokeColor=#5B3F8C;")

legend(p1, 330, 1260)
title_block(p1, 1460, 1260, "1 / 3 — System block diagram")

# ======================================================================
# PAGE 2 : pin map & wiring
# ======================================================================
p2 = Page("2 · Pin map & wiring", "pin", 1800, 1260)
header_bar(p2, "Header P2 — Pin Map &amp; Wiring",
           "P2 = 2×14, 2.54 mm. All I/O on VCCIO 3.3 V. Pins NOT 5 V tolerant. Source: seller schematic 'Core Board 1A' sheet 6 + trozodejamon/ep4ce6CoreBoard")

# big header drawing
hx, hy, cw, ch = 520, 150, 250, 32
kinds = {}
p2map = {1: ("GND", "pwr"), 2: ("3V3", "pwr3"), 3: ("PIN_86 · uart_rx (in)", "uart"), 4: ("PIN_85 · uart_tx (out)", "uart"),
         5: ("PIN_84 · spare", "nc"), 6: ("PIN_83 · spare", "nc"), 23: ("PIN_59 · spare", "nc"), 24: ("PIN_58 · spare", "nc"),
         25: ("GND", "pwr"), 26: ("3V3", "pwr3"), 27: ("GND", "pwr"), 28: ("5V  ⚠", "pwr5")}
bitpins = [80, 77, 76, 75, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 60]
for k, pin in enumerate(bitpins):
    p2map[7 + k] = (f"PIN_{pin} · BIN[{15 - k}]", "bin")
sty = {"pwr": ("#333333", "#D9D9D9", "#000000"), "pwr3": ("#B85450", "#F8CECC", "#000000"),
       "pwr5": ("#B85450", "#B85450", "#FFFFFF"), "uart": ("#1F4E79", "#DCE8F5", "#1F4E79"),
       "nc": ("#999999", "#FFFFFF", "#888888"), "bin": ("#5B3F8C", "#ECE5F5", "#3A2766")}
p2.box(hx - 14, hy - 14, 2 * cw + 2 * 60 + 28, 14 * ch + 28, "",
       "rounded=1;arcSize=3;absoluteArcSize=1;html=1;fillColor=#1B2A3A;strokeColor=none;")
for r in range(14):
    for c in range(2):
        pn = r * 2 + c + 1
        lbl, kind = p2map[pn]
        s, f, fc = sty[kind]
        y = hy + r * ch
        if c == 0:
            p2.box(hx, y + 2, cw, ch - 4, f"<b>{lbl}</b>", f"rounded=1;html=1;{FONT}fontSize=11;align=right;spacingRight=8;fillColor={f};strokeColor={s};fontColor={fc};")
            p2.box(hx + cw + 6, y + 2, 48, ch - 4, f"{pn}", f"ellipse;html=1;{FONT}fontSize=11;fontStyle=1;fillColor=#E8C547;strokeColor=#8A6D00;")
        else:
            p2.box(hx + cw + 60, y + 2, 48, ch - 4, f"{pn}", f"ellipse;html=1;{FONT}fontSize=11;fontStyle=1;fillColor=#E8C547;strokeColor=#8A6D00;")
            p2.box(hx + cw + 114, y + 2, cw, ch - 4, f"<b>{lbl}</b>", f"rounded=1;html=1;{FONT}fontSize=11;align=left;spacingLeft=8;fillColor={f};strokeColor={s};fontColor={fc};")
p2.text(hx, hy + 14 * ch + 20, 620, 40, "Viewed from the top of the board. Pin 1 = square pad (check silkscreen). "
        "Reading left→right, top→bottom over rows 4–11 gives BIN[15] … BIN[0], MSB first.", size=11, color="#444444")

# USB-UART wiring
uu = p2.block(60, 170, 320, 130, "USB-UART module (3.3 V)", "GND ─────→ P2.1 (GND)<br>TXD ─────→ P2.3 (PIN_86, uart_rx)<br>RXD ←───── P2.4 (PIN_85, uart_tx)<br>VCC: <b>do not connect</b><br>(board powered by its own USB/DC)", "ext")
p2.edge(uu, uu, "", color="#FFFFFF")  # placeholder no-op avoided below
p2.cells.pop()
notes = p2.block(60, 330, 320, 200, "Electrical notes", "• VCCIO = 3.3 V (LM1085-3.3)<br>• Input HIGH ≥ 2.0 V, LOW ≤ 0.8 V<br>"
                 "• <b>Never</b> feed 5 V into any IO<br>• Default drive 8 mA (LVTTL); for LEDs use ≥ 330 Ω series<br>"
                 "• Avoid header P1: pins 98/87 are the on-board LEDs<br>• P3/P4 reserved for SDRAM module<br>"
                 "• P2 is also the VGA/SD module slot — unplug that module", "ext")
# Pin table
tbl_rows = [("Signal", "Dir", "FPGA pin", "Header", "I/O std"),
            ("clk_50m", "in", "PIN_23", "X1 (on-board)", "3.3-V LVTTL"),
            ("rst_btn_n", "in", "PIN_88", "RESET key", "3.3-V LVTTL"),
            ("s1_n (opt.)", "in", "PIN_24", "S1 key", "3.3-V LVTTL"),
            ("uart_rx", "in", "PIN_86", "P2.3", "3.3-V LVTTL"),
            ("uart_tx", "out", "PIN_85", "P2.4", "3.3-V LVTTL"),
            ("led_n[0]", "out", "PIN_98", "LED1", "3.3-V LVTTL"),
            ("led_n[1]", "out", "PIN_87", "LED2", "3.3-V LVTTL")]
for k, pin in enumerate(bitpins):
    tbl_rows.append((f"gpio_bin[{15 - k}]", "out", f"PIN_{pin}", f"P2.{7 + k}", "3.3-V LVTTL"))
tx0, ty0 = 1220, 150
widths = [130, 44, 84, 110, 100]
for r, row in enumerate(tbl_rows):
    xx = tx0
    for c, val_ in enumerate(row):
        hdr = r == 0
        p2.box(xx, ty0 + r * 26, widths[c], 26, val_,
               f"rounded=0;html=1;{FONT}fontSize=11;align=left;spacingLeft=6;"
               f"fillColor={'#1B2A3A' if hdr else ('#F4F6F9' if r % 2 else '#FFFFFF')};"
               f"fontColor={'#FFFFFF' if hdr else '#222222'};strokeColor=#C8CED6;{'fontStyle=1;' if hdr else ''}")
        xx += widths[c]
p2.text(tx0, ty0 + len(tbl_rows) * 26 + 8, 470, 18, "Full I/O list (top-level ports of dob2bin_top)", size=10, color="#666666")

# schematic reference image
with open(SCH_PNG, "rb") as fh:
    b64 = base64.b64encode(fh.read()).decode()
p2.box(60, 580, 400, 368, "",
       f"shape=image;html=1;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=1;aspect=fixed;image=data:image/png,{b64};"
       "strokeColor=#BBBBBB;")
p2.text(60, 952, 400, 18, "Seller schematic, sheet 6: expansion headers P1–P4 (reference)", size=10, color="#666666")
title_block(p2, 1370, 1090, "2 / 3 — Pin map &amp; wiring")

# ======================================================================
# PAGE 3 : parser / control FSM
# ======================================================================
p3 = Page("3 · Parser & control FSM", "fsm", 1800, 1100)
header_bar(p3, "Input Parser FSM (U2) + Main Control (U5)",
           "Moore FSM, advances on rx_valid. Grammar:  D D sep M M [ sep Y Y Y Y ] ( CR | LF )   with sep ∈ { '/', '-', '.' }")

def st(x, y, name, sub="", kind="ctl", w=150, h=64):
    s, f = C[kind]
    return p3.box(x, y, w, h, f"<b>{name}</b><br><font style='font-size:10px'>{sub}</font>",
                  f"rounded=1;arcSize=40;html=1;{FONT}fontSize=12;fillColor={f};strokeColor={s};strokeWidth=2;")
def tr(a, b, lbl, **kw):
    kw.setdefault("color", "#444444")
    return p3.edge(a, b, lbl, **kw)

Y = 200
idle = st(60, Y, "IDLE", "clear buffers")
d1 = st(270, Y, "DAY_HI", "store D1")
d0 = st(480, Y, "DAY_LO", "store D0")
s1 = st(690, Y, "SEP1", "expect sep")
m1 = st(900, Y, "MON_HI", "store M1")
m0 = st(1110, Y, "MON_LO", "store M0")
s2 = st(1320, Y, "SEP2 / END", "sep → year · CR/LF → check", w=170)
y3 = st(1330, 380, "YEAR ×4", "Y3..Y0 (counter)")
B = 600
ye = st(1330, B, "YEAR_END", "expect CR/LF")
chk = st(1100, B, "CHECK", "validator result", kind="dp")
load = st(860, B, "LOAD_OUT", "out_reg ← DDMM", kind="reg")
sdone = st(620, B, "SEND_DONE", "\"Done!\\r\\n\"", kind="io")
serr = st(340, B, "SEND_ERR", "\"Err!\\r\\n\"", kind="io")
flush = st(100, B, "FLUSH", "drop bytes until CR/LF", kind="clk")

tr(idle, d1, "digit")
tr(d1, d0, "digit")
tr(d0, s1, "digit")
tr(s1, m1, "sep")
tr(m1, m0, "digit")
tr(m0, s2, "digit")
tr(s2, y3, "sep", exit=(0.65, 1), entry=(0.5, 0), pts=[(1405, 300)])
tr(y3, ye, "4th digit")
tr(s2, chk, "CR / LF", exit=(0.15, 1), entry=(0.85, 0), pts=[(1345, 320), (1227, 320)])
tr(ye, chk, "CR / LF")
tr(chk, load, "ok")
tr(load, sdone, "")
tr(chk, serr, "range err", exit=(0.2, 0), entry=(0.5, 0), pts=[(1130, 540), (415, 540)])
tr(flush, serr, "CR / LF")
tr(sdone, idle, "tx done", exit=(0.5, 1), entry=(0, 0.75), pts=[(695, 800), (30, 800), (30, 248)], color="#1F4E79")
tr(serr, idle, "tx done", exit=(0.5, 1), entry=(0, 0.35), pts=[(415, 770), (45, 770), (45, 222)], color="#1F4E79")
p3.text(100, 815, 1500, 30,
        "<b>Any state DAY_HI … YEAR_END:</b> unexpected char (non-digit where digit expected, wrong separator, extra chars) → <b>FLUSH</b>  ·  "
        "CR/LF received too early → <b>SEND_ERR</b>  ·  IDLE ignores leading CR/LF/space  ·  Main Control (U5) owns LOAD_OUT / SEND_*.", size=11, color="#9C2A2A")

p3.block(1000, 860, 600, 150, "Design decisions to confirm in review",
         "1. Output = <b>DDMM</b> (date+month only, per assignment). Year parsed for validation only.<br>"
         "2. TX reply exactly <b>\"Done!\\r\\n\"</b>; on bad input <b>\"Err!\\r\\n\"</b> and GPIO keeps old value.<br>"
         "3. Optional verbose mode: also echo \"2010 = 0000011111011010\" (off by default, parameter).<br>"
         "4. Bytes arriving while TX busy are dropped (terminal user types slowly).", "ext")
title_block(p3, 60, 880, "3 / 3 — Parser &amp; control FSM")

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write('<mxfile host="Electron" agent="claude" version="29.7.9" pages="3">')
    for p in (p1, p2, p3):
        fh.write(p.xml())
    fh.write("</mxfile>")
print("written", OUT)
