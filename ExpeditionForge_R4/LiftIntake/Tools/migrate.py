from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def migrate(d):
    assert SITE=='stage'and ROOT==H/'Build/Stage'
    assert read(L/'RenameMap.json')['status']=='ok' and read(L/'Swatches.json')['status']=='ok'
    assert read(L/'PathFix.json')['status']=='ok'
    a=read(H/'Audit/Aliases.json')
    roster=sorted(a['move'].values())
    g=read(L/'StageManifest.json')['refs']
    reachable={DEST}
    for _ in range(50):
        c=len(reachable)
        reachable.update(n for k in list(reachable) for n in g[k])
        if len(reachable)==c:break
    assert reachable==set(roster)|set(a['reuse'])
    assert all(q.startswith(LOC+'/')for q in roster)
    assert all(p in reachable for k in reachable for p in g[k])
    game=W/'PolarShift_R4'
    end=game/'Content'
    assert (game/'PolarShift.uproject').is_file()
    assert not any((end/'Polar/B4').rglob('*.uasset')) and not any((end/'Polar/B4').rglob('*.umap'))
    for k in a['reuse']:
        assert (end/(k[6:]+'.uasset')).is_file(),k
    opts=u.MigrationOptions()
    opts.set_editor_property('prompt',False)
    opts.set_editor_property('ignore_dependencies',True)
    assert 'SKIP' in str(get(opts,'asset_conflict')).upper()
    d['options']=str(opts)
    stamp('migrating '+str(len(roster))+' with conflicts skipped')
    REG.wait_for_completion()
    assert all(REG.get_assets_by_package_name(v)for v in roster)
    x=TOOLS.migrate_packages(roster,end.as_posix()+'/',opts)
    d['api']=str(x)
    paths=[end/(p[6:]+('.umap'if p==DEST else '.uasset'))for p in roster]
    d['missing']=[str(p)for p in paths if not p.exists()]
    d['migrated']=len(roster)-len(d['missing'])
    assert d['migrated']==len(roster),d['missing'][:5]
    stamp('destination verified '+str(d['migrated']))
run(migrate)
