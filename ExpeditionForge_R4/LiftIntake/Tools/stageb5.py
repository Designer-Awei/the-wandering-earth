from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
"""Perform the move in the temporary UE project only. These files never
replace TWE or other project content. Archive and game manifests are checked
again before native AssetTools migration."""
def change(d):
    assert SITE=='stage'and ROOT==H/'Build/Stage'
    work=read(W/'Audit/B5Paths.json')
    reg={};registry(reg)
    trans=work['move']
    source=LFT
    assert set(reg['refs'])==set(work['mapping'])
    assert not (ROOT/'Content/Polar').exists()
    # Preload referencers to let the editor repair soft links in this staging project.
    jobs=[];inputs={}
    for k in work['rebind']:
        if k!=TR:asset(k)
    
    for k,dest in sorted(trans.items(),key=lambda kv:(kv[0]==source,kv[0])):
        old=u.load_object(None,k+'.'+k.rsplit('/',1)[-1])
        assert old and path(old).split('.')[0]==k,k
        inputs[k]=old
        folder,name=dest.rsplit('/',1)
        jobs.append(u.AssetRenameData(old,folder,name))
    stamp('staged '+str(len(jobs))+' ready, sequence editor soft path remap')
    ok=TOOLS.rename_assets(jobs);d['accepted']=str(ok)
    stamp('returned: '+str(ok))
    d['moved']={k:path(obj).split('.')[0]for k,obj in inputs.items()if obj}
    d['notRenamed']=[k for k in trans if d['moved'].get(k)!=trans[k]]
    assert not d['notRenamed'],d['notRenamed'][:4]
    dirty=u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    d.update(saved=str(dirty))
    stamp('saved '+str(dirty)+' count '+str(len(d['moved'])))
run(change)
