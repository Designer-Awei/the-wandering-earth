"""Build a local review page. Pass --expect ASSET-ID ... to check a delivery."""
import argparse
import csv
import json
import math
import shutil
import subprocess
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "preview"
SCENES = {"ICE": "冰原远征", "LFT": "天梯危机", "ORB": "地球之外",
          "COR": "行星之心", "SH": "共享资产", "END": "片尾"}


def folder(row):
    return BASE / row["ID"].split("-")[0] / row["岗位"]


def video(row):
    return folder(row) / (row["ID"] + ".mp4")


def check_file(path, still=False):
    if not path.is_file():
        return "missing"
    with path.open("rb") as stream:
        header = stream.read(64)
    if header.startswith(b"version https://git-lfs"):
        return "LFS pointer only, run git lfs pull"
    if still and not header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "expected PNG"
    if not still and (header[4:8] != b"ftyp" or header[8:12] == b"qt  "):
        return "expected MP4"
    result = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                             "-show_entries", "stream=duration,width,height,codec_name:format=duration,format_name",
                             "-of", "json", str(path)], capture_output=True)
    if result.returncode or result.stderr:
        return "unreadable media"
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    if not streams or not streams[0].get("width") or not streams[0].get("height"):
        return "no image or video stream"
    if still:
        return None if streams[0].get("codec_name") == "png" else "expected PNG"
    if "mp4" not in data["format"]["format_name"].split(","):
        return "expected MP4"
    for track in (streams[0], data["format"]):
        try:
            duration = float(track.get("duration", "nan"))
        except ValueError:
            return "missing duration"
        if not math.isclose(duration, 5, abs_tol=0.05):
            return f"expected 5 s, found {duration:g} s"


def validate(rows, ids):
    if not shutil.which("ffprobe"):
        raise SystemExit("ffprobe is required for --expect")
    paths = {}
    errors = []
    for key in ids:
        if key not in rows:
            errors.append("Unknown asset " + key)
            continue
        row = rows[key]
        paths[video(row)] = False
        if row["岗位"] == "CHAR" and not key.startswith("SH-"):
            for name in ("front.png", "side.png"):
                paths[folder(row) / name] = True
    for path, still in paths.items():
        error = check_file(path, still)
        if error:
            errors.append(f"{path.relative_to(ROOT)}: {error}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(paths)} preview files")


def gallery(rows):
    content = ['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>远征 · 资产预览</title>
<style>body{background:#101417;color:#eee;font:16px/1.6 system-ui;margin:4vw}
a,h2{color:#ffaf72}a{margin-right:16px}section{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))}
figure{margin:0;background:#20272c;padding:12px}video,img{display:block;object-fit:contain;width:100%;height:320px;background:#080b0e}
figcaption{padding-top:8px}p{color:#b8c3ca}</style><h1>远征 · 资产预览</h1>''']
    content.extend(f'<a href="#{s}">{name}</a>' for s, name in SCENES.items())
    for scene, name in SCENES.items():
        content.append(f'<h2 id="{scene}">{scene}　{name}</h2><section>')
        items = []
        if scene not in ("SH", "END"):
            for side, label in (("front", "正视"), ("side", "侧视")):
                path = BASE / scene / "CHAR" / (side + ".png")
                if path.is_file():
                    items.append((path, "CHAR · " + label, "img"))
                else:
                    items.append((None, "人物" + label + "图待交付", None))
        for key, row in rows.items():
            if key.startswith(scene + "-") and video(row).is_file():
                items.append((video(row), f'{row["岗位"]} · {key} · {row["名称"]}', "video"))
        for path, label, tag in items:
            title = escape(label)
            if path is None:
                content.append(f"<figure>{title}</figure>")
                continue
            url = escape(path.relative_to(BASE).as_posix())
            media = (f'<video src="{url}" controls loop playsinline preload="metadata"></video>'
                     if tag == "video" else f'<img src="{url}" alt="{title}">')
            content.append(f'<figure>{media}<figcaption><a href="{url}">{title}</a></figcaption></figure>')
        if not any(tag == "video" for _, _, tag in items):
            content.append("<figure>暂无视频</figure>")
        content.append("</section>")
    output = BASE / "gallery.local.html"
    output.write_text("\n".join(content) + "</html>", encoding="utf-8")
    print("preview/gallery.local.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect", nargs="+", metavar="ID")
    args = parser.parse_args()
    with (ROOT / "Docs/Assets/Register.csv").open(encoding="utf-8-sig", newline="") as f:
        assets = {r["ID"]: r for r in csv.DictReader(f)}
    if args.expect:
        validate(assets, args.expect)
    gallery(assets)
