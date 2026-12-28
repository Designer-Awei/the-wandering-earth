from run_lift import *
rollback=H/'Rollback'/'Before_B4'
def preserve():
    files={}
    items=['PolarShift.uproject','README.md','Play_UE59.cmd','Config','Content','Credits','Docs']
    for folder,root in [(E,items),(B,['UE','guide_charts.py','transit_ui.py','host.py','Art/Visor'])]:
        for x in root:
            base=folder/x
            for src in (base.rglob('*')if base.is_dir()else[base]):
                if not src.is_file()or any(k in src.parts for k in ('__pycache__',)):continue
                assert src.resolve().is_relative_to(folder)
                rel=src.relative_to(W)
                dst=rollback/rel
                dst.parent.mkdir(exist_ok=True,parents=True)
                if not dst.exists():shutil.copy2(src,dst)
                h=digest(src)
                assert h==digest(dst),rel
                files[rel.as_posix()]=h
    write(H/'Audit'/'Before_B4.json',dict(location=str(rollback),hashes=files))
    print('Sealed',len(files),flush=True)
def stage():
    source=read(H/'Audit'/'Zipped.json')['files']
    for p,h in source.items():
        f=STAGE/p;assert f.resolve().is_relative_to(STAGE)
        f.parent.mkdir(parents=True,exist_ok=True)
        if not f.exists():shutil.copy2(PROJ/p,f)
        assert digest(f)==h,p
    print('Private staging verified',len(source),flush=True)
if __name__=='__main__':stage();preserve()
