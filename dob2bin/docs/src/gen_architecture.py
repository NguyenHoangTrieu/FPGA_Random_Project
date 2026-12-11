#!/usr/bin/env python3
"""DOB2BIN diagrams: TI-datasheet layout (chip outline, pin squares, port-level arrows, bus slashes)
   + colour/presentation of the user's FOX-M4 block diagram (pastel square parts, white port boxes,
   colour-coded named signals, Part/Signal Definition legend, blue right-aligned title)."""
import sys
from xml.sax.saxutils import escape
OUT = sys.argv[1]
def q(s): return escape(s, {'"': "&quot;"})

PURP = "#7030A0"
BLUE, GREEN, MAG, ORG, RED, BLK = "#0000FF", "#00B050", "#CC00CC", "#FF8000", "#FF0000", "#000000"
FILL = {"if": "#DAE8FC", "dp": "#CCFF99", "chk": "#FFF2CC", "ctl": "#F8CECC", "reg": "#E5CCFF",
        "clk": "#FFCC99", "oth": "#E2E2E2", "rst": "#FFD966", "wait": "#B8E6E0"}
PARTS = [("if", "UART interface"), ("dp", "Datapath"), ("chk", "Checker"), ("ctl", "Control"),
         ("reg", "Register / storage"), ("clk", "Clock &amp; reset"), ("oth", "Other / user I/O")]
SIGS = [(BLUE, "Data bus"), (GREEN, "Control / enable"), (MAG, "Clock / tick"), (ORG, "Reset"),
        (BLK, "Pin I/O"), (RED, "Power")]

def pw(label, size=10): return int(len(label) * 6.3 + 12)

class Page:
    def __init__(s, name, pid, w, h): s.name, s.pid, s.w, s.h, s.c, s.n = name, pid, w, h, [], 0
    def id(s):
        s.n += 1; return f"{s.pid}{s.n}"
    def v(s, x, y, w, h, val, st):
        i = s.id()
        s.c.append(f'<mxCell id="{i}" value="{q(val)}" style="{st}" vertex="1" parent="1">'
                   f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i
    def text(s, x, y, w, h, val, color=BLK, size=11, align="center", style=0, valign="middle"):
        s.v(x, y, w, h, val, f"text;html=1;whiteSpace=wrap;align={align};verticalAlign={valign};fontColor={color};"
                             f"fontSize={size};fontStyle={style};")
    def rect(s, x, y, w, h, fill="none", stroke=BLK, sw=1, extra=""):
        s.v(x, y, w, h, "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};{extra}")
    def line(s, pts, color=BLK, width=2, end="block", start="none", dashed=False):
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        st = (f"endArrow={end};startArrow={start};endFill=1;startFill=1;endSize=5;startSize=5;html=1;rounded=0;"
              f"strokeWidth={width};strokeColor={color};{'dashed=1;' if dashed else ''}")
        mid = "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts[1:-1])
        arr = f'<Array as="points">{mid}</Array>' if mid else ""
        s.c.append(f'<mxCell id="{s.id()}" value="" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                   f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/>{arr}'
                   f'</mxGeometry></mxCell>')
    def dot(s, x, y, color=BLK):
        s.v(x - 4, y - 4, 8, 8, "", f"ellipse;html=1;fillColor={color};strokeColor={color};")
    def busmark(s, x, y, n, color=BLK, vertical=False):
        s.line([(x - 5, y + 6), (x + 5, y - 6)], color, 1, "none")
        if vertical: s.text(x + 4, y - 4, 30, 12, f"x{n}", color, 10, align="left")
        else: s.text(x - 6, y + 3, 30, 12, f"x{n}", color, 10, align="left")
    def sig(s, x1, x2, y, name, color=BLK, bus=None, end="block", start="none", lx=None):
        s.line([(x1, y), (x2, y)], color, 2, end, start)
        lx = (x1 + x2) / 2 if lx is None else lx
        s.text(lx - 70, y - 15, 140, 13, name, color, 10)
        if bus: s.busmark(min(x1, x2) + 14, y, bus, color)
    # ---- FOX-style part with port boxes
    def part(s, x, y, w, h, kind, lines, L=(), R=(), T=(), B=()):
        sl = max([pw(l) for _, l in L], default=0) + 4
        sr = max([pw(l) for _, l in R], default=0) + 4
        st_ = 22 if T else 4
        sb = 22 if B else 4
        s.v(x, y, w, h, "<br>".join(lines),
            f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL[kind]};strokeColor=#000000;fontColor=#000000;"
            f"fontSize=11;spacingLeft={sl};spacingRight={sr};spacingTop={st_};spacingBottom={sb};")
        P = {}
        for yy, l in L:
            s.port(x, yy - 9, pw(l), l); P[l] = (x, yy)
        for yy, l in R:
            s.port(x + w - pw(l), yy - 9, pw(l), l); P[l] = (x + w, yy)
        for xx, l in T:
            s.port(xx - pw(l) / 2, y, pw(l), l); P[l] = (xx, y)
        for xx, l in B:
            s.port(xx - pw(l) / 2, y + h - 18, pw(l), l); P[l] = (xx, y + h)
        return P
    def port(s, x, y, w, label):
        s.v(x, y, w, 18, label, "rounded=0;whiteSpace=wrap;html=1;fontStyle=1;fontSize=10;strokeColor=#000000;fillColor=#FFFFFF;")
    # ---- TI-style pins on chip outline
    def pin(s, side, x, y, name, num="", color=BLK):
        s.rect(x - 6, y - 6, 12, 12, "#FFFFFF", BLK, 1.5)
        n = f"<b>{name}</b>" + (f" <font color='#7F7F7F'>({num})</font>" if num else "")
        if side == "L": s.text(x - 250, y - 10, 238, 20, n, color, 12, align="right")
        elif side == "R": s.text(x + 12, y - 10, 260, 20, n, color, 12, align="left")
        else: s.text(x - 60, y + 8, 120, 20, n, color, 11)
    def title(s, t1, t2):
        s.text(s.w - 900, 18, 880, 90, f"<b><font style='font-size:32px'>{t1}</font></b><br>"
                                        f"<b><font style='font-size:24px'>{t2}</font></b>", BLUE, align="right")
    def legend(s, x, y, parts=PARTS, sigs=SIGS):
        rows = max((len(parts) + 1) // 2, len(sigs))
        h = 32 + 18 * rows
        s.rect(x, y, 330, h, "none", ORG, 2, "dashed=1;")
        s.text(x + 8, y + 4, 160, 20, "<b>Part Definition</b>", align="left")
        for i, (k, lbl) in enumerate(parts):
            cx, cy = x + 12 + (i % 2) * 160, y + 30 + (i // 2) * 18
            s.rect(cx, cy + 3, 44, 10, FILL[k], BLK, 1)
            s.text(cx + 50, cy, 110, 16, lbl, align="left", size=10)
        sx = x + 345
        s.rect(sx, y, 140, h, "none", ORG, 2, "dashed=1;")
        s.text(sx + 8, y + 4, 130, 20, "<b>Signal Definition</b>", align="left")
        for i, (col, lbl) in enumerate(sigs):
            cy = y + 26 + i * 18
            s.text(sx + 8, cy, 125, 14, lbl, col, 10, align="left")
            s.line([(sx + 8, cy + 15), (sx + 128, cy + 15)], col, 2, "none")
    def body_shift(s, dy):
        """everything drawn after this call is moved down by dy (keeps legend/title clear of the diagram)"""
        s.shift_idx, s.shift_dy = len(s.c), dy
        s.h += dy
    def xml(s):
        import re
        k = getattr(s, "shift_idx", None)
        if k is not None:
            dy = s.shift_dy
            f = lambda m: f'{m.group(1)}y="{float(m.group(2)) + dy:g}"'
            s.c = s.c[:k] + [re.sub(r'(\s)y="(-?[\d.]+)"(?! as="offset")', f, cell) for cell in s.c[k:]]
            s.shift_idx = None
        return (f'<diagram name="{q(s.name)}" id="{s.pid}"><mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" '
                f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{s.w}" pageHeight="{s.h}" '
                f'background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(s.c)}'
                f'</root></mxGraphModel></diagram>')

def txt(title, ref, func, clk=None, param=None):
    t = [f"<b>{title}</b>", f"{ref}", f"<b>{func}</b>"]
    if clk: t.append(f"<font color='{MAG}'>{clk}</font>")
    if param: t.append(f"<i><u>{param}</u></i>")
    return t

# -------- v7 helpers: FOX-style uniform port stacks (left/right only) --------
PH = 20
def part2(pg, x, y, w, h, kind, lines, L=(), R=(), lw=None, rw=None):
    lw = lw or (max([pw(l) for _, l in L], default=0))
    rw = rw or (max([pw(l) for _, l in R], default=0))
    pg.v(x, y, w, h, "<br>".join(lines),
         f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL[kind]};strokeColor=#000000;fontColor=#000000;"
         f"fontSize=11;spacingLeft={lw + 4};spacingRight={rw + 4};")
    for yy, l in L:
        pg.v(x, yy - PH / 2, lw, PH, l, "rounded=0;whiteSpace=wrap;html=1;fontStyle=1;fontSize=10;strokeColor=#000000;fillColor=#FFFFFF;")
    for yy, l in R:
        pg.v(x + w - rw, yy - PH / 2, rw, PH, l, "rounded=0;whiteSpace=wrap;html=1;fontStyle=1;fontSize=10;strokeColor=#000000;fillColor=#FFFFFF;")
GLB = f"<font color='{MAG}'>clk_50m · rst_n</font>"
def t2(title, ref, func, param=None, comb=False):
    t = [f"<b>{title}</b>", ref, f"<b>{func}</b>",
         f"<font color='{MAG}'>combinational</font>" if comb else GLB]
    if param: t.append(f"<i><u>{param}</u></i>")
    return t
def hsig(pg, x1, x2, y, name, color, bus=None, lx=None):
    """straight horizontal signal between two port edges, arrow at x2, name above, bus slash near x2"""
    pg.line([(x1, y), (x2, y)], color, 2)
    cx = (x1 + x2) / 2 if lx is None else lx
    pg.text(cx - 50, y - 14, 100, 12, name, color, 10)
    if bus:
        bx = x2 - 22 if x2 > x1 else x2 + 22
        pg.line([(bx - 5, y + 6), (bx + 5, y - 6)], color, 1, "none")
        pg.text(bx + 3, y + 1, 30, 12, f"x{bus}", color, 9, align="left")

# ---------- TI-style helpers (coloured blocks, black arrows, no port boxes) ----------
def blk(pg, x, y, w, h, kind, title, ref, func=None, extra=""):
    t = f"<b>{title}</b><br><font style='font-size:10px'>{ref}</font>" + (f"<br>{func}" if func else "")
    return pg.v(x, y, w, h, t, f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL[kind]};strokeColor=#000000;strokeWidth=1.5;"
                               f"fontColor=#000000;fontSize=12;{extra}")
def arrow(pg, x1, x2, y, name="", bus=None, lx=None, col=BLK, dashed=False):
    pg.line([(x1, y), (x2, y)], col, 1.5, dashed=dashed)
    if name:
        cx = (x1 + x2) / 2 if lx is None else lx
        pg.text(cx - 55, y - 14, 110, 12, name, col, 10)
    if bus:
        bx = x2 - 22 if x2 > x1 else x2 + 22
        pg.line([(bx - 5, y + 6), (bx + 5, y - 6)], col, 1, "none")
        pg.text(bx + 3, y + 1, 30, 12, f"x{bus}", col, 9, align="left")
TIPARTS = PARTS
SIG1 = [(BLUE, "Data bus"), (GREEN, "Control / status"), (MAG, "Clock"), (PURP, "Clock enable (tick)"), (BLK, "Pin I/O"), (RED, "Power")]
# =====================================================================================
# PAGE 1 : Functional block diagram (TI layout, FOX colours + notation)
# =====================================================================================
p = Page("1 - Functional Block Diagram", "fbd", 2520, 920)
p.title("DOB2BIN - FUNCTIONAL BLOCK DIAGRAM", "Version 1")
p.legend(40, 10, PARTS, SIG1)
p.body_shift(60)
C = [320, 710, 1100, 1490, 1880]; W = 250
X = lambda i: C[i]; XR = lambda i: C[i] + W
CL, CR, CT, CB = 260, 2210, 150, 880
p.rect(CL, CT, CR - CL, CB - CT, "none", BLK, 2)
p.text(CL + 8, CT + 4, 600, 18, "<b>U0  dob2bin_top.v</b>", BLK, 11, align="left")
blk(p, X(0), 210, W, 110, "if", "UART Receiver", "U1 · uart_rx.v", "2-FF sync, 16× oversample, 8N1")
blk(p, X(0), 370, W, 110, "clk", "Clock &amp; Reset", "U10 reset_sync.v · U11 baud_gen.v", "rst_n, tick16 (÷27)")
blk(p, X(0), 590, W, 130, "if", "UART Transmitter", "U8 · uart_tx.v", "8N1, LSB first")
blk(p, X(0), 750, W, 80, "oth", "Key Debounce", "U12 · debounce.v", "sync + 10 ms")
blk(p, X(1), 210, W, 340, "dp", "ASCII Date Parser", "U2 · date_parser.v", "DD/MM[/YYYY] ⏎ → BCD")
blk(p, X(1), 610, W, 120, "ctl", "Reply Message ROM", "U7 · resp_gen.v", "\"Done!\" / \"Err!\" + CR LF")
blk(p, X(2), 210, W, 90, "dp", "BCD → Binary", "U4 · bcd2bin.v", "DD·100 + MM")
blk(p, X(2), 380, W, 90, "chk", "Date Validator", "U3 · date_validator.v", "month, day, leap year")
blk(p, X(3), 360, W, 470, "ctl", "Control FSM", "U5 · ctrl_fsm.v", "main control (page 3)")
blk(p, X(4), 210, W, 250, "reg", "Output Register", "U6 · in top", "16-bit, load-enable")
blk(p, X(4), 520, W, 100, "oth", "LED Status", "U9 · led_status.v", "LED1 Done, LED2 Err")
for y, n, num in [(250, "UART_RX", "PIN_86"), (410, "CLK_50M", "PIN_23"), (430, "RST_N", "PIN_88"),
                  (650, "UART_TX", "PIN_85"), (790, "S1_N", "PIN_24")]:
    p.pin("L", CL, y, n, num)
p.pin("R", CR, 250, "GPIO_BIN[15:0]", "PIN_80…PIN_60"); p.text(CR + 12, 262, 260, 16, "header P2.7 (MSB) … P2.22 (LSB)", "#7F7F7F", 10, align="left")
p.pin("R", CR, 560, "LED1_N", "PIN_98"); p.pin("R", CR, 580, "LED2_N", "PIN_87")
for x, n in [(1700, "VCCIO 3.3 V"), (1840, "VCCA 2.5 V"), (1980, "VCCINT 1.2 V"), (2120, "GND")]:
    p.pin("B", x, CB, n, color=RED)
G = 6
arrow(p, CL + G, X(0), 250); arrow(p, CL + G, X(0), 410, col=MAG); arrow(p, CL + G, X(0), 430)
arrow(p, X(0), CL + G, 650); arrow(p, CL + G, X(0), 790)
arrow(p, XR(0), X(1), 250, "rx_data", 8, col=BLUE); arrow(p, XR(0), X(1), 270, "rx_valid", col=GREEN)
arrow(p, XR(1), X(2), 250, "ddmm_bcd", 16, col=BLUE)
arrow(p, XR(2), X(4), 250, "ddmm_bin", 16, col=BLUE)
arrow(p, XR(4), CR - G, 250, "", 16)
arrow(p, XR(1), X(2), 420, "day/mon/yr", col=BLUE)
arrow(p, XR(2), X(3), 420, "date_ok", col=GREEN)
arrow(p, XR(1), X(3), 500, "frame_done", col=GREEN); arrow(p, XR(1), X(3), 520, "syntax_err", col=GREEN)
arrow(p, XR(3), X(4), 400, "load_en", col=GREEN); arrow(p, XR(3), X(4), 420, "clr", col=GREEN)
arrow(p, XR(3), X(4), 560, "led_ok", col=GREEN); arrow(p, XR(3), X(4), 580, "led_err", col=GREEN)
arrow(p, XR(4), CR - G, 560); arrow(p, XR(4), CR - G, 580)
arrow(p, X(3), XR(1), 650, "msg_sel", col=BLUE); arrow(p, X(3), XR(1), 670, "send", col=GREEN); arrow(p, XR(1), X(3), 690, "resp_done", col=GREEN)
arrow(p, X(1), XR(0), 650, "tx_data", 8, col=BLUE); arrow(p, X(1), XR(0), 670, "tx_start", col=GREEN); arrow(p, XR(0), X(1), 690, "tx_busy", col=GREEN)
arrow(p, XR(0), X(3), 790, "s1_press", col=GREEN)
TX_ = (XR(0) + X(1)) / 2
p.line([(XR(0), 410), (TX_, 410), (TX_, 290), (XR(0), 290)], PURP, 1.5, dashed=True)
p.line([(TX_, 410), (TX_, 630), (XR(0), 630)], PURP, 1.5, dashed=True); p.dot(TX_, 410, PURP)
p.text(TX_ + 6, 345, 60, 12, "tick16", PURP, 10, align="left"); p.text(TX_ + 6, 520, 60, 12, "tick16", PURP, 10, align="left")

# =====================================================================================
# PAGE 2 : Clock tree + reset tree (TI clock-tree notation, FOX colours + notation)
# =====================================================================================
c = Page("2 - Clock & Reset Tree", "ck", 1760, 1010)
c.title("DOB2BIN - CLOCK &amp; RESET TREE", "Version 1")
c.legend(40, 10, PARTS[:5] + [("clk", "Clock generation"), ("rst", "Reset"), ("oth", "Other / user I/O")], [(MAG, "Clock clk_50m"), (PURP, "Clock enable (tick)"), (ORG, "Reset rst_n"), (BLK, "Pin / board net")])
c.body_shift(40)
ROWS = [(210, "clk", "Baud Generator", "U11 · baud_gen.v · ÷27"),
        (262, "if", "UART Receiver", "U1 · uart_rx.v"),
        (314, "if", "UART Transmitter", "U8 · uart_tx.v"),
        (366, "dp", "Parser · Validator · BCD→Bin", "U2 · U3 · U4"),
        (418, "ctl", "Control FSM · Reply ROM", "U5 · U7"),
        (470, "reg", "Output Register", "U6"),
        (522, "oth", "LED Status · Key Debounce", "U9 · U12"),
        (574, "rst", "Reset Synchronizer", "U10 · reset_sync.v")]
BH = 40
def leaf(pg, x, y, k, t, r, w=260):
    pg.v(x, y - BH / 2, w, BH, f"<b>{t}</b><br><font style='font-size:10px'>{r}</font>",
         f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL[k]};strokeColor=#000000;strokeWidth=1.5;fontSize=11;")
# ---- clock tree (Cyclone IV: dedicated CLK pin -> clock control block -> GCLK network -> every register)
c.rect(25, 150, 895, 470, "none", "#595959", 1.5, "dashed=1;dashPattern=8 4;")
c.text(40, 158, 300, 18, "<b>Clock tree</b>", BLK, 12, align="left")
c.v(40, 362, 140, 56, "<b>50 MHz Oscillator</b><br><font style='font-size:10px'>on board</font>",
    f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL['clk']};strokeColor=#000000;strokeWidth=1.5;fontSize=11;")
c.line([(180, 390), (240, 390)], BLK, 1.5)
c.text(176, 372, 70, 14, "CLK_50M", BLK, 10, style=1); c.text(176, 392, 70, 14, "PIN_23", "#7F7F7F", 10)
c.v(240, 355, 130, 70, "<b>Clock Control</b><br><font style='font-size:10px'>CLKCTRL → GCLK</font><br><font style='font-size:10px'>(built-in)</font>",
    f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL['clk']};strokeColor=#000000;strokeWidth=1.5;fontSize=11;")
SP = 420
c.line([(370, 390), (SP, 390)], MAG, 2.5, "none"); c.dot(SP, 390, MAG)
c.line([(SP, ROWS[0][0]), (SP, ROWS[-1][0])], MAG, 2.5, "none")
c.text(SP - 156, 440, 150, 30, "GCLK network<br>(global, low-skew)", MAG, 10, align="right", style=1)
LX = 470
for y, k, t, r in ROWS:
    c.line([(SP, y), (LX, y)], MAG, 1.5); c.dot(SP, y, MAG)
    leaf(c, LX, y, k, t, r)
EX = LX + 260 + 50
c.line([(LX + 260, 210), (EX, 210), (EX, 262), (LX + 260, 262)], PURP, 1.5, dashed=True)
c.line([(EX, 262), (EX, 314), (LX + 260, 314)], PURP, 1.5, dashed=True); c.dot(EX, 262, PURP)
c.text(EX + 6, 228, 120, 28, "tick16 (CE)<br>1.852 MHz", PURP, 10, align="left")
# ---- reset tree (normal routed fan-out from U10)
R0 = 960
c.rect(945, 150, 635, 470, "none", "#595959", 1.5, "dashed=1;dashPattern=8 4;")
c.text(R0, 158, 300, 18, "<b>Reset tree</b>", BLK, 12, align="left")
c.line([(R0, 390), (R0 + 70, 390)], BLK, 1.5)
c.text(R0, 372, 70, 14, "RST_N", BLK, 10, style=1); c.text(R0, 392, 70, 14, "PIN_88", "#7F7F7F", 10)
c.v(R0 + 70, 355, 150, 70, "<b>Reset Synchronizer</b><br><font style='font-size:10px'>U10 · 2-FF</font><br>"
    "<font style='font-size:10px'>async assert, sync release</font>",
    f"rounded=0;whiteSpace=wrap;html=1;fillColor={FILL['rst']};strokeColor=#000000;strokeWidth=1.5;fontSize=11;")
RS = R0 + 290
c.line([(R0 + 220, 390), (RS, 390)], ORG, 2.5, "none"); c.dot(RS, 390, ORG)
c.text(R0 + 222, 372, 60, 14, "rst_n", ORG, 10, style=1)
c.line([(RS, ROWS[0][0]), (RS, ROWS[-2][0])], ORG, 2.5, "none")
RLX = RS + 50
for y, k, t, r in ROWS[:-1]:
    c.line([(RS, y), (RLX, y)], ORG, 1.5); c.dot(RS, y, ORG)
    leaf(c, RLX, y, k, t, r)
c.text(RS + 6, 540, 50, 14, "", ORG, 10)
# ---- table
TX0, TY0 = 40, 645
cols = [("Signal", 120), ("Source", 230), ("Frequency", 120), ("Period / width", 190), ("Loads", 400), ("Note", 230)]
rows = [("clk_50m", "OSC → PIN_23 → CLKCTRL → GCLK", "50 MHz", "20 ns", "all sequential blocks", "single clock domain, no gating"),
        ("tick16", "U11 baud_gen ÷27", "1.852 MHz", "1 clk wide, every 540 ns", "U1, U8 clock enable", "16 ticks = 1 UART bit"),
        ("UART bit", "16 × tick16", "115 741 baud", "8.64 µs", "rx / tx line", "+0.47 % vs 115 200"),
        ("rst_n", "U10 reset_sync", "-", "≥ 2 clk after RST_N high", "all sequential blocks", "active low")]
x = TX0
for name, w in cols:
    c.v(x, TY0, w, 22, f"<b>{name}</b>", "rounded=0;html=1;whiteSpace=wrap;fillColor=#D9D9D9;strokeColor=#000000;fontSize=10;"); x += w
for i, r in enumerate(rows):
    x = TX0
    for (name, w), val in zip(cols, r):
        c.v(x, TY0 + 22 * (i + 1), w, 22, val, "rounded=0;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#000000;fontSize=10;"
            + ("fontStyle=1;" if name == "Signal" else "")); x += w
# ---- timing
TY = 790
c.rect(25, 772, 1555, 150, "none", "#595959", 1.5, "dashed=1;dashPattern=8 4;")
c.text(40, 778, 200, 18, "<b>Timing</b>", BLK, 12, align="left")
X0, P = 160, 22
def wave(y, label, high, n=60, color=BLK):
    pts, lvl = [(X0, y + 20)], 0
    for k in range(n * 2):
        t = X0 + k * P / 2
        want = 1 if high(k) else 0
        if want != lvl:
            pts += [(t, y + (20 if lvl == 0 else 0)), (t, y + (0 if want else 20))]; lvl = want
    pts.append((X0 + n * P, y + (0 if lvl else 20)))
    c.line(pts, color, 1.5, "none")
    c.text(40, y, 110, 20, f"<b>{label}</b>", color, 11, align="right")
wave(TY + 20, "clk_50m", lambda k: k % 2 == 0, color=MAG)
wave(TY + 60, "tick16", lambda k: (k // 2) % 27 == 26, color=PURP)
a, b = X0 + 26 * P, X0 + 53 * P
c.line([(a, TY + 100), (b, TY + 100)], BLK, 1, "block", "block")
c.text(a, TY + 102, b - a, 16, "27 clk = 540 ns", BLK, 10)
c.line([(X0 + 2 * P, TY + 12), (X0 + 3 * P, TY + 12)], BLK, 1, "block", "block")
c.text(X0 + 3 * P + 4, TY + 4, 60, 14, "20 ns", BLK, 10, align="left")
# =====================================================================================
# PAGE 3 : Control FSM - standard state diagram (compact)
# =====================================================================================
s = Page("3 - Control FSM", "fsm", 1760, 700)
s.title("DOB2BIN - CONTROL FSM (U5)", "Version 1")
s.legend(40, 10, [("oth", "IDLE"), ("chk", "CHECK"), ("dp", "LOAD"), ("if", "SEND_DONE"), ("wait", "WAIT_TX"), ("ctl", "SEND_ERR"), ("reg", "CLEAR")],
         [(BLK, "Transition"), (RED, "Reset arc")])
s.body_shift(60)
D = 116
def bubble(cx, cy, name, code, outs, k):
    return s.v(cx - D / 2, cy - D / 2, D, D,
               f"<b style='font-size:12px'>{name}</b><br><font color='#555555' style='font-size:10px'>{code}</font>"
               f"<br><font style='font-size:10px'>{outs}</font>",
               f"ellipse;whiteSpace=wrap;html=1;fillColor={FILL[k]};strokeColor=#000000;strokeWidth=1.5;fontColor=#000000;")
def arc(a, b, label="", pts=(), extra="", lx=0, ly=0):
    mid = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
    arr = f'<Array as="points">{mid}</Array>' if mid else ""
    off = f'<mxPoint x="{lx}" y="{ly}" as="offset"/>' if (lx or ly) else ""
    s.c.append(f'<mxCell id="{s.id()}" value="{q(label)}" style="endArrow=block;endFill=1;endSize=7;html=1;rounded=0;strokeWidth=1.5;'
               f'strokeColor=#000000;fontSize=10;fontColor=#000000;labelBackgroundColor=#FFFFFF;{extra}" edge="1" parent="1" '
               f'source="{a}" target="{b}"><mxGeometry relative="1" as="geometry">{arr}{off}</mxGeometry></mxCell>')
Y1, Y2, Y3 = 240, 390, 560
ID = bubble(170, Y2, "IDLE", "000", "-", "oth")
CK = bubble(380, Y1, "CHECK", "001", "-", "chk")
LD = bubble(590, Y1, "LOAD", "010", "load_en<br>led_ok", "dp")
SD = bubble(800, Y1, "SEND_DONE", "011", "msg_sel=DONE<br>send", "if")
WT = bubble(980, Y2, "WAIT_TX", "101", "-", "wait")
SE = bubble(590, Y3, "SEND_ERR", "100", "msg_sel=ERR<br>send, led_err", "ctl")
CLR = bubble(170, Y3 + 30, "CLEAR", "110", "clr", "reg")
s.c.append(f'<mxCell id="{s.id()}" value="reset" style="endArrow=block;endFill=1;endSize=7;html=1;rounded=0;strokeWidth=1.5;'
           f'strokeColor=#FF0000;fontColor=#FF0000;fontSize=10;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" target="{ID}">'
           f'<mxGeometry relative="1" as="geometry"><mxPoint x="60" y="250" as="sourcePoint"/></mxGeometry></mxCell>')
arc(ID, CK, "frame_done")
arc(CK, LD, "date_ok")
arc(LD, SD, "1")
arc(SD, WT, "1")
arc(CK, SE, "!date_ok")
arc(ID, SE, "syntax_err")
arc(SE, WT, "1")
arc(WT, ID, "resp_done", pts=[(980, 160), (170, 160)], extra="exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
arc(ID, CLR, "s1_press", extra="exitX=0.3;exitY=0.96;entryX=0.3;entryY=0.04;", lx=-36)
arc(CLR, ID, "1", extra="exitX=0.7;exitY=0.04;entryX=0.7;entryY=0.96;", lx=16)
arc(ID, ID, "else", pts=[(78, 405), (62, 445), (90, 478)], extra="curved=1;exitX=0.03;exitY=0.62;exitDx=0;exitDy=0;entryX=0.2;entryY=0.92;entryDx=0;entryDy=0;", lx=-30)
arc(WT, WT, "!resp_done", pts=[(1070, 345), (1100, 390), (1070, 435)], extra="curved=1;exitX=0.93;exitY=0.25;exitDx=0;exitDy=0;entryX=0.93;entryY=0.75;entryDx=0;entryDy=0;")

def table(x0, y0, cols, rows, title):
    s.text(x0, y0 - 22, 500, 18, f"<b>{title}</b>", BLK, 11, align="left")
    x = x0
    for n, w in cols:
        s.v(x, y0, w, 20, f"<b>{n}</b>", "rounded=0;html=1;whiteSpace=wrap;fillColor=#D9D9D9;strokeColor=#000000;fontSize=10;"); x += w
    for i, r in enumerate(rows):
        x = x0
        for j, ((n, w), val) in enumerate(zip(cols, r)):
            s.v(x, y0 + 20 * (i + 1), w, 20, val, "rounded=0;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#000000;fontSize=10;"
                + ("fontStyle=1;" if j == 0 else "")); x += w
table(1170, 150, [("State", 96), ("S[2:0]", 50), ("load_en", 60), ("clr", 40), ("msg_sel", 60), ("send", 44), ("led_ok", 52), ("led_err", 52)],
      [("IDLE", "000", "0", "0", "x", "0", "0", "0"), ("CHECK", "001", "0", "0", "x", "0", "0", "0"),
       ("LOAD", "010", "1", "0", "x", "0", "1", "0"), ("SEND_DONE", "011", "0", "0", "DONE", "1", "0", "0"),
       ("SEND_ERR", "100", "0", "0", "ERR", "1", "0", "1"), ("WAIT_TX", "101", "0", "0", "x", "0", "0", "0"),
       ("CLEAR", "110", "0", "1", "x", "0", "0", "0"), ("(111)", "111", "→ IDLE", "", "", "", "", "")], "State encoding / Moore outputs")
table(1170, 360, [("Current", 96), ("Condition", 110), ("Next", 96), ("Prio", 40)],
      [("IDLE", "s1_press", "CLEAR", "1"), ("IDLE", "syntax_err", "SEND_ERR", "2"), ("IDLE", "frame_done", "CHECK", "3"),
       ("IDLE", "else", "IDLE", "-"), ("CHECK", "date_ok", "LOAD", "-"), ("CHECK", "!date_ok", "SEND_ERR", "-"),
       ("LOAD", "1", "SEND_DONE", "-"), ("SEND_DONE", "1", "WAIT_TX", "-"), ("SEND_ERR", "1", "WAIT_TX", "-"),
       ("WAIT_TX", "resp_done", "IDLE", "-"), ("WAIT_TX", "else", "WAIT_TX", "-"), ("CLEAR", "1", "IDLE", "-")],
      "State transitions")

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write('<mxfile host="Electron" agent="claude" version="29.7.9" pages="3">' + p.xml() + c.xml() + s.xml() + "</mxfile>")
print("written", OUT)
