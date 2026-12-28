"""Blender-only export of the private 07A entry revision. Never writes outside Corrections."""
from pathlib import Path
import sys
Q=Path(__file__).resolve().parent;f=Q/'Corrections/Boot'
sys.path[:0]=[str(f),str(Q)]
import b4_motion as motion
assert Path(motion.__file__).resolve()==f/'b4_motion.py'
import b4_bake as bb
bb.SRC=f;bb.FILES=f/'FBX';bb.FILES.mkdir(exist_ok=True)
assert bb.series==motion.series
bb.save(f/'Timing.json',bb.read(Q/'Corrections/Before/Actions/Timing.json'))
bb.export(['Board'])
