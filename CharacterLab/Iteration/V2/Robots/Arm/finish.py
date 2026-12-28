"""Texture synthesis on the mapped three-dimensional surfaces. All inputs are derived from geometry.
Base Color is in sRGB, tangent normals in DirectX (+Y down), ORM in linear RGB.
No scene lights, photographic filters, or floor shadows are baked into the pigment.
"""
from pipeline import *
from raster import barycentric
PALETTE=list(COATS['swatches'])
DATA=list(COATS['swatches'].values())
COLOR=np.stack([rgb(d[0]) for d in DATA])
ROUGH=np.array([d[1] for d in DATA],F)
METAL=np.array([d[2] for d in DATA],F)
def tone(key,value,r=None,m=None):
    idx=PALETTE.index(key);COLOR[idx]=rgb(value)
    if r is not None:ROUGH[idx]=r
    if m is not None:METAL[idx]=m
tone('warmcast','babcaf',.564,.028)
tone('ochre','c08835',.523,.025)
tone('powder','d5d4c6',.54,.014)
tone('trace','955533',.533,.0)
tone('graphite','3e474a',.518,.055)
tone('iron','686e6f',.405,.749)
tone('steel','a6a9a8',.367,.871)
tone('bright','b8b9ad',.325,.865)
tone('washer','69706e',.364,.733)
tone('charcoal','34393b',.54,.065)
tone('rod','b5bdbe',.252,.935)
tone('weave','343638',.615,.042)
tone('cable','2a2e30',.5,.035)
tone('rubber','2c3030',.672,.0)
FRAME=np.asarray([r['matrix'] for r in COATS['parts']],F)
TUBE=np.array([r['kind'][0]=='tube' for r in COATS['parts']])
TURN=np.array([r['kind'][0] in ('spin','bolt') for r in COATS['parts']])
def matches(material,*names):return np.isin(material,[PALETTE.index(n) for n in names])
def field(a,u,v):
    # cv.remap is CPU-only. Split into strips below the short-integer image limits.
    n=len(u)
    if not n:return np.zeros(0,F)
    width=768;w=(-n)%width
    x=np.pad(u.astype(F,copy=False),(0,w)).reshape(-1,width)
    y=np.pad(v.astype(F,copy=False),(0,w)).reshape(-1,width)
    return cv.remap(a,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP).ravel()[:n]
rng=np.random.default_rng(1201939)
NOISE=rng.standard_normal((1193,1171),dtype=F)
STREAK=rng.standard_normal((1217,1213),dtype=F)
# A deterministic planar field of small scrapes. The world projection below is in mm;
# two non-parallel fields prevent an artificial directional grain on upright surfaces.
SCUFF=np.zeros((2048,2048),F)
for k in range(15370):
    x,y=rng.integers(0,2048,2);a=float(rng.uniform(0,np.pi))
    l=min(112,4+rng.exponential(13.))
    if k%3==0:a=.18+rng.normal(0,.25)
    t=float(rng.random()**.65)
    cv.line(SCUFF,(x,y),(x+round(l*np.cos(a)),y+round(l*np.sin(a))),t,1 if k%13 else 2)
SCUFF=cv.GaussianBlur(SCUFF,(3,3),.57)
def noise(u,v,s,t=0.):
    return field(NOISE,u/F(s)+F(t)*37.72,v/F(s)+F(t)*41.03)
def alloy(p,axis,uv,part,mat,facing,coarse,grain,metal):
    axial=TURN[part]
    if not axial.any():return np.zeros(len(part),F)
    radial=p-FRAME[part,:3,3]
    radius=np.sqrt(np.maximum(0.,(radial*radial).sum(1)-(radial*axis).sum(1)**2))
    x=uv[:,0];y=uv[:,1]
    d=np.where(axial,np.where(facing>.63,radius,y),y)
    u=np.where(axial,x*.032,x*.088)
    brush=field(STREAK,u,d*1.23)+.58*field(NOISE,u*.41,d*.71)
    ring=np.sin(2.*PI*(d*.459+grain*.058))*.43+np.sin(2.*PI*d*.177)*.24
    return (brush*.79+ring*axial)*metal
def shell_marks(part,p,albedo,rough,metal,bump,wear):
    # Cast ribs, transaxle seal bands, restrained service cut lines, all evaluated
    # in the same local 3D space in which the part was manufactured.
    origin=FRAME[part,:3,3];basis=FRAME[part,:3,:3]
    q=np.einsum('ni,nij->nj',p-origin,basis)
    x,y,z=q.T
    cast=(part==1)
    key=smooth(-z,435.,438.)*(part==1)
    key=np.maximum(key,(part==0)*smooth(26.-z,0.,2.))
    key=np.maximum(key,((part==2)&(y>-153.)&(z>150.)&(z<324.)&(x>-47.)&(x<140.))*F(.9))
    if key.any():
        albedo[:]=blend(albedo,rgb('41484b')+wear[:,None]*9.,key)
        rough[:]=blend(rough,F(.49),key)
        metal[:]=blend(metal,F(.078),key)
    # Double witness line on the balance housing, partly polished away.
    spring=x*F(np.cos(.20897))+z*F(np.sin(.20897))
    d=np.minimum(np.abs(spring+92.)-3.,np.abs(spring+106.)-1.3)
    stripe=(1.-smooth(d,-.65,.7))*(part==7)*sat(1.-wear*.8)
    albedo[:]=blend(albedo,rgb('4c4c45'),stripe)
    rough[:]+=stripe*.039
    bump[:]+=stripe*.064
    # Painted alignment mark on one inside wrist land.
    flag=(part==4)&(x>727.)&(x<742.)&(z>89.)&(abs(y)<99.)
    albedo[flag]=blend(albedo[flag],rgb('4a5456'),sat(.87-wear[flag]))
    # Dark shallow channel around the upper and lower moulding lines.
    d=np.minimum(np.abs(z+439.),np.abs(z+451.))
    seal=np.exp(-(d/1.45)**2)*(part==1)
    albedo[:]*=1.-.29*seal[:,None]
    rough[:]+=.08*seal;bump[:]-=.245*seal
def line_finish(tube,part,uv,mat,albedo,rough,metal,bump,grain,ao):
    if not tube.any():return
    u=uv[:,0];v=uv[:,1]
    weave=tube&matches(mat,'weave')
    sheath=tube&matches(mat,'cable')
    trace=tube&matches(mat,'trace')
    # The rigid helically wound cover has physically spaced ribs. The two other
    # leads use a finer overbraid and a dated, low-contrast vulcanized stripe.
    if weave.any():
        pitch=8.65
        w=.5+.5*np.cos(2.*PI*(v/pitch-u*.0076))
        ribs=smooth(w,.23,.67)
        a=(.73+.33*ribs+.12*grain*.18)
        albedo[weave]*=a[weave,None]
        rough[weave]+=(.113-.171*ribs)[weave]
        bump[weave]+=((ribs-.5)*.85)[weave]
        ao[weave]*=(.88+.115*ribs)[weave]
    if sheath.any():
        track=np.sin(2.*PI*(u*.179+v*.163))*np.sin(2.*PI*(u*.179-v*.163))
        albedo[sheath]*=(1.+.074*track[sheath,None])
        rough[sheath]+=track[sheath]*.029
        bump[sheath]+=track[sheath]*.061
    if trace.any():
        witness=smooth(np.cos(u*.153+part*.439),.94,.993)*trace
        albedo[:]=blend(albedo,rgb('bb8a56'),witness*.63)
        rough[trace]=sat(rough[trace]-.036)
def shade(name,cache,ids,weights,ao,rng):
    ix=ids
    mat=cache['coat'][ix];part=cache['part'][ix]
    p=barycentric(cache['p'],ix,weights)
    n=barycentric(cache['n'],ix,weights)
    uv=barycentric(cache['aux'],ix,weights)
    pitch=cache['pitch'][ix]
    axis=FRAME[part,:3,2]
    facing=np.abs((axis*n).sum(1))
    w=np.column_stack((1.-weights[:,0]-weights[:,1],weights))
    d=w*cache['h'][ix]
    edge=cache['edge'][ix]
    exposure=(np.maximum(0.,edge)*np.exp(-d*F(.41))).max(1)
    cavity=(np.maximum(0.,-edge)*np.exp(-d*F(.37))).max(1)
    # The field is sampled in world millimetres before deformation. Texture
    # stays attached to each moving link even across source UV cuts.
    x,y,z=p.T
    u=x+.519*y-.331*z;v=z+.328*x+.233*y
    a=y-.318*z+.071*x;b=z-.584*x-.347*y
    macro=noise(u,v,217.1,1)*.83+noise(a,b,83.3,2)*.58
    medium=noise(a,b,23.6,4)*.85+noise(u,v,7.4,7)*.45
    fine=noise(u,v,1.54,3)*.89+noise(a,b,2.44,5)*.52
    flake=noise(a,b,.863,8)*.77+noise(u,v,4.2,9)*.62
    grain=rng.standard_normal(len(ix),dtype=F)
    scuffs=np.maximum(field(SCUFF,u*1.26,v*1.26),field(SCUFF,a*1.44+587,b*1.44-266)*.76)
    streak=field(STREAK,(x+.479*y)*.33,z*.025)
    paint=matches(mat,'warmcast','graphite','ochre','charcoal','powder','safety')
    polymer=matches(mat,'rubber','seal','cable','trace','weave','black','soot')
    bare=~(paint|polymer)
    dist=1.-ao
    linearage=(.54+.11*medium+.13*macro+.13*fine+grain*.073)
    brush=alloy(p,axis,uv,part,mat,facing,medium,fine,bare)
    # Micro abrasion exposes dull phosphate first, then isolated metal.
    frag=sat(.44+.26*fine+.174*flake+.128*medium+.08*grain)
    losses=smooth(frag*.78+.56*exposure+.04*macro,.71,.983)*smooth(exposure,.054,.23)*paint
    scratches=smooth(scuffs,.24,.61)*sat(.38+.29*medium+.34*exposure+.115*fine)
    primer=sat(losses*1.38+scratches*.53*paint)
    chips=smooth(losses,.53,.95)*paint
    # Tiny chips are more common on actuator lips, the feet and working jaw.
    foot=1.-smooth(z,2.,412.)
    low=smooth(np.maximum(0.,n[:,2]),.39,.80)
    capillary=sat(.62*dist+.54*cavity+.063*foot)
    dirt=sat(capillary*sat(.76+.37*medium+.27*flake+.14*streak)+.036*low+.042*foot)
    albedo=COLOR[mat].copy();rough=ROUGH[mat].copy();metal=METAL[mat].copy()
    variation=1.+.019*macro+.015*medium+.011*fine+.006*grain+.011*streak*dist
    albedo*=variation[:,None]
    albedo+=((.72+bare*1.55)*grain+brush*4.2+fine*.8)[:,None]
    warm=matches(mat,'warmcast','powder')
    albedo+=warm[:,None]*macro[:,None]*np.asarray([2.,.64,-1.5],F)
    albedo+=exposure[:,None]*np.asarray([9.,9.,8.],F)
    albedo=blend(albedo,rgb('686860')+flake[:,None]*5.,primer*.94)
    albedo=blend(albedo,rgb('999c95')+medium[:,None]*7.,chips)
    albedo=blend(albedo,rgb('9e9d97'),scratches*bare*.51)
    albedo=blend(albedo,rgb('514b41')+flake[:,None]*6.,dirt*.366)
    albedo=blend(albedo,rgb('b3aa98'),sat(.066*foot+.048*low)*sat(linearage))
    rough+=.041*macro+.033*medium+.026*fine+.023*grain+.036*brush
    rough+=dirt*.107-.068*exposure-.054*scratches
    rough=blend(rough,F(.422),primer);rough=blend(rough,F(.35)+fine*.062,chips)
    metal=blend(metal,F(.32),primer)
    metal=blend(metal,F(.81),chips)
    metal*=1.-.43*dirt
    bump=medium*.023+fine*.022+flake*.017+brush*.014
    bump+=.085*exposure-.073*cavity-.22*primer-.098*chips-.091*scratches
    micro=.016+paint*.008+warm*.006+polymer*.005+bare*.0014
    ao=sat(ao*(1.-.14*cavity))
    if name=='ArmShell':shell_marks(part,p,albedo,rough,metal,bump,primer)
    if name=='ArmWorks':line_finish(TUBE[part],part,uv,mat,albedo,rough,metal,bump,grain,ao)
    orm=np.column_stack([np.clip(ao,.24,1.),np.clip(rough,.225,.826),sat(metal)])
    return byte(albedo),byte(orm*255.),bump,pitch,micro,part
def slot(name):
    begin=time.time()
    data=dict(np.load(CACHE/(name+'_source.npz')))
    with np.load(CACHE/(name+'_map.npz')) as raster:
        ids=raster['id'];bary=raster['w']
        assert int(raster['overlap'])==0
    side=ids.shape[0]
    ao=np.load(CACHE/(name+'_ao.npy'))
    finite=ao>=0
    ao=paint_dilation(ao,fill_indices(finite))
    ao=cv.GaussianBlur(ao,(5,5),.745)
    ao=cv.resize(ao,(side,side),interpolation=cv.INTER_LINEAR)
    ao=np.clip(.21+.79*ao,.265,1.)
    mask=ids>=0
    bc=np.zeros((side,side,3),np.uint8);orm=np.zeros_like(bc)
    ht=np.zeros(mask.shape,F);micro=np.zeros_like(ht)
    px=np.ones((side,side,2),F);parts=np.full((side,side),-1,np.int32)
    rng=np.random.default_rng(2179)
    for pos in range(0,side,64):
        r=slice(pos,pos+64)
        valid=mask[r]
        if not valid.any():continue
        ii=ids[r][valid]
        result=shade(name,data,ii,bary[r][valid].astype(F),ao[r][valid],rng)
        for channel,value in zip((bc,orm,ht,px,micro,parts),result):channel[r][valid]=value
        if not pos%1024:print(name,'rows',pos,'time',round(time.time()-begin,2),flush=True)
    del ids,bary,data,ao
    norm=softened_normal(ht,mask,parts,px,micro)
    del ht,parts,micro,px
    pad=fill_indices(mask)
    for a,kind in ((bc,'BC'),(norm,'N'),(orm,'ORM')):save(name+'_'+kind,paint_dilation(a,pad))
    print(name,'completed in',round(time.time()-begin,2),flush=True)
if __name__=='__main__':
    for name in ['ArmParts','ArmShell','ArmWorks']:
        if len(sys.argv)==1 or name in sys.argv:slot(name)

