"""Explicit UE editor commandlet entry point for the TWE environment."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_assets import *
data=records()
u.log('TWE_BUILD '+str(list(data)))
if os.getenv('TWE_IMPORT','auto')!='skip':
    mats=materials(os.getenv('TWE_REFRESH')=='1')
    selected = data
    if os.getenv('TWE_IMPORT_ONLY'):
        selected = {k:data[k] for k in os.environ['TWE_IMPORT_ONLY'].split(',')}
    import_meshes(selected,mats,os.getenv('TWE_IMPORT')=='force')
    from ue_virtual import virtualize
    virtualize(selected,mats)
if os.getenv('TWE_LEVELS'):
    from ue_levels import build
    for level in os.environ['TWE_LEVELS'].split(','):
        build(level,data)
u.log('TWE_BUILD_OK')
