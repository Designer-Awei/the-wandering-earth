"""Entry for laboratory commands. Select an explicitly named module in this directory."""
from pathlib import Path
import os,time,sys,traceback,json,importlib
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent
sys.path.insert(0,str(Q))
from b4_workspace import PROJ,T
sys.path.insert(1,str(Q/'Modules'))
sys.path.insert(2,str(T))
import unreal as u
t0=time.monotonic();tag=os.environ['POLAR_TAG'];which=os.environ['B4_STAGE'];job=os.environ['POLAR_ACTION'];arg=os.environ['POLAR_ARG']
proj=Path(os.environ['POLAR_PROJECT']).resolve();report=Q/'Reports'/(tag+'.json')
assert proj==PROJ[which] and proj.is_relative_to(Q)and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==proj.parent
def record(status,data=None,exc=''):
    report.write_text(json.dumps(dict(status=status,project=which,engine=u.SystemLibrary.get_engine_version(),job=job,arg=arg,elapsed_s=round(time.monotonic()-t0,3),exc=exc,data=data),ensure_ascii=False,allow_nan=False,indent=1),'utf8')
try:
    record('start')
    eng=importlib.import_module('b4_'+job)
    if os.environ['B4_PIE']=='1':eng.start(record)
    else:record('ok',eng.run())
except Exception:
    record('failed',exc=traceback.format_exc())
    u.log_error(traceback.format_exc())
