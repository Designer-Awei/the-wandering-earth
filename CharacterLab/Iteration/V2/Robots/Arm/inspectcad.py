from pathlib import Path
import sys,os,json
ROOT = Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT.parents[2]/'Art'/'preplib'),str(ROOT.parents[2]/'Lib')]
sys.dont_write_bytecode=True
import numpy as np, trimesh
np.set_printoptions(suppress=True, precision=4)
sources=ROOT/'Cache'/'Upstream'/'abb_irb6700_support'
def read(stl):
    return trimesh.load_mesh(stl, process=True)
def info(m):
    b=np.round(m.bounds*1000).astype(int)
    return f'{len(m.faces)}f {b[0].tolist()}-{b[1].tolist()}'
if __name__=='__main__':
    for stl in sorted(sources.rglob('*.stl')):
        m = read(stl)
        print(stl.stem,info(m),stl.open('rb').read(80).strip(b'\0')[:52])
        parts=sorted(m.split(only_watertight=False,repair=False), key=lambda m:-len(m.faces))
        print(len(parts),'components ',','.join(info(t) for t in parts[:9] if len(t.faces)>30) if len(parts)>1 else '')
    print('\n'.join(x.strip() for x in next((ROOT/'Sources').rglob('*.xacro')).read_text().splitlines() if 'joint name=' in x or '<origin' in x and '0 0 0" rpy="0 0 0' not in x or 'limit' in x))

def section(name, axis, positions, reorient=None):
    m=read(next(sources.rglob(name+'.stl')))
    m.vertices*=1000
    if reorient:m.vertices=m.vertices@reorient.T
    label='xyz'.index(axis); ay=[i for i in (0,1,2) if i!=label]
    for z in positions:
        n=np.eye(3)[label];v=trimesh.intersections.mesh_plane(m,n,n*z).reshape(-1,3)[:,ay]
        if len(v):print(f'{name:>8} {axis} {z:>5}:  {v[:,0].min():6.1f} {v[:,0].max():6.1f}    {v[:,1].min():6.1f} {v[:,1].max():6.1f}')
def cut(name,axis,pos):
    m=read(next(sources.rglob(name+'.stl')))
    m.vertices*=1000
    n=np.eye(3)['xyz'.index(axis)]
    sec=m.section(n,n*pos)
    print(name,'at',pos,'axis',axis)
    if sec is not None:
        for s in sorted(sec.discrete,key=lambda v:-np.max(np.ptp(v,axis=0)))[:12]:print('  ',np.round(s.min(0),1),np.round(s.max(0),1))

