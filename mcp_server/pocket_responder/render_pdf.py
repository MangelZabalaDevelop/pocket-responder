"""Pocket Responder visual report renderer: the story map (PNG, cairo) and the colourful PDF report (reportlab).

Usage: python3 -I render_pdf.py <report_payload.json> <reports_dir>
Runs in its own process (system Python with reportlab + pycairo). Pure presentation: every number, sentence and
colour comes from the payload built by report.py, so the structure is identical for every case:

  Cover
  PART A - FOR THE OWNER        1 What happened (5 stages)  2 At a glance  3 What to do now
                                4 Step-by-step timeline  5 Computers checked
  PART B - TECHNICAL APPENDIX   6 Technical findings  7 Indicators of compromise  8 Containment decisions
                                9 Evidence integrity & chain of custody  10 Methodology, tools & limitations
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import cairo
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

# Brand: NVIDIA black, white and green. Other colours only encode meaning (attack phase, danger).
NAVY, INK, MUTED, LIGHT, LINE = "#000000", "#1A1A1A", "#666666", "#F4F4F4", "#DDDDDD"
GREEN, GREEN_DARK, GREEN_TINT = "#76B900", "#4E7A00", "#F1F8E6"
STATUS = {"compromised": ("#D7263D", "INTRUDER FOUND", "#FFFFFF"), "clean": (GREEN, "NO SIGNS FOUND", "#000000"),
          "not_checked": ("#ADB5BD", "NOT CHECKED", "#000000")}
ASSETS = Path(__file__).resolve().with_name("assets")


def _device() -> str:
    """Name of the machine the analysis ran on (read from firmware), for the report's closing line."""
    try:
        vendor = Path("/sys/class/dmi/id/sys_vendor").read_text().strip()
        product = Path("/sys/class/dmi/id/product_name").read_text().strip()
        if "Dell" in vendor and "GB10" in product:
            return "a Dell Pro Precision with NVIDIA GB10"
        return f"{vendor} {product}".strip() or "this device"
    except Exception:
        return "this device"


def rgb(h: str, mix_white: float = 0.0):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return (r + (1 - r) * mix_white, g + (1 - g) * mix_white, b + (1 - b) * mix_white)


def cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


# ======================================================================================== story map (cairo)
class Pen:
    def __init__(self, ctx):
        self.c = ctx

    def font(self, size, bold=False):
        self.c.select_font_face("Ubuntu", cairo.FONT_SLANT_NORMAL,
                                cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.c.set_font_size(size)

    def width(self, s):
        return self.c.text_extents(s).x_advance

    def wrap(self, s, w, max_lines=99):
        words, lines, cur = s.split(), [], ""
        for word in words:
            t = (cur + " " + word).strip()
            if self.width(t) <= w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            while lines[-1] and self.width(lines[-1] + "…") > w:
                lines[-1] = lines[-1][:-1]
            lines[-1] = lines[-1].rstrip() + "…"
        return lines

    def text(self, x, y, s, color=INK, size=None, bold=None, center=False):
        if size is not None:
            self.font(size, bool(bold))
        self.c.set_source_rgb(*rgb(color))
        if center:
            x -= self.width(s) / 2
        self.c.move_to(x, y)
        self.c.show_text(s)

    def rrect(self, x, y, w, h, r, fill=None, stroke=None, lw=2):
        c = self.c
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        c.close_path()
        if fill:
            c.set_source_rgb(*(fill if isinstance(fill, tuple) else rgb(fill)))
            c.fill_preserve() if stroke else c.fill()
        if stroke:
            c.set_source_rgb(*rgb(stroke))
            c.set_line_width(lw)
            c.stroke()

    def circle(self, x, y, r, fill):
        self.c.arc(x, y, r, 0, 2 * math.pi)
        self.c.set_source_rgb(*rgb(fill))
        self.c.fill()

    def arrow_head(self, x, y, ang, color, size=16):
        c = self.c
        c.move_to(x, y)
        c.line_to(x - size * math.cos(ang - 0.45), y - size * math.sin(ang - 0.45))
        c.line_to(x - size * math.cos(ang + 0.45), y - size * math.sin(ang + 0.45))
        c.close_path()
        c.set_source_rgb(*rgb(color))
        c.fill()


def _stage_icon(p: Pen, key, cx, cy, r, col):
    c = p.c
    p.circle(cx, cy, r, col)
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.new_path()
    if key == "access":                                   # door, arrow going in
        c.rectangle(cx - 4, cy - 26, 28, 52)
        c.stroke()
        c.move_to(cx - 30, cy)
        c.line_to(cx + 8, cy)
        c.move_to(cx - 3, cy - 11)
        c.line_to(cx + 8, cy)
        c.line_to(cx - 3, cy + 11)
        c.stroke()
    elif key == "recon":                                  # magnifier
        c.new_sub_path()
        c.arc(cx - 6, cy - 6, 17, 0, 2 * math.pi)
        c.stroke()
        c.move_to(cx + 7, cy + 7)
        c.line_to(cx + 24, cy + 24)
        c.stroke()
    elif key == "extract":                                # key
        c.new_sub_path()
        c.arc(cx - 14, cy, 12, 0, 2 * math.pi)
        c.stroke()
        c.move_to(cx - 2, cy)
        c.line_to(cx + 27, cy)
        c.move_to(cx + 19, cy)
        c.line_to(cx + 19, cy + 11)
        c.move_to(cx + 10, cy)
        c.line_to(cx + 10, cy + 8)
        c.stroke()
    elif key == "exfil":                                  # tray, arrow going out
        c.move_to(cx - 25, cy + 4)
        c.line_to(cx - 25, cy + 22)
        c.line_to(cx + 25, cy + 22)
        c.line_to(cx + 25, cy + 4)
        c.move_to(cx, cy + 10)
        c.line_to(cx, cy - 25)
        c.move_to(cx - 12, cy - 13)
        c.line_to(cx, cy - 25)
        c.line_to(cx + 12, cy - 13)
        c.stroke()
    else:                                                 # padlock
        c.new_sub_path()
        c.arc(cx, cy - 8, 12, math.pi, 2 * math.pi)
        c.stroke()
        c.move_to(cx - 12, cy - 8)
        c.line_to(cx - 12, cy)
        c.move_to(cx + 12, cy - 8)
        c.line_to(cx + 12, cy)
        c.stroke()
        p.rrect(cx - 21, cy - 2, 42, 30, 5, fill="#FFFFFF")
        p.circle(cx, cy + 12, 4.5, col)


def _card_layout(p: Pen, st, cw):
    p.font(27, True)
    head = p.wrap(st["headline"], cw - 36, 3)
    p.font(18)
    det = p.wrap(st["detail"], cw - 36, 2) if st["detail"] else []
    items = []
    for it in st["items"][:4]:
        p.font(18, True)
        items.append(p.wrap(it["title"], cw - 74, 2))
    return head, det, items


def story_map(d: dict, out: Path) -> None:
    """The attack in 5 stages: one card per question an executive asks, coloured when it happened."""
    W, M, gap = 1800, 50, 58
    stages, stealth, a = d["stages"], d["stealth"], d["analysis"]
    cw = (W - 2 * M - 4 * gap) / 5
    top = 215
    meas = Pen(cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)))
    lay = [_card_layout(meas, st, cw) for st in stages]
    body_h = []
    for st, (head, det, items) in zip(stages, lay):
        h = 330 + 34 * len(head) + 24 * len(det)
        if items:
            h += 26 + sum(16 + 23 * len(x) for x in items) + (30 if len(st["items"]) > 4 else 0)
        body_h.append(h + 26)
    card_h = max(body_h + [520])
    y_band = top + card_h + 46
    band_rows = 0
    if stealth:
        meas.font(19, True)
        x, band_rows = 0, 1
        for it in stealth[:8]:
            w = meas.width(it["title"]) + 74
            if x + w > W - 2 * M - 330:
                x, band_rows = 0, band_rows + 1
            x += w + 14
    band_h = 40 + 50 * band_rows if stealth else 0
    y_hosts = y_band + band_h + (40 if stealth else 0)
    pills = []
    meas.font(19, True)
    for h in sorted(d["hosts"], key=lambda h: ({"compromised": 0, "clean": 1, "not_checked": 2}[h["status"]],
                                               h["label"])):
        name = cap(h["label"][4:] if h["label"].lower().startswith("the ") else h["label"])
        word = {"compromised": "intruder found", "clean": "clean", "not_checked": "not checked"}[h["status"]]
        pills.append((h["status"], f"{name}: {word}", meas.width(f"{name}: {word}") + 36))
    rows, x = 1, M + 230
    for _, _, w in pills:
        if x + w > W - M:
            rows, x = rows + 1, M + 230
        x += w + 14
    H = int(y_hosts + 100 + 56 * rows)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    p = Pen(cairo.Context(surf))
    p.c.set_source_rgb(1, 1, 1)
    p.c.paint()
    # header
    p.rrect(0, 0, W, 150, 0, fill=NAVY)
    p.c.rectangle(0, 150, W, 8)
    p.c.set_source_rgb(*rgb(GREEN))
    p.c.fill()
    p.text(M, 34, "POCKET RESPONDER", GREEN, 17, True)
    p.text(M, 82, "The attack in 5 stages", "#FFFFFF", 42, True)
    fs = d["findings"]
    win = f'{fs[0]["when"]["day"]}, {fs[0]["when"]["utc_short"]} to {fs[-1]["when"]["utc_short"]} UTC' if fs else ""
    p.text(M, 124, f'{d["organization"]}  ·  {win or "no intrusion found"}  ·  case {d["case_id"]}', "#BFBFBF", 22)
    sev = f'SEVERITY: {a["severity"].upper()}'
    p.font(24, True)
    sw = p.width(sev) + 44
    p.rrect(W - M - sw, 46, sw, 52, 26, fill=a["severity_color"])
    p.text(W - M - sw + 22, 81, sev, "#FFFFFF")
    hit = sum(1 for st in stages if st["status"] == "confirmed")
    msg = f"{hit} of 5 stages confirmed by evidence"
    p.font(19, True)
    p.text(W - M - p.width(msg), 192, msg, MUTED)

    for i, (st, (head, det, items)) in enumerate(zip(stages, lay)):
        x = M + i * (cw + gap)
        on = st["status"] == "confirmed"
        col = st["color"] if on else "#ADB5BD"
        p.rrect(x, top, cw, card_h, 20, fill="#FFFFFF" if on else "#F8F9FA", stroke=col, lw=4 if on else 2.5)
        p.rrect(x + 2, top + 2, cw - 4, 62, 18, fill=col if on else "#E9ECEF")
        p.c.rectangle(x + 2, top + 40, cw - 4, 24)
        p.c.set_source_rgb(*rgb(col if on else "#E9ECEF"))
        p.c.fill()
        p.text(x + 20, top + 43, f'{st["n"]}', "#FFFFFF" if on else "#868E96", 30, True)
        p.text(x + 52, top + 42, st["title"].upper(), "#FFFFFF" if on else "#868E96", 22, True)
        cx = x + cw / 2
        _stage_icon(p, st["key"], cx, top + 132, 46, col)
        p.font(18)
        for j, ln in enumerate(p.wrap(st["question"], cw - 30, 2)):
            p.text(cx, top + 210 + j * 22, ln, MUTED, center=True)
        pill, pc, tc = ("CONFIRMED", "#D7263D", "#FFFFFF") if on else ("NOT SEEN", GREEN, "#000000")
        p.font(16, True)
        pw = p.width(pill) + 30
        p.rrect(cx - pw / 2, top + 238, pw, 30, 15, fill=pc)
        p.text(cx, top + 259, pill, tc, center=True)
        y = top + 310
        p.font(27, True)
        for ln in head:
            p.text(cx, y, ln, INK if on else "#868E96", center=True)
            y += 34
        p.font(18)
        for ln in det:
            p.text(cx, y - 4, ln, MUTED, center=True)
            y += 24
        if items:
            y += 6
            p.c.set_source_rgb(*rgb(LINE))
            p.c.rectangle(x + 18, y, cw - 36, 2)
            p.c.fill()
            y += 20
            for it, lines in zip(st["items"][:4], items):
                ih = 23 * len(lines)
                p.circle(x + 34, y + 10, 15, col)
                p.text(x + 34, y + 17, str(it["n"]), "#FFFFFF", 17, True, center=True)
                p.font(18, True)
                for j, ln in enumerate(lines):
                    p.text(x + 58, y + 16 + j * 23, ln, INK)
                y += ih + 16
            if len(st["items"]) > 4:
                p.text(x + 58, y + 10, f'+ {len(st["items"]) - 4} more', MUTED, 17)
        # arrow to next stage
        if i < 4:
            ay = top + 132
            ax0, ax1 = x + cw + 10, x + cw + gap - 10
            nxt = stages[i + 1]["status"] == "confirmed"
            acol = "#000000" if on and nxt else "#ADB5BD"
            p.c.set_source_rgb(*rgb(acol))
            p.c.set_line_width(8)
            p.c.move_to(ax0, ay)
            p.c.line_to(ax1 - 14, ay)
            p.c.stroke()
            p.arrow_head(ax1, ay, 0, acol, 22)

    if stealth:
        p.rrect(M, y_band, W - 2 * M, band_h, 18, fill="#000000")
        p.c.rectangle(M, y_band + 10, 8, band_h - 20)
        p.c.set_source_rgb(*rgb(GREEN))
        p.c.fill()
        p.text(M + 30, y_band + 44, "THROUGHOUT THE ATTACK", GREEN, 17, True)
        p.text(M + 30, y_band + 74, "How they stayed hidden", "#FFFFFF", 24, True)
        x0 = M + 330
        x, y = x0, y_band + 22
        for it in stealth[:8]:
            p.font(19, True)
            w = p.width(it["title"]) + 74
            if x + w > W - M - 20:
                x, y = x0, y + 50
            p.rrect(x, y, w, 40, 20, fill="#1F1F1F", stroke=it["color"], lw=2)
            p.circle(x + 21, y + 20, 14, it["color"])
            p.text(x + 21, y + 27, str(it["n"]), "#FFFFFF", 16, True, center=True)
            p.text(x + 44, y + 27, it["title"], "#FFFFFF", 19, True)
            x += w + 14

    # computers
    p.text(M, y_hosts + 30, "Computers", INK, 22, True)
    comp = sum(1 for h in d["hosts"] if h["status"] == "compromised")
    p.text(M, y_hosts + 58, f"{comp} of {len(d['hosts'])} affected", MUTED, 18)
    x, y = M + 230, y_hosts + 14
    for status, label, w in pills:
        col, _, tcol = STATUS[status]
        if x + w > W - M:
            x, y = M + 230, y + 56
        p.rrect(x, y, w, 44, 22, fill=col)
        p.text(x + 18, y + 29, label, tcol, 19, True)
        x += w + 14
    p.text(M, H - 30, "Numbers are the steps in time order (UTC), as in the timeline of the report. Every step is "
           "backed by sealed evidence listed in the technical appendix.", MUTED, 18)
    surf.write_to_png(str(out))


# ======================================================================================== PDF (reportlab)
def _fonts() -> dict:
    base = Path("/usr/share/fonts/truetype")
    want = {"UB": "liberation/LiberationSans-Regular.ttf", "UB-B": "liberation/LiberationSans-Bold.ttf",
            "UB-M": "liberation/LiberationSans-Bold.ttf", "UB-L": "liberation/LiberationSans-Regular.ttf",
            "UB-I": "liberation/LiberationSans-Italic.ttf", "MONO": "dejavu/DejaVuSansMono.ttf"}
    ok = {}
    for name, rel in want.items():
        try:
            pdfmetrics.registerFont(TTFont(name, str(base / rel)))
            ok[name] = name
        except Exception:
            ok[name] = {"UB-B": "Helvetica-Bold", "UB-M": "Helvetica-Bold", "MONO": "Courier",
                        "UB-I": "Helvetica-Oblique"}.get(name, "Helvetica")
    try:
        pdfmetrics.registerFontFamily("UB", normal=ok["UB"], bold=ok["UB-B"], italic=ok["UB-I"],
                                      boldItalic=ok["UB-B"])
    except Exception:
        pass
    return ok


F = {}
S = {}


def _styles():
    def st(name, font="UB", size=10, lead=None, color=INK, **kw):
        S[name] = ParagraphStyle(name, fontName=F[font], fontSize=size, leading=lead or size * 1.35,
                                 textColor=colors.HexColor(color), **kw)
    st("body", size=10.2, lead=14.5)
    st("lead", size=11.5, lead=16.5)
    st("small", size=8.4, lead=11, color=MUTED)
    st("cell", size=8.6, lead=11.2)
    st("cellb", "UB-B", 8.6, 11.2)
    st("tcell", size=7.4, lead=9.4)
    st("tcellb", "UB-B", 7.4, 9.4)
    st("mono", "MONO", 6.6, 8.6)
    st("th", "UB-B", 8.2, 10.4, "#FFFFFF")
    st("kpi_t", "UB-M", 7.6, 9.4, "#FFFFFF")
    st("kpi_v", "UB-B", 11.5, 13.8, "#FFFFFF")
    st("kpi_g", "UB-M", 7.6, 9.4, GREEN)
    st("kpi_k", "UB-M", 7.6, 9.4, "#000000")
    st("h3", "UB-B", 11.5, 15, NAVY, spaceBefore=6, spaceAfter=4, keepWithNext=1)
    st("center_small", size=8.4, lead=11, color=MUTED, alignment=TA_CENTER)


def P(text, style="body"):
    return Paragraph(text, S[style])


def E(s) -> str:
    return escape(str(s)).replace("\n", "<br/>")


class SectionHeader(Flowable):
    def __init__(self, number, title, color, subtitle=""):
        super().__init__()
        self.number, self.title, self.color, self.subtitle = number, title, color, subtitle
        self.height = 40 if subtitle else 30

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.height

    def draw(self):
        c = self.canv
        top = self.height
        c.setFillColor(colors.HexColor(self.color))
        c.circle(13, top - 14, 13, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#000000" if self.color == GREEN else GREEN))
        c.setFont(F["UB-B"], 12)
        c.drawCentredString(13, top - 18.2, str(self.number))
        c.setFillColor(colors.HexColor(NAVY))
        c.setFont(F["UB-B"], 16)
        c.drawString(34, top - 19.5, self.title)
        if self.subtitle:
            c.setFillColor(colors.HexColor(MUTED))
            c.setFont(F["UB"], 9)
            c.drawString(34, top - 33, self.subtitle)
        c.setStrokeColor(colors.HexColor(GREEN))
        c.setLineWidth(2)
        c.line(34, 1, self.width, 1)


class FitImage(Flowable):
    """Full-width image that shrinks (down to `min_scale`) to fit the space left on the page."""
    def __init__(self, path, iw, ih, min_scale=0.78):
        super().__init__()
        self.path, self.ratio, self.min_scale = path, ih / iw, min_scale

    def wrap(self, aw, ah):
        w, h = aw, aw * self.ratio
        if h > ah and ah >= h * self.min_scale:
            w, h = ah / self.ratio, ah
        self.w, self.h = w, h
        self.width = aw
        return aw, h

    def draw(self):
        self.canv.drawImage(self.path, (self.width - self.w) / 2, 0, self.w, self.h, mask="auto")


class NumberBadge(Flowable):
    def __init__(self, n, color=GREEN, r=10):
        super().__init__()
        self.n, self.color, self.r = n, color, r

    def wrap(self, aw, ah):
        return 2 * self.r, 2 * self.r

    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor(self.color))
        c.circle(self.r, self.r, self.r, fill=1, stroke=0)
        c.setFillColor(colors.black)
        c.setFont(F["UB-B"], self.r * 1.05)
        c.drawCentredString(self.r, self.r * 0.64, str(self.n))


class PartBanner(Flowable):
    def __init__(self, title, subtitle, color):
        super().__init__()
        self.title, self.subtitle, self.color = title, subtitle, color

    def wrap(self, aw, ah):
        self.width = aw
        return aw, 58

    def draw(self):
        c = self.canv
        green = self.color == GREEN
        c.setFillColor(colors.HexColor(self.color))
        c.roundRect(0, 0, self.width, 58, 10, fill=1, stroke=0)
        if not green:
            c.setFillColor(colors.HexColor(GREEN))
            c.rect(0, 0, 8, 58, fill=1, stroke=0)
        c.setFillColor(colors.black if green else colors.white)
        c.setFont(F["UB-B"], 17)
        c.drawString(18, 33, self.title)
        c.setFillColor(colors.black if green else colors.HexColor(GREEN))
        c.setFont(F["UB"], 9.5)
        c.drawString(18, 15, self.subtitle)


def _table(rows, widths, header=True, zebra=True, extra=None, pad=5):
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), pad),
             ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), 4),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(LINE))]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY))]
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor(LIGHT)))
    t.setStyle(TableStyle(style + (extra or [])))
    return t


def _tile(title, value, color, w):
    t = Table([[P(E(title.upper()), "kpi_g")], [P(E(value), "kpi_v")]], colWidths=[w], rowHeights=[20, 50])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.black),
                           ("LINEBELOW", (0, -1), (-1, -1), 5, colors.HexColor(color)),
                           ("ROUNDEDCORNERS", [8, 8, 8, 8]), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, 0), 9),
                           ("BOTTOMPADDING", (0, -1), (-1, -1), 6), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def _callout(flow, color, bg):
    t = Table([[flow]], colWidths=[7.1 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                           ("LINEBEFORE", (0, 0), (0, -1), 4, colors.HexColor(color)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    return t


def _num_canvas(d):
    class NumberedCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            for state in self._saved:
                self.__dict__.update(state)
                if self._pageNumber > 1:
                    self.setFont(F["UB"], 8)
                    self.setFillColor(colors.HexColor(MUTED))
                    self.drawRightString(letter[0] - 0.7 * inch, 0.45 * inch, f"Page {self._pageNumber} of {total}")
                super().showPage()
            super().save()
    return NumberedCanvas


def _body_page(d):
    def draw(c, doc):
        w, h = letter
        c.saveState()
        c.setFillColor(colors.HexColor(NAVY))
        c.rect(0, h - 0.48 * inch, w, 0.48 * inch, fill=1, stroke=0)
        c.setFillColor(colors.HexColor(GREEN))
        c.rect(0, h - 0.48 * inch - 4, w, 4, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont(F["UB-B"], 9.5)
        c.drawString(0.7 * inch, h - 0.3 * inch, "Pocket Responder")
        c.setFillColor(colors.HexColor(GREEN))
        c.drawString(0.7 * inch + c.stringWidth("Pocket Responder  ", F["UB-B"], 9.5), h - 0.3 * inch,
                     "Incident Investigation Report")
        c.setFillColor(colors.white)
        c.setFont(F["UB"], 8.5)
        c.drawRightString(w - 0.7 * inch, h - 0.3 * inch, f'{d["organization"]}  ·  {d["case_id"]}  ·  CONFIDENTIAL')
        c.setFillColor(colors.HexColor(MUTED))
        c.setFont(F["UB"], 8)
        c.drawString(0.7 * inch, 0.45 * inch, "Every statement in this report is backed by sealed evidence.")
        c.restoreState()
    return draw


def _cover_page(d):
    def draw(c, doc):
        w, h = letter
        a = d["analysis"]
        f = d["findings"]
        c.saveState()
        top = h * 0.46
        c.setFillColor(colors.HexColor(NAVY))
        c.rect(0, h - top, w, top, fill=1, stroke=0)
        c.setFillColor(colors.HexColor(GREEN))
        c.rect(0, h - top - 12, w, 12, fill=1, stroke=0)
        x = 0.8 * inch
        logo = ASSETS / "dell_technologies_white.png"
        if logo.exists():
            lw = 1.7 * inch
            c.drawImage(str(logo), x, h - top + 0.42 * inch, lw, lw * 131 / 1016, mask="auto")
            c.setFillColor(colors.HexColor(GREEN))
            c.setFont(F["UB-B"], 8.5)
            c.drawString(x + lw + 12, h - top + 0.44 * inch, "WITH NVIDIA  ·  ANALYSED ON-DEVICE")
        c.setFillColor(colors.HexColor(GREEN))
        c.setFont(F["UB-B"], 9)
        c.drawString(x, h - 0.9 * inch, "POCKET RESPONDER   ·   DIGITAL FORENSICS & INCIDENT RESPONSE")
        c.setFillColor(colors.white)
        c.setFont(F["UB-B"], 34)
        c.drawString(x, h - 1.65 * inch, "Incident Investigation")
        c.drawString(x, h - 2.15 * inch, "Report")
        c.setFont(F["UB-M"], 18)
        c.setFillColor(colors.HexColor("#E6E6E6"))
        c.drawString(x, h - 2.75 * inch, d["organization"])
        c.setFont(F["UB"], 10.5)
        lines = [f'Case  {d["case_id"]}', f'Report generated  {d["generated_at"].replace("T", " ")[:16]} UTC']
        if f:
            lines.append(f'Incident window  {f[0]["when"]["utc"]}  to  {f[-1]["when"]["utc"]} UTC')
        for i, ln in enumerate(lines):
            c.drawString(x, h - 3.2 * inch - i * 15, ln)
        sev = f'SEVERITY: {a["severity"].upper()}'
        c.setFont(F["UB-B"], 13)
        sw = c.stringWidth(sev, F["UB-B"], 13) + 30
        c.setFillColor(colors.HexColor(a["severity_color"]))
        c.roundRect(w - 0.8 * inch - sw, h - 1.0 * inch, sw, 30, 15, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.drawString(w - 0.8 * inch - sw + 15, h - 1.0 * inch + 10, sev)
        # status headline
        c.setFillColor(colors.HexColor(a["severity_color"]))
        c.setFont(F["UB-B"], 22)
        c.drawString(x, h - top - 0.75 * inch,
                     "Confirmed intrusion" if f else "No intrusion found in the evidence collected")
        c.setFillColor(colors.HexColor(MUTED))
        c.setFont(F["UB"], 8.5)
        c.drawString(x, 0.6 * inch, "CONFIDENTIAL  ·  Prepared for the business owner, their IT provider, insurer and "
                                    "law enforcement.  ·  Analysed entirely on this device.")
        c.restoreState()
    return draw


def build_pdf(d: dict, map_png: Path, out: Path) -> None:
    a = d["analysis"]
    doc = BaseDocTemplate(str(out), pagesize=letter, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                          topMargin=0.85 * inch, bottomMargin=0.75 * inch,
                          title=f'Incident Investigation Report {d["case_id"]}', author="Pocket Responder",
                          subject=d["organization"], creator="Pocket Responder")
    w, h = letter
    cover_frame = Frame(0.8 * inch, 0.9 * inch, w - 1.6 * inch, h * 0.54 - 1.85 * inch, id="cover")
    body_frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate("cover", [cover_frame], onPage=_cover_page(d)),
                          PageTemplate("body", [body_frame], onPage=_body_page(d))])
    st = []

    # ---------------- cover body: summary + fixed contents
    st.append(P("<b>In short.</b> " + E(" ".join(a["summary"]) or "No signs of an intruder were found in the "
                                                                   "evidence collected."), "lead"))
    st.append(Spacer(1, 12))
    toc = [["PART A  ·  FOR THE OWNER", "PART B  ·  TECHNICAL APPENDIX"]]
    left = ["1  What happened (the attack in 5 stages)", "2  At a glance", "3  What to do now", "4  Step-by-step timeline",
            "5  Computers checked"]
    right = ["6  Technical findings", "7  Indicators of compromise", "8  Containment decisions",
             "9  Evidence integrity & chain of custody", "10  Methodology, tools & limitations"]
    for l, r in zip(left, right):
        toc.append([l, r])
    t = Table([[P(E(x), "cellb" if i == 0 else "cell") for x in row] for i, row in enumerate(toc)],
              colWidths=[3.45 * inch, 3.45 * inch])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 1.5, colors.HexColor(GREEN)),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    st += [t, NextPageTemplate("body"), PageBreak()]

    # ---------------- PART A
    st.append(PartBanner("PART A:  FOR THE OWNER", "Plain language. No technical knowledge needed.", GREEN))
    st.append(Spacer(1, 12))
    block = [SectionHeader(1, "What happened", GREEN, "The attack in 5 stages. Coloured stages happened. "
                                                       "Numbers are the steps in the timeline."),
             Spacer(1, 10)]
    need = 60
    if map_png and map_png.exists():
        from PIL import Image as PILImage
        iw, ih = PILImage.open(map_png).size
        fit = FitImage(str(map_png), iw, ih, min_scale=0.9)
        block.append(fit)
        need += doc.width * ih / iw * fit.min_scale
    st += block + [Spacer(1, 12)]
    st.append(CondPageBreak(2.6 * inch))
    st.append(SectionHeader(2, "At a glance", GREEN))
    st.append(Spacer(1, 8))
    tw = (doc.width - 16) / 3
    k = a["kpis"]
    grid = Table([[_tile(x["title"], x["value"], x["color"], tw - 4) for x in k[i:i + 3]] for i in (0, 3)],
                 colWidths=[tw + 5] * 3)
    grid.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                              ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                              ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st += [grid, Spacer(1, 6)]
    st.append(_callout(P(f'<b>What you told us:</b> "{E(d["story"])}"', "body"), GREEN, GREEN_TINT))
    st.append(Spacer(1, 12))

    st.append(CondPageBreak(2.5 * inch))
    st.append(SectionHeader(3, "What to do now", GREEN, "Decisions only you can make, then your recovery checklist."))
    st.append(Spacer(1, 8))
    st.append(P("Decisions waiting for you", "h3"))
    if d["proposals"]:
        rows = []
        for p in d["proposals"]:
            waiting = p["status"] == "awaiting_owner_approval"
            pill = Table([[P("NEEDS YOUR OK" if waiting else E(p["status"].replace("_", " ").upper()),
                               "kpi_g" if waiting else "kpi_k")]], colWidths=[1.18 * inch])
            pill.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#000000" if waiting else GREEN)),
                                      ("ROUNDEDCORNERS", [6, 6, 6, 6]), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                      ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            rows.append([pill, P(f'<b>{E(p["headline"])}.</b> {E(p["plain_reason"])}', "body")])
        st.append(_table(rows, [1.32 * inch, doc.width - 1.32 * inch], header=False, zebra=True))
        st.append(P("Nothing has been changed on any computer. Each step happens only after you approve it.", "small"))
    else:
        st.append(P("No containment step is waiting for you.", "body"))
    st.append(Spacer(1, 8))
    st.append(P("Your recovery checklist", "h3"))
    if a["checklist"]:
        rows = []
        for i, item in enumerate(a["checklist"], 1):
            rows.append([NumberBadge(i), P(f'<b>{E(item["title"])}.</b> {E(item["text"])}', "body")])
        st.append(_table(rows, [0.5 * inch, doc.width - 0.5 * inch], header=False, zebra=False))
    else:
        st.append(P("No recovery steps are needed based on the evidence collected.", "body"))
    st.append(Spacer(1, 14))


    st.append(CondPageBreak(2.2 * inch))
    st.append(SectionHeader(4, "Step-by-step timeline", GREEN, "Times are UTC, taken from the computers' own logs."))
    st.append(Spacer(1, 8))
    if d["findings"]:
        rows = [[P("#", "th"), P("When", "th"), P("Computer", "th"), P("What happened", "th")]]
        extra = []
        for i, f in enumerate(d["findings"], 1):
            when = f'{f["when"]["utc"]} UTC' + (f'<br/><font size="7" color="{MUTED}">{E(f["when"]["local"])}</font>'
                                                if f["when"]["local"] else "")
            rows.append([P(f'<b>{f["n"]}</b>', "kpi_v"), P(when, "cell"), P(E(cap(f["host_label"])), "cell"),
                         P(f'<font color="{f["color"]}"><b>{E(f["phase_label"])}</b></font><br/>{E(f["plain"])}',
                           "cell")])
            extra += [("BACKGROUND", (0, i), (0, i), colors.HexColor(f["color"])), ("ALIGN", (0, i), (0, i), "CENTER")]
        st.append(_table(rows, [0.36 * inch, 1.15 * inch, 1.3 * inch, doc.width - 2.81 * inch], extra=extra))
    else:
        st.append(P("No malicious activity was confirmed.", "body"))
    st.append(Spacer(1, 14))

    sec5 = [SectionHeader(5, "Computers checked", GREEN), Spacer(1, 8)]
    rows = [[P("Computer", "th"), P("Type", "th"), P("Result", "th"), P("What happened there", "th")]]
    extra = []
    for i, hst in enumerate(sorted(d["hosts"], key=lambda x: (x["status"] != "compromised", x["label"])), 1):
        col, word, tcol = STATUS[hst["status"]]
        rows.append([P(f'<b>{E(cap(hst["label"]))}</b><br/><font size="7" color="{MUTED}">{E(hst["name"])}</font>', "cell"),
                     P(E(cap(hst["role"])), "cell"), P(f'<font color="{tcol}"><b>{word.title()}</b></font>', "kpi_t"),
                     P(E(", ".join(hst["phases"]) or "Nothing found"), "cell")])
        extra.append(("BACKGROUND", (2, i), (2, i), colors.HexColor(col)))
    sec5.append(_table(rows, [1.9 * inch, 1.1 * inch, 1.25 * inch, doc.width - 4.25 * inch], extra=extra))
    st.append(KeepTogether(sec5))

    # ---------------- PART B
    st += [PageBreak(), PartBanner("PART B:  TECHNICAL APPENDIX",
                                   "For the IT provider, insurer and law enforcement. Evidence IDs refer to the sealed "
                                   "evidence database.", NAVY), Spacer(1, 12)]
    st.append(SectionHeader(6, "Technical findings", NAVY, "Mapped to MITRE ATT&CK. Every finding cites evidence IDs."))
    st.append(Spacer(1, 8))
    rows = [[P(x, "th") for x in ("ID", "Time (UTC)", "Host", "Tactic / Technique", "Finding", "Evidence")]]
    extra = []
    for i, f in enumerate(d["findings"], 1):
        notes = "".join(f'<br/><font color="#E8590C"><i>Analyst check: {E(w)}</i></font>' for w in f["warnings"])
        rows.append([P(f'<b>{E(f["id"])}</b>', "tcell"), P(E(f["time"].replace("T", " ")), "tcell"),
                     P(E(f["host"]), "tcell"),
                     P(f'<font color="{f["color"]}"><b>{E(f["tactic"])}</b></font><br/>{E(f["technique"])}', "tcell"),
                     P(E(f["title"]) + notes, "tcell"), P(E(", ".join(f["evidence_ids"])), "mono")])
        extra.append(("LINEBEFORE", (0, i), (0, i), 3, colors.HexColor(f["color"])))
    st.append(_table(rows, [0.45 * inch, 0.95 * inch, 0.8 * inch, 1.25 * inch, 2.25 * inch, doc.width - 5.7 * inch],
                     extra=extra))
    st.append(Spacer(1, 14))

    st.append(CondPageBreak(1.5 * inch))
    st.append(SectionHeader(7, "Indicators of compromise", NAVY, "Values copied exactly from the evidence and verified "
                                                                 "against it."))
    st.append(Spacer(1, 8))
    if d["iocs"]:
        rows = [[P(x, "th") for x in ("ID", "Type", "Value", "Evidence", "Note")]]
        for i in d["iocs"]:
            rows.append([P(E(i["id"]), "tcell"), P(E(i["type"]), "tcellb"), P(E(i["value"]), "mono"),
                         P(E(", ".join(i["evidence_ids"])), "mono"), P(E(i.get("note", "")), "tcell")])
        st.append(_table(rows, [0.45 * inch, 0.65 * inch, 2.9 * inch, 1.1 * inch, doc.width - 5.1 * inch]))
    else:
        st.append(P("None recorded.", "body"))
    st.append(Spacer(1, 14))

    st.append(CondPageBreak(1.5 * inch))
    st.append(SectionHeader(8, "Containment decisions", NAVY, "Proposed by the investigator. Executed only with owner "
                                                              "approval."))
    st.append(Spacer(1, 8))
    if d["proposals"]:
        rows = [[P(x, "th") for x in ("ID", "Action", "Target", "Status", "Technical reason")]]
        for p in d["proposals"]:
            rows.append([P(E(p["id"]), "tcell"), P(E(p["action"]), "tcellb"), P(E(p["target"]), "tcell"),
                         P(E(p["status"].replace("_", " ")), "tcell"), P(E(p["reason"]), "tcell")])
        st.append(_table(rows, [0.45 * inch, 0.95 * inch, 1.2 * inch, 1.2 * inch, doc.width - 3.8 * inch]))
    else:
        st.append(P("None proposed.", "body"))
    st.append(Spacer(1, 14))

    st.append(CondPageBreak(2 * inch))
    st.append(SectionHeader(9, "Evidence integrity & chain of custody", NAVY))
    st.append(Spacer(1, 8))
    ok = d["journal_ok"]
    st.append(_callout(P(
        f'<b>Case journal hash chain: {"VERIFIED" if ok else "FAILED"}.</b> Every action of the investigation is '
        "recorded in an append-only journal where each entry commits to the previous one (SHA-256). Collected "
        "evidence is stored read-only in the vault and fingerprinted at collection time. The sealed evidence package "
        "delivered with this report contains the vault, the case state, the journal, this report and a SHA256SUMS "
        "manifest. Its own fingerprint is recorded in the case journal.", "body"),
        GREEN if ok else "#B00020", GREEN_TINT if ok else "#FDECEC"))
    st.append(Spacer(1, 8))
    rows = [[P(x, "th") for x in ("Artifact", "Host", "Source", "Events", "Detections", "SHA-256", "Collected (UTC)")]]
    for art in d["artifacts"]:
        rows.append([P(E(art["id"]), "tcell"), P(E(art["host"]), "tcell"), P(E(art.get("label") or art["package"]), "tcell"),
                     P(f'{art.get("events", 0):,}', "tcell"), P(f'{art.get("detections", 0):,}', "tcell"),
                     P(E(art["sha256"]), "mono"), P(E(art["collected_at"].replace("T", " ")[:19]), "tcell")])
    st.append(_table(rows, [0.6 * inch, 0.8 * inch, 0.6 * inch, 0.62 * inch, 0.78 * inch, 2.5 * inch,
                            doc.width - 5.9 * inch]))
    st.append(Spacer(1, 14))

    st.append(CondPageBreak(2.5 * inch))
    st.append(SectionHeader(10, "Methodology, tools & limitations", NAVY))
    st.append(Spacer(1, 8))
    mode = ("Recorded-evidence replay (dataset mode)" if d["mode"] == "dataset"
            else "Live collection from the business's computers through Velociraptor")
    stats = d["stats"]
    method = [
        f"<b>Scope.</b> {len(d['hosts'])} authorised machines: "
        + E(", ".join(f'{h["name"]} ({h["label"]})' for h in d["hosts"])) + f". Collection: {E(mode)}.",
        f"<b>Process.</b> Collect &rarr; seal (read-only vault, SHA-256) &rarr; detect "
        f"({stats.get('events', 0):,} events checked, {stats.get('detections', 0):,} Sigma rule hits) &rarr; "
        "AI-led investigation in which every claim must cite evidence IDs that exist in the sealed database, and "
        "every indicator must appear literally in the cited evidence &rarr; deterministic report.",
        "<b>Toolchain.</b> " + E(", ".join(d["tools"]) or "see case journal") + ", and a local AI model on this device.",
        "<b>Privacy.</b> All analysis ran on this device. No evidence was sent to a cloud service.",
        "<b>Limitations.</b> Only the evidence sources listed in section 9 were examined. Absence of evidence is "
        "not evidence of absence. Times come from the computers' own clocks (UTC). Containment steps are proposals "
        "and were not executed unless marked approved.",
    ]
    for m in method:
        st.append(P(m, "body"))
        st.append(Spacer(1, 4))
    st.append(Spacer(1, 10))
    st.append(_callout(P(
        f'<b>Prepared by Pocket Responder</b>, autonomous digital forensics investigator  ·  Case {E(d["case_id"])}  ·  '
        f'generated {E(d["generated_at"].replace("T", " ")[:19])} UTC. This report states only what the sealed '
        "evidence shows.", "small"), NAVY, LIGHT))
    lockup = ASSETS / "dell_ai_factory_nvidia.png"
    if lockup.exists():
        lw = 3.0 * inch
        img = Image(str(lockup), lw, lw * 564 / 1400)
        img.hAlign = "CENTER"
        rule = Table([[""]], colWidths=[doc.width], rowHeights=[2])
        rule.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 2, colors.HexColor(GREEN))]))
        st.append(KeepTogether([Spacer(1, 22), rule, Spacer(1, 14), img, Spacer(1, 8),
                                P(f"Investigated entirely on {E(_device())}. No evidence left the building.",
                                  "center_small"),
                                P("Built for the Dell Pro Precision Ambassador Hackathon.", "center_small")]))
    doc.build(st, canvasmaker=_num_canvas(d))


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    rep = Path(sys.argv[2])
    global F
    F = _fonts()
    _styles()
    map_png = rep / "story_map.png"
    story_map(data, map_png)
    pdf = rep / f'{data["case_id"]}_incident_report.pdf'
    build_pdf(data, map_png, pdf)
    print(json.dumps({"pdf": str(pdf), "story_map": str(map_png)}))


if __name__ == "__main__":
    main()
