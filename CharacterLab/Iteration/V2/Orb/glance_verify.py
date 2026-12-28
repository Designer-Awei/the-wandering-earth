import sys,os,json,pathlib
sys.path.insert(0,os.path.abspath('../../Lib'))
import numpy as np
d=np.load('glance_data.npz')
j=json.load(open('../QA/ORB_bake.json',encoding='utf8'))
def pts(k):return np.array([r['pose'][k]for r in j])
eye=pts('eye')
tag=d['tag']
allv=d['pts'].astype(float)-eye[:,None,:]
cut=allv[:,d['cut']]
L=allv[:,d['hand']]
R=allv[:,np.array([g.startswith('R_')and any(x in g for x in ('Wrist','thumb','index','middle','ring','pinky'))for g in tag])]
def axes(y,p):
 y,p=np.deg2rad(y),np.deg2rad(p)
 cy,sy=np.cos(y),np.sin(y)
 cp,sp=np.cos(p),np.sin(p)
 f=np.stack([sy*cp,-cy*cp,-sp],axis=-1)
 r=np.stack([-cy,-sy,np.zeros_like(cy)],axis=-1)
 v=np.cross(r,f)
 return np.stack([r,v,f],axis=1)
def uv(v,m):
 d=np.einsum('ijk,iak->ija',v,m)
 u=d[:,:,0]/np.maximum(1.e-8,d[:,:,2])*(17/18)
 w=d[:,:,1]/np.maximum(1.e-8,d[:,:,2])*(17/18)*(16/9)
 extent=np.maximum(np.abs(u),np.abs(w))
 return u,w,extent
def angles(f):
 y=np.degrees(np.arctan2(f[:,0],-f[:,1]))
 p=np.degrees(np.arctan2(-f[:,2],np.hypot(f[:,0],f[:,1])))
 return y,p
def stats(y,p,times=None):
 m=axes(y,p)
 c=uv(cut,m)[2].min(axis=1)
 l=uv(L,m)[2]
 r=uv(R,m)[2]
 if times is None:times=[1,5,10,14,16,18,20,22,24,26,29,31,33,36,39,43,46,50,56,63,75,85,102,127,138,151]
 print('t yaw pitch cut_min hands_l hands_r')
 for t in times:
  i=t-1
  print(t,round(y[i],1),round(p[i],1),round(c[i],2),round(np.mean(l[i]<1),2),round(np.mean(r[i]<1),2))
 print('worst cut',c.min(),c.argmin()+1)
t=np.arange(1,152)
def smooth(a,b):
 u=np.clip((t-a)/(b-a),0,1)
 return u*u*u*(10+u*(6*u-15))
fy,fp=angles(pts('target')-eye)
def camcurve(start=31.,entry=25.5,coast=34.,yaw1=7.,yaw2=69.,pitch2=39.):
 y=start+(fy[110]-start)*smooth(yaw1,yaw2)
 p=entry+(coast-entry)*smooth(1,pitch2)+(fp[110]-coast)*smooth(46.,101.)+(fp[-1]-fp[110])*smooth(128,151)
 return y,p
y,p=camcurve(33.6,25.,37.6,12.,81.,30.)
m=axes(y,p)
out=[]
for i,row in enumerate(j):
 pose=dict(row['pose'])
 pose['up']=[0.,0.,1.]
 pose['target']=(eye[i]+m[i,2]).round(9).tolist()
 pose["lens_mm"]=17.
 out.append({"frame":row["frame"],"pose":pose})
c=uv(cut,m)[2].min(axis=1)
lhs=uv(L,m)[2]
rhs=uv(R,m)[2]
ang=np.rad2deg(np.arccos(np.clip(np.einsum('ij,ij->i',m[:-1,2],m[1:,2]),-1,1)))*30.
frac=np.mean(lhs<1,axis=1)
rfrac=np.mean(rhs<1,axis=1)
print('release visibility',frac[:26],'max in hand 1..22',lhs[:22].max())
print('cut min',c.min(),'max optical speed',ang.max())

def seam_margin():
 # Clip all source cut-line segments to the view frustum, expanded by a
 # measured fractional safety margin. Normals use positive forward depth.
 e=allv[:,d['edges']]
 loc=np.einsum('tfij,tkj->tfik',e,m)
 x,y,z=loc[:,:,:,0]*(17/18),loc[:,:,:,1]*(17/18)*(16/9),loc[:,:,:,2]
 def feasible(b):
  cond=np.stack((z-.01,b*z+x,b*z-x,b*z+y,b*z-y),axis=-1)
  A=cond[:,:,0,:]
  delta=cond[:,:,1,:]-A
  inv=-A/np.where(delta!=0,delta,1.)
  low=np.maximum(np.max(np.where(delta>0,inv,0.),axis=-1),0.)
  high=np.minimum(np.min(np.where(delta<0,inv,1.),axis=-1),1.)
  return (low<=high)&(np.all((delta!=0)|(A>=0),axis=-1))
 lo,hi=0.,2.
 for i in range(32):
  b=.5*(lo+hi)
  if feasible(b).any():hi=b
  else:lo=b
 return int(feasible(1.).sum()),lo
nseg,edge_margin=seam_margin()
print("edge",edge_margin,"endpoints",nseg,flush=True)
assert nseg==0 and c.min()>1. and lhs[:22].max()<1.
qa={"asset":"FP_Object_106","vertices":4830,"duration_frames":151,
    "fps":30,"sensor_fit":"HORIZONTAL","lens_mm":17,"sensor_mm":36,
    "screen_aspect":[16,9],"camera":"original eye, level horizon, minimum jerk direction curves",
    "cut_vertices":len(d['cut']),"cut_edges":len(d['edges']),
    "cut_edge_view_intersections":nseg,"edge_min_half_extent":edge_margin,
    "edge_vertex_min_half_extent":float(c.min()),
    "visible_all_left_hand_vertices_through_frame":int(np.where(frac<1)[0][0]),
    "peak_frame_angle_deg":float(ang.max()/30),"peak_optical_speed_deg_s":float(ang.max()),
    "exposure_camera_direction_variance":float(np.max(abs(m[101:127]-m[101]))),
    "first_hand_update":frac[:27].round(4).tolist(),
    "body_source":"Tests/ORB_pose.blend","pose_source":"QA/ORB_bake.json"}
pathlib.Path("ORB_glance.json").write_text(json.dumps(out,indent=2)+"\n")
pathlib.Path("ORB_glance_qa.json").write_text(json.dumps(qa,indent=2)+"\n")
print(qa)

