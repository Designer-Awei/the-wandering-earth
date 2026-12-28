from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def retarget(d):
    assert SITE=='stage'
    b=asset(LOC+'/Gameplay/LFT/BP_LFT_Traveller')
    src=dslread(b)
    pos=src.index('(fn `ReadControls`')
    func=src[pos:src.index('\n(fn `',pos+1)]
    assert 'GameplayStatics.OpenLevel' in func and func.count(LFT)==1
    func=func.replace(LFT,DEST)
    lib=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
    status=lib.call_method('Write',(path(b),func,''))
    d['warnings']=[str(r)[:282]for r in status.warnings]
    stamp('DSL warnings '+str(d['warnings'][:1]))
    assert status.revision
    assert BL.compile_blueprint(b)and b.status==u.BlueprintStatus.BS_UP_TO_DATE,b.status
    full=dslread(b)
    assert LFT not in full and full.count(DEST)==1 and len(full)>.98*len(src)
    assert full.count('(fn `')==src.count('(fn `') and full.count('(event `')==src.count('(event `')
    assert A.save_loaded_asset(b,only_if_is_dirty=False)
    exposes(b,d)
run(retarget)
