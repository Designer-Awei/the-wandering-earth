"""Local editor convenience entry. Explicit opt-in to each build / test / still stage.
Only run on the editor's main thread in a dedicated local editor instance.
"""
from pathlib import Path
import traceback
import unreal as u
import os,runpy,sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
def invoke(unit):
    runpy.run_path(str(root/(unit+'.py')),run_name='__main__')
try:
    if os.getenv('TWE_PLAYER')=='1':
        invoke('ue_boarding')
    if os.getenv('TWE_LEVELS'):
        invoke('ue_build')
    if os.getenv('TWE_CHECK'):
        invoke('ue_routes')
    u.log('TWE_STUDIO_READY')
    if os.getenv('TWE_STILLS'):
        invoke('ue_stills')
except Exception:
    u.log_error('TWE_STUDIO_FAILED '+traceback.format_exc())
    raise
