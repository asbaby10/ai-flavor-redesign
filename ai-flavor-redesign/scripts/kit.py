"""波波英语 v2 设计工具箱：贴纸风（粗描边 + 硬阴影）SVG 生成器。

所有文字都是原生 <text>，所有图形都是独立形状/矢量组，
不使用 <image> / <pattern> / <filter> / <clipPath>，保证导入 Ardot 后可逐层编辑。
"""
from pathlib import Path
from PIL import ImageFont

FONT_DIR = Path("C:/Windows/Fonts")
_FILES = {
    ("disp", 400): "FredokaOne-Regular.ttf",
    ("disp", 700): "FredokaOne-Regular.ttf",
    ("body", 400): "Comfortaa-Regular.ttf",
    ("body", 700): "Comfortaa-Bold.ttf",
    ("cn", 400): "HarmonyOS_Sans_SC_Regular.ttf",
    ("cn", 700): "HarmonyOS_Sans_SC_Bold.ttf",
}
STACK = {
    "disp": "'Fredoka One','HarmonyOS Sans SC',sans-serif",
    "body": "'Comfortaa','HarmonyOS Sans SC',sans-serif",
}

# ---------- 色板 ----------
INK = "#1B1B3A"
INK2 = "#5B5E8C"
INK3 = "#9A9EC2"
BLUE = "#4C5BF0"
BLUE_D = "#2B32B5"
BLUE_DD = "#1F2260"
BLUE_L = "#E7E9FF"
BLUE_LL = "#F2F4FF"
SUN = "#FFB627"
SUN_D = "#E8912A"
SUN_L = "#FFF1D2"
MINT = "#12C08B"
MINT_D = "#0B9C70"
MINT_L = "#DCF7EE"
CORAL = "#FF5468"
CORAL_D = "#D93A4E"
CORAL_L = "#FFE3E6"
WHITE = "#FFFFFF"
PAPER = "#FFFFFF"
LINE = "#D5D9F7"
SHADE = "#C4C9F2"
RED = "#F0414A"

_fcache = {}


def _font(kind, weight, size):
    key = (kind, weight, int(round(size)))
    if key not in _fcache:
        _fcache[key] = ImageFont.truetype(str(FONT_DIR / _FILES[(kind, weight)]), key[2])
    return _fcache[key]


def _is_cn(ch):
    o = ord(ch)
    return 0x2E80 <= o <= 0x9FFF or 0xFF00 <= o <= 0xFFEF or 0x3000 <= o <= 0x303F


def _run_w(run, size, kind, weight, cn):
    return _font("cn" if cn else kind, weight, size).getlength(run)


def measure(s, size, kind="body", weight=400):
    total, run, run_cn = 0.0, "", None
    for ch in s:
        cn = _is_cn(ch)
        if run_cn is None or cn == run_cn:
            run += ch
            run_cn = cn
        else:
            total += _run_w(run, size, kind, weight, run_cn)
            run, run_cn = ch, cn
    if run:
        total += _run_w(run, size, kind, weight, run_cn)
    return total * 1.04


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ---------- 文字 ----------
def T(x, y, s, size, kind="body", weight=400, fill=INK, anchor="start", max_w=None, op=None):
    if max_w:
        w = measure(s, size, kind, weight)
        if w > max_w:
            size = size * max_w / w
    a = f'<text x="{n(x)}" y="{n(y)}" font-family="{STACK[kind]}" font-size="{n(size)}" font-weight="{weight}" fill="{fill}"'
    if anchor != "start":
        a += f' text-anchor="{anchor}"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + f">{esc(s)}</text>"


def TL(x, y, lines, size, kind="body", weight=400, fill=INK, anchor="start", lh=1.45, max_w=None):
    out = []
    for i, line in enumerate(lines):
        out.append(T(x, y + i * size * lh, line, size, kind, weight, fill, anchor, max_w))
    return "".join(out)


def T_parts(x, y, parts, size, kind="body", weight=400, anchor="start"):
    """parts: [(text, fill, highlight_fill or None)]，返回 (底色矩形, 文本)。"""
    widths = [measure(p[0], size, kind, weight) for p in parts]
    total = sum(widths)
    x0 = x - total / 2 if anchor == "middle" else (x - total if anchor == "end" else x)
    rects, tspans, cur = [], [], x0
    for (text, fill, hl), w in zip(parts, widths):
        if hl:
            rects.append(R(cur - 6, y - size * 0.92, w + 12, size * 1.22, 10, fill=hl))
        tspans.append(f'<tspan fill="{fill}">{esc(text)}</tspan>')
        cur += w
    a = (f'<text x="{n(x)}" y="{n(y)}" font-family="{STACK[kind]}" font-size="{n(size)}" '
         f'font-weight="{weight}" fill="{INK}"')
    if anchor != "start":
        a += f' text-anchor="{anchor}"'
    return "".join(rects), a + ">" + "".join(tspans) + "</text>"


# ---------- 基础形状 ----------
def R(x, y, w, h, r=0, fill="none", stroke=None, sw=0, op=None, dash=None):
    a = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"'
    if r:
        a += f' rx="{n(r)}"'
    a += f' fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + "/>"


def C(cx, cy, r, fill="none", stroke=None, sw=0, op=None):
    a = f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + "/>"


def E(cx, cy, rx, ry, fill="none", stroke=None, sw=0, op=None):
    a = f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + "/>"


def P(d, fill="none", stroke=None, sw=0, cap="round", join="round", op=None, dash=None):
    a = f'<path d="{d}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(sw)}" stroke-linecap="{cap}" stroke-linejoin="{join}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + "/>"


def L(x1, y1, x2, y2, stroke=INK, sw=4, cap="round", dash=None):
    return P(f"M{n(x1)},{n(y1)} L{n(x2)},{n(y2)}", stroke=stroke, sw=sw, cap=cap, dash=dash)


def G(label, body):
    return f'<g aria-label="{esc(label)}">{body}</g>'


def chunk(x, y, w, h, r, fill, dy=8, sw=4, stroke=INK, shade=INK):
    """贴纸块：硬阴影 + 粗描边。"""
    return R(x, y + dy, w, h, r, fill=shade) + R(x, y, w, h, r, fill=fill, stroke=stroke, sw=sw)


def panel(x, y, w, h, r=28, fill=WHITE, sw=3, stroke=LINE, dy=6, shade=SHADE):
    return R(x, y + dy, w, h, r, fill=shade) + R(x, y, w, h, r, fill=fill, stroke=stroke, sw=sw)


def pill(x, y, w, h, fill, dy=4, sw=3, stroke=INK, shade=INK):
    return chunk(x, y, w, h, h / 2, fill, dy=dy, sw=sw, stroke=stroke, shade=shade)


def chip(x, y, s, size=20, fill=BLUE_L, fg=INK, icon=None, pad=18, h=None, kind="body", weight=700, dy=4):
    """胶囊标签，返回 (svg, 宽度)。"""
    h = h or size * 1.9
    iw = size * 1.2 if icon else 0
    w = measure(s, size, kind, weight) + pad * 2 + iw
    body = pill(x, y, w, h, fill, dy=dy)
    tx = x + pad + iw
    if icon:
        body += icon(x + pad + size * 0.5, y + h / 2, size * 0.6, fg)
    body += T(tx, y + h / 2 + size * 0.36, s, size, kind, weight, fg)
    return body, w


def btn(x, y, w, h, s, fill=BLUE, fg=WHITE, size=26, dy=8, icon=None, kind="body", weight=700, r=None):
    r = r or h / 2
    body = chunk(x, y, w, h, r, fill, dy=dy)
    tw = measure(s, size, kind, weight)
    iw = size * 1.1 if icon else 0
    tx = x + (w - tw - iw) / 2
    if icon:
        body += icon(tx + size * 0.45, y + h / 2, size * 0.55, fg)
        tx += iw
    body += T(tx, y + h / 2 + size * 0.36, s, size, kind, weight, fg)
    return body


def sticker(x, y, s, size=22, fill=SUN, fg=INK, rot=-6, pad=20, h=None):
    """手贴感徽章：轻微旋转。"""
    h = h or size * 2.0
    w = measure(s, size, "body", 700) + pad * 2
    body = chunk(0, 0, w, h, 14, fill, dy=6)
    body += T(w / 2, h / 2 + size * 0.36, s, size, "body", 700, fg, anchor="middle")
    return f'<g transform="translate({n(x)},{n(y)}) rotate({rot})">{body}</g>', w


def dots(x, y, w, h, step=26, r=3, fill=WHITE, op=0.14):
    out = []
    row = 0
    yy = y
    while yy <= y + h:
        xx = x + (step / 2 if row % 2 else 0)
        while xx <= x + w:
            out.append(C(xx, yy, r, fill=fill, op=op))
            xx += step
        yy += step
        row += 1
    return "".join(out)


# ---------- 图标 ----------
def star(cx, cy, r, fill=SUN, stroke=INK, sw=3):
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.46
        pts.append(f"{n(cx + rr * __import__('math').cos(__import__('math').radians(ang)))},"
                   f"{n(cy + rr * __import__('math').sin(__import__('math').radians(ang)))}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{n(sw)}" stroke-linejoin="round"/>'


def heart(cx, cy, r, fill=CORAL, stroke=INK, sw=3):
    k = r / 20
    d = (f"M{n(cx)},{n(cy - 8 * k)} A{n(10 * k)},{n(10 * k)} 0 0 1 {n(cx + 20 * k)},{n(cy - 8 * k)} "
         f"L{n(cx)},{n(cy + 18 * k)} L{n(cx - 20 * k)},{n(cy - 8 * k)} "
         f"A{n(10 * k)},{n(10 * k)} 0 0 1 {n(cx)},{n(cy - 8 * k)} Z")
    return P(d, fill=fill, stroke=stroke, sw=sw)


def flame(cx, cy, r, fill=CORAL, inner=SUN):
    k = r / 20
    sw_ = 2.4 if r <= 14 else 3
    d = (f"M{n(cx)},{n(cy - 20 * k)} C{n(cx + 12 * k)},{n(cy - 6 * k)} {n(cx + 15 * k)},{n(cy + 2 * k)} "
         f"{n(cx + 15 * k)},{n(cy + 8 * k)} A{n(15 * k)},{n(15 * k)} 0 0 1 {n(cx - 15 * k)},{n(cy + 8 * k)} "
         f"C{n(cx - 15 * k)},{n(cy + 2 * k)} {n(cx - 10 * k)},{n(cy - 6 * k)} {n(cx)},{n(cy - 20 * k)} Z")
    d2 = (f"M{n(cx)},{n(cy - 2 * k)} C{n(cx + 6 * k)},{n(cy + 4 * k)} {n(cx + 7 * k)},{n(cy + 8 * k)} "
          f"{n(cx + 7 * k)},{n(cy + 11 * k)} A{n(7 * k)},{n(7 * k)} 0 0 1 {n(cx - 7 * k)},{n(cy + 11 * k)} "
          f"C{n(cx - 7 * k)},{n(cy + 6 * k)} {n(cx - 4 * k)},{n(cy + 2 * k)} {n(cx)},{n(cy - 2 * k)} Z")
    return P(d, fill=fill, stroke=INK, sw=sw_) + P(d2, fill=inner)


def star_sun(cx, cy, r, fg=None):
    return star(cx, cy, r * 1.15, SUN, INK, 2.6)


def flame_c(cx, cy, r, fg=None):
    return flame(cx, cy, r * 1.1)


def speaker(cx, cy, r, fill=INK):
    k = r / 20
    d = (f"M{n(cx - 16 * k)},{n(cy - 7 * k)} L{n(cx - 8 * k)},{n(cy - 7 * k)} L{n(cx + 2 * k)},{n(cy - 16 * k)} "
         f"L{n(cx + 2 * k)},{n(cy + 16 * k)} L{n(cx - 8 * k)},{n(cy + 7 * k)} L{n(cx - 16 * k)},{n(cy + 7 * k)} Z")
    arc1 = P(f"M{n(cx + 7 * k)},{n(cy - 8 * k)} Q{n(cx + 14 * k)},{n(cy)} {n(cx + 7 * k)},{n(cy + 8 * k)}", stroke=fill, sw=3.2)
    arc2 = P(f"M{n(cx + 12 * k)},{n(cy - 14 * k)} Q{n(cx + 24 * k)},{n(cy)} {n(cx + 12 * k)},{n(cy + 14 * k)}", stroke=fill, sw=3.2)
    return P(d, fill=fill, stroke=fill, sw=2) + arc1 + arc2


def mic(cx, cy, r, fill=WHITE, fg=INK):
    k = r / 20
    body = R(cx - 7 * k, cy - 16 * k, 14 * k, 22 * k, 7 * k, fill=fill, stroke=fg, sw=3)
    arc = P(f"M{n(cx - 13 * k)},{n(cy - 2 * k)} A{n(13 * k)},{n(13 * k)} 0 0 0 {n(cx + 13 * k)},{n(cy - 2 * k)}", stroke=fg, sw=3.4)
    stem = L(cx, cy + 11 * k, cx, cy + 18 * k, fg, 3.4)
    base = L(cx - 8 * k, cy + 18 * k, cx + 8 * k, cy + 18 * k, fg, 3.4)
    return body + arc + stem + base


def check(cx, cy, r, fill=WHITE, fg=MINT_D, sw=5):
    k = r / 20
    return P(f"M{n(cx - 11 * k)},{n(cy + 1 * k)} L{n(cx - 3 * k)},{n(cy + 9 * k)} L{n(cx + 12 * k)},{n(cy - 9 * k)}",
             stroke=fg, sw=sw, cap="round")


def cross(cx, cy, r, fg=WHITE, sw=5):
    k = r / 20
    return (L(cx - 9 * k, cy - 9 * k, cx + 9 * k, cy + 9 * k, fg, sw) +
            L(cx + 9 * k, cy - 9 * k, cx - 9 * k, cy + 9 * k, fg, sw))


def lock(cx, cy, r, fill=INK3):
    k = r / 20
    return (P(f"M{n(cx - 8 * k)},{n(cy - 2 * k)} A{n(8 * k)},{n(8 * k)} 0 0 1 {n(cx + 8 * k)},{n(cy - 2 * k)}",
              stroke=fill, sw=3.4) +
            R(cx - 12 * k, cy - 2 * k, 24 * k, 18 * k, 5 * k, fill=fill))


def bulb(cx, cy, r, fill=SUN):
    k = r / 20
    return (C(cx, cy - 4 * k, 11 * k, fill=fill, stroke=INK, sw=3) +
            R(cx - 6 * k, cy + 6 * k, 12 * k, 7 * k, 3 * k, fill=INK))


def arrow(cx, cy, r, fg=INK, sw=4.5):
    k = r / 20
    return (L(cx - 12 * k, cy, cx + 12 * k, cy, fg, sw) +
            P(f"M{n(cx + 3 * k)},{n(cy - 9 * k)} L{n(cx + 12 * k)},{n(cy)} L{n(cx + 3 * k)},{n(cy + 9 * k)}", stroke=fg, sw=sw))


def icon_home(cx, cy, r, fg=WHITE):
    k = r / 20
    return (P(f"M{n(cx - 14 * k)},{n(cy - 1 * k)} L{n(cx)},{n(cy - 14 * k)} L{n(cx + 14 * k)},{n(cy - 1 * k)}",
              stroke=fg, sw=3.6) +
            P(f"M{n(cx - 10 * k)},{n(cy - 3 * k)} L{n(cx - 10 * k)},{n(cy + 12 * k)} L{n(cx + 10 * k)},{n(cy + 12 * k)} "
              f"L{n(cx + 10 * k)},{n(cy - 3 * k)}", stroke=fg, sw=3.6))


def icon_map(cx, cy, r, fg=WHITE):
    k = r / 20
    return (P(f"M{n(cx - 13 * k)},{n(cy - 10 * k)} L{n(cx - 4 * k)},{n(cy - 13 * k)} L{n(cx + 4 * k)},{n(cy - 10 * k)} "
              f"L{n(cx + 13 * k)},{n(cy - 13 * k)} L{n(cx + 13 * k)},{n(cy + 10 * k)} L{n(cx + 4 * k)},{n(cy + 13 * k)} "
              f"L{n(cx - 4 * k)},{n(cy + 10 * k)} L{n(cx - 13 * k)},{n(cy + 13 * k)} Z", stroke=fg, sw=3.4) +
            L(cx - 4 * k, cy - 13 * k, cx - 4 * k, cy + 10 * k, fg, 3) +
            L(cx + 4 * k, cy - 10 * k, cx + 4 * k, cy + 13 * k, fg, 3))


def icon_cards(cx, cy, r, fg=WHITE):
    k = r / 20
    return (R(cx - 13 * k, cy - 11 * k, 17 * k, 22 * k, 4 * k, stroke=fg, sw=3.4) +
            R(cx - 3 * k, cy - 7 * k, 17 * k, 22 * k, 4 * k, fill=fg, stroke=fg, sw=3.4))


def icon_chart(cx, cy, r, fg=WHITE):
    k = r / 20
    return (L(cx - 14 * k, cy + 12 * k, cx + 14 * k, cy + 12 * k, fg, 3.4) +
            R(cx - 11 * k, cy - 2 * k, 6 * k, 14 * k, 2 * k, fill=fg) +
            R(cx - 2 * k, cy - 9 * k, 6 * k, 21 * k, 2 * k, fill=fg) +
            R(cx + 7 * k, cy - 14 * k, 6 * k, 26 * k, 2 * k, fill=fg))


def icon_person(cx, cy, r, fg=WHITE):
    k = r / 20
    return (C(cx, cy - 7 * k, 6 * k, stroke=fg, sw=3.4) +
            P(f"M{n(cx - 12 * k)},{n(cy + 13 * k)} A{n(12 * k)},{n(11 * k)} 0 0 1 {n(cx + 12 * k)},{n(cy + 13 * k)}",
              stroke=fg, sw=3.4))


def icon_flag(cx, cy, r, fg=INK):
    k = r / 20
    return (L(cx - 8 * k, cy - 14 * k, cx - 8 * k, cy + 16 * k, fg, 3.6) +
            P(f"M{n(cx - 8 * k)},{n(cy - 13 * k)} L{n(cx + 12 * k)},{n(cy - 7 * k)} L{n(cx - 8 * k)},{n(cy - 1 * k)} Z",
              fill=CORAL, stroke=INK, sw=3))


# ---------- 吉祥物 波波 ----------
def mascot(cx, cy, s=1.0, pose="idle", head=BLUE, face=WHITE, ear=BLUE_D):
    """机器人吉祥物。pose: idle / listen / cheer / think"""
    g = [f'<g transform="translate({n(cx)},{n(cy)}) scale({n(s)})">']
    if pose == "cheer":
        g.append(P(f"M-88,40 L-140,-8", stroke=INK, sw=16, cap="round"))
        g.append(P(f"M88,40 L140,-8", stroke=INK, sw=16, cap="round"))
        g.append(C(-144, -14, 15, fill=SUN, stroke=INK, sw=4))
        g.append(C(144, -14, 15, fill=SUN, stroke=INK, sw=4))
    g.append(P("M0,-90 L0,-116", stroke=INK, sw=6))
    g.append(star(0, -128, 17, SUN, INK, 4))
    g.append(R(-120, -30, 28, 60, 12, fill=ear, stroke=INK, sw=5))
    g.append(R(92, -30, 28, 60, 12, fill=ear, stroke=INK, sw=5))
    g.append(R(-96, -90, 192, 174, 58, fill=head, stroke=INK, sw=6))
    g.append(R(-72, -58, 144, 114, 42, fill=face, stroke=INK, sw=5))
    g.append(C(-46, 14, 10, fill=CORAL, op=0.85))
    g.append(C(46, 14, 10, fill=CORAL, op=0.85))
    if pose == "cheer":
        g.append(P("M-44,-8 Q-30,-28 -16,-8", stroke=INK, sw=6))
        g.append(P("M16,-8 Q30,-28 44,-8", stroke=INK, sw=6))
        g.append(P("M-26,12 Q0,50 26,12 Z", fill=INK, stroke=INK, sw=4))
    elif pose == "listen":
        g.append(E(-28, -14, 11, 15, fill=INK))
        g.append(E(28, -14, 11, 15, fill=INK))
        g.append(C(-24, -20, 4, fill=WHITE))
        g.append(C(32, -20, 4, fill=WHITE))
        g.append(E(0, 26, 9, 11, fill=INK))
        g.append(P("M118,-34 Q140,0 118,34", stroke=CORAL, sw=7))
        g.append(P("M140,-58 Q176,0 140,58", stroke=CORAL, sw=7, op=0.55))
    elif pose == "think":
        g.append(E(-24, -20, 11, 15, fill=INK))
        g.append(E(32, -20, 11, 15, fill=INK))
        g.append(L(-18, 28, 18, 28, INK, 6))
    else:
        g.append(E(-28, -14, 11, 15, fill=INK))
        g.append(E(28, -14, 11, 15, fill=INK))
        g.append(C(-24, -20, 4, fill=WHITE))
        g.append(C(32, -20, 4, fill=WHITE))
        g.append(P("M-22,18 Q0,40 22,18", stroke=INK, sw=6))
    g.append("</g>")
    return "".join(g)


def kid_avatar(cx, cy, r=28):
    return (C(cx, cy, r, fill=SUN_L, stroke=INK, sw=4) +
            P(f"M{n(cx - r * 0.62)},{n(cy - r * 0.2)} Q{n(cx)},{n(cy - r * 1.05)} {n(cx + r * 0.62)},{n(cy - r * 0.2)}",
              fill=INK) +
            C(cx - r * 0.26, cy + r * 0.12, r * 0.09, fill=INK) +
            C(cx + r * 0.26, cy + r * 0.12, r * 0.09, fill=INK) +
            P(f"M{n(cx - r * 0.24)},{n(cy + r * 0.42)} Q{n(cx)},{n(cy + r * 0.62)} {n(cx + r * 0.24)},{n(cy + r * 0.42)}",
              stroke=INK, sw=3))


# ---------- 插画 ----------
def apple(cx, cy, s=1.0, body=RED):
    g = [f'<g transform="translate({n(cx)},{n(cy)}) scale({n(s)})">']
    g.append(E(0, 104, 74, 13, fill=INK, op=0.14))
    g.append(P("M0,-48 C-18,-80 -94,-78 -94,-10 C-94,46 -52,94 -12,94 C-4,94 0,88 0,88 "
               "C0,88 4,94 12,94 C52,94 94,46 94,-10 C94,-78 18,-80 0,-48 Z",
               fill=body, stroke=INK, sw=6))
    g.append(P("M-64,-26 C-72,-6 -66,20 -58,32", stroke=WHITE, sw=9, op=0.75))
    g.append(P("M2,-50 C4,-68 12,-82 22,-90", stroke=INK, sw=7))
    g.append(P("M8,-70 C30,-98 68,-92 72,-66 C48,-50 22,-54 8,-70 Z", fill=MINT, stroke=INK, sw=5))
    g.append("</g>")
    return "".join(g)


def cafe_scene(x, y, w, h):
    """咖啡馆门面：遮阳棚 + 招牌 + 橱窗 + 门 + 盆栽，全部按比例内缩。"""
    u = w / 372.0
    bx, by, bw, bh = x + 16 * u, y + 16 * u, w - 32 * u, h - 32 * u
    g = [R(x, y, w, h, 28 * u, fill=SUN_L)]
    g.append(R(bx, by, bw, bh, 18 * u, fill="#FFF8E8"))
    gy = by + bh * 0.84
    g.append(R(bx, gy, bw, by + bh - gy, 0, fill="#EFD6AE"))
    g.append(L(bx, gy, bx + bw, gy, INK, 4))
    g.append(R(bx, by, bw, bh, 18 * u, fill="none", stroke=INK, sw=4))
    ah = bh * 0.2
    sw_ = bw / 6
    for i in range(6):
        g.append(R(bx + i * sw_, by, sw_, ah, 8 * u, fill=CORAL if i % 2 == 0 else WHITE, stroke=INK, sw=4))
    sy, sh, swd = by + ah + bh * 0.05, bh * 0.18, bw * 0.46
    g.append(R(bx + (bw - swd) / 2, sy, swd, sh, 10 * u, fill=WHITE, stroke=INK, sw=4))
    g.append(T(bx + bw / 2, sy + sh * 0.74, "Sunny Café", sh * 0.55, "disp", 400, INK, anchor="middle"))
    wy = sy + sh + bh * 0.05
    wh = gy - wy - bh * 0.03
    wx, ww = bx + bw * 0.06, bw * 0.52
    g.append(R(wx, wy, ww, wh, 10 * u, fill=BLUE_L, stroke=INK, sw=4))
    g.append(L(wx + ww / 2, wy, wx + ww / 2, wy + wh, INK, 3))
    g.append(L(wx, wy + wh / 2, wx + ww, wy + wh / 2, INK, 3))
    g.append(C(wx + ww * 0.26, wy + wh * 0.28, min(ww, wh) * 0.12, fill=SUN, stroke=INK, sw=3))
    dx, dw = bx + bw * 0.64, bw * 0.3
    dh = gy - wy
    g.append(R(dx, wy, dw, dh, 10 * u, fill=BLUE, stroke=INK, sw=4))
    g.append(R(dx + dw * 0.2, wy + dh * 0.12, dw * 0.6, dh * 0.3, 6 * u, fill=BLUE_L, stroke=INK, sw=3))
    g.append(C(dx + dw * 0.82, wy + dh * 0.62, 4.5 * u, fill=SUN, stroke=INK, sw=2.6))
    px, ph = bx + bw * 0.08, bh * 0.2
    g.append(P(f"M{n(px + ph * 0.25)},{n(gy - ph * 0.4)} q{n(-ph * 0.45)},{n(-ph * 0.5)} {n(-ph * 0.05)},{n(-ph * 0.9)} "
               f"q{n(ph * 0.35)},{n(ph * 0.25)} {n(ph * 0.05)},{n(ph * 0.9)}", fill=MINT, stroke=INK, sw=3.6))
    g.append(P(f"M{n(px + ph * 0.25)},{n(gy - ph * 0.4)} q{n(ph * 0.5)},{n(-ph * 0.42)} {n(ph * 0.3)},{n(-ph * 0.82)} "
               f"q{n(-ph * 0.4)},{n(ph * 0.2)} {n(-ph * 0.3)},{n(ph * 0.82)}", fill=MINT, stroke=INK, sw=3.6))
    g.append(R(px, gy - ph * 0.45, ph * 0.5, ph * 0.45, 6 * u, fill=CORAL, stroke=INK, sw=4))
    cx_, ch = bx + bw * 0.44, bh * 0.13
    g.append(R(cx_, gy - ch, ch * 1.1, ch, 6 * u, fill=WHITE, stroke=INK, sw=3.6))
    g.append(P(f"M{n(cx_ + ch * 1.1)},{n(gy - ch * 0.82)} q{n(ch * 0.4)},0 {n(ch * 0.4)},{n(ch * 0.35)} "
               f"q0,{n(ch * 0.35)} {n(-ch * 0.4)},{n(ch * 0.35)}", stroke=INK, sw=3.6))
    return "".join(g)


def fruit_scene(x, y, w, h):
    """果蔬摊：条纹棚顶 + 招牌 + 价签 + 两个木箱。"""
    u = w / 372.0
    bx, by, bw, bh = x + 16 * u, y + 16 * u, w - 32 * u, h - 32 * u
    g = [R(x, y, w, h, 28 * u, fill=MINT_L)]
    g.append(R(bx, by, bw, bh, 18 * u, fill="#F8FFFB", stroke=INK, sw=4))
    ah = bh * 0.24
    sw_ = bw / 6
    for i in range(6):
        g.append(R(bx + i * sw_, by, sw_, ah, 8 * u, fill=MINT if i % 2 == 0 else WHITE, stroke=INK, sw=4))
    g.append(L(bx + bw * 0.08, by + ah, bx + bw * 0.08, by + bh * 0.92, INK, 5))
    g.append(L(bx + bw * 0.92, by + ah, bx + bw * 0.92, by + bh * 0.92, INK, 5))
    sy, sh = by + ah + bh * 0.05, bh * 0.18
    g.append(R(bx + bw * 0.06, sy, bw * 0.5, sh, 10 * u, fill=WHITE, stroke=INK, sw=4))
    g.append(T(bx + bw * 0.31, sy + sh * 0.74, "Fruit Stand", sh * 0.55, "disp", 400, INK, anchor="middle"))
    g.append(R(bx + bw * 0.66, sy, bw * 0.24, sh, 10 * u, fill=SUN, stroke=INK, sw=4))
    g.append(T(bx + bw * 0.78, sy + sh * 0.76, "¥5", sh * 0.6, "disp", 400, INK, anchor="middle"))
    cy = by + bh * 0.6
    ch = bh * 0.22
    fr = bh * 0.075
    for i, cxx in enumerate((bx + bw * 0.1, bx + bw * 0.54)):
        g.append(R(cxx, cy, bw * 0.36, ch, 8 * u, fill="#E8A76B", stroke=INK, sw=4))
        g.append(R(cxx + bw * 0.02, cy + ch * 0.42, bw * 0.32, ch * 0.2, 4 * u, fill="#D98C4C"))
        for j, col in enumerate((RED, SUN, MINT)):
            g.append(C(cxx + bw * 0.07 + j * bw * 0.11, cy - fr * 0.55, fr, fill=col, stroke=INK, sw=3.4))
    return "".join(g)


# ---------- 组件 ----------
def waveform(x, y, w, h, n=26, fill=BLUE, seed=7, live=True):
    import random
    rnd = random.Random(seed)
    bw = w / (n * 1.6)
    gap = (w - bw * n) / (n - 1)
    out = []
    for i in range(n):
        hh = h * (0.28 + 0.72 * rnd.random())
        out.append(R(x + i * (bw + gap), y + (h - hh) / 2, bw, hh, bw / 2, fill=fill, stroke=INK, sw=2.4))
    if live:
        out.append(C(x + w + 14, y + h / 2, 7, fill=CORAL, stroke=INK, sw=3))
    return "".join(out)


def score_ring(cx, cy, r, pct, color=MINT, label="88"):
    import math
    out = [C(cx, cy, r, fill="none", stroke="#E3E6FC", sw=18)]
    a0, a1 = -90, -90 + 360 * pct / 100
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) > 180 else 0
    out.append(P(f"M{n(x0)},{n(y0)} A{n(r)},{n(r)} 0 {large} 1 {n(x1)},{n(y1)}",
                 stroke=color, sw=18))
    out.append(C(cx, cy, r + 9, fill="none", stroke=INK, sw=3.4))
    out.append(C(cx, cy, r - 9, fill="none", stroke=INK, sw=3.4))
    out.append(T(cx, cy + 6, label, r * 0.72, "disp", 400, INK, anchor="middle"))
    return "".join(out)


def progress(x, y, w, h, pct, fill=SUN, track=WHITE):
    out = [chunk(x, y, w, h, h / 2, track, dy=5, sw=4)]
    if pct > 0:
        out.append(R(x + 6, y + 6, max(h - 12, (w - 12) * pct), h - 12, (h - 12) / 2, fill=fill))
    return "".join(out)


def hearts(x, y, n_full, n_total=3, r=13, gap=34):
    out = []
    for i in range(n_total):
        out.append(heart(x + i * gap, y, r, CORAL if i < n_full else "#E3E6FC"))
    return "".join(out)


def day_bubbles(x, y, r=19, gap=46, done=6, today=6, labels="一二三四五六日"):
    out = []
    for i, ch in enumerate(labels):
        cx = x + i * gap
        if i < done:
            out.append(C(cx, y, r, fill=MINT, stroke=INK, sw=3.4))
            out.append(check(cx, y, r * 0.9, WHITE, WHITE, 4))
        elif i == today:
            out.append(C(cx, y, r, fill=SUN, stroke=INK, sw=3.4))
            out.append(T(cx, y + 7, ch, 18, "body", 700, INK, anchor="middle"))
        else:
            out.append(C(cx, y, r, fill=WHITE, stroke=INK, sw=3.4))
            out.append(T(cx, y + 7, ch, 18, "body", 700, INK3, anchor="middle"))
    return "".join(out)


def mini_bars(x, y, w, h, values, fill=BLUE, hi=SUN):
    n = len(values)
    bw = w / (n * 1.5)
    gap = (w - bw * n) / (n - 1)
    mx = max(values)
    out = []
    for i, v in enumerate(values):
        hh = h * v / mx
        out.append(R(x + i * (bw + gap), y + h - hh, bw, hh, bw / 2,
                     fill=hi if i == n - 1 else fill, stroke=INK, sw=2.6))
    return "".join(out)


def sidebar(active="首页", x=0, y=0, w=200, h=1008):
    items = [("首页", icon_home), ("课程", icon_map), ("口语", mic), ("单词", icon_cards),
             ("报告", icon_chart), ("家长", icon_person)]
    g = [R(x, y, w, h, 0, fill=BLUE_DD)]
    g.append(R(x + w - 4, y, 4, h, 0, fill=INK))
    g.append(mascot(x + w / 2, y + 96, 0.42, "idle", head=BLUE))
    g.append(T(x + w / 2, y + 178, "波波英语", 24, "body", 700, WHITE, anchor="middle"))
    for i, (label, ic) in enumerate(items):
        cy = y + 262 + i * 76
        if label == active:
            g.append(chunk(x + 16, cy - 28, w - 40, 56, 18, SUN, dy=6, sw=4))
            g.append(ic(x + 46, cy, 15, INK))
            g.append(T(x + 72, cy + 9, label, 24, "body", 700, INK))
        else:
            g.append(ic(x + 46, cy, 15, WHITE))
            g.append(T(x + 72, cy + 9, label, 24, "body", 400, "#C9CCF5"))
    return "".join(g)


def topbar(x, y, w, title, sub, right=""):
    return (T(x, y + 46, title, 50, "body", 700, INK) +
            T(x, y + 84, sub, 22, "body", 400, INK2) + right)


def node_label(cx, y, s, size=20, fill=WHITE, fg=INK, h=42):
    """以 cx 为中心居中的标签。"""
    w = measure(s, size, "body", 700) + 36
    body, _ = chip(cx - w / 2, y, s, size, fill, fg, h=h, pad=18)
    return body
