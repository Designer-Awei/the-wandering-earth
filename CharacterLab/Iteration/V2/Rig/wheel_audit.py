"""Test every mesh surface of the steering surrogate, including spokes, collars, boss, bolts and column.
Run in Blender, factory stdio. UE vertices are from GetCPUSkinnedVertices. Blender interpolated
samples use the actual evaluated mesh between baked keys rather than rerunning IK.
"""
import sys,json,math,bpy
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'Studio'),str(P/'Rig')]
from mathutils.bvhtree import BVHTree
import numpy as np
from look import palette,steering,sc
from cabin import meshdata
import motion_a as m,contact
def triangles(me):
    me.calc_loop_triangles()
    ids=np.empty(len(me.loop_triangles)*3,dtype=np.int32)
    me.loop_triangles.foreach_get('vertices',ids)
    return ids.reshape((-1,3))
def frame(o):
    a=np.array(o.matrix_world)
    return a[:3,:3],a[:3,3]
def vert(me):
    p=np.empty(len(me.vertices)*3,dtype=np.float32)
    me.vertices.foreach_get('co',p)
    return p.reshape(-1,3).astype(float)
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True);palette();wheel=steering()
    sc().frame_set(1)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    trees=[]
    for static in (True,False):
        vs=[];fs=[];names=[];n=0
        for ob in list(sc().objects):
            if ob.type not in ('MESH','FONT') or static!=(ob.parent is None):continue
            eval=ob.evaluated_get(deps)
            geo=eval.to_mesh()
            T=triangles(geo)
            a,b=frame(eval)
            points=vert(geo)@a.T+b
            vs.append((points-m.WHEEL_C)@m.wheel(0))
            fs.append(T+n);n+=len(points);names.extend([ob.name]*len(T))
            eval.to_mesh_clear()
        vs=np.vstack(vs);fs=np.vstack(fs)
        print('fixed' if static else 'rotating',len(vs),len(fs),len(set(names)),vs.min(0),vs.max(0),flush=True)
        trees.append((BVHTree.FromPolygons(vs.tolist(),fs.tolist(),all_triangles=True,epsilon=1.e-6),names,vs.min(0)-.0001,vs.max(0)+.0001))
    return trees
def hit(v,t,deg,trees):
    v=v-m.WHEEL_C
    crossings=[]
    for angle,(tree,names,lo,hi) in zip((0.,deg),trees):
        w=v@m.wheel(math.radians(angle))
        keep=np.ones(len(t),dtype=bool)
        for j in (1,2,0):
            below=w[:,j]<lo[j];above=w[:,j]>hi[j]
            if j==0 and not keep.any():break
            ids=np.flatnonzero(keep)
            sub=t[ids]
            keep[ids]=~((below[sub[:,0]]&below[sub[:,1]]&below[sub[:,2]])|(above[sub[:,0]]&above[sub[:,1]]&above[sub[:,2]]))
        if not keep.any():continue
        f=t[keep]
        unique,idx=np.unique(f,return_inverse=True)
        body=BVHTree.FromPolygons(w[unique].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
        pairs=tree.overlap(body)
        if len(pairs):crossings.extend(names[a] for a,b in pairs)
    return sorted(set(crossings))
def degrees(frame,control=False):
    if control:return (frame-1)*.5-34.
    a=math.floor(frame)
    return m.lerp(m.spin_degrees(a),m.spin_degrees(a+1),frame-a)
def save(name,n,rows,trees,extras=None):
    record=dict(name=name,fixture='Rig/../Studio/look.py::steering',unit='mm',triangle_counts=[len(tree[1])for tree in trees],evaluations=n,overlap_samples=len(rows),overlaps=rows,**(extras or {}))
    print('AUDIT',name,n,len(rows),str(rows[:3]),str(extras)[:350],flush=True)
    (P/'QA'/('Steering_'+name+'.json')).write_text(json.dumps(record,indent=2),encoding='utf8')
def ue(name,trees):
    use_control='Angle' in name
    rec,pos,faces,_=contact.dataset(name)
    assert len(pos)==(137 if use_control else 151)
    issues=[]
    for i,arr in enumerate(pos):
        v=arr[:,[1,0,2]].astype(float)*np.array([-.01,-.01,.01])
        deg=degrees(i+1,use_control)
        bad=hit(v,faces,deg,trees)
        if bad:issues.append(dict(frame=i+1,angle=deg,parts=bad))
    save(name,len(pos),issues,trees,dict(vertex_sha256=rec.get('vertex_sha256'),method=rec.get('kind')))
def sub(trees,control=False,k=4):
    bpy.ops.wm.open_mainfile(filepath=str(P/'Tests'/('ICE_control.blend' if control else 'ICE_pose.blend')),load_ui=False)
    sc().frame_set(1)
    deps=bpy.context.evaluated_depsgraph_get()
    obj=next(o for o in sc().objects if o.name=='A_Spacesuit')
    tri=triangles(obj.evaluated_get(deps).data)
    n= (136 if control else 150)*k+1
    rows=[];bounds=[]
    for i in range(n):
        f=1+i/k
        sc().frame_set(1+i//k,subframe=(i%k)/k)
        val=obj.evaluated_get(deps)
        a,b=frame(val)
        v=meshdata(val)@a.T+b
        ang=degrees(f,control)
        bad=hit(v,tri,ang,trees)
        if bad:rows.append(dict(frame=f,angle=ang,parts=bad))
        lb,ub,dst=contact.ring(v*1000,tri)
        bounds.append((lb,ub,f))
        if i%150==0:print('sample',i,n,min(bounds),flush=True)
    worst=min(bounds)
    save('Blender_Angle' if control else 'Blender_ICE',n,rows,trees,dict(subsamples_per_interval=k,triangles=len(tri),worst_lower_bound_mm=worst[0],minimum_upper_bound_mm=min(b[1] for b in bounds),worst_frame=worst[2]))
if __name__=='__main__':
    trees=setup()
    for arg in sys.argv[sys.argv.index('--')+1:]:
        if arg.startswith('Blender'):sub(trees,'Angle' in arg)
        else:ue(arg,trees)

