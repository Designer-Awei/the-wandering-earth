import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cutdye import *
import bpy,dress
sc,r=dress.openfile()
actors=unit(sc,r)
sys.path.insert(0,str(dress.WB.parent.parent/'Tools'))
from riglib import fbx
bpy.ops.object.select_all(action='DESELECT')
r.hide_set(False);r.hide_viewport=False
fbx(r,actors,dress.D/'SK_PS_Interdictor.fbx')
print('D17',list(actors[0].data.materials.keys()))
