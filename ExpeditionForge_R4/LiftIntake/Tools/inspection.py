from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def inspect(d):
    registry(d)
    target=LFT if SITE=='source'or ARGS=='before'else DEST if SITE=='stage'or ARGS=='after'else '/Game/Polar/Maps/L_Breach'
    ind_map(target,d)
    for p in d['refs']:
        if '/Gameplay/LFT/BP_LFT_'in p or p.rsplit('/',1)[-1]in ('BP_PS_Itinerary','BP_PS_Session','BP_PS_Mode'):
            exposes(asset(p),d)
    d.update(tools=[n for n in dir(TOOLS)if any(q in n for q in ('rename','refer','migrate','redirect','duplicate'))])
run(inspect)
