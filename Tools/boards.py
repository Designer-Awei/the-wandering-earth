"""Build the browsing pages offline from reference/catalog.json. No network access."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference"
SCENES = {
  "01-Ice": [
    "冰原远征",
    "ICE",
    "窗内结霜，窗外是风雪中的巨型设施。",
    "S01–S02"
  ],
  "02-Lift": [
    "天梯危机",
    "LFT",
    "锁扣松开后，靠窗框与云层的相对运动表达上升。",
    "S03–S04"
  ],
  "03-Orbit": [
    "地球之外",
    "ORB",
    "手松开扶栏，地球的弧面占据视野。",
    "S05"
  ],
  "04-Core": [
    "行星之心",
    "COR",
    "从检修平台看向转子，光与运动由下向上传递。",
    "S06–S07"
  ]
}


def render():
    entries = json.loads((REF / "catalog.json").read_text(encoding="utf-8"))
    pages = {}
    for folder, (title, code, intro, shots) in SCENES.items():
        md = f"# {title} · {shots}\n\n{intro}\n\n"
        md += f"[所有图板](../README.md) · [关卡任务](../../Docs/Levels/{folder}.md) · [资产表](../../Docs/Assets/Register.csv)\n\n"
        for r in entries:
            if r["scene"] != folder:
                continue
            md += "## {id} · {name}\n\n[![{name}]({url})]({page})\n\n".format(**r)
            md += "[{source}]({page}) · [原图]({url}) · `{ids}`\n\n{note}\n\n".format(**r)
        pages[REF / folder / "README.md"] = md.rstrip() + "\n"
    template = (ROOT / "Tools" / "gallery.html.in").read_text(encoding="utf-8")
    data = json.dumps([SCENES, entries], ensure_ascii=False).replace("<", "\\u003c")
    pages[REF / "index.html"] = template.replace("/*DATA*/", data)
    return pages


if __name__ == "__main__":
    for path, body in render().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body.encode("utf-8"))
        print(path.relative_to(ROOT))
