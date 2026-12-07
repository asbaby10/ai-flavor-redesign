"""把平板画布设计稿导出成交付物：单屏 PNG、封面、总览图、可编辑 SVG 包、Ardot 同步包。"""
from pathlib import Path
import shutil
import zipfile
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TAB = HERE / "tablet"
SYNC = HERE / "ardot-sync-v2"
OUT = ROOT / "outputs-v2"
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*.png"):
    old.unlink()
for old in OUT.glob("*.zip"):
    old.unlink()

LABELS = {
    "01-home": "01 首页",
    "02-course": "02 课程地图",
    "03-voice-record": "03 口语陪练 · 正在录音",
    "04-voice-feedback": "04 口语陪练 · 发音反馈",
    "05-voice-finished": "05 口语陪练 · 本轮完成",
    "06-word-wrong": "06 单词闯关 · 答错纠错",
    "07-word-correct": "07 单词闯关 · 答对",
    "08-report": "08 学习报告",
}

shutil.copy2(TAB / "00-cover.png", OUT / "00-cover.png")
for stem in LABELS:
    shutil.copy2(TAB / f"{stem}.png", OUT / f"{stem}.png")
shutil.copy2(HERE / "selfcheck.txt", OUT / "selfcheck.txt")
if SYNC.exists():
    shutil.rmtree(OUT / "ardot-sync-v2", ignore_errors=True)
    shutil.copytree(SYNC, OUT / "ardot-sync-v2")

# ---------- 总览图 ----------
TW, TH, GAP, PAD, LABEL, HEAD = 620, 433, 36, 40, 44, 150
cols, rows = 4, 2
W = PAD * 2 + cols * TW + (cols - 1) * GAP
H = HEAD + rows * (TH + LABEL) + (rows - 1) * GAP + PAD
sheet = Image.new("RGB", (W, H), "#1F2260")
draw = ImageDraw.Draw(sheet)
f_title = ImageFont.truetype("C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf", 56)
f_label = ImageFont.truetype("C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf", 24)
draw.text((PAD, 44), "波波英语 v2 · 8 屏核心页面", font=f_title, fill="#FFFFFF")
draw.text((PAD, 112), "贴纸风重设计 · 平板画布 2388 × 1668 · 图层拆分设计稿", font=f_label, fill="#C9CCF5")
for i, stem in enumerate(LABELS):
    r, c = divmod(i, cols)
    x = PAD + c * (TW + GAP)
    y = HEAD + r * (TH + LABEL + GAP)
    im = Image.open(TAB / f"{stem}.png").convert("RGB").resize((TW, TH), Image.LANCZOS)
    draw.rectangle([x + 6, y + 8, x + TW + 6, y + TH + 8], fill="#0E1038")
    sheet.paste(im, (x, y))
    draw.rectangle([x, y, x + TW - 1, y + TH - 1], outline="#1B1B3A", width=3)
    draw.text((x + 4, y + TH + 10), LABELS[stem], font=f_label, fill="#FFFFFF")
sheet.save(OUT / "overview.png")

# ---------- 可编辑 SVG 包 ----------
with zipfile.ZipFile(OUT / "bobo-v2-editable-svg.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for svg in sorted(TAB.glob("*.svg")):
        z.write(svg, svg.name)

for p in sorted(OUT.iterdir()):
    print(f"{p.name:32s} {p.stat().st_size / 1024:8.1f} KB")
