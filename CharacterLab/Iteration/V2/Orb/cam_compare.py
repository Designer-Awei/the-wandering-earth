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

for pars in [(33.8,25,37.5,7.,79.,30.),(34.,25.4,37.5,10.,82.,30.),(34.,25.2,37.7,11.,82.,30.),(34.7,25.8,37.8,11.,81.,30.),(33.6,25.,37.6,12.,81.,30.),(34.,25.,37.7,12.,82.,31.)]:
 y,p=camcurve(*pars)
 m=axes(y,p);c=uv(cut,m)[2].min(axis=1);l=uv(L,m)[2];a=m[:,2]
 ang=np.rad2deg(np.arccos(np.clip(np.einsum('ij,ij->i',a[:-1],a[1:]),-1.,1.)))*30
 print(pars,round(float(c.min()),3),int(c.argmin())+1,round(float(ang.max()),1),round(float(l[:22].max()),3),np.round(np.mean(l[21:28]<1,axis=1),2),round(float(l[:25].max()),3))
