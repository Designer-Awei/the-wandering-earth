"""Project sharp and raised CAD features for preflight inspection. Diagnostic, not a model texture."""
from inspectcad import *
import cv2 as cv
cv.setNumThreads(2)
cv.ocl.setUseOpenCL(False)
def edges_to_check(name,verts,fs):
    m=trimesh.Trimesh(verts,fs,process=True)
    bends=m.face_adjacency_angles
    picks=m.face_adjacency_edges[bends>.39]
    e=m.vertices[picks]
    width=640;height=532
    out=np.full((height,width*3,3),255,np.uint8)
    for i in range(3):
        ix=[j for j in range(3) if j!=i]
        if i==0:ix=[1,2]
        if i==1:ix=[0,2]
        if i==2:ix=[0,1]
        xy=e[:,:,ix];xy=xy-xy.min((0,1))
        ext=xy.max((0,1));f=min((width-18)/ext[0],(height-35)/ext[1])
        xy=(xy-ext*.5)*f*np.asarray([1,-1])+np.asarray([width*.5+i*width,height*.5+9])
        cv.polylines(out,np.rint(xy).astype(np.int32),False,(35,35,35),1,cv.LINE_AA)
        cv.putText(out,name+'  '+'xyz'[i],(5+width*i,22),0,.61,(20,20,164),2,cv.LINE_AA)
    return out
if __name__=='__main__':
    batch=[]
    with np.load(ROOT/'Cache'/'ArmShell_source.npz') as f:
        for i,k in enumerate(('base','table','spar','elbow','roll','bend','flange','spring','rod')):
            p=f['p'][f['part']==i].reshape(-1,3)
            datum=np.array(json.loads((ROOT/'Cache'/'coats.json').read_text())['parts'][i]['matrix'])
            v=(p-datum[:3,3])@datum[:3,:3]
            batch.append(edges_to_check(k,v,np.arange(len(v)).reshape(-1,3)))
            if i%3==2:
                (ROOT/'QA'/f'relief_{i//3}.png').write_bytes(cv.imencode('.png',np.concatenate(batch,axis=0))[1])
                batch=[]

