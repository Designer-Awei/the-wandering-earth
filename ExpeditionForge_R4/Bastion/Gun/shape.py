"""Batch geometry entry. Blender background only."""
from pathlib import Path
import sys,bpy,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
assert bpy.app.background
makers={'BGFoot':('mounts','foot'),'BGYaw':('mounts','yaw'),'BGPitch':('elevator','pitch'),'BGCell':('elevator','cell'),
        'BGSlide':('limb','slide'),'BGCockpit':('operator7','cockpit'),'BGReady':('operator7','ready'),
        'BGNeedle':('operator7','needle'),'BGHandles':('operator7','handles')}
if __name__=='__main__':
    pin()
    for key in (sys.argv[sys.argv.index('--')+1:] or list(makers)):
        mod,fn=makers[key]
        o=getattr(importlib.import_module(mod),fn)();assert o.key==key
        o.finish()
