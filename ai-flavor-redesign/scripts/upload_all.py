"""把 9 个 HTML 上传到 register_assets 给出的临时地址，并写出 downloads.json。"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
URLS = json.loads(Path(HERE / "asset_urls.json").read_text(encoding="utf-8"))

for stem, pair in URLS.items():
    html = HERE / "html" / f"{stem}.html"
    res = subprocess.run(["curl.exe", "-sS", "-X", "PUT", pair["upload"],
                          "-H", "Content-Type: text/html", "--data-binary", "@" + str(html)],
                         capture_output=True, text=True)
    print(stem, "exit", res.returncode, res.stdout[:80], res.stderr[:80])

(HERE / "downloads.json").write_text(
    json.dumps({k: v["download"] for k, v in URLS.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
print("downloads.json written")
