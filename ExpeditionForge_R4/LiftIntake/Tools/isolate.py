"""Prepare a local disposable working tree for failure-path tests. Project
files are regular independent copies (never links). An optional missing map is
left out at creation, never moved in the content browser or on the team drive.
"""
from run_lift import *
R=CONF['simulation'].parent
ORB=Path('Content/Polar/Maps/L_Orbit.umap')
PAD=Path('Content/Polar/B4/Maps/Levels/L_LFT.umap')
SAVE='PolarShiftR4_Verification.sav'
def verify():
    assert R.resolve()==(B/'LiftIntake/Build'/CLONE).resolve()and not R.is_symlink()
    assert not (R/'Saved'/'SaveGames'/'PolarShiftR4_Visit.sav').is_file()
def inject(kind):
    assert kind in ('nolink','all','nomap','nobook','ground')
    verify()
    excluded={'nolink':ORB,'nomap':PAD}.get(kind)
    if excluded and (R/excluded).exists():
        raise ValueError('Use a new empty temp project to omit this map. The existing file will not be deleted.')
    report={};R.mkdir(parents=True,exist_ok=True)
    st=time.monotonic()
    for f0 in ('PolarShift.uproject','Config','Content'):
        p=E/f0
        for f in (p.rglob('*')if p.is_dir()else [p]):
            if not f.is_file():continue
            rel=f.relative_to(E)
            if rel==excluded:continue
            t=R/rel
            assert t.resolve().is_relative_to(R)
            t.parent.mkdir(parents=True,exist_ok=True)
            if not t.is_file()or t.stat().st_mtime_ns!=f.stat().st_mtime_ns or t.stat().st_size!=f.stat().st_size:
                shutil.copy2(f,t)
            assert not t.samefile(f)
            report[rel.as_posix()]=t.stat().st_size
    tag=None
    save=R/'Saved/SaveGames'/SAVE
    if kind=='nobook':assert not save.exists()
    else:
        source=B/'Ground/B4/Records/B4Final03/AFinal3Cool'/('visit2_02.sav'if kind in ('nomap','ground')else'visit3_03.sav')
        save.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,save)
        tag=dict(src=str(source),sha256=digest(save))
    audit=dict(root=str(R),kind=kind,files=report,record=tag,excluded=str(excluded))
    write(H/'Audit'/('Sim_'+kind+'.json'),audit)
    write(H/'Audit'/(CLONE+'_'+kind+'.json'),audit)
    print(kind,len(report),round(time.monotonic()-st,2))
if __name__=='__main__':inject(sys.argv[1])

