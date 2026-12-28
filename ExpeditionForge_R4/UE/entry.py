import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from core import *
t=time.monotonic()
def main():
    if GPU:
        for s in ('r.Streaming.PoolSize 420','r.Streaming.MaxTempMemoryAllowed 42','r.Shadow.MaxResolution 2048'):u.SystemLibrary.execute_console_command(None,s)
    import importlib
    return importlib.import_module('ps_'+ACTION).run()
try:
    dump(OUT,dict(status='started'))
    r=main()
    dump(OUT,dict(status='ok',data=r,version=u.SystemLibrary.get_engine_version(),elapsed_s=time.monotonic()-t))
except Exception:
    dump(OUT,dict(status='failed',exc=traceback.format_exc()))
    raise
