exec(open('check.py',encoding='utf8').read().split('qa={}')[0])
from mathutils.bvhtree import BVHTree as Tree
from collections import Counter
sleeves=np.array([tuple(p.vertices) for p in F.data.polygons if min(abs(F.data.vertices[k].co.x) for k in p.vertices)>.337])
gear=[o for o in m if o.name in ('Object_99','Object_100')]
gear_faces=[]
tags=[]
for o in gear:
 g=[o.vertex_groups[max(v.groups,key=lambda p:p.weight).group].name for v in o.data.vertices]
 fs=[tuple(p.vertices) for p in o.data.polygons]
 gear_faces.append(fs)
 tags.append([g[x[0]] for x in fs])
def chk3(obj,faces):
 return Tree.FromPolygons(obj.tolist(),faces,all_triangles=True)
for t in [1,8,*range(14,46),48,56,64,72,82,99,112,151]:
 sc.frame_set(t)
 vv=points(F)
 arm=chk3(vv,sleeves.tolist())
 hits=Counter()
 for i,o in enumerate(gear):
  other=chk3(points(o),gear_faces[i])
  for s,k in arm.overlap(other):
   hits[(group[sleeves[s][0]],tags[i][k])]+=1
 print(t,sum(hits.values()),hits.most_common(5),flush=True)

