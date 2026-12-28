from pathlib import Path
import sys,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import hardkit as h
args=sys.argv[sys.argv.index('--')+1:]
for step in args:
    if step.startswith('export'):
        selection=step.split(':')[1:]
        h.export(['SM_PS_'+k for k in selection])
    else:importlib.import_module(step).run()
