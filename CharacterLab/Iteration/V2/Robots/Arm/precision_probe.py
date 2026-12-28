"""Prepare a test copy with high-precision, algebraically identical FBX relative bind matrices.

This is a strictly local import compatibility probe, never an in-place FBX rewrite.
The Blender exporter stores float32 products in FBX float64 Transform blocks.
Use cached TransformLink and the mesh's own BindPose, both unmodified, as input.
The resulting Transform remains the exact inverse link times mesh binding.
"""
from bind_check import *
import struct
def make(path):
    source=path.read_bytes()
    assert source.startswith(b'Kaydara FBX Binary') and struct.unpack_from('<I',source,23)[0]==7400
    bind,clusters,mesh=parse_bind(path)
    result=bytearray(source)
    changed=0
    def payload(m):
        return b'Transformd'+struct.pack('<III',16,0,128)+struct.pack('<16d',*m.T.ravel())
    for key,links in clusters.items():
        previous=payload(links['Transform'])
        if source.count(previous)!=1:raise ValueError('Expected one direct matrix for '+key)
        target=payload(np.linalg.inv(links['TransformLink'])@bind[mesh])
        if target==previous:continue
        assert len(previous)==len(target)
        pos=source.index(previous)
        result[pos:pos+len(target)]=target
        changed+=1
    assert len(result)==len(source)
    target=ROOT/'Cache'/'Precision'/path.name
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(result)
    report=audit(target)
    assert report['max_residual']['closure_mm']<1.e-8
    (target.parent/'bind_check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Test copy',target.name,'count',changed,report['max_residual'])
if __name__=='__main__':make(ROOT/'SK_RBT_ARM_01.fbx')

