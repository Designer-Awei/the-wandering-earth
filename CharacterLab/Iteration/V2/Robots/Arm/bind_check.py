"""Compute double-precision bind matrix closure directly on a binary FBX.

Run via Python 3.13 with NumPy. No Blender or import plug-in is involved.
"""
import sys, json
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[2]/'Lib'))
import numpy as np
from curve_check import read

def parse_bind(path):
    def m(array):
        return np.array(array,dtype=np.float64).reshape(4,4).T
    tree=read(path)
    nodes=tree['Objects']
    names={attr[0]:attr[1] for name,attr,sub in nodes if name=='Model'}
    mesh=next(attr[1] for name,attr,sub in nodes if name=='Model' and attr[2]=='Mesh')
    pose=next(sub for name,attr,sub in nodes if name=='Pose' and attr[2]=='BindPose')
    bind={names[sub[0][1][0]]:m(sub[1][1][0]) for kind,attr,sub in pose if kind=='PoseNode'}
    clusters={attr[1]:{key:m(value[0]) for key,value,data in sub if key.startswith('Transform')}
              for kind,attr,sub in nodes if kind=='Deformer' and attr[2]=='Cluster'}
    return bind,clusters,mesh

def audit(path):
    bind,clusters,mesh=parse_bind(path)
    mesh_world=bind[mesh]
    result={}
    for bone,cluster in clusters.items():
        relative=cluster['Transform']
        link=cluster['TransformLink']
        bind_link_error=float(np.max(np.abs(bind[bone]-link)))
        diff=np.linalg.inv(link)@mesh_world-relative
        gap=link@relative-mesh_world
        result[bone]=dict(link_residual=bind_link_error,relative_residual=float(np.max(np.abs(diff))),
                          closure_linear=float(np.max(np.abs(gap[:3,:3]))),
                          closure_mm=float(np.linalg.norm(gap[:3,3])*10.))
    assert len(result)==67
    summary=dict(file=path.name,clusters=len(result),max_residual={k:max(row[k] for row in result.values()) for k in next(iter(result.values()))},
                 by_bone=result)
    return summary
if __name__=='__main__':
    path=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'SK_RBT_ARM_01.fbx')
    report=audit(path)
    result=(ROOT/'QA' if path.parent==ROOT else path.parent)/'bind_check.json'
    result.write_text(json.dumps(report,indent=2),encoding='utf8')
    print('coverage',report['clusters'],'worst residuals',report['max_residual'])

