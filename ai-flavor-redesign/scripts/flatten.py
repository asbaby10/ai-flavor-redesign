"""把逻辑稿 SVG 的 transform 全部烘焙成绝对坐标（Ardot 的 SVG 导入会忽略 transform）。

- 缩放/平移：烘焙进所有几何属性与 path 数据
- 旋转：不烘焙，记录到 rotations.json，导入后用 batch_edit 给对应节点设置 rotation
产出：html/<key>.html（无任何 transform 的 SVG）+ rotations.json
"""
from pathlib import Path
import json
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
BOARDS = HERE / "boards"
HTML = HERE / "html"
HTML.mkdir(parents=True, exist_ok=True)
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")
CMD = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])")
TARGETS = {"01-home": (2388, 1668), "02-course": (2388, 1668), "03-voice-record": (2388, 1668),
           "04-voice-feedback": (2388, 1668), "05-voice-finished": (2388, 1668),
           "06-word-wrong": (2388, 1668), "07-word-correct": (2388, 1668), "08-report": (2388, 1668),
           "00-cover": (2700, 1800)}
FONT_MAP = {"'Fredoka One'": "Fredoka", "'HarmonyOS Sans SC'": "Noto Sans SC"}


def parse_transform(t):
    tx = ty = 0.0
    s = 1.0
    rot = 0.0
    for m in re.finditer(r"(\w+)\s*\(([^)]*)\)", t or ""):
        name, nums = m.group(1), [float(x) for x in NUM.findall(m.group(2))]
        if name == "translate":
            tx += nums[0]
            ty += nums[1] if len(nums) > 1 else 0.0
        elif name == "scale":
            s *= nums[0]
        elif name == "rotate":
            rot += nums[0]
    return tx, ty, s, rot


def bake_path(d, s, tx, ty):
    out = []
    pos = 0
    for m in CMD.finditer(d):
        out.append(d[pos:m.start()])
        cmd = m.group(1)
        nxt = CMD.search(d, m.end())
        seg_end = nxt.start() if nxt else len(d)
        seg = d[m.end():seg_end]
        pos = seg_end
        nums = NUM.findall(seg)
        res = []
        upper = cmd.isupper()
        for i, tok in enumerate(nums):
            v = float(tok)
            if cmd in "Aa":
                if i in (0, 1):
                    res.append(f"{v * s:.2f}")
                elif i in (2, 3, 4):
                    res.append(tok)
                elif i == 5:
                    res.append(f"{v * s + (tx if upper else 0):.2f}")
                else:
                    res.append(f"{v * s + (ty if upper else 0):.2f}")
            elif cmd in "Hh":
                res.append(f"{v * s + (tx if upper else 0):.2f}")
            elif cmd in "Vv":
                res.append(f"{v * s + (ty if upper else 0):.2f}")
            elif upper:
                res.append(f"{v * s + (tx if i % 2 == 0 else ty):.2f}")
            else:
                res.append(f"{v * s:.2f}")
        out.append(cmd + " ".join(res))
    out.append(d[pos:])
    return "".join(out)


def bake(node, s, tx, ty, rots, label=None):
    tag = node.tag.rpartition("}")[2]
    if tag == "g":
        lt, lty, ls, lrot = parse_transform(node.get("transform"))
        ns, ntx, nty = s * ls, s * lt + tx, s * lty + ty
        if abs(lrot) > 0.01:
            rots.append({"label": node.get("aria-label") or label or "", "rotation": lrot})
        node.attrib.pop("transform", None)
        for child in list(node):
            bake(child, ns, ntx, nty, rots, node.get("aria-label") or label)
        return
    for attr in ("width", "height", "rx", "ry", "r", "font-size", "stroke-width"):
        if node.get(attr) is not None:
            node.set(attr, f"{float(node.get(attr)) * s:.2f}")
    for attr, t in (("x", tx), ("y", ty), ("cx", tx), ("cy", ty), ("x1", tx), ("x2", tx),
                    ("y1", ty), ("y2", ty)):
        if node.get(attr) is not None:
            node.set(attr, f"{float(node.get(attr)) * s + t:.2f}")
    if node.get("points"):
        vals = [float(v) for v in NUM.findall(node.get("points"))]
        pts = [f"{vals[i] * s + tx:.2f},{vals[i + 1] * s + ty:.2f}" for i in range(0, len(vals), 2)]
        node.set("points", " ".join(pts))
    if node.get("d"):
        node.set("d", bake_path(node.get("d"), s, tx, ty))
    if node.get("stroke-dasharray"):
        node.set("stroke-dasharray", " ".join(f"{float(v) * s:.2f}" for v in NUM.findall(node.get("stroke-dasharray"))))
    if node.get("font-family"):
        fam = node.get("font-family")
        for old, new in FONT_MAP.items():
            fam = fam.replace(old, new)
        node.set("font-family", fam)
        if fam.startswith("Fredoka") and node.get("font-weight") == "400":
            node.set("font-weight", "700")
    node.attrib.pop("transform", None)


def main():
    all_rots = {}
    for svg in sorted(BOARDS.glob("*.svg")):
        stem = svg.stem
        w, h = TARGETS[stem]
        root = ET.parse(svg).getroot()
        bw = float(root.get("width"))
        s = w / bw
        rots = []
        for child in list(root):
            if child.tag.rpartition("}")[2] in ("title",):
                continue
            bake(child, s, 0.0, 0.0, rots)
        root.set("width", str(w))
        root.set("height", str(h))
        root.set("viewBox", f"0 0 {w} {h}")
        markup = ET.tostring(root, encoding="unicode")
        page = ("<!doctype html><html><head><meta charset=\"utf-8\">"
                "<style>html,body{margin:0;padding:0;background:#F2F4FF}svg{display:block}</style>"
                f"</head><body>{markup}</body></html>")
        (HTML / f"{stem}.html").write_text(page, encoding="utf-8")
        all_rots[stem] = [r for r in rots if r["label"]]
        print(stem, len(page), "rotations:", [(r["label"], r["rotation"]) for r in all_rots[stem]])
    (HERE / "rotations.json").write_text(json.dumps(all_rots, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
