"""UV-space pressure garment inlays. No mesh editing, no rig updates.
Values relative to weighted joint centroids in the original author's bind frame.
"""
from glbread import *
pi=np.pi
def sat(v):return np.clip(v,0.,1.)
def sm(a,b,v):
 f=sat((v-a)/(b-a));return f*f*(3-2*f)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def band(z,c,w,f=.08):return sm(w+f,w-f,abs(z-c))
def rounded(x,y,a,b,r):
 u=abs(x)-a+r;v=abs(y)-b+r
 return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)-r
def raster(uv,tri,vary,size):
 # The two sides use the same UV islands. Only evaluate the positive-X hand.
 xy=uv*np.float32(size)-.5
 idx=[];val=[]
 for f in tri:
  p,a,b=xy[f];ax,ay=a-p;bx,by=b-p;den=ax*by-ay*bx
  if abs(den)<1e-6:continue
  x=max(0,int(np.ceil(min(p[0],a[0],b[0]))));xe=min(size,int(np.floor(max(p[0],a[0],b[0])))+1)
  y=max(0,int(np.ceil(min(p[1],a[1],b[1]))));ye=min(size,int(np.floor(max(p[1],a[1],b[1])))+1)
  if xe<=x or ye<=y:continue
  X=np.arange(x,xe,dtype='f')[None,:]-p[0];Y=np.arange(y,ye,dtype='f')[:,None]-p[1]
  u=(X*by-Y*bx)/den;v=(Y*ax-X*ay)/den
  ii,jj=np.nonzero((u>=-.00005)&(v>=-.00005)&(u+v<=1.00005))
  if len(ii)==0: continue
  i0,i1,i2=vary[f];idx.append((ii+y)*size+(jj+x));val.append(i0+(i1-i0)*u[ii,jj,None]+(i2-i0)*v[ii,jj,None])
 ids=np.concatenate(idx).astype(np.int32);q=np.concatenate(val).astype('f')
 ids,unique=np.unique(ids,return_index=True)
 return ids,q[unique]
def glove(src,N):
 isA=(src.code=='A')
 mesh=next(src.prim('Spacesuit' if isA else 'material_2'))
 p=mesh['POSITION'];nor=mesh['NORMAL'];uv=mesh['TEXCOORD_0'];ids=mesh['indices'];js=mesh['JOINTS_0'];wt=mesh['WEIGHTS_0']
 idw=13 if isA else 9
 jid=js[np.arange(len(p)),wt.argmax(1)]
 base=p[jid==idw].mean(0)
 fingers=['thumb','index','middle','ring','pinky']
 centers=[];finger_w=[]
 for label in fingers:
  joints=[j for j in range(idw+1,idw+16) if label in src.joints[j]]
  finger_w.append((np.isin(js,joints)*wt).sum(1))
  centers.append(np.stack([p[jid==j].mean(0) for j in joints]))
 axis=unit(centers[2][-1]-base)
 front=unit(np.cross(axis,centers[-1][0]-centers[1][0]));trans=np.cross(front,axis);rot=np.stack((axis,trans,front)).T
 cm=1 if isA else .775
 coord=(p-base)@rot*cm; nn=nor@rot
 fw=np.array(finger_w).T
 mw=((js==idw)*wt).sum(1)+fw.sum(1)
 tris=ids[np.max(mw[ids],axis=1)>.04]
 vary=np.column_stack([coord,nn,fw,mw])
 pix,vals=raster(uv,tris,vary,N)
 P=vals[:,:3];F=unit(vals[:,3:6]);x,y,z=P.T;fx,fy,fz=F.T
 fi=vals[:,6:11];hand=sm(.20,.72,vals[:,11])
 most=fi.argmax(1);w=sm(.08,.78,fi.sum(1))
 L=np.zeros_like(x);V=L.copy();Q=L.copy();back=fz.copy();height=L.copy()
 # Local finger axes follow each of the ten chains, including the opposed thumb.
 for k,C in enumerate(centers):
  s=(most==k)&(w>0)
  R=(C-base)@rot*cm
  long=unit(R[-1]-R[0]);radial=np.array([0.,0.,1.],dtype='f') if k else np.array([0.,-.90,.44],dtype='f')
  sideways=unit(np.cross(radial,long)); up=unit(np.cross(long,sideways))
  u=((P[s]-R[0])@long); ax=(R-R[0])@long;off=P[s]-(R[0]+u[:,None]*long)
  L[s]=np.where(u<ax[1],u/ax[1],1+(u-ax[1])/(ax[2]-ax[1]))
  V[s]=off@sideways;Q[s]=off@up
  back[s]=.55*(F[s]@up)+.45*sat2(Q[s]/1.15)
 # Bend pleats and outer cuff butt joins are projected in object space, not pasted across UV seams.
 width=np.where(most==4,1.04,1.20).astype('f')
 face=sm(-.02,.60,back);inner=sm(.02,-.54,back)
 grip=sm(.12,.44,-back)*sm(1.08,.81,abs(V)/width)
 u=L-.048*(V/width)**2
 b1=abs(u-.51);b2=abs(u-1.53);fold=np.minimum(b1,b2)
 base_f=sm(-.55,-.15,u)*w
 grooves=band(fold,0,.048,.061)*base_f
 ribpair=(band(fold,.09,.017,.026)+band(fold,.158,.016,.022))*base_f
 phalanx=sm(.035,.128,fold)*sm(-.30,-.145,u)*w
 cap=sm(1.74,1.91,u)*w
 finger_pad=phalanx*grip
 side_line=band(abs(V)/width,.832,.040,.058)*base_f*sm(.02,.33,abs(back))
 fingertip=cap*sm(1.15,.13,back)
 # Tapered pad edges avoid continuous longitudinal rails across the flexible joints.
 zone=np.minimum(.36,fold)
 w0=.35+.42*sm(.03,.23,zone)
 knuckle=face*phalanx*sm(w0+.16,w0-.09,abs(V)/width)
 knuc_mask=band(abs(V)/width,w0,.047,.067)*face*phalanx
 hinge_note=band(fold,.18,.021,.027)*face*phalanx
 pt=V*1.62+np.sin(u*1.9)*.12
 transverse=np.sin((L*7.7-.72*abs(V))*2*pi)
 groove_grip=sm(.27,.88,transverse)
 micro=sm(.1,.9,np.cos(pt*2*pi)+np.cos((u*9+V*V*.44)*2*pi))
 # Palm overlays and seatable joint pads in centimetre coordinates.
 palm=sm(-.14,-.51,fz)*(1-sm(.12,.89,fi.sum(1)))
 rear=sm(.16,.62,fz)*(1-sm(.14,.86,fi.sum(1)))
 pp=rounded(x-.3+.043*y*y,y+.2,4.84,4.32,1.58)
 pp2=rounded(x-.65,y+.10,3.47,3.92,.98)
 thenar=rounded(x-.70-.20*y,y-.31*x+.1,3.59,3.43,1.12)
 heel=rounded(x+2.15+.32*y,y+1.5,1.83,1.62,.84)
 edge=sm(.12,-.08,pp)*palm
 palmgrip=sm(.13,-.08,thenar)*palm
 pad_heel=sm(.11,-.08,heel)*palm
 line=band(pp,-.13,.063,.064)*palm
 crease=band(.30*y+x,.46,.14,.11)*edge
 slash=band(y-.29*x,-1.57,.11,.08)*edge*sm(-4.6,-1.6,x)
 crease=np.maximum(crease,slash)
 cell=sm(-.46,.42,np.sin((x+y*.59)*2*pi*1.73)+np.sin((x-y*.59)*2*pi*1.73))
 stitching=band(pp,-.37,.068,.063)*palm*sm(-.37,.27,np.sin(2*pi*(x+y*.88)*1.87))
 badge=sm(.10,-.11,pp2)*rear
 frame=band(pp2,-.23,.058,.046)*rear
 frame2=band(pp2,.02,.085,.082)*rear
 bar=sm(-.74,.68,np.cos((x+.081*y**2)*2*pi*1.18))*badge*sm(3.57,2.91,abs(y))*sm(3.27,2.95,abs(x-.65))
 sewn=band(pp2,-.40,.058,.055)*rear*sm(-.31,.24,np.cos((x+y)*2*pi*1.97))
 if isA:
  # Follow the orange gusset in the original glove chart instead of the centred B pad.
  U=(pix%N+.5)*(1024/N)-926.8;T=(pix//N+.5)*(1024/N)-111.0
  qa=U+.135*T;qb=T-.135*U
  bbox=rounded(qa,qb,28.7,9.69,6.5)
  badge=sm(.53,-.53,bbox).astype('f')
  frame=band(bbox,-.83,.29,.26).astype('f')
  frame2=band(bbox,.19,.41,.41).astype('f')
  angle=np.arctan2(qb,qa)
  sewn=(band(bbox,-1.86,.32,.32)*sm(-.33,.18,np.cos(2*pi*(qa+.93*qb)/2.56))).astype('f')
  bar=(sm(.04,.82,np.cos((qa*.13+qb)*2*pi/2.44))*badge*.25).astype('f')
 wrist=band(x,-5.05,.75,.22)*(1-w)
 wrist_stitch=band(abs(x+5.05),.55,.059,.057)*wrist*sm(-.58,.06,np.cos((y*.74+z*.28)*2*pi*2.21))
 pressure=np.maximum(finger_pad,fingertip)
 pressure=np.maximum(pressure,edge*.91)
 joint=np.maximum(grooves,crease)
 tread=np.maximum(groove_grip*finger_pad,cell*palmgrip)
 bridge=np.maximum(np.maximum(side_line*.14,knuc_mask*.11),np.maximum(line,frame2))
 dashes=np.maximum.reduce((stitching,sewn,wrist_stitch))
 # Folds cluster at each phalanx, never around the shaft as uninterrupted rings.
 aft=(.5+.5*np.cos((u+V*.026)*pi*2.67))
 stretch=sm(.12,.84,abs(back))*base_f
 slit=band(fold,.127,.033,.033)*stretch*sm(1.10,.51,abs(V)/width)
 knee=sm(.03,.27,fold)*face*base_f
 dimples=sm(-.44,.45,np.sin((u*6.7-.36*V**2)*2*pi)+.61*np.cos(V*1.21*2*pi))*knee*sm(.93,.57,abs(V)/width)
 contact_edge=band(abs(V)/width,.70,.062,.068)*phalanx*inner
 side_needle=band(abs(V)/width,.877,.049,.055)*sm(.2,.51,abs(back))*sm(-.04,.44,np.cos(u*2*pi*5.24))*phalanx
 dst=rounded(x-.47+.032*y*y,y+.17,3.81,3.97,1.03)
 ribbed=sm(.19,-.18,dst)*rear
 gusset=band(dst,-.40,.065,.085)*rear*sm(-.20,.28,np.cos((x+.94*y)*2*pi*2.14))
 bellows=sm(.02,.97,.57*np.cos((x+.055*y*y)*2*pi*1.389)+.44)*ribbed*sm(3.51,2.83,abs(y))
 cuff2=band(x,-5.32,.79,.20)*(1-w)
 selvedge=band(abs(x+5.32),.625,.079,.075)*(1-w)
 bond=sm(-.12,.82,back)*base_f*(1-sm(1.17,1.95,u))
 vstrap=sm(-.15,.56,-back)*phalanx
 outer=sm(.192,-.165,pp2)*rear
 shield=band(pp2,-.66,.24,.12)*rear
 gusset_thread=band(pp2,-.64,.080,.096)*rear*sm(-.46,.27,np.cos((x-y*.84)*2*pi*1.72))
 tab=rounded(x-.47+.036*y*y,y+.10,2.55,2.98,.59)
 pressure_pad=sm(.13,-.13,tab)*outer
 t=x+.07*y*y
 vent=sm(-.53,.76,np.cos(t*2*pi*1.25))*pressure_pad*sm(2.96,2.49,abs(y-.03*x))
 mark=band(x,-5.37,.36,.12)*sm(2.74,2.39,abs(y-1.17))*sm(-.3,.6,np.cos((y-1.17)*2*pi*.656))*rear
 trim=band(abs(y),4.59,.25,.19)*rear*sm(-4.21,-3.75,x)*sm(4.18,3.46,x)
 # Isotropic brushed contact and recessed concave accordion areas.
 height+=(.47*edge+.26*palmgrip+.21*pad_heel+.12*cell*palmgrip+.19*badge+.155*bar
  +.32*knuckle+.29*pressure+.13*micro*finger_pad+.083*tread+.15*wrist-.28*joint+.101*ribpair
  +.13*frame-.096*bridge+.26*dashes-.078*hinge_note+.038*np.cos((u*4.1+.56*V)*2*pi)*base_f*inner)
 # Coverage is expanded a few texels into the UV padding to protect filtered boundaries.
 out=np.column_stack([hand,pressure,knuckle,wrist,joint,tread,dashes,bridge,bar,badge,height,ribpair,hinge_note,base_f,cap,frame,palmgrip,side_line,
   slit,dimples,contact_edge,side_needle,ribbed,gusset,bellows,cuff2,selvedge,bond,vstrap,
   outer,shield,gusset_thread,pressure_pad,vent,mark,trim]).astype('f')
 out*=hand[:,None]; out[:,0]=hand
 seal=255*np.ones((N,N),np.uint8); seal.ravel()[pix]=0
 dist,labs=cv.distanceTransformWithLabels(seal,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
 ext=np.flatnonzero((dist<=max(2,round(N/800))).ravel()).astype(np.int32)
 vals=out[labs.ravel()[ext]-1]
 print('Hand',src.code,'UV samples',len(pix),'padded',len(ext),'coverage',np.mean(vals,axis=0).round(3),flush=True)
 return ext,vals
def sat2(x):return np.clip(x,-1,1)
if __name__=='__main__':
 for code in ('A','B'):glove(Model(code),4096)

