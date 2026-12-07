"""波波英语 v2：6 屏核心页面 + 2700x1800 作品封面，贴纸风重设计。

运行：python build.py
产出：boards/*.svg（分层可编辑）、renders/*.png
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BOARDS = HERE / "boards"
RENDERS = HERE / "renders"
for d in (BOARDS, RENDERS):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1440, 1008
CX, CW = 240, 1160
RIGHT = CX + CW


def board(inner, w, h, bg=BLUE_LL, title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<title>{esc(title)}</title>' + R(0, 0, w, h, 0, fill=bg) + inner + "</svg>")


def chips_right(xr, y, items, h=44, size=20, pad=18):
    out, cur = [], xr
    for text, fill, fg, ic in reversed(items):
        w = measure(text, size, "body", 700) + pad * 2 + (size * 1.2 if ic else 0)
        body, _ = chip(cur - w, y, text, size, fill, fg, icon=ic, h=h, pad=pad)
        out.append(body)
        cur -= w + 12
    return "".join(out)


def step_pills(x, y, done=2, cur=2, n=5, w=46, h=16, gap=10):
    out = []
    for i in range(n):
        fill = MINT if i < done else (BLUE if i == cur else WHITE)
        out.append(chunk(x + i * (w + gap), y, w, h, h / 2, fill, dy=4, sw=3))
    return "".join(out)


def bubble(x, y, w, h, fill=BLUE_L, tail="left", r=28, dy=6, sw=4):
    body = chunk(x, y, w, h, r, fill, dy=dy, sw=sw)
    if tail == "left":
        body += P(f"M{n(x + 6)},{n(y + h * 0.55)} l-26,18 l26,-4 Z", fill=fill, stroke=INK, sw=sw)
        body += R(x + 2, y + h * 0.5, 12, 26, 4, fill=fill)
    else:
        body += P(f"M{n(x + w - 6)},{n(y + h * 0.55)} l26,18 l-26,-4 Z", fill=fill, stroke=INK, sw=sw)
        body += R(x + w - 14, y + h * 0.5, 12, 26, 4, fill=fill)
    return body


# ============================================================ 01 首页
def screen_home():
    g = [sidebar("首页")]
    g.append(topbar(CX, 40, CW, "下午好，小雨", "今天还差 2 件事 · 全部说完拿 3 颗星"))
    g.append(chips_right(RIGHT - 76, 52, [("连续 7 天", SUN_L, INK, flame_c), ("128", BLUE_L, INK, star_sun)]))
    g.append(kid_avatar(RIGHT - 30, 74, 30))

    hx, hy, hw, hh = CX, 150, 700, 480
    g.append(G("继续说主卡", chunk(hx, hy, hw, hh, 36, BLUE, dy=10, sw=5)))
    g.append(R(hx + 6, hy + 6, hw - 12, hh - 12, 30, fill="none", stroke="#6E7BFF", sw=3))
    st, _ = sticker(hx + 34, hy + 34, "继续说", 24, SUN, INK, rot=-6)
    g.append(G("继续说贴纸", st))
    g.append(T(hx + 34, hy + 152, "咖啡馆点餐", 64, "body", 700, WHITE))
    g.append(T(hx + 36, hy + 198, "Unit 4 · 情景对话 · 还差最后 1 句", 24, "body", 400, "#D9DCFF"))
    g.append(G("例句", chunk(hx + 34, hy + 230, 380, 82, 22, WHITE, dy=6, sw=4) +
               speaker(hx + 66, hy + 271, 18, BLUE) +
               T(hx + 96, hy + 282, "I'd like a sandwich, please.", 26, "body", 700, INK, max_w=300)))
    g.append(btn(hx + 34, hy + 348, 236, 76, "接着说", SUN, INK, 30, dy=8, icon=arrow))
    g.append(G("吉祥物", mascot(hx + 572, hy + 274, 0.85, "cheer")))
    g.append(G("问候气泡", bubble(hx + 424, hy + 40, 206, 76, WHITE, "right", r=24) +
               T(hx + 527, hy + 90, "Hi! 欢迎光临", 24, "body", 700, INK, anchor="middle")))
    g.append(T(hx + 566, hy + 434, "说完这句就打卡啦", 20, "body", 400, "#D9DCFF", anchor="middle"))

    tx, ty, tw, th = 964, 150, 436, 480
    g.append(G("今日任务", panel(tx, ty, tw, th, 32)))
    g.append(T(tx + 28, ty + 56, "今日任务", 30, "body", 700, INK))
    g.append(T(tx + tw - 28, ty + 54, "2 / 4 完成", 20, "body", 700, MINT_D, anchor="end"))
    rows = [("晨读", "跟读单词 · 12 个", "done"), ("听力", "听一听 · 3 段小对话", "done"),
            ("AI 口语陪练", "进行中 · 还差 1 句", "cur"), ("单词闯关", "第 12 关 · 10 道题", "todo")]
    for i, (name, sub, st_) in enumerate(rows):
        ry = ty + 82 + i * 96
        if st_ == "cur":
            g.append(chunk(tx + 20, ry, tw - 40, 84, 22, SUN_L, dy=6, sw=4))
            g.append(C(tx + 62, ry + 42, 24, fill=SUN, stroke=INK, sw=3.4))
            g.append(mic(tx + 62, ry + 42, 15, INK, INK))
            g.append(T(tx + 98, ry + 38, name, 24, "body", 700, INK))
            g.append(T(tx + 98, ry + 66, sub, 19, "body", 400, INK2))
            g.append(btn(tx + tw - 148, ry + 18, 112, 48, "继续", BLUE, WHITE, 22, dy=5))
        else:
            g.append(R(tx + 20, ry, tw - 40, 84, 22, fill=WHITE, stroke=LINE, sw=3))
            if st_ == "done":
                g.append(C(tx + 62, ry + 42, 24, fill=MINT, stroke=INK, sw=3.4))
                g.append(check(tx + 62, ry + 42, 20, WHITE, WHITE, 4.5))
            else:
                g.append(C(tx + 62, ry + 42, 24, fill=WHITE, stroke=INK, sw=3.4))
            g.append(T(tx + 98, ry + 38, name, 24, "body", 700, INK))
            g.append(T(tx + 98, ry + 66, sub, 19, "body", 400, INK2))
            if st_ == "done":
                g.append(T(tx + tw - 40, ry + 50, "已完成", 20, "body", 700, MINT_D, anchor="end"))
            else:
                g.append(T(tx + tw - 40, ry + 50, "约 7 分钟", 20, "body", 400, INK3, anchor="end"))

    sy, sh = 654, 300
    for i, (name, sub, scene) in enumerate([("果蔬摊", "第 12 关 · 看图选词", fruit_scene),
                                             ("咖啡馆", "Unit 4 · 情景对话", cafe_scene)]):
        sx = CX + i * 376
        g.append(G(name + "入口", chunk(sx, sy, 352, sh, 30, WHITE, dy=8, sw=4)))
        g.append(G(name + "插画", scene(sx + 14, sy + 14, 324, 178)))
        g.append(T(sx + 24, sy + 234, name, 30, "body", 700, INK))
        g.append(T(sx + 24, sy + 268, sub, 20, "body", 400, INK2))
        g.append(C(sx + 300, sy + 246, 26, fill=BLUE, stroke=INK, sw=3.4))
        g.append(arrow(sx + 300, sy + 246, 15, WHITE, 4))

    wx = CX + 752
    g.append(G("本周学习", panel(wx, sy, 408, sh, 30)))
    g.append(T(wx + 28, sy + 54, "本周学习", 26, "body", 700, INK))
    g.append(T(wx + 28, sy + 124, "205", 56, "disp", 400, INK))
    g.append(T(wx + 134, sy + 124, "分钟", 22, "body", 400, INK2))
    g.append(mini_bars(wx + 216, sy + 62, 160, 72, [30, 25, 35, 40, 20, 35, 20]))
    g.append(day_bubbles(wx + 46, sy + 198, 20, 46, done=6, today=6))
    g.append(T(wx + 28, sy + 270, "还差 5 分钟就完成本周目标", 20, "body", 400, INK2))
    return "".join(g)


# ============================================================ 02 课程地图
def _curve(points, samples=140):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(samples):
            t = s / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


def screen_course():
    g = [sidebar("课程")]
    g.append(topbar(CX, 40, CW, "课程地图", "Level 2 · 日常生活英语 · 已完成 3 / 6 单元"))
    g.append(chips_right(RIGHT, 52, [("8 / 18", SUN_L, INK, star_sun), ("Level 3", WHITE, INK3, lock),
                                     ("Level 2", SUN, INK, None), ("Level 1", WHITE, INK2, None)]))

    mx, my, mw, mh = CX, 150, 740, 800
    g.append(G("路线地图", panel(mx, my, mw, mh, 34)))
    g.append(G("云朵", chunk(mx + 30, my + 60, 150, 46, 23, WHITE, dy=5, sw=3) +
               chunk(mx + 68, my + 40, 90, 46, 23, WHITE, dy=0, sw=3) +
               R(mx + 32, my + 63, 146, 40, 20, fill=WHITE) +
               chunk(mx + 520, my + 330, 176, 46, 23, WHITE, dy=5, sw=3) +
               chunk(mx + 566, my + 310, 92, 46, 23, WHITE, dy=0, sw=3) +
               R(mx + 522, my + 333, 172, 40, 20, fill=WHITE)))

    nodes = [(300, 900, "起点", "start"), (440, 812, "认识新朋友", "done"),
             (600, 730, "我的家人", "done"), (660, 570, "我的学校", "done"),
             (480, 462, "美味食物", "cur"), (330, 372, "动物朋友", "lock"),
             (470, 244, "天气与季节", "lock"), (660, 168, "通关宝箱", "box")]
    samples = _curve([(n_[0], n_[1]) for n_ in nodes])
    g.append(G("路线", "".join(C(x, y, 4.2, fill=INK2) for x, y in samples[::9])))

    for x, y, label, kind in nodes:
        if kind == "start":
            g.append(G("起点", icon_flag(x, y, 22)))
        elif kind == "box":
            g.append(G("通关宝箱", chunk(x - 34, y - 30, 68, 60, 14, SUN, dy=6, sw=4) +
                       R(x - 34, y - 6, 68, 10, 0, fill=INK) +
                       R(x - 8, y - 12, 16, 22, 5, fill=WHITE, stroke=INK, sw=3)))
        elif kind == "done":
            g.append(G(label, C(x, y + 6, 46, fill=INK) + C(x, y, 46, fill=MINT, stroke=INK, sw=4) +
                       check(x, y, 34, WHITE, WHITE, 6) + node_label(x, y + 62, label)))
        elif kind == "cur":
            g.append(G(label, C(x, y + 8, 66, fill=INK) + C(x, y, 66, fill=SUN, stroke=INK, sw=5) +
                       C(x, y, 52, fill="none", stroke=WHITE, sw=5) +
                       T(x, y + 18, "4", 54, "disp", 400, INK, anchor="middle") +
                       node_label(x, y + 84, label + " · 学习中", 20, SUN, INK, 44)))
            g.append(G("吉祥物", mascot(x + 92, y - 44, 0.34, "idle")))
        else:
            g.append(G(label, C(x, y + 6, 46, fill=INK) + C(x, y, 46, fill="#E3E6FC", stroke=INK, sw=4) +
                       lock(x, y - 2, 20, INK3) + node_label(x, y + 62, label, 20, WHITE, INK2)))

    ux, uy, uw, uh = 1004, 150, 396, 800
    g.append(G("单元卡", chunk(ux, uy, uw, uh, 34, WHITE, dy=10, sw=5)))
    g.append(G("单元卡头", chunk(ux + 14, uy + 14, uw - 28, 176, 24, SUN, dy=6, sw=4)))
    body, _ = chip(ux + 32, uy + 32, "UNIT 4 · 进行中", 18, WHITE, INK, h=38)
    g.append(body)
    g.append(T(ux + 32, uy + 128, "美味食物", 46, "body", 700, INK))
    for i, (wd, rot) in enumerate([("apple", -5), ("milk", 4), ("bread", -3)]):
        g.append(G(f"单词贴纸 {wd}", f'<g transform="translate({n(ux + 214 + i * 52)},{n(uy + 136)}) rotate({rot})">'
                 f'{chunk(0, 0, 50, 34, 12, WHITE, dy=4, sw=3)}'
                 f'{T(25, 24, wd, 16, "disp", 400, INK, anchor="middle")}</g>'))
    g.append(T(ux + 30, uy + 236, "5 节课 · 约 37 分钟", 22, "body", 400, INK2))
    g.append(progress(ux + 30, uy + 254, uw - 60, 26, 0.4, SUN))
    lessons = [("L1", "Words", "已完成", "done"), ("L2", "Sentences", "已完成", "done"),
               ("L3", "情景对话 · Let's Talk", "继续", "cur"), ("L4", "Word Quest", "7 分钟", "todo"),
               ("L5", "Unit Check", "10 分钟", "todo")]
    for i, (tag, name, right, st_) in enumerate(lessons):
        ry = uy + 300 + i * 80
        if st_ == "cur":
            g.append(chunk(ux + 20, ry, uw - 40, 74, 20, BLUE_L, dy=5, sw=4))
            g.append(C(ux + 58, ry + 37, 22, fill=BLUE, stroke=INK, sw=3.4))
            g.append(mic(ux + 58, ry + 37, 14, WHITE, WHITE))
            g.append(T(ux + 92, ry + 46, f"{tag}  {name}", 21, "body", 700, INK, max_w=196))
            g.append(T(ux + uw - 36, ry + 46, right + " ›", 21, "body", 700, BLUE, anchor="end"))
        else:
            g.append(R(ux + 20, ry, uw - 40, 74, 20, fill=WHITE, stroke=LINE, sw=3))
            if st_ == "done":
                g.append(C(ux + 58, ry + 37, 22, fill=MINT, stroke=INK, sw=3.4))
                g.append(check(ux + 58, ry + 37, 18, WHITE, WHITE, 4))
            else:
                g.append(C(ux + 58, ry + 37, 22, fill=WHITE, stroke=INK, sw=3.4))
            g.append(T(ux + 92, ry + 46, f"{tag}  {name}", 21, "body", 400,
                       INK if st_ == "done" else INK2, max_w=196))
            g.append(T(ux + uw - 36, ry + 46, right, 20, "body", 400,
                       MINT_D if st_ == "done" else INK3, anchor="end"))
    g.append(btn(ux + 20, uy + uh - 96, uw - 40, 72, "继续练习 · L3 情景对话", BLUE, WHITE, 24, dy=8))
    return "".join(g)


# ============================================================ 03 / 04 口语
def _voice_left():
    g = []
    g.append(G("情景插画卡", chunk(CX, 150, 400, 400, 30, WHITE, dy=8, sw=4)))
    g.append(G("咖啡馆插画", cafe_scene(CX + 14, 164, 372, 300)))
    body, _ = chip(CX + 24, 476, "情景插画 · 阳光咖啡馆", 20, INK, WHITE, h=44)
    g.append(body)
    g.append(T(CX, 598, "关键词", 22, "body", 700, INK2))
    x = CX
    for wd in ("sandwich", "please"):
        body, w = chip(x, 614, wd, 24, BLUE_L, INK, icon=speaker, h=54, pad=20, kind="disp", weight=400)
        g.append(body)
        x += w + 14
    g.append(G("句型小帮手", chunk(CX, 690, 400, 240, 26, SUN_L, dy=8, sw=4)))
    g.append(T(CX + 26, 738, "句型小帮手", 22, "body", 700, INK))
    g.append(T(CX + 26, 792, "I'd like a ______, please.", 28, "body", 700, INK, max_w=300))
    g.append(T(CX + 26, 832, "我想……，谢谢。空格填你想点的东西", 20, "body", 400, INK2, max_w=320))
    g.append(C(CX + 350, 738, 26, fill=WHITE, stroke=INK, sw=3.4))
    g.append(speaker(CX + 350, 738, 15, BLUE))
    g.append(T(CX + 26, 888, "本轮目标：把这句话完整说一遍", 20, "body", 400, INK2, max_w=340))
    return "".join(g)


def _voice_head(right, done=2, cur=2):
    g = [sidebar("口语")]
    g.append(topbar(CX, 40, CW, "口语陪练", "Unit 4 · 情景对话：在餐厅点餐"))
    g.append(step_pills(RIGHT - 480, 66, done=done, cur=cur))
    g.append(chips_right(RIGHT, 52, right))
    return g


def _voice_bobo(px, py):
    g = [G("波波提问", bubble(px + 56, py + 40, 560, 176, BLUE_L, "left"))]
    g.append(G("波波头像", mascot(px + 116, py + 108, 0.3, "idle")))
    g.append(TL(px + 176, py + 92, ["Hi! Welcome to Sunny Café.", "What would you like to eat?"],
                26, "body", 700, INK, lh=1.4, max_w=380))
    g.append(T(px + 176, py + 168, "你好！欢迎来到阳光咖啡馆。你想吃点什么？", 19, "body", 400, INK2, max_w=380))
    g.append(C(px + 646, py + 84, 24, fill=WHITE, stroke=INK, sw=3.4))
    g.append(speaker(px + 646, py + 84, 14, BLUE))
    return "".join(g)


def screen_voice_record():
    g = _voice_head([("本次已得 3", SUN_L, INK, star)])
    g.append(_voice_left())
    px, py, pw, ph = 664, 150, 736, 800
    g.append(G("对话区", panel(px, py, pw, ph, 34)))
    g.append(_voice_bobo(px, py))
    g.append(G("我的回答", bubble(px + 152, py + 250, 520, 140, SUN_L, "right")))
    g.append(T(px + 182, py + 292, "正在听你说…", 20, "body", 700, INK2))
    g.append(waveform(px + 182, py + 310, 270, 62, n=22, fill=BLUE, seed=11))
    g.append(T(px + 484, py + 356, "00:04", 28, "disp", 400, CORAL_D))
    g.append(kid_avatar(px + 620, py + 320, 28))
    g.append(T(px + pw / 2, py + 452, "说完再点下面的红色按钮，不用急", 22, "body", 400, INK2, anchor="middle"))
    g.append(G("吉祥物", mascot(px + 150, py + 610, 0.52, "listen")))
    g.append(G("录音按钮", C(px + 368, py + 618, 78, fill=INK) + C(px + 368, py + 606, 78, fill=CORAL, stroke=INK, sw=5) +
               C(px + 368, py + 606, 62, fill="none", stroke=WHITE, sw=4) +
               mic(px + 368, py + 606, 26, WHITE, WHITE)))
    g.append(T(px + 368, py + 730, "正在录音 · 说完点这里", 22, "body", 700, CORAL_D, anchor="middle"))
    g.append(btn(px + 536, py + 578, 152, 60, "取消", WHITE, INK2, 22, dy=6))
    return "".join(g)


def screen_voice_feedback():
    g = _voice_head([("本次已得 3", SUN_L, INK, star)])
    g.append(_voice_left())
    px, py, pw, ph = 664, 150, 736, 800
    g.append(G("对话区", panel(px, py, pw, ph, 34)))
    g.append(_voice_bobo(px, py))
    g.append(G("我的回答", bubble(px + 152, py + 250, 520, 140, SUN_L, "right")))
    g.append(T(px + 176, py + 292, "识别成功 · 你说的是", 20, "body", 700, MINT_D))
    rects, txt = T_parts(px + 176, py + 350,
                         [("I'd like a ", INK, None), ("sandwich", INK, SUN), (", please.", INK, None)],
                         24, "body", 700)
    g.append(G("识别句子", rects + txt))
    g.append(kid_avatar(px + 620, py + 320, 28))

    fx, fy, fw, fh = px + 36, py + 410, 664, 300
    g.append(G("发音反馈卡", chunk(fx, fy, fw, fh, 28, WHITE, dy=8, sw=4)))
    g.append(G("得分环", score_ring(fx + 106, fy + 100, 54, 88, MINT, "88")))
    g.append(T(fx + 106, fy + 198, "很棒！", 26, "body", 700, MINT_D, anchor="middle"))
    g.append(L(fx + 204, fy + 30, fx + 204, fy + 190, LINE, 3))
    for i, (name, val, col) in enumerate([("流利度", 92, BLUE), ("完整度", 85, BLUE), ("发音准确", 78, SUN)]):
        my_ = fy + 44 + i * 54
        g.append(T(fx + 232, my_ + 22, name, 20, "body", 700, INK2))
        g.append(progress(fx + 332, my_ + 4, 210, 24, val / 100, col))
        g.append(T(fx + 606, my_ + 24, str(val), 24, "disp", 400, INK, anchor="end"))
    g.append(G("重读提示", chunk(fx + 20, fy + 212, fw - 40, 68, 20, SUN_L, dy=5, sw=3.4)))
    g.append(T(fx + 44, fy + 254, "重读第一个音节：san", 24, "body", 700, INK))
    body, _ = chip(fx + 344, fy + 224, "听示范", 20, WHITE, INK, icon=speaker, h=44)
    g.append(body)
    body, _ = chip(fx + 468, fy + 224, "听我的录音", 20, WHITE, INK, icon=speaker, h=44)
    g.append(body)
    g.append(btn(px + 36, py + 722, 190, 60, "再说一次", WHITE, INK, 24, dy=6))
    g.append(btn(px + pw - 276, py + 722, 240, 60, "下一题", BLUE, WHITE, 26, dy=7, icon=arrow))
    return "".join(g)


def screen_voice_finished():
    g = _voice_head([("本次已得 3", SUN_L, INK, star_sun)], done=5, cur=5)
    # 左：本轮小结
    g.append(G("本轮小结", chunk(CX, 150, 400, 800, 32, WHITE, dy=10, sw=5)))
    g.append(G("吉祥物", mascot(CX + 200, 268, 0.62, "cheer")))
    g.append(T(CX + 200, 404, "这轮全部说完啦！", 28, "body", 700, INK, anchor="middle"))
    g.append(T(CX + 200, 438, "5 句话 · 平均 86 分", 21, "body", 400, INK2, anchor="middle"))
    rows = [("说对句子", "5 / 5", MINT_D), ("平均得分", "86", BLUE), ("用时", "2 分 10 秒", INK)]
    for i, (name, val, col) in enumerate(rows):
        yy = 476 + i * 78
        g.append(R(CX + 24, yy, 352, 64, 20, fill=BLUE_LL, stroke=LINE, sw=3))
        g.append(T(CX + 48, yy + 41, name, 22, "body", 700, INK2))
        g.append(T(CX + 352, yy + 42, val, 26, "disp", 400, col, anchor="end"))
    g.append(T(CX + 200, 756, "获得 3 颗星", 22, "body", 700, INK, anchor="middle"))
    for i in range(3):
        g.append(star(CX + 128 + i * 72, 806, 28, SUN, INK, 3.6))
    g.append(T(CX + 200, 878, "下一轮换到「果蔬摊」场景", 20, "body", 400, INK2, anchor="middle"))
    g.append(T(CX + 200, 912, "关键词会换成 carrot 和 milk", 20, "body", 400, INK2, anchor="middle"))

    # 右：完整对话
    px, py, pw, ph = 664, 150, 736, 800
    g.append(G("对话区", panel(px, py, pw, ph, 34)))
    qa = [("What would you like to eat?", "你想吃点什么？", "I'd like a sandwich, please.", "92"),
          ("Anything to drink?", "要喝点什么吗？", "A glass of milk, please.", "88")]
    for i, (q, qcn, a, score) in enumerate(qa):
        qy = py + 36 + i * 196
        g.append(G(f"提问 {i + 1}", bubble(px + 56, qy, 520, 108, BLUE_L, "left", r=24)))
        g.append(T(px + 92, qy + 46, q, 24, "body", 700, INK, max_w=400))
        g.append(T(px + 92, qy + 80, qcn, 19, "body", 400, INK2, max_w=400))
        ay = qy + 124
        g.append(G(f"回答 {i + 1}", bubble(px + 152, ay, 520, 64, SUN_L, "right", r=22)))
        g.append(T(px + 186, ay + 42, a, 22, "body", 700, INK, max_w=330))
        g.append(C(px + 578, ay + 32, 22, fill=MINT, stroke=INK, sw=3.2))
        g.append(check(px + 578, ay + 32, 17, WHITE, WHITE, 4))
        g.append(T(px + 628, ay + 41, score, 22, "disp", 400, MINT_D, anchor="middle"))
    fy = py + 440
    g.append(G("波波表扬", bubble(px + 56, fy, 620, 168, BLUE_L, "left")))
    g.append(G("波波头像", mascot(px + 122, fy + 84, 0.32, "cheer")))
    g.append(T(px + 190, fy + 74, "Great job! 你这轮说得", 26, "body", 700, INK, max_w=440))
    g.append(T(px + 190, fy + 112, "又清楚又完整。", 26, "body", 700, INK, max_w=440))
    g.append(T(px + 190, fy + 146, "下一轮我们换个场景，继续保持！", 19, "body", 400, INK2, max_w=440))
    g.append(T(px + pw / 2, py + 660, "本轮 5 句已全部完成", 22, "body", 400, INK2, anchor="middle"))
    g.append(btn(px + 36, py + 722, 190, 60, "再练一次", WHITE, INK, 24, dy=6))
    g.append(btn(px + pw - 276, py + 722, 240, 60, "继续下一轮", BLUE, WHITE, 24, dy=7, icon=arrow))
    return "".join(g)


# ============================================================ 05 单词闯关
def screen_word(correct=False):
    g = [sidebar("单词")]
    g.append(topbar(CX, 40, CW, "单词闯关", "第 12 关 · 美味食物"))
    g.append(progress(RIGHT - 580, 56, 280, 30, 0.4, SUN))
    g.append(T(RIGHT - 580, 118, "第 4 / 10 题", 20, "body", 700, INK2))
    g.append(hearts(RIGHT - 236, 68, 3 if correct else 2, 3, 15, 38))
    g.append(chips_right(RIGHT, 52, [("连对 5" if correct else "连对 4", SUN_L, INK, flame_c)]))

    ix, iy, iw, ih = CX, 150, 540, 690
    g.append(G("题图卡", chunk(ix, iy, iw, ih, 34, WHITE, dy=10, sw=5)))
    g.append(T(ix + 32, iy + 58, "第 4 题 · 看图选词", 24, "body", 700, INK2))
    g.append(C(ix + iw - 60, iy + 52, 30, fill=BLUE, stroke=INK, sw=3.4))
    g.append(speaker(ix + iw - 60, iy + 52, 17, WHITE))
    g.append(C(ix + iw / 2, iy + 432, 232, fill=SUN_L))
    g.append(G("苹果题图", apple(ix + iw / 2, iy + 420, 1.85)))

    ox, oy, ow, oh, gap = 804, 150, 284, 330, 28
    opts = [("A", "banana", "香蕉", "idle"), ("B", "apple", "苹果", "right"),
            ("C", "orange", "橙子", "idle" if correct else "wrong"), ("D", "pear", "梨", "idle")]
    for i, (letter, word, cn, st_) in enumerate(opts):
        x = ox + (i % 2) * (ow + gap)
        y = oy + (i // 2) * (oh + gap)
        fill = MINT_L if st_ == "right" else (CORAL_L if st_ == "wrong" else WHITE)
        g.append(G(f"选项 {word}", chunk(x, y, ow, oh, 28, fill, dy=8, sw=4)))
        g.append(C(x + 40, y + 42, 24, fill=INK, stroke=INK, sw=3))
        g.append(T(x + 40, y + 51, letter, 24, "disp", 400, WHITE, anchor="middle"))
        g.append(speaker(x + ow - 66, y + 44, 15, INK2))
        g.append(T(x + ow / 2, y + 172, word, 56, "disp", 400, INK, anchor="middle", max_w=ow - 60))
        g.append(T(x + ow / 2, y + 220, cn, 24, "body", 400, INK2, anchor="middle"))
        if st_ == "right":
            g.append(C(x + ow - 26, y + 26, 24, fill=MINT, stroke=INK, sw=3.4))
            g.append(check(x + ow - 26, y + 26, 19, WHITE, WHITE, 4.5))
            g.append(node_label(x + ow / 2, y + 252, "正确答案", 20, MINT, WHITE, 44))
        elif st_ == "wrong":
            g.append(C(x + ow - 26, y + 26, 24, fill=CORAL, stroke=INK, sw=3.4))
            g.append(cross(x + ow - 26, y + 26, 15, WHITE, 4.5))
            g.append(node_label(x + ow / 2, y + 252, "你的选择", 20, CORAL, WHITE, 44))
        else:
            g.append(T(x + ow / 2, y + 280, "点一下选中", 20, "body", 400, INK3, anchor="middle"))

    by = 862
    g.append(G("答题底栏", chunk(CX, by, CW, 96, 28, MINT_L if correct else CORAL_L, dy=8, sw=4)))
    g.append(G("吉祥物", mascot(CX + 52, by + 50, 0.3, "cheer" if correct else "think")))
    g.append(T(CX + 116, by + 46, "答对啦！" if correct else "差一点点！", 28, "body", 700,
               MINT_D if correct else CORAL_D))
    g.append(T(CX + 116, by + 78, "apple 就是苹果 · 连对 5 题" if correct else "正确答案是 apple，再看一眼它的样子",
               20, "body", 400, INK2))
    g.append(G("正确单词卡", chunk(CX + 520, by + 18, 330, 60, 18, WHITE, dy=5, sw=3.4) +
               T(CX + 546, by + 60, "apple", 32, "disp", 400, INK) +
               T(CX + 646, by + 58, "/ˈæp.əl/", 22, "body", 400, INK2) +
               speaker(CX + 820, by + 48, 15, BLUE)))
    g.append(btn(CX + 900, by + 18, 230, 60, "下一题" if correct else "我知道了", BLUE, WHITE, 26, dy=6,
                icon=arrow))
    return "".join(g)


# ============================================================ 06 学习报告
def screen_report():
    g = [sidebar("报告")]
    g.append(topbar(CX, 40, CW, "学习报告", "11 月 9 日 – 11 月 15 日 · 本周"))
    g.append(chips_right(RIGHT, 52, [("导出", WHITE, INK2, None), ("本月", WHITE, INK2, None), ("本周", SUN, INK, None)]))

    stats = [("本周学习时长", "205", "分钟", "平均每天 29 分钟", BLUE),
             ("掌握单词", "18", "个", "本周新学会 · 累计 236 个", MINT),
             ("坚持学习", "7", "天", "这周每天都学了", SUN)]
    for i, (name, num, unit, sub, col) in enumerate(stats):
        x = CX + i * 396
        g.append(G(name, chunk(x, 150, 368, 176, 28, WHITE, dy=8, sw=4)))
        g.append(T(x + 28, 198, name, 22, "body", 700, INK2))
        g.append(T(x + 28, 272, num, 60, "disp", 400, INK))
        g.append(T(x + 28 + measure(num, 60, "disp") + 10, 272, unit, 24, "body", 400, INK2))
        g.append(T(x + 28, 306, sub, 19, "body", 400, INK2, max_w=310))
        if i == 0:
            g.append(mini_bars(x + 216, 206, 120, 62, [30, 25, 35, 40, 20, 35, 20]))
        elif i == 1:
            g.append(star(x + 306, 226, 26, SUN, INK, 3.4))
            g.append(star(x + 256, 254, 16, SUN, INK, 3))
        else:
            g.append(day_bubbles(x + 156, 232, 13, 27, done=6, today=6))

    px, py, pw, ph = CX, 350, 740, 600
    g.append(G("口语趋势", panel(px, py, pw, ph, 32)))
    g.append(T(px + 32, py + 54, "每天口语陪练的平均得分", 26, "body", 700, INK))
    g.append(T(px + 32, py + 88, "分数越高，说得越清楚、越流利", 19, "body", 400, INK2))
    ax, ay, aw, ah = px + 78, py + 124, 520, 400
    g.append(R(ax, ay, aw, 100, 14, fill=MINT_L))
    g.append(R(ax, ay + 100, aw, 100, 14, fill=BLUE_L))
    g.append(R(ax, ay + 200, aw, 200, 14, fill=CORAL_L))
    for label, yy, col in [("很棒", ay + 56, MINT_D), ("不错", ay + 156, BLUE), ("继续加油", ay + 306, CORAL_D)]:
        g.append(T(ax + aw + 16, yy, label, 20, "body", 700, col))
    for v in (60, 70, 80, 90, 100):
        yy = ay + ah - (v - 60) * 10
        g.append(T(ax - 16, yy + 7, str(v), 19, "body", 400, INK3, anchor="end"))
    vals = [76, 78, 80, 79, 84, 86, 88]
    days = "一二三四五六日"
    pts = [(ax + 40 + i * (aw - 80) / 6, ay + ah - (v - 60) * 10) for i, v in enumerate(vals)]
    avg_y = ay + ah - (77 - 60) * 10
    for xx in range(int(ax) + 8, int(ax + aw) - 4, 16):
        g.append(C(xx, avg_y, 3, fill=CORAL_D))
    g.append(T(ax + aw - 8, avg_y - 14, "上周平均 77", 19, "body", 700, CORAL_D, anchor="end"))
    d = "M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts)
    g.append(P(d, stroke=INK, sw=10))
    g.append(P(d, stroke=BLUE, sw=6))
    for i, (x, y) in enumerate(pts):
        g.append(C(x, y, 12, fill=WHITE, stroke=INK, sw=3.4))
        g.append(C(x, y, 5, fill=BLUE))
        g.append(T(x, y - 24, str(vals[i]), 22, "disp", 400, INK, anchor="middle"))
        if i == 6:
            g.append(pill(x - 32, ay + ah + 16, 64, 36, SUN, dy=4, sw=3))
            g.append(T(x, ay + ah + 41, "周" + days[i], 19, "body", 700, INK, anchor="middle"))
        else:
            g.append(T(x, ay + ah + 41, "周" + days[i], 19, "body", 400, INK2, anchor="middle"))

    rx, ry, rw, rh = 1004, 350, 396, 600
    g.append(G("待复练", panel(rx, ry, rw, rh, 32)))
    g.append(G("吉祥物", mascot(rx + 56, ry + 70, 0.3, "think")))
    g.append(G("鼓励气泡", bubble(rx + 96, ry + 34, 270, 78, BLUE_L, "left", r=22)))
    g.append(TL(rx + 122, ry + 68, ["小雨，这 3 个词", "再练一次就稳了"], 21, "body", 700, INK, lh=1.4))
    g.append(T(rx + 30, ry + 166, "还要多练一练", 22, "body", 700, CORAL_D))
    for i, wd in enumerate(("sandwich", "carrot", "potato")):
        yy = ry + 184 + i * 66
        body, w = chip(rx + 30, yy, wd, 26, CORAL_L, INK, icon=speaker, h=52, pad=18, kind="disp", weight=400)
        g.append(body)
        g.append(btn(rx + rw - 140, yy + 4, 110, 44, "复练", BLUE, WHITE, 21, dy=5))
    g.append(T(rx + 30, ry + 412, "已经掌握得很好了", 22, "body", 700, MINT_D))
    x, y = rx + 30, ry + 430
    for wd in ("apple", "bread", "milk"):
        body, w = chip(x, y, wd, 22, MINT_L, INK, h=46, pad=16, kind="disp", weight=400)
        g.append(body)
        x += w + 10
    g.append(G("家长小贴士", chunk(rx + 22, ry + 478, rw - 44, 104, 22, SUN_L, dy=5, sw=3.4)))
    g.append(bulb(rx + 54, ry + 512, 17, SUN))
    g.append(T(rx + 78, ry + 516, "家长小贴士", 21, "body", 700, INK))
    g.append(T(rx + 40, ry + 546, "吃饭时和孩子用英语说桌上的食物，", 19, "body", 400, INK2, max_w=320))
    g.append(T(rx + 40, ry + 570, "每天 2 分钟就够了。", 19, "body", 400, INK2))
    return "".join(g)


# ============================================================ 封面
def cover(screens):
    W2, H2 = 2700, 1800
    g = [dots(0, 0, W2, H2, step=140, r=8, fill=WHITE, op=0.13)]
    g.append(C(2130, 470, 470, fill=SUN, stroke=INK, sw=10))
    g.append(C(2130, 470, 396, fill="none", stroke="#FFD27A", sw=10))
    for sx, sy, sr in [(300, 1500, 46), (1180, 240, 34), (2480, 1180, 40), (1010, 1710, 28)]:
        g.append(star(sx, sy, sr, SUN, INK, 6))

    st, _ = sticker(200, 250, "K12 · 平板端", 46, SUN, INK, rot=-6, pad=36, h=104)
    g.append(G("K12 贴纸", st))
    g.append(T(210, 714, "波波英语", 250, "body", 700, INK))
    g.append(T(196, 700, "波波英语", 250, "body", 700, WHITE))
    g.append(T(204, 836, "开口说一句，AI 帮你听", 78, "body", 700, WHITE))
    x = 204
    for name, ic in [("情景口语", mic), ("看图闯关", icon_cards), ("学习报告", icon_chart)]:
        w = measure(name, 42, "body", 700) + 96
        g.append(chunk(x, 930, w, 100, 30, WHITE, dy=8, sw=5))
        g.append(ic(x + 50, 980, 22, BLUE))
        g.append(T(x + 82, 996, name, 42, "body", 700, INK))
        x += w + 26
    g.append(L(204, 1500, 1180, 1500, "#6E7BFF", 6))
    g.append(T(204, 1580, "AI 英语学习软件 · 平板端", 46, "body", 700, WHITE))
    g.append(T(204, 1648, "8 屏核心页面 + 作品封面 · 图层拆分设计稿", 38, "body", 400, "#D9DCFF"))

    def frame(key, fx, fy, rot, s):
        inner, w, h = screens[key]
        bw, bh = w * s, h * s
        body = [f'<g transform="translate({n(fx)},{n(fy)}) rotate({rot})">']
        body.append(chunk(-26, -26, bw + 52, bh + 52, 36, WHITE, dy=16, sw=8))
        body.append(f'<g transform="scale({n(s)})">{inner}</g>')
        body.append("</g>")
        return "".join(body)

    g.append(G("报告屏", frame("08-report", 1560, 210, 6, 0.62)))
    g.append(G("口语屏", frame("04-voice-feedback", 1300, 720, -5, 0.72)))
    g.append(G("吉祥物", mascot(2390, 1420, 1.45, "cheer")))
    sentence = "I'd like a sandwich, please."
    g.append(G("例句贴纸", '<g transform="translate(1130,1500) rotate(-4)">'
             + chunk(0, 0, 720, 120, 30, SUN, dy=10, sw=6)
             + T(40, 80, sentence, 46, "body", 700, INK, max_w=640) + "</g>"))
    return board("".join(g), W2, H2, BLUE, "波波英语 · 作品封面")


# ============================================================ 主流程
def all_screens():
    return {
        "01-home": ("首页", screen_home()),
        "02-course": ("课程地图", screen_course()),
        "03-voice-record": ("口语陪练 · 正在录音", screen_voice_record()),
        "04-voice-feedback": ("口语陪练 · 发音反馈", screen_voice_feedback()),
        "05-voice-finished": ("口语陪练 · 本轮完成", screen_voice_finished()),
        "06-word-wrong": ("单词闯关 · 答错纠错", screen_word(False)),
        "07-word-correct": ("单词闯关 · 答对", screen_word(True)),
        "08-report": ("学习报告", screen_report()),
    }


def main():
    screens = all_screens()
    files = {}
    for key, (name, inner) in screens.items():
        files[key] = (inner, W, H)
        (BOARDS / f"{key}.svg").write_text(board(inner, W, H, BLUE_LL, f"波波英语 · {name}"), encoding="utf-8")
    (BOARDS / "00-cover.svg").write_text(cover(files), encoding="utf-8")

    from playwright.sync_api import sync_playwright
    from xml.etree import ElementTree
    ns = "{http://www.w3.org/2000/svg}"
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True)
        for svg in sorted(BOARDS.glob("*.svg")):
            root = ElementTree.parse(svg).getroot()
            dims = tuple(int(root.get(k)) for k in ("width", "height"))
            for bad in ("image", "pattern", "filter", "clipPath", "foreignObject"):
                if root.findall(f".//{ns}{bad}"):
                    problems.append(f"{svg.name}: 含 <{bad}>")
            if len(root.findall(f".//{ns}text")) < 8:
                problems.append(f"{svg.name}: 文本层不足")
            page = browser.new_page(viewport={"width": dims[0], "height": dims[1]})
            page.goto(svg.as_uri(), wait_until="load")
            out = page.evaluate("""() => Array.from(document.querySelectorAll('text'))
                .filter(el => el.ownerSVGElement === document.documentElement)
                .flatMap(el => { const b = el.getBoundingClientRect();
                  return (b.left < -1 || b.right > innerWidth + 1 || b.top < -1 || b.bottom > innerHeight + 1)
                    ? [el.textContent] : [] })""")
            if out:
                problems.append(f"{svg.name}: 文字出界 {out}")
            page.screenshot(path=str(RENDERS / f"{svg.stem}.png"))
            page.close()
        browser.close()
    print("PROBLEMS:" if problems else "all boards clean")
    for p_ in problems:
        print(" -", p_)


if __name__ == "__main__":
    main()
