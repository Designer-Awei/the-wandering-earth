"""Offline structural checks. Run from any directory with Python 3.9+."""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
from boards import ROOT, REF, SCENES, render


def require(ok, message):
    if not ok:
        raise SystemExit("ERROR: " + str(message))


with (ROOT / "Docs/Assets/Register.csv").open(encoding="utf-8-sig", newline="") as f:
    records = list(csv.DictReader(f))
assets = {r["ID"]: r for r in records}
require(len(assets) == len(records) > 0, "Duplicate or empty register")
shots = (ROOT / "Docs/Storyboards/Opening.md").read_text(encoding="utf-8")
shot_ids = set(re.findall(r"^\| (S\d+) \|", shots, re.M))
require(shot_ids == {f"S{i:02}" for i in range(1, 9)}, "Shot IDs")
done = set()


def check_asset(key, stack):
    if key in done:
        return
    require(key in assets and key not in stack, f"Dependency {stack} -> {key}")
    r = assets[key]
    require(None not in r and all(r.values()), key)
    require(re.fullmatch(r"(SH|ICE|LFT|ORB|COR|END)-[0-9]{2,}", key), key)
    require(r["岗位"] in {"CHAR", "ENV", "GAME"} and r["优先级"] in {"P0", "P1", "P2"}, key)
    require(set(r["镜头"].split()) <= shot_ids, key)
    require(r["状态"] in "待认领 制作中 待联调 已联调 已验收 阻塞 延期".split(), key)
    for dep in r["依赖"].split():
        if dep != "-":
            check_asset(dep, stack + [key])
    done.add(key)


for key in assets:
    check_asset(key, [])
for folder, (_, code, _, _) in SCENES.items():
    level = (ROOT / f"Docs/Levels/{folder}.md").read_text(encoding="utf-8")
    for key in assets:
        if key.startswith(code + "-"):
            require(key in level, f"{key} absent from {folder}")
for name in ROOT.rglob("*.md"):
    rel = name.relative_to(ROOT)
    if rel.parts[0] not in {".github", "Docs", "reference", "Unreal", "Blender", "Exports", "Resources"} and len(rel.parts) > 1:
        continue
    content = name.read_text(encoding="utf-8")
    for href in re.findall(r"\]\(([^)]+)\)", content):
        if href.startswith(("https://", "#")):
            continue
        path = (name.parent / href.split("#")[0]).resolve()
        require(ROOT in path.parents and path.exists(), f"{rel} -> {href}")
    for key in re.findall(r"\b(?:SH|ICE|LFT|ORB|COR|END)-\d{2,}\b", content):
        require(key in assets, f"{rel} -> {key}")
refs = json.loads((REF / "catalog.json").read_text(encoding="utf-8"))
require(len({r["id"] for r in refs}) == len(refs), "Duplicate references")
local_count = 0
for scene in SCENES:
    require(any(r["scene"] == scene for r in refs), scene)
for r in refs:
    key = r["id"]
    folder = r["scene"]
    require(folder in SCENES and key.startswith(SCENES[folder][1] + "-R"), key)
    require(set(r["ids"].split()) <= set(assets) and r["ids"], key)
    for field in ["page", "url"]:
        url = urlsplit(r[field])
        require(url.scheme == "https" and url.hostname and not url.username, key)
    file = REF / r["local"]
    require(file.parent == REF / folder / "local" and file.stem == key, key)
    if file.is_file():
        require(file.stat().st_size > 1024, file)
        local_count += 1
for name, expected in render().items():
    require(name.read_text(encoding="utf-8") == expected, f"Regenerate {name} via Tools/boards.py")
print(f"OK: {len(assets)} tasks, {len(shot_ids)} shots, {len(SCENES)} scenes, {len(refs)} refs ({local_count} local), docs and boards")
