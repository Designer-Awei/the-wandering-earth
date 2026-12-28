from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def go(d):
    assert SITE=='stage' and ROOT==H/'Build/Stage'
    plan=read(W/'Audit/B5Paths.json')
    g=read(W/'Audit/StageGraph_Graph.json')
    assert g['actual']==442 and not any(g[k] for k in ['extra','missing','redirected'])
    assert read(L/'DonorRide.json')['status']=='ok'
    end=W/'PolarShift_R4/Content'
    assert (end.parent/'PolarShift.uproject').is_file() and (end/'Polar/Maps/L_Orbit.umap').is_file()
    file=lambda p:end/(p[6:]+('.umap'if p==DEST else '.uasset'))
    assert all(file(k).is_file() for k in plan['reuse'])
    assert all(not file(k).exists()for k in plan['migrate'])
    REG.wait_for_completion()
    opts=u.MigrationOptions()
    opts.set_editor_property('prompt',False)
    opts.set_editor_property('ignore_dependencies',False)
    assert 'SKIP'in str(get(opts,'asset_conflict')).upper()
    d.update(source=DEST,destination=str(end),settings=str(opts))
    stamp('AssetTools native map migration with dependency traversal and skip existing')
    d['api']=str(TOOLS.migrate_packages([DEST],end.as_posix()+'/',opts))
    d['missing']=[p for p in plan['migrate']if not file(p).exists()]
    d['added']=len(plan['migrate'])-len(d['missing'])
    stamp('Migration complete '+str(d['added']))
    assert not d['missing'],d['missing'][:4]
run(go)
