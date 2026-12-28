"""Move only validated, private 07A revisions into authoring paths. This does not invoke Unreal."""
from b4_numeric import *
import shutil
F=Q/'Corrections';O=F/'Before'
files={
    'b4_apron.py':F/'Sleeve/b4_apron.py',
    'Actions/Apron.npz':F/'Sleeve/Apron.npz',
    'Actions/FBX/SK_PS_Arctic07A_Lens.fbx':F/'Sleeve/FBX/SK_PS_Arctic07A_Lens.fbx',
    'b4_motion.py':F/'Boot/b4_motion.py',
    'Actions/Board.npz':F/'Boot/Board.npz',
    'Actions/FBX/AN_SH07A_Board.fbx':F/'Boot/FBX/AN_SH07A_Board.fbx',
    'Actions/Timing.json':F/'Boot/Timing.json'}
def promote():
    p=read(F/'Boot/Readback.json');q=read(F/'Sleeve/Readback.json');m=read(F/'Sleeve/Sleeve.json')
    assert p['other_peak']==0 and len(p['nonzero'])==8 and max(q['morph_delta'].values())==0.
    assert not any(a['observed']for a in m['probes'].values())
    assert all(not read(F/'Boot'/(k+'-boots.json'))['hits']for k in ('Team_Main30','Team_Main60','pose60'))
    old=read(O/'Actions/Timing.json');new=read(F/'Boot/Timing.json')
    assert set(old)==set(new) and all(old[k]==new[k]for k in old if k!='Board')
    assert old['Board']['sha256']==p['before'] and new['Board']['sha256']==p['revised']
    assert sha(files['Actions/FBX/SK_PS_Arctic07A_Lens.fbx'])==q['revised']
    assert sha(files['Actions/FBX/AN_SH07A_Board.fbx'])==p['revised']
    assert sha(files['Actions/Apron.npz'])==m['target']
    manifest={}
    for k,f in files.items():
        a,b=Q/k,O/k
        assert a.resolve().is_relative_to(Q)and b.resolve().is_relative_to(O)and f.resolve().is_relative_to(F)
        assert a.is_file() and b.is_file()and f.is_file()and sha(a)==sha(b),k
        manifest[k]={'before':sha(b),'staged':sha(f)}
    done=[]
    try:
        for k,f in files.items():
            a=Q/k;temp=a.with_name(a.name+'.revision')
            shutil.copyfile(f,temp)
            assert sha(temp)==manifest[k]['staged']
            temp.replace(a);done.append(k)
        for k in files:assert sha(Q/k)==manifest[k]['staged']
        save(F/'Applied.json',manifest)
    except BaseException:
        for k in done:shutil.copyfile(O/k,Q/k)
        raise
    print('applied',len(done),p['revised'],q['revised'])
if __name__=='__main__':promote()
