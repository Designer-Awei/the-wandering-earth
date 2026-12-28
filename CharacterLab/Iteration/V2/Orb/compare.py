"""Compare V1 with V2, including UE-ready rail dimensions and 120 Hz FP seam projection."""
import sys,json,hashlib,math
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;P=D.parent
sys.path[:0]=[str(P.parent/'Lib'),str(P.parent/'Rig')]
import numpy as np
from scipy.spatial.transform import Rotation
import contact
def read(p):return json.loads(p.read_text(encoding='utf8'))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(1.e-12,norm(v)[...,None])
def peak(s):
 z=np.abs(s)
 k=np.unravel_index(z.argmax(),z.shape)
 return {'value':float(z.max()),'rms':float(np.sqrt(np.mean(z*z))),'end_frame':int(k[0]+152-z.shape[0])}
def displacement(x):
 return {k:peak(1000.*norm(np.diff(x,n=i,axis=0)))for i,k in enumerate(['mm_frame','mm_frame2','mm_frame3'],1)}
def base(version):
 folder=P if version=='v2'else P.parent
 m=np.load(D/(version+'_motion.npz'))
 names=m['names'].tolist()
 xyz=m['xyz']
 q=unit(m['quat'])
 i=lambda name:names.index(name)
 def limbs(part):return xyz[:,[i('R_'+part),i('L_'+part)]]
 root=xyz[:,i('Root')]
 eyeclip=read(folder/'Orb/ORB_glance.json')
 p=np.array([row['pose']['eye']for row in eyeclip])
 y=unit(np.array([row['pose']['target']for row in eyeclip])-p)
 ang=np.degrees(np.arccos(np.clip(np.sum(y[1:]*y[:-1],axis=-1),-1,1)))*30.
 ik=np.degrees(2*np.arccos(np.clip(np.abs(np.sum(q[1:]*q[:-1],axis=-1)),0,1)))
 fp=read(folder/'Orb/ORB_glance_qa.json')
 out={'wrist':displacement(limbs('Wrist')),'elbow':displacement(limbs('Elbow')),'toe':displacement(limbs('Toe_End')),'eye':displacement(p),
      'index_distal':displacement(limbs('index_3')),'max_local_bone_deg_per_frame':peak(ik),'max_angular_bone':names[int(ik.max(axis=0).argmax())],
      'peak_optical_speed_deg_s':float(ang.max()),'min_seam_edge_margin_pct_at_30hz':100*(fp['edge_min_half_extent']-1.),
      'relative_exposure_drift_mm':{},'half_open_frame':{},'toe_speed_peak_frame':{}}
 for side in ('R','L'):
  close=xyz[101:127,i(side+'_Toe_End')]-root[101:127]
  out['relative_exposure_drift_mm'][side+'_toe']=float(norm(close-close[:1]).max()*1000)
  out['toe_speed_peak_frame'][side]=int(norm(np.diff(xyz[:,i(side+'_Toe_End')],axis=0)).argmax()+2)
  for digit in ('index','middle','ring','pinky'):
   poses=q[:,i(side+'_'+digit+'_2')]
   theta=np.degrees(2*np.arccos(np.clip(np.abs(poses@poses[0]),0,1)))
   half=theta[:26].max()*.5
   t=int(np.where(theta>=half)[0][0]); alpha=float((half-theta[t-1])/(theta[t]-theta[t-1]))
   out['half_open_frame'][side+'_'+digit]=t+alpha
 for k in ['wrist_L','wrist_R','index_L','index_R','thumb_L','thumb_R','target']:
  delta=np.asarray([row['pose'][k]for row in eyeclip])[101:127]-p[101:127]
  out['relative_exposure_drift_mm'][k]=float(1000*norm(delta-delta[:1]).max())
 return out
def dense():
 data=np.load(D/'shell_dense.npz')
 extra=np.load(D/'glance_data.npz')
 G=read(D/'ORB_glance.json')
 t=np.arange(601)/4
 k=np.minimum(t.astype(int),149)
 a=t-k
 def interp(x):return x[k]+a[:,None]*(x[k+1]-x[k])
 eye=interp(np.array([r['pose']['eye']for r in G]))
 forward=unit(interp(np.array([r['pose']['target']for r in G]))-eye)
 right=unit(np.cross(forward,[0.,0.,1.]))
 up=unit(np.cross(right,forward))
 axes=np.stack([right,up,forward],axis=1)
 shell=data['verts'].astype(float)
 edge=shell[:,extra['edges']]-eye[:,None,None,:]
 loc=np.einsum('tfij,tkj->tfik',edge,axes)
 x,y,z=loc[:,:,:,0]*(17/18),loc[:,:,:,1]*(17/18)*(16/9),loc[:,:,:,2]
 def visible(b):
  cond=np.stack((z-.01,b*z+x,b*z-x,b*z+y,b*z-y),axis=-1)
  A=cond[:,:,0,:];delta=cond[:,:,1,:]-A
  inv=-A/np.where(delta!=0,delta,1.)
  low=np.maximum(np.max(np.where(delta>0,inv,0.),axis=-1),0.)
  high=np.minimum(np.min(np.where(delta<0,inv,1.),axis=-1),1.)
  return (low<=high)&(np.all((delta!=0)|(A>=0),axis=-1))
 lo,hi=0.,2.
 for _ in range(35):
  mid=.5*(lo+hi)
  if visible(mid).any():hi=mid
  else:lo=mid
 hand=shell[:85,extra['hand']]-eye[:85,None,:]
 gl=np.einsum('tij,tkj->tik',hand,axes[:85])
 lh=np.maximum(np.abs(gl[:,:,0])*(17/18),np.abs(gl[:,:,1])*(17/18)*(16/9))/gl[:,:,2]
 assert gl[:,:,2].min()>.01 and lh.max()<1.
 assert visible(1.).sum()==0 and lo>1.10
 tri=data['triangles'];small=[]
 for i,v in enumerate(shell):
  row=[1.+i/4]
  for s in (1,-1):
   lb,ub,_=contact.rail(v*1000,tri,(s*.555,-.430,1.435),2,.47,.021)
   row.extend([lb,ub])
  small.append(row)
 low={k:min(small,key=lambda q:q[j])for k,j in [('left',1),('right',3)]}
 assert min(min(v[1],v[3])for v in small)>1.2
 p={'fps':120,'samples':601,'arm_mesh_triangles':len(tri),'aperture':'36 mm horizontal, 17 mm focal length, 16:9','visible_seams':int(visible(1.).sum()),'edge_min_outside_margin_pct':(lo-1)*100.,
    'nearest_seam_frame':1+int(np.argmax(visible(hi).any(axis=1)))/4,
    'left_glove_max_half_extent_through_frame_22':float(lh.max()),'rail_centre_xyz_m':[[.555,-.430,1.435],[-.555,-.430,1.435]],'height_m':.47,'radius_m':.021,
    'worst_rail_frame_gap_pair_lb_ub_mm':low}
 (D/'dense_rails.json').write_text(json.dumps({'summary':p,'data_frame_Llo_Lhi_Rlo_Rhi':small},indent=1))
 return p
if __name__=='__main__':
 versions={label:base(label)for label in ('v1','v2')}
 out={**versions,'dense':dense(),'bvh':read(D/'dense_bvh.json'),'fbx':read(D/'roundtrip.json')}
 out['deliverables_sha256']={p.name:h(p) for p in [P/'Tests/ORB_pose.blend',P/'Exports/Animations/ORB/AN_ORB_05_Egress.fbx',P/'QA/ORB_bake.json',D/'ORB_glance.json']}
 print(out['dense'])
 for z,r in versions.items():
  print(z,'wrist',r['wrist'],'elbow',r['elbow'],'finger half open',r['half_open_frame'],'toe peak',r['toe_speed_peak_frame'])
  print(z,r['relative_exposure_drift_mm'],r['peak_optical_speed_deg_s'])
 (D/'ORB_V2_compare.json').write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf8')

