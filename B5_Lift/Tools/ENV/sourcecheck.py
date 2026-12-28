"""Reopen every selected .blend without scripts, confirm local data and transforms."""
import bpy
from mathutils import Vector
import os
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).resolve().parent / "Data"
GROUPS = os.getenv("TWE_MEASURE", "SH,ICE,LFT,ORB,COR").split(",")
def read_one(path):
    manifest = json.loads(path.read_text(encoding="utf8"))
    filename = ROOT / manifest["source"]
    bpy.ops.wm.open_mainfile(filepath=str(filename), load_ui=False, use_scripts=False)
    assert not bpy.data.libraries, filename
    images = 0
    for image in bpy.data.images:
        if image.source != 'FILE' or image.packed_file or not image.filepath:
            continue
        location = Path(bpy.path.abspath(image.filepath)).resolve()
        assert (image.filepath.startswith('//') and location.is_relative_to(ROOT) and location.is_file()), (filename, image.filepath)
        images += 1
    assert bpy.context.scene.unit_settings.system == "METRIC"
    sockets = 0
    for item in manifest["instances"]:
        label = item["label"]
        obj = bpy.data.objects.get(label)
        assert obj and obj.type == "MESH" and obj.get("TWE_mesh") == item["key"], (filename, label)
        assert (obj.parent.name if obj.parent else None) == item["parent"], (filename, label, "parent")
        assert (obj.location-Vector(item["p"])).length < .002, (filename, label, "position")
        definition = manifest["meshes"][item["key"]]
        assert [m.name for m in obj.data.materials] == ["MAT_" + s for s in definition["slots"]], (filename,label,"slots")
        helpers = [c for c in obj.children if c.type == 'EMPTY']
        assert len(helpers) == len(definition["sockets"]), (filename, label, "sockets")
        for key, point in definition["sockets"].items():
            assert any(empty.name.split(".")[0] == key and (empty.location-Vector(point)).length<.001
                       for empty in helpers), (filename, label, key)
            sockets += 1
    return dict(asset=manifest["code"], objects=len(manifest["instances"]), meshes=len(manifest["meshes"]),
                sockets=sockets, relative_images=images)
report = [read_one(p) for p in sorted(DATA.glob("*-??.json")) if p.stem.split('-')[0] in GROUPS]
assert report
target = ROOT / "Unreal" / "Saved" / "EnvImport" / "sources.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(report,indent=1)+"\n",encoding="utf8")
print("TWE_ALL_SOURCES",len(report),{k:sum(r[k] for r in report) for k in report[0] if k!='asset'})
