"""Evaluate LOD0 surface data from UE in the moving Blender fixture frame.
Bounds are used only for rejecting distant triangles. BVH tests use all remaining faces.
"""
import sys, json, math, os, hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'Studio'),str(P/'Rig')]
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from wheel_audit import vert, triangles, frame
import contact,production
def collect(root,dg):
    inverse=np.linalg.inv(np.array(root.evaluated_get(dg).matrix_world))
    vv=[];tt=[];objects=[];n=0
    for ob in [root]+list(root.children_recursive):
        if ob.type not in ('MESH','FONT','CURVE') or ob.hide_render:continue
        fo=ob.evaluated_get(dg);d=fo.to_mesh()
        T=triangles(d)
        if not len(T):fo.to_mesh_clear();continue
        M=inverse@np.array(fo.matrix_world)
        points=vert(d)@M[:3,:3].T+M[:3,3]
        vv.append(points);tt.append(T+n);n+=len(points)
        objects.extend([ob.name]*len(T))
        fo.to_mesh_clear()
    vs=np.vstack(vv);fs=np.vstack(tt)
    return BVHTree.FromPolygons(vs.tolist(),fs.tolist(),all_triangles=True,epsilon=.000001),objects,vs.min(0)-.0001,vs.max(0)+.0001
def overlap(v,f,tree):
    geom,parts,lo,hi=tree
    available=np.arange(len(f),dtype=np.int32)
    for k in (2,1,0):
        under=v[:,k]<lo[k];over=v[:,k]>hi[k]
        i,j,s=f[available].T
        available=available[~((under[i]&under[j]&under[s]) | (over[i]&over[j]&over[s]))]
        if not len(available):return []
    indices,local=np.unique(f[available],return_inverse=True)
    body=BVHTree.FromPolygons(v[indices].tolist(),local.reshape(-1,3).tolist(),all_triangles=True)
    hits=geom.overlap(body)
    return sorted(set(parts[a] for a,b in hits))
def audit(z,draft=False):
    path=production.defpath(z) if draft else production.apath(z)
    production.read(path)
    s=bpy.data.scenes[z+'_TP'];production.scene_set(s);s.frame_set(1)
    rigs=[o for o in s.objects if o.get('character_fixture')]
    assert rigs
    dg=bpy.context.evaluated_depsgraph_get()
    variables=[''] if z=='LFT' else ['','_FP']
    raw={x:contact.dataset(z+x) for x in variables}
    for rec,v,t,_ in raw.values():assert len(v)==s.frame_end
    data={'scene':path.relative_to(P).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'samples':s.frame_end,'source':'UE GetCPUSkinnedVertices LOD 0','rigs':{},'overlaps':[], 'meshes':{suf or 'body':v[0]['vertex_sha256'] for suf,v in raw.items()}}
    caches={};floor={};caps=[]
    for idx in range(s.frame_end):
        s.frame_set(idx+1)
        if idx==0 or (z=='FPS_Swap' and 14<=idx<=26):
            caches={r.name:collect(r,dg) for r in rigs}
            data['rigs'][idx+1]={k:len(v[1]) for k,v in caches.items()}
        for suf,(rec,vertices,faces,regions) in raw.items():
            world=vertices[idx][:,[1,0,2]].astype(float)*np.array([-.01,-.01,.01])
            if not suf:floor[idx+1]=round(1000*float(world[:,2].min()),4)
            for root in rigs:
                R,T=frame(root.evaluated_get(dg))
                v=(world-T)@np.linalg.inv(R).T
                bad=overlap(v,faces,caches[root.name])
                if bad:data['overlaps'].append(dict(frame=idx+1,variant=suf or 'body',fixture=root.name,parts=bad))
    data['overlap_samples']=len(data['overlaps']);data['reference_floor_mm']=floor
    print('BVH',z,'overlap',data['overlap_samples'],data['overlaps'][:3],data['rigs'],'ground min',min(floor.values()),'max',max(floor.values()),flush=True)
    (P/'QA'/(('Draft_' if draft else '')+'Stage_'+z+'.json')).write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for z in args:
        if z!='draft':audit(z,'draft' in args)

