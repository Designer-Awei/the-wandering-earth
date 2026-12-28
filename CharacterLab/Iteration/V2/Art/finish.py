"""Deterministic procedural finishing, UV0 retained. World-aware inlays built in pressure.py.
Run python finish.py [A|B] [slot ...] in the same installation as glbread.py.
"""
from glbread import *
from pressure import sm,sat,band,rounded,glove
from markings import equip,armfields,armfinish,pressure_latch
from optical import smoked_glass,solar_glass,lens_options,evalens,helmet_hardware
from laminate import fabric_layout,cover_stitch,equipment_field,equipment_response,identity
import time,math,gc
cv.setNumThreads(3)
PI=np.float32(math.pi)
sizes={'Spacesuit':4096,'Body':1024,'Glass':2048,'Helmet':2048,'material_0':4096,'material_1':64,'material_2':4096}
def save(rel,a):
 p=ROOT/rel;p.parent.mkdir(exist_ok=True,parents=True)
 if not a.dtype==np.uint8: a=np.clip(np.rint(a),0,255).astype(np.uint8)
 if a.ndim==3:a=cv.cvtColor(a,cv.COLOR_RGB2BGR)
 ok,b=cv.imencode('.png',a,[cv.IMWRITE_PNG_COMPRESSION,3])
 assert ok
 w=p.with_suffix('.tmp');w.write_bytes(b);w.replace(p)
def simple(v):return np.float32(v)
def mix(x,y,t):return x+(y-x)*t
def paint(img,target,w):
 a=w[...,None]
 img+=(np.array(target,dtype='f')-img)*a
def tile(src,start,end,N):
 h,w=src.shape[:2]
 return np.tile(src,(int(np.ceil((end-start+h)/h)),int(np.ceil(N/w))))[start%h:start%h+(end-start),:N]
def bl(a,g):return cv.GaussianBlur(a,(0,0),g)
def rndtile(gen,n,k):
 b=gen.standard_normal((k,k),dtype='f')
 # Periodic cubic reconstruction with a wrapped border avoids a seam at each repeat.
 q=np.arange(n,dtype='f')*(k/n)
 return cv.remap(b,np.broadcast_to(q,(n,n)),np.broadcast_to(q[:,None],(n,n)),cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def normals(x,y,z=1):
 s=127.5/np.sqrt(x*x+y*y+z*z)
 return np.clip(np.rint(np.stack([127.5+s*x,127.5+s*y,127.5+s*z],-1)),0,255).astype('uint8')
def slope(h,wrap=False):
 if wrap:return (.5*(np.roll(h,1,1)-np.roll(h,-1,1)),.5*(np.roll(h,1,0)-np.roll(h,-1,0)))
 return (cv.Sobel(h,-1,1,0,ksize=3,scale=-.125),cv.Sobel(h,-1,0,1,ksize=3,scale=-.125))
def weave(n,count,seed):
 rng=np.random.default_rng(seed)
 v=np.arange(n,dtype='f')/n;u=v[None,:];v=v[:,None]
 # 2/2 broken twill, every 24th yarn is a ripstop rail. Twin fibres at each crossover.
 x=u*count+.098*rndtile(rng,n,7)+.026*rndtile(rng,n,25)+.009*rndtile(rng,n,90)
 y=v*count+.091*rndtile(rng,n,9)+.022*rndtile(rng,n,21)+.008*rndtile(rng,n,83)
 X=x*2*PI;Y=y*2*PI
 over=sm(-.26,.26,np.cos((x-y)*.5*PI))
 wx=(.5+.5*np.cos(X))**.72;wy=(.5+.5*np.cos(Y))**.72
 h=wx*(.22+.72*over)+wy*(.94-.72*over)+.045*np.sin(2*X+.50*Y)+.044*np.cos(2*Y-.50*X)
 rail=sm(.956,.993,np.cos(X/24)) + sm(.956,.993,np.cos(Y/24))
 fuzz=rng.standard_normal((n,n),dtype='f')
 h+=(.21*rail+.055*fuzz+.058*rndtile(rng,n,151))*(.86+.22*h)
 return h-h.mean()
def foundation():
 n=1024
 g=np.random.default_rng(1012)
 fine=weave(n,168,8382);dx,dy=slope(fine*.71,True)
 save('Detail/T_BiasWeave_Detail_N.png',normals(dx,dy))
 base=weave(n,192,1154)
 # Sparse hard-coat scuffs, polished scratches and small abrasions.
 sc=np.zeros((n,n),np.uint8);dots=np.zeros_like(sc)
 for i in range(465):
  x,y=g.integers(22,n-22,size=2)
  length=min(74,1+g.exponential(7.5));angle=g.uniform(-.42,.42)+(0 if g.random()<.69 else g.uniform(.5,2.8))
  thick=1 if g.random()<.95 else 2
  cv.line(sc,(int(x),int(y)),(int(x+length*math.cos(angle)),int(y+length*math.sin(angle))),int(g.uniform(40,248)),thick,cv.LINE_AA)
 for i in range(805):
  x,y=g.integers(10,n-10,size=2)
  cv.ellipse(dots,(int(x),int(y)),(int(g.uniform(1,4)),1),int(g.uniform(0,179)),0,360,int(g.uniform(30,201)),-1,cv.LINE_AA)
 return dict(weave=base,
 scratch=bl(sc.astype('f')/255,.47),
 pit=bl(dots.astype('f')/255,.76),
 broad=.58*rndtile(g,n,9)+.32*rndtile(g,n,35)+.18*rndtile(g,n,163),
 grain=.66*g.standard_normal((n,n),dtype='f')+.55*rndtile(g,n,265),
 stain=sat((rndtile(g,n,9)*.63+rndtile(g,n,43)*.37+rndtile(g,n,136)*.19-1.10)*1.15))
def perimeters(mat,src,N):
 # Stitch paths follow selected original colour-block boundaries. UV island boundaries
 # are not interpreted as real seam lines. Short fragments and small emblems are skipped.
 s=N/1024;art=np.zeros((N,N,3),np.uint8)
 def drawpath(curve,stitch=True,gauge=1.,bias=0):
  curve=np.asarray(curve,np.float32).reshape(-1,2)*s
  if len(curve)<2:return
  d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
  def at(f):
   return np.stack([np.interp(f,d,curve[:,i]) for i in range(2)],1)
  nodes=np.arange(0,d[-1],max(1.,s*.52))
  path=at(nodes)
  tangent=at(nodes+s*1.7)-at(nodes-s*1.7);tangent/=np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),.0001)
  nor=np.stack([tangent[:,1],-tangent[:,0]],1)
  def sidepath(pos,g):
   return np.round((path+nor*(s*g+pos*s))*16).astype(np.int32)
  pts=sidepath(0,bias)
  cv.polylines(art,[pts],False,(200,0,0),max(1,round(.78*s*gauge)),cv.LINE_AA,4)
  if not stitch:return
  gauge=float(gauge)
  for off in [bias+1.29*gauge,bias-1.29*gauge]:
   par=sidepath(0,off)
   cv.polylines(art,[par],False,(26,65,0),max(1,round(.35*s*gauge)),cv.LINE_AA,4)
   stride=max(3,round((2.7*s*gauge)/max(1.,s*.52)))
   for j in range(1,len(par)-stride+1,stride):
    cv.line(art,par[j],par[min(len(par)-1,j+round(stride*.52))],(0,52,250),max(1,round(s*.31*gauge)),cv.LINE_AA,4)
 if mat=='Spacesuit':
  rgb=src.image(0).astype('f')
  r,g,b=cv.split(rgb)
  orange=bl((r-b),1.22)>75
  panel=(bl(g,2)<81)&(bl(r,2)<94)
  for mask in [orange,panel]:
   loops=cv.findContours((mask*255).astype('uint8'),cv.RETR_LIST,cv.CHAIN_APPROX_NONE)[0]
   for loop in loops:
    if cv.arcLength(loop,True)<105 or cv.contourArea(loop)<480:continue
    p=loop.reshape(-1,2).astype('f')
    if p[:,0].min()>820 and p[:,1].max()<334:continue
    p=sum(np.roll(p,i,0) for i in range(-3,4))/7
    # Disregard isolated pepper and whole-atlas borders.
    if np.ptp(p[:,0])>975:continue
    drawpath(np.concatenate([p,p[:1]],axis=0),True,.87)
  # Paired seams on access panel and upper sleeve welt.
  for c in [[(553,775),(559,792),(562,811),(571,824),(582,831),(596,833),(607,828),(617,816),(624,797),(625,776)],[(563,259),(566,288),(571,303),(583,308),(596,306),(606,289),(611,253)]]:
   drawpath(c,True,.84)
 if mat=='material_2':
  # Sleeve stitching is generated in model space by armfields().
  pass
 if mat=='material_0':
  for p in [[(45,688),(42,758),(40,811),(39,883),(39,947)],[(251,697),(252,769),(256,870),(256,940)],[(14,668),(76,682),(122,689),(172,690),(247,685),(313,672)],[(269,27),(328,32),(398,34),(485,32),(498,33)],[(272,121),(322,121),(397,122),(485,120),(498,117)]]:
   drawpath(p,True,1.14)
  # Side strap lockstitch rows.
  for x in [675,713,857,889]:drawpath([(x,162),(x,361),(x,459)],True,.93)
 return cv.GaussianBlur(art,(3,3),.74)

def integrate_hand(ext,vals,start,end,N,code,rgb,rough,metal,ao,h,dm,hard,noise,grain):
 i0,i1=np.searchsorted(ext,[start*N,end*N])
 if i0==i1:return
 index=ext[i0:i1]-start*N
 m=vals[i0:i1]
 ad,grip,knuc,wrist,joint,tread,dash,edges,bars,badge,raised,pleat,hinge,fg,cap,frame,palm,side=m[:,:18].T
 slit,dimples,contact_edge,needle,ribbed,gusset,bellows,cuff2,selvedge,bond,vstrap=m[:,18:29].T
 outer,shield,gusset_thread,pressure_pad,vent,mark,trim=m[:,29:].T
 raised=raised.copy()
 # Stock joinery stays visible under the new overlay, including retroreflective knuckle caps.
 idx=np.unravel_index(index,ao.shape)
 patch=rgb[idx].copy()
 var=noise[idx];jitter=grain[idx]
 if code=='A':
  inserts=sm(.2,.76,hard[idx])*ad
  paint(patch,[49,55,55],inserts*.93)
  paint(patch,[112,103,83],knuc*.106*(1-inserts))
  paint(patch,[40,47,49],grip*.91)
  paint(patch,[184,91,41],badge*.74)
  paint(patch,[157,82,27],bars*.28)
  paint(patch,[76,81,79],wrist*.46)
  paint(patch,[163,159,147],needle*.30)
  patch+=((.55*dash-.76*slit+1.51*dimples)*4.9)[:,None]
  raised+=dimples*.075-.17*slit+.216*needle-.116*contact_edge
 else:
  inserts=sm(.24,.66,hard[idx])*ad
  paint(patch,[132,143,142],knuc*.674)
  paint(patch,[61,74,76],grip*.73)
  paint(patch,[86,93,92],cuff2*.73)
  paint(patch,[139,143,136],outer*.43)
  paint(patch,[111,119,114],shield*.53)
  paint(patch,[210,202,175],gusset_thread*.86)
  paint(patch,[161,168,163],pressure_pad*.71)
  paint(patch,[121,132,131],vent*.56)
  paint(patch,[154,70,39],mark*.82)
  paint(patch,[128,130,122],trim*.28)
  paint(patch,[76,88,89],cap*.61)
  paint(patch,[84,93,93],slit*.14+selvedge*.28)
  paint(patch,[217,203,168],needle*.63)
  patch+=((.60*dash-.94*slit+1.5*dimples+.41*bellows)*6.4)[:,None]
  raised+=.11*dimples-.19*slit+.20*needle-.14*contact_edge-.13*shield+.24*gusset_thread+.185*pressure_pad-.143*vent-.194*selvedge
 paint(patch,[56,57,55],joint*.302)
 paint(patch,[70,63,56],edges*.59)
 paint(patch,[222,219,192],dash*.98)
 paint(patch,[83,91,93],hinge*.13)
 paint(patch,[226,224,204],frame*.69)
 patch+=((tread*19+bars*7+pleat*4+joint*1.4+grip*(var*8+5*jitter)+knuc*jitter*3)[:,None])
 rgb[idx]=patch
 rough[idx]=sat(rough[idx]*(1-ad*.58)+(.639+var*.034)*ad*.58
     -.107*grip-.084*knuc-.052*inserts+.08*joint-.043*cap+.033*tread+.042*slit-.036*vstrap+.032*bond)
 metal[idx]*=1-.963*ad
 ao[idx]*=1-.10*edges-.06*joint-.039*hinge
 h[idx]+=raised*1.37+.074*grip*jitter+.037*knuc*var
 dm[idx]*=1-.84*ad
 dm[idx]+=(ad-grip*.71-knuc*.49-inserts*.46)*.65
def pbr(src,mat,basis):
 t=time.time();code=src.code;N=sizes[mat]
 print('Generating',code,mat,N,flush=True)
 isA=code=='A';uniform=mat in ('Spacesuit','material_2');textile=uniform or mat=='material_0'
 halo=16; rows=384 if N>2048 else 512
 basecolor=np.empty((N,N,3),'u1');nrmap=np.empty_like(basecolor);ormmap=np.empty_like(basecolor);detail=np.zeros((N,N),'u1')
 def tex(i):
  im=src.image(i)
  if len(im)==N:return im
  return cv.resize(im,(N,N),interpolation=cv.INTER_CUBIC)
 if mat=='material_1':
  basecolor[:]=[48,55,59];nrmap[:]=[128,128,255];ormmap[:]=[255,146,53]
  return bundle(src,mat,basecolor,nrmap,ormmap,None)
 if isA:
  main={'Spacesuit':0,'Helmet':4,'Glass':None,'Body':3}[mat]
  color=tex(main) if main!=None else None
  matpack=tex(main+1) if mat in ['Spacesuit','Helmet'] else None
  norms=tex({'Spacesuit':2,'Helmet':6,'Glass':7}[mat]) if mat!='Body' else None
 else:
  main=0 if mat=='material_0' else 4
  color=tex(main);matpack=tex(main+1);norms=tex(main+2);occlusion=tex(main+3)
 sewing=perimeters(mat,src,N) if textile else None
 if textile:surface_types=equipment_field(src,mat,N)
 if uniform:ext,values=glove(src,N)
 if mat=='material_2':
  arms=armfields(src,N);cutpattern=fabric_layout(src,N)
 # UV 0 is measured from the top-left of the glTF texture. All arithmetic below is in this frame.
 for row in range(0,N,rows):
  s=max(row-halo,0);e=min(N,row+rows+halo)
  cut=slice(row-s,min(e-s,row+rows-s)); dest=slice(row,min(N,row+rows))
  H=e-s;dims=(H,N);one=np.ones(dims,'f')
  u=np.arange(N,dtype='f')[None,:]*(1024/N)
  v=np.arange(s,e,dtype='f')[:,None]*(1024/N)
  proc={k:tile(src0,s,e,N) for k,src0 in basis.items()}
  grain=proc['grain'];weft=proc['weave'];grain_l=proc['broad'];smear=proc['stain'];scratch=proc['scratch'];pit=proc['pit']
  h=one*0;ao=one.copy();metal=one*0;rough=one*.6;dm=one*0
  if norms is not None:
   vx,vy,vz=cv.split(norms[s:e].astype('f')/127.5-1)
   vy*=-1
   # Curvature from tangent-space variation. Darken broad cavities only lightly.
   dx=cv.Sobel(vx,-1,1,0,ksize=3,scale=.125);dy=cv.Sobel(vy,-1,0,1,ksize=3,scale=.125)
   curve=bl(dx+dy,1.75)*3.8
   cavity=sat(-curve);peak=sat(curve)
   ao-=.22*cavity
  else:
   vx,vy,vz=one*0,one*0,one.copy();cavity=one*0;peak=one*0
  if color is not None:
   c=color[s:e].astype('f');r,g,b=cv.split(c)
   l=r*.21+g*.71+b*.08
   macro=bl(l,3.2);variation=np.clip(l-macro,-20,20)
  if mat=='Spacesuit':
   _,pr,pm=cv.split(matpack[s:e].astype('f')/255)
   orange=sm(50,85,r-b)*sm(85,112,r)
   marking=sm(32,59,r-g)*sm(64,36,g)*sm(63,101,r)
   fittings=sm(.20,.80,pm)
   seal=sm(96,61,l)*(1-orange)*(1-fittings); orange*=1-.91*fittings
   buckle=sm(49,28,l)*(1-orange)*(1-fittings)
   shade=sm(61,140,macro)
   # Colour is remapped by material class, never by a global exposure multiplier.
   white=(macro*1.235+23+shade*5.5+variation*.77);rgb=np.stack([white+1,white,white-5.1],-1)
   paint(rgb,[196,90,32],orange)
   rgb+=((r-143)*orange)[...,None]*np.array([.73,.54,.245],dtype='f')
   paint(rgb,[143,56,27],marking*.82)
   paint(rgb,[52,55,54],seal)
   rgb+=((l-57)*seal*.77)[...,None]
   paint(rgb,[34,39,43],buckle*.74)
   paint(rgb,[130,136,137],fittings)
   rgb+=((l-142)*fittings*.60)[...,None]
   paint(rgb,[41,47,50],sm(122,75,l)*fittings)
   metal=sat(.905*fittings+.135*buckle)
   rough=sat(.696+.137*(pr-.53)-.14*seal-.112*buckle-.328*fittings)
   dm=sat(1-.95*fittings-.57*seal-.51*buckle)
   hard=fittings
   nfactor=.94-.22*dm
  elif mat=='Helmet':
   _,pr,pm=cv.split(matpack[s:e].astype('f')/255)
   stripe=sm(42,78,r-b)*sm(92,126,r)
   light=sm(99,146,l)*(1-stripe);dark=sm(59,32,l)
   led=sm(13,34,b-r)*sm(52,85,b)
   shell=sm(67,93,l)*(1-light)
   rgb=np.stack([l*.58+9,l*.616+11,l*.65+12],-1)
   paint(rgb,[191,192,184],light);paint(rgb,[183,83,27],stripe)
   rgb+=(variation*.61)[...,None]
   paint(rgb,[54,121,145],led)
   fittings=sm(.41,.79,pm)
   metal=sat(.15+.39*fittings-.35*light-.32*dark+.07*stripe)
   rough=.321+.16*pr+.158*dark-.092*fittings-.133*led
   h+=.021*grain+.014*scratch
   nfactor=.893
   scuff=sat(.63*scratch+.38*pit+1.17*peak)*(.13+.49*sat(.39+grain_l*.83))
   paint(rgb,[143,147,146],scuff*.55)
   rough+=.069*scuff+.0093*grain+.024*grain_l+.039*smear
   rgb+=((grain_l*1.41-pit*21-smear*6+grain*.86+scratch*9.4)*(1-dark*.75))[...,None]
   helmet_hardware(u,v,rgb,rough,metal,h,ao,proc)
  elif mat=='Glass':
   # No imprinted reflections. Replace the old octagonal normal texture completely.
   rgb,rough,metal,vx,vy,vz,h=smoked_glass(u,v,one,proc)
   nfactor=1;ao=one.copy()
  elif mat=='Body':
   # The original enclosed head is retained only for source inspection.
   rgb=c.copy();rough=one*.575;nfactor=1
  else:
   sr,sg,sb,gloss=cv.split(matpack[s:e].astype('f')/255.)
   ao*=.16+.84*occlusion[s:e,:,0].astype('f')/255.
   alloy=sm(.45,.75,sg)*sm(93,28,l)
   specpaint=sm(.22,.45,sr-sg)*sm(.62,.87,gloss)
   shadow=sm(93,27,l); red=sm(69,112,r-g)
   # In the original SpecGloss file metal reflectance is in the specular RGB map.
   # Glass has a copper-tinted specular signal and zero diffuse.
   mirror=evalens(sr,sg,gloss,l)
   if mat=='material_0':mirror*=0
   alloy=sat(alloy+.17*shadow-.48*specpaint)
   neutral=(l-172)*1.30+186
   rgb=np.stack((neutral+2,neutral+1,neutral-4),-1)
   paint(rgb,[68,73,77],sm(122,64,l))
   rgb+=((l-75)*sm(116,63,l)*.49)[...,None]
   paint(rgb,[150,55,38],red*.95)
   paint(rgb,[141,54,35],specpaint)
   paint(rgb,[165,172,175],alloy)
   rgb+=((sg-.71)*alloy*83)[...,None]
   hard=sat(shadow+specpaint+alloy+sm(.23,.48,gloss)+red*.37)
   if mat=='material_0':
    hard=np.maximum(hard,sm(497,420,v)*.69)
    hard=np.maximum(hard,sm(329,268,v)*sm(640,820,u)*.83)
   dm=sat(1-hard*.97)
   rough=.750-.297*hard-.214*(gloss-.21)-.039*alloy
   rough=np.clip(rough,.297,.84);metal=sat(.066*hard+.869*alloy+.193*specpaint)
   nfactor=(.926-.085*dm)
   if mat=='material_2':
    dm*=1-mirror
   paint(rgb,[128,155,167],sm(14,34,b-r)*.68)
  if textile:
   equipment_response(mat,surface_types[s:e],u,v,rgb,rough,metal,ao,h,dm,proc,None if isA else mirror)
   if uniform:
    integrate_hand(ext,values,s,e,N,code,rgb,rough,metal,ao,h,dm,hard,grain_l,grain)
   if mat=='Spacesuit':pressure_latch(s,e,N,rgb,rough,metal,ao,h,dm,grain_l,grain,vx,vy,vz)
   if mat=='material_2':armfinish(arms,s,e,N,rgb,rough,metal,ao,h,dm,grain_l,grain)
   if mat=='material_2':cover_stitch(cutpattern,s,e,N,rgb,rough,metal,ao,h,dm,proc)
   if mat=='material_0':equip(s,e,N,rgb,rough,metal,ao,h,dm,grain_l,grain,smear,pit)
   grooves,rail,thread=cv.split(sewing[s:e].astype('f')/255.)
   fibre=sat(dm)
   # Mid-scale twill, with a physically finer detail normal at run time.
   wear=sat(peak*(.46+.27*grain_l)+.39*scratch+.49*pit)
   scuff=wear*(1-.51*fibre)
   occluded=sat(cavity*.65+smear*.48+.6*pit)
   rgb+=((3.52*grain_l+1.81*grain+5.2*weft*fibre-5.45*occluded-6.2*smear-8.3*pit-2.86*cavity)*(1-.87*metal))[...,None]
   paint(rgb,[144,146,143],scuff*.46*(1-mirror if not isA else 1))
   sseam=sat(grooves+.31*rail)*fibre
   paint(rgb,[50,46,40],sseam*.59)
   paint(rgb,[232,220,190],thread*.86*fibre)
   rgb+=(7*wear*fibre)[...,None]
   rough+=.011*grain+.026*grain_l+.025*weft*dm+.032*smear+.058*wear+.061*sseam
   h+=.287*weft*fibre+.038*grain+.027*grain_l-.107*scratch-.102*pit
   h+=(-.54*grooves+.23*rail+.49*thread)*fibre
   ao*=1-.097*sseam
   if mat=='Spacesuit':identity(s,e,N,rgb,rough,metal,ao,h,dm,vx,vy,vz,proc)
   if mat=='material_2':
    solar_glass(u,v,mirror,rgb,rough,metal,ao,h,vx,vy,vz,proc)
  nx,ny=slope(h)
  # Preserve the artist's tangent geometry, then append the height slope in DirectX convention.
  nz=np.maximum(vz,.15)
  outnormal=normals(vx*nfactor+nx*nz,vy*nfactor+ny*nz,nz)
  basecolor[dest]=np.clip(np.rint(rgb[cut]),6,243).astype('u1')
  nrmap[dest]=outnormal[cut]
  ormmap[dest]=np.rint(np.stack([sat(ao[cut]),np.clip(rough[cut],.092,.94),sat(metal[cut])],-1)*255).astype('u1')
  detail[dest]=np.rint(sat(dm[cut])*255).astype('u1')
 print(mat,'computed',round(time.time()-t,1),'s',flush=True)
 return bundle(src,mat,basecolor,nrmap,ormmap,detail if textile else None)
def bundle(src,mat,bc,nm,orm,mask):
 code=src.code
 prefix=code+'/T_'+code+'_'+mat+'_'
 record={'basecolor':prefix+'BC.png','normal':prefix+'N.png','orm':prefix+'ORM.png',
    'uv':0,'two_sided':not(code=='A' and mat in ('Spacesuit','Body','Glass')),'alpha':1.0,'blend':'OPAQUE','size':len(bc)}
 save(record['basecolor'],bc);save(record['normal'],nm);save(record['orm'],orm)
 if mat in ('Glass','material_2'):
  record.update(lens_options(mat))
  if mat=='material_2':
   sr,sg,sb,gloss=cv.split(src.image(5).astype('f')/255.)
   lens=evalens(sr,sg,gloss,src.image(4)[:,:,1].astype('f'))
   m=cv.resize(lens,(2048,2048),interpolation=cv.INTER_CUBIC)
   save(record['coat_mask'],cv.cvtColor(sat(m)*255,cv.COLOR_GRAY2RGB))
 if mask is not None:
  record.update(detail_normal='Detail/T_BiasWeave_Detail_N.png',detail_mask=prefix+'DetailMask.png',
     detail_repeat=16 if mat=='Spacesuit' else (18 if mat=='material_2' else 12),detail_strength=.745)
  # A colour triplet keeps the mask explicitly accessible in the red channel after UE import.
  save(record['detail_mask'],cv.cvtColor(cv.resize(mask,(2048,2048),interpolation=cv.INTER_AREA),cv.COLOR_GRAY2RGB))
 print(mat,'exported',record['size'],flush=True)
 return record
def main():
 args=sys.argv[1:]
 files=[x for x in args if x in ['A','B']] or ['A','B']
 slots=[x for x in args if x in sizes]
 mpath=ROOT/'manifest.json'
 manifest=json.loads(mpath.read_text(encoding='utf8')) if mpath.exists() else {}
 basis=foundation()
 for c in files:
  src=Model(c);block=manifest.setdefault(c,{})
  for mat in src.mats:
   if slots and mat not in slots:continue
   block[mat]=pbr(src,mat,basis)
   tmp=mpath.with_suffix('.tmp');tmp.write_text(json.dumps(manifest,indent=2),encoding='utf8');tmp.replace(mpath)
   gc.collect()
if __name__=='__main__':main()

