from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

sys.path.insert(0,str(B/'UE'))
def study(d):
    assert SITE=='simulation' and ROOT==H/'Build/Sim'
    from ps_b4warm import run as configure
    d['data']=configure()
    stamp(d['data']['after'])
run(study)

