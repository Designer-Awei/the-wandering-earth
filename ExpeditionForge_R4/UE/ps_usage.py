"""Validate and persist per-instance cook flags only in the standalone export copy."""
from core import *
import re
ml=u.MaterialEditingLibrary
def targets():
    rows=set()
    for f in [*(B/'Logs').glob('Game_*.log'),*(B/'CineLab/reports').glob('render*.log')]:
        for m in re.finditer(r'Material (/Game/[^ ]+) missing usage flag (\w+)',f.read_text('utf8',errors='replace')):
            rows.add((m[1].split('.')[0],m[2]))
    return sorted(rows)
def run():
    assert E==(B/'QA/Studio/PolarShift').resolve(),E
    out=[]
    for p,k in targets():
        assert p.startswith(('/Game/TWE/Environment/Materials/',BASE+'/')),p
        ins=load(p,u.MaterialInstanceConstant)
        mode={'Nanite':u.MaterialUsage.MATUSAGE_NANITE,'InstancedStaticMeshes':u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES}[k]
        item=dict(asset=p,usage=k,enabledBefore=ml.has_material_usage(ins,mode),overrideBefore=ml.has_material_usage_override(ins,mode))
        if ARG!='verify':
            # UE5.9 supports per-instance usage. No material graph, parent or texture is altered.
            ml.set_material_usage_override(ins,mode,True,True)
            ml.update_material_instance(ins)
            assert AS.save_loaded_asset(ins,only_if_is_dirty=False)
        item.update(enabledAfter=ml.has_material_usage(ins,mode),overrideAfter=ml.has_material_usage_override(ins,mode))
        assert item['enabledAfter'] and item['overrideAfter'],item
        out.append(item)
    return out
