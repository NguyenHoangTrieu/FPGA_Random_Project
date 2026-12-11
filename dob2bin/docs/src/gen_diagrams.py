#!/usr/bin/env python3
"""DOB2BIN diagrams in the flat style of eda_diagrams.drawio (Inter, solid blocks, straight grey arrows)."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
FONT = "fontFamily=Inter;"
GREY, NAVY, PURPLE, TEAL, MAROON, DARK, BANNER = "#6B7075", "#34495E", "#5B4A6B", "#2C5F5D", "#7B3B3B", "#2E3032", "#6B0F0F"
TXT, SUB = "#25272A", "#6A6E6E"

def q(s):
    return escape(s, {'"': "&quot;"})

class Page:
    def __init__(self, name, pid, w, h):
        self.name, self.pid, self.w, self.h, self.cells, self.n = name, pid, w, h, [], 0
    def nid(self):
        self.n += 1
        return f"{self.pid}{self.n}"
    def v(self, x, y, w, h, val, style):
        i = self.nid()
        self.cells.append(f'<mxCell id="{i}" value="{q(val)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i
    def solid(self, x, y, w, h, title, sub="", color=NAVY):
        val = f"<b>{title}</b>" + (f"<br><font style='font-size:11px;font-weight:normal'>{sub}</font>" if sub else "")
        return self.v(x, y, w, h, val, f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fillColor={color};strokeColor=none;"
                                        f"fontColor=#FFFFFF;fontSize=15;{FONT}")
    def outline(self, x, y, w, h, title, sub="", color=GREY, bold=False):
        val = (f"<b>{title}</b>" if bold else title) + (f"<br><font style='font-size:11px' color='{SUB}'>{sub}</font>" if sub else "")
        return self.v(x, y, w, h, val, f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={color};"
                                        f"strokeWidth=2;fontColor={TXT};fontSize=15;{FONT}")
    def text(self, x, y, w, h, val, size=14, color=TXT, align="center"):
        return self.v(x, y, w, h, val, f"text;html=1;align={align};verticalAlign=middle;fontSize={size};fontColor={color};{FONT}")
    def bracket(self, x, yc, w, label):
        self.v(x + w / 2 - 10, yc - w / 2, 20, w, "", f"shape=curlyBracket;whiteSpace=wrap;html=1;rounded=1;rotation=90;"
               f"strokeColor={GREY};strokeWidth=1.5;fillColor=none;")
        self.text(x, yc - 40, w, 26, label, size=14)
    def e(self, s, t, label="", ex=None, en=None, pts=None, dashed=False, color=GREY, width=2):
        st = (f"endArrow=block;endFill=1;html=1;strokeWidth={width};strokeColor={color};fontSize=12;fontColor={SUB};{FONT}"
              "labelBackgroundColor=#FFFFFF;")
        if pts:
            st += "edgeStyle=orthogonalEdgeStyle;rounded=1;"
        if dashed:
            st += "dashed=1;"
        if ex: st += f"exitX={ex[0]};exitY={ex[1]};exitDx=0;exitDy=0;"
        if en: st += f"entryX={en[0]};entryY={en[1]};entryDx=0;entryDy=0;"
        geo = '<mxGeometry relative="1" as="geometry">'
        if pts:
            geo += '<Array as="points">' + "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + "</Array>"
        geo += "</mxGeometry>"
        i = self.nid()
        self.cells.append(f'<mxCell id="{i}" value="{q(label)}" style="{st}" edge="1" parent="1" source="{s}" target="{t}">{geo}</mxCell>')
        return i
    def xml(self):
        return (f'<diagram name="{q(self.name)}" id="{self.pid}"><mxGraphModel dx="1400" dy="800" grid="1" gridSize="10" guides="1" '
                f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" '
                f'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(self.cells)}</root></mxGraphModel></diagram>')

# ================================================================ page 1: block diagram
p = Page("Block diagram", "bd", 1640, 760)
BW, BH, Y1, Y2, Y3 = 160, 70, 140, 300, 440
X = [20, 220, 440, 640, 840, 1040, 1240, 1450]   # column x positions

# FPGA boundary
p.v(415, 95, 1005, 450, "", f"rounded=1;arcSize=3;absoluteArcSize=1;html=1;fillColor=none;strokeColor={GREY};strokeWidth=1.5;dashed=1;dashPattern=6 4;")
p.text(430, 102, 400, 24, "FPGA · Cyclone IV EP4CE6E22C8", size=13, color=SUB, align="left")

# brackets
p.bracket(440, 52, 560, "Receive &amp; decode: <i>what did the user type?</i>")
p.bracket(1040, 52, 360, "Convert &amp; output: <i>show it on 16 pins</i>")

pc   = p.outline(X[0], Y1, BW, BH, "PC terminal", "115200 baud, 8N1")
usb  = p.outline(X[1], Y1, BW, BH, "USB-UART", "3.3 V adapter")
rx   = p.solid(X[2], Y1, BW, BH, "UART RX", "byte receiver", NAVY)
par  = p.solid(X[3], Y1, BW, BH, "Input parser", "DD / MM / YYYY", PURPLE)
val  = p.solid(X[4], Y1, BW, BH, "Date check", "valid day &amp; month?", PURPLE)
bcd  = p.solid(X[5], Y1, BW, BH, "BCD → Binary", "DDMM → 16 bit", TEAL)
oreg = p.solid(X[6], Y1, BW, BH, "Output register", "holds last value", TEAL)
gpio = p.outline(X[7], Y1, 170, BH, "16 GPIO", "header P2.7 – P2.22", TEAL, bold=True)

tx   = p.solid(X[2], Y2, BW, BH, "UART TX", "byte sender", NAVY)
msg  = p.solid(X[3], Y2, BW, BH, "Reply message", "\"Done!\" / \"Err!\"", MAROON)
ctl  = p.solid(X[4], Y2, BW, BH, "Control FSM", "decides what to do", MAROON)
led  = p.outline(X[4], Y3, BW, BH, "Status LEDs", "LED1 activity · LED2 error", MAROON)

for a, b in [(pc, usb), (usb, rx), (rx, par), (par, val), (val, bcd), (bcd, oreg), (oreg, gpio)]:
    p.e(a, b, ex=(1, 0.5), en=(0, 0.5))
p.e(val, ctl, "ok / error", ex=(0.5, 1), en=(0.5, 0))
p.e(ctl, msg, ex=(0, 0.5), en=(1, 0.5))
p.e(msg, tx, ex=(0, 0.5), en=(1, 0.5))
p.e(ctl, oreg, "load", ex=(1, 0.5), en=(0.5, 1), pts=[(1320, 335)])
p.e(ctl, led, ex=(0.5, 1), en=(0.5, 0))
p.e(tx, usb, ex=(0, 0.5), en=(0.5, 1), pts=[(300, 335)])
p.text(220, 225, 80, 20, "P2.3 / P2.4", size=11, color=SUB)

# clock banner (like the PDK banner)
ban = p.v(415, 580, 1005, 46, "Clock 50 MHz (PIN_23) • Reset button (PIN_88) • Baud tick 16× → shared by every block in the FPGA",
          f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fillColor={BANNER};strokeColor=none;fontColor=#FFFFFF;fontSize=13;{FONT}")
for tgt, cx in [(tx, X[2] + BW / 2), (msg, X[3] + BW / 2), (led, X[4] + BW / 2)]:
    p.e(ban, tgt, ex=(round((cx - 415) / 1005, 4), 0), en=(0.5, 1), dashed=True, color="#B85450", width=1.5)

p.text(20, 660, 1600, 30,
       "Example:  type <b>20/10/2004 ⏎</b>  →  DDMM = <b>2010</b>  →  <b>0000 0111 1101 1010</b> on P2.7 … P2.22  →  terminal shows <b>Done!</b>",
       size=14)
p.text(20, 692, 1600, 24, "Wrong input (letters, 31/04, 29/02 of a non-leap year…) → \"Err!\" and the 16 pins keep their old value.",
       size=12, color=SUB)

# ================================================================ page 2: FSM
f = Page("Parser FSM", "fsm", 1300, 470)
FY, FW = 110, 160
idle = f.solid(20, FY, FW, 70, "IDLE", "wait for a digit", GREY)
dd   = f.solid(230, FY, FW, 70, "Read day", "2 digits (DD)", NAVY)
mm   = f.solid(440, FY, FW, 70, "Read month", "2 digits (MM)", NAVY)
yy   = f.solid(650, FY, FW, 70, "Read year", "4 digits, optional", NAVY)
chk  = f.outline(860, FY, 150, 70, "Date valid?", "", MAROON, bold=True)
ok   = f.solid(1080, FY, 190, 70, "Load 16 GPIO", "send \"Done!\"", TEAL)
err  = f.solid(860, 250, 150, 70, "Send \"Err!\"", "GPIO unchanged", MAROON)

f.e(idle, dd, ex=(1, 0.5), en=(0, 0.5))
f.e(dd, mm, "/", ex=(1, 0.5), en=(0, 0.5))
f.e(mm, yy, "/", ex=(1, 0.5), en=(0, 0.5))
f.e(yy, chk, "Enter", ex=(1, 0.5), en=(0, 0.5))
f.e(mm, chk, "Enter (no year)", ex=(0.5, 0), en=(0.5, 0), pts=[(520, 60), (935, 60)])
f.e(chk, ok, "yes", ex=(1, 0.5), en=(0, 0.5))
f.e(chk, err, "no", ex=(0.5, 1), en=(0.5, 0))
f.e(err, idle, "back to IDLE", ex=(0, 0.5), en=(0.75, 1), pts=[(140, 285)], dashed=True, color="#B85450", width=1.5)
f.e(ok, idle, "back to IDLE", ex=(0.5, 1), en=(0.25, 1), pts=[(1175, 360), (60, 360)], dashed=True, color=GREY, width=1.5)
f.text(20, 395, 1260, 26, "Wrong character at any step (letter, wrong separator, too many digits) → <b>Send \"Err!\"</b>. "
       "Separator can be / - or .", size=13, color=SUB)

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write('<mxfile host="Electron" agent="claude" version="29.7.9" pages="2">' + p.xml() + f.xml() + "</mxfile>")
print("written", OUT)
