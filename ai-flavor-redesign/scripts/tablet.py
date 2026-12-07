"""平板画布导出（2388x1668）+ Ardot 同步包 + 自检报告。

运行：python tablet.py
"""
from pathlib import Path
import json
import re
import sys
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B
from kit import R, BLUE_LL, esc

HERE = Path(__file__).resolve().parent
TAB = HERE / "tablet"
SYNC = HERE / "ardot-sync-v2"
for d in (TAB, SYNC):
    d.mkdir(parents=True, exist_ok=True)

TW, TH = 2388, 1668          # 比赛素材使用的 iPad Pro 11" 横屏画布
S = TW / B.W                 # 逻辑稿 1440 宽 → 平板画布
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"

METRICS = """() => Array.from(document.querySelectorAll('text')).map(el => {
  const cs = getComputedStyle(el);
  const m = el.getScreenCTM();
  const pt = new DOMPoint(el.x.baseVal[0].value, el.y.baseVal[0].value).matrixTransform(m);
  const box = el.getBoundingClientRect();
  const tspans = Array.from(el.querySelectorAll('tspan')).map(t => {
    const b = t.getBoundingClientRect();
    return {content: t.textContent, fill: t.getAttribute('fill') || cs.fill, left: b.left, right: b.right};
  });
  return {content: el.textContent, x: pt.x, y: pt.y, left: box.left, right: box.right,
          top: box.top, bottom: box.bottom, size: parseFloat(cs.fontSize) * m.a,
          weight: Number(cs.fontWeight), fill: el.getAttribute('fill') || cs.fill,
          anchor: el.getAttribute('text-anchor') || 'start', tspans};
})"""

ALIGN = {"start": "LEFT", "middle": "CENTER", "end": "RIGHT"}


def tablet_svg(inner, title, bg=BLUE_LL):
    return (f'<svg xmlns="{NS}" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}">'
            f"<title>{esc(title)}</title>" + R(0, 0, TW, TH, 0, fill=bg) +
            f'<g transform="scale({S:.6f})">{inner}</g></svg>')


def family_of(content):
    return "Nunito" if not re.search(r"[\u3400-\u9fff]", content) else "Noto Sans SC"


def style_of(weight):
    return "Bold" if weight >= 700 else "SemiBold" if weight >= 600 else "Medium" if weight >= 500 else "Regular"


def text_layer(content, x, left, right, top, bottom, size, weight, fill, anchor):
    measured = right - left
    width = max(measured + size * 0.32, measured * 1.15)
    lx = x - width / 2 if anchor == "middle" else (x - width if anchor == "end" else x)
    return {
        "type": "text", "name": content, "content": content,
        "x": round(lx, 2), "y": round((top + bottom) / 2 - size * 0.66, 2),
        "width": round(width, 2), "height": round(size * 1.32, 2),
        "fontSize": round(size, 2), "lineHeight": round(size * 1.16, 2), "fill": fill,
        "fontName": {"family": family_of(content), "style": style_of(weight)},
        "textAlignHorizontal": ALIGN[anchor], "textAlignVertical": "CENTER", "textAutoResize": "NONE",
    }


def main():
    from playwright.sync_api import sync_playwright
    screens = B.all_screens()
    files = {}
    for key, (name, inner) in screens.items():
        files[key] = (inner, B.W, B.H)
        (TAB / f"{key}.svg").write_text(tablet_svg(inner, f"波波英语 · {name}"), encoding="utf-8")
    (TAB / "00-cover.svg").write_text(B.cover(files), encoding="utf-8")

    report = []
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        for svg in sorted(TAB.glob("*.svg")):
            root = ET.parse(svg).getroot()
            w, h = int(root.get("width")), int(root.get("height"))
            page = browser.new_page(viewport={"width": w, "height": h})
            page.goto(svg.as_uri(), wait_until="load")
            metrics = page.evaluate(METRICS)
            page.screenshot(path=str(TAB / f"{svg.stem}.png"))
            page.close()

            for bad in ("image", "pattern", "filter", "clipPath", "foreignObject"):
                if root.findall(f".//{{{NS}}}{bad}"):
                    problems.append(f"{svg.name}: 含 <{bad}>")
            sizes = [m["size"] for m in metrics]
            for m in metrics:
                if m["left"] < -1 or m["right"] > w + 1 or m["top"] < -1 or m["bottom"] > h + 1:
                    problems.append(f"{svg.name}: 文字出界 {m['content']}")
            shapes = sum(1 for _ in root.iter() if _.tag.rpartition("}")[2] in
                         ("rect", "circle", "ellipse", "path", "polygon", "line"))
            report.append(f"{svg.name:26s} 画布 {w}x{h}  文本层 {len(metrics):3d}  图形 {shapes:4d}  "
                          f"最小字号 {min(sizes):5.1f}px  最大字号 {max(sizes):5.1f}px")

            if svg.stem == "00-cover":
                continue
            # ---- Ardot 同步包：抽出原生文本层 ----
            title = root.find(f"{{{NS}}}title")
            if title is not None:
                root.remove(title)
            base = next(c for c in root if c.tag.rpartition("}")[2] == "rect")
            background = base.get("fill")
            root.remove(base)
            texts = []
            parents = {child: parent for parent in root.iter() for child in parent}
            for node, m in zip(list(root.iter(f"{{{NS}}}text")), metrics):
                assert m["content"] == "".join(node.itertext()), m["content"]
                if m["tspans"]:
                    for t in m["tspans"]:
                        texts.append(text_layer(t["content"], t["left"], t["left"], t["right"],
                                                m["top"], m["bottom"], m["size"], m["weight"],
                                                t["fill"], "start"))
                else:
                    texts.append(text_layer(m["content"], m["x"], m["left"], m["right"], m["top"],
                                            m["bottom"], m["size"], m["weight"], m["fill"], m["anchor"]))
                parents[node].remove(node)
            for child in root.iter():
                child.attrib.pop("aria-label", None)
                child.attrib.pop("role", None)
            root.insert(0, ET.Element(f"{{{NS}}}rect", {"x": "0", "y": "0", "width": str(w),
                                                       "height": str(h), "fill": background}))
            data = {"width": w, "height": h, "background": background,
                    "svg": ET.tostring(root, encoding="unicode"), "texts": texts}
            (SYNC / f"{svg.stem}.json").write_text(json.dumps(data, ensure_ascii=True), encoding="utf-8")
        browser.close()

    lines = ["波波英语 v2 自检报告", f"平板画布 {TW}x{TH}（iPad Pro 11\" 横屏，与比赛素材一致）",
             f"逻辑稿 {B.W}x{B.H}，缩放 {S:.6f}", ""] + report + [""]
    lines += ["问题：" + ("无" if not problems else "")] + [f" - {p_}" for p_ in problems]
    (HERE / "selfcheck.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
