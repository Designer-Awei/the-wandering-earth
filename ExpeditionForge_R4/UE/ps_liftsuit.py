"""Import the tested 07A animations and clothes into the game project.
The generator uses the project's existing 70-bone SH skeleton and Arctic
materials. Re-import is explicitly limited to the B4/Characters subtree.
"""
from core import *
THIS=B/'RigLab/B4'
def run():
    assert E==W/'PolarShift_R4'
    sys.path.insert(0,str(THIS))
    import b4_assets as kit
    assert kit.ROOT07==BASE+'/B4/Characters/SH07A'
    meta=read(THIS/'Actions/Timing.json')
    src=THIS/'Actions/FBX'
    sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    motions={item['asset']:item['sha256']for item in meta.values()}
    assert all(sha(src/(item+'.fbx'))==hash0 for item,hash0 in motions.items())
    assert all((src/(item.split('/')[-1]+'.fbx')).is_file()for item in [kit.CLOTH,kit.LENS,kit.ARMOR])
    skel_path=E/'Content'/(SKEL[6:]+'.uasset')
    original=E/'Content/Polar/Character/SK_PS_Arctic.uasset'
    assert skel_path.exists() and original.exists()
    fingerprint=sha(skel_path),sha(original)
    out=kit.run()
    for k in ('suit','lens'):
        if k in out:
            assert all(name in out[k]['morphs'] for name in kit.SHAPES)
            assert out[k]['skeleton'].startswith(SKEL+'.')
    for k,anim in out.get('motion',{}).items():
        assert abs(anim['duration']-meta[k]['seconds'])<=.034
        assert anim['sha']==meta[k]['sha256']
    assert (sha(skel_path),sha(original))==fingerprint
    out.update(referencePose=fingerprint[0],model=fingerprint[1])
    return out
