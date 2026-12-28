"""A real ascent, in the same local metric reference frame as the in-game B4 car.
Only the orbital backdrop is in kilometres. The sled stays near the floating origin.
"""
from azimuth import *
import wire_shades
import hashlib
HOME=ROOT/'Meshes/Rail'
LIFT=json.loads((HOME/'scene.json').read_text('utf8'))
ATLAS=json.loads((HOME/'Atlas_rail.json').read_text('utf8'))
# film time, camera range, bearing, elevation in metres, target, roll, FOV, looking off-axis
DOLLY=continuum([
 [21.38,48.,-47.,-53.,5.1,-21.,64.,-13.],
 [21.78,45.,-43.,-41.,4.1,-19.,61.,-12.],
 [22.24,40.,-39.,-25.,3.1,-14.,60.,-9.],
 [23.12,34.,-27.,-5.,2.3,-10.,59.,-5.],
 [23.99,25.,-10.,3.7,2.6,4.,61.,-3.],
 [24.56,16.9,2.,5.6,2.8,13.,70.,-1.],
 [24.91,21.,12.,9.7,3.1,16.,74.,0.],
 [25.42,57.,23.,35.,5.,19.,79.,1.],
 [25.90,77.,28.,69.,8.,21.,81.,3.],
 [26.32,79.,34.,76.,-2.,18.,78.,4.],
 [26.78,74.,39.,64.,-9.,14.,74.,6.],
 [27.40,54.,42.,29.6,1.4,8.,67.,8.],
 [27.99,39.,45.,7.3,2.31,3.,59.,10.],
 [28.86,38.,34.,1.84,2.43,-3.,55.,11.],
 [29.83,39.,16.,10.,2.7,-12.,53.,5.],
 [30.81,35.,6.,21.,2.7,-18.,56.,-2.],
 [31.52,42.,3.,31.,2.1,-17.,58.,-4.],
 [32.18,53.,5.,47.,1.4,-11.,61.,-7.],
 [32.95,61.,12.,96.,-.9,-4.,64.,-11.],
 [33.76,67.,17.,182.,-26.,4.,64.,-19.],
 [34.81,136.,23.,392.,-158.,8.,67.,-37.],
 [35.71,310.,38.,818.,-582.,13.,66.,-61.],
 [36.41,385.,46.,1277.,-742.,18.,67.,-74.]
],CubicSpline)
# Cover 520 m to the physical centre of the magnetic gate.
def travelled(t):return 520.478+132.2*(t-26.01)+4.78*(t-26.01)**2
def create_finish(pal):
    shades={
        'Oil02':((.035,.042,.047),.54,.71),
        'Ash02':((.281,.313,.325),.484,.452),
        'Wash02':((.656,.643,.575),.474,.287),
        'Porcelain02':((.816,.803,.741),.419,.177),
        'Gimbal02':((.105,.143,.177),.333,.752),
        'Signal02':((.781,.182,.046),.447,.391),
        'Gilt02':((.711,.321,.048),.394,.606),
        'Heat02':((.276,.242,.198),.431,.891),
        'Film02':((.085,.093,.099),.525,.595),
        'Inlet02':((.014,.023,.031),.162,.508),
        'Seam02':((.14,.143,.154),.398,.561),
        'SEVprint':((.013,.016,.019),.591,.16),
        'WhiteTube':((.781,.857,.866),.29,.318,(3.66,4.68,5.35)),
        'Reaction':((.794,.665,.539),.324,.613,(16.,8.44,3.6)),
        'Magnet02':((.813,.773,.673),.27,.48,(5.83,8.56,12.05)),
        'RailLamp':((.914,.59,.169),.377,.174,(8.48,3.34,.531)),
        'Warning':((.937,.163,.046),.41,.276,(6.51,.551,.046)),
        'Titan':((.194,.217,.24),.383,.711),
        'Cord02':((.147,.163,.18),.31,.679),
        'Fibre02':((.027,.042,.057),.387,.702),
        'BlackGlass':((.008,.017,.031),.159,.568),
        'Etched':((.354,.374,.405),.439,.719),
        'CapSeal':((.019,.026,.031),.777,.071),
        'Ceramide':((.529,.57,.569),.546,.272),
        'Recess':((.008,.012,.018),.71,.111)
    }
    return {k:pal.define('Wire_'+k,*args)for k,args in shades.items()}
def sample(k,inks):
    ii=LIFT[k]
    a=np.load(HOME/(k+'.npz'));vv,indices=a['v'].copy(),a['i'].copy()
    slots=[s.removeprefix('MI_')for s in ii['slots']]
    grey=inks['Gimbal02']
    idx=[inks.get(n,grey)for n in slots]
    vv[:,8]=np.array(idx,np.float32)[vv[:,8].astype('i')]
    return vv,indices
def launch_gear(r,inks):
    main='Sled NoseShield OuterSkin VectorBells ThermalLeafL ThermalLeafR GuidePods TractionBridge Shoe Bridle Chambers WeatherSide SeatBoss_R SeatBoss_L'.split()
    allparts={}
    for k in main+['Rail','Stay','Ribbon','Exchange','InductionTier']:
        allparts[k]=sample(k,inks)
    cart=[];spokes=[]
    for actor in ATLAS['actors']:
        for item in actor['components']:
            key=item['key'].removeprefix('SM_LFT_02_')
            if key not in allparts:continue
            p=v(item['t'])*v(.01,-.01,.01)
            roll,pitch,yaw=np.radians(item['r'])
            basis=rz(-yaw)@ry(-pitch)@rx(roll)
            if key in main:
                if key.startswith('ThermalLeaf'):p[1]=0.
                cart.append(moved(allparts[key],transform(p,basis,item['sx'])))
            if key=='Stay':
                spokes.append(moved(allparts[key],transform(p,basis,item['sx'])))
    rails=[];guide=[]
    for side in [-1,1]:
        rot=rz(pi if side==-1 else 0.)
        pos=(-.68,9.48*side,0.)
        rails.append(moved(allparts['Ribbon'],transform(pos,rot)))
        for d in range(-10,11):
            guide.append(moved(allparts['Rail'],transform((pos[0],pos[1],d*12.-3.4),rot)))
    prop=r.add(assemble(*cart));lines=r.add(assemble(*rails,*spokes))
    guides=r.add(assemble(*guide))
    hoop=r.add(allparts['Exchange'])
    booster=r.add(allparts['InductionTier'])
    return prop,lines,guides,hoop,booster
def frame(t):
    sweep=t-10.
    distance,bearing,z,at,roll,hfov,pan=DOLLY(t)
    psi=np.radians(bearing)
    x=-.68-distance*cos(psi);y=distance*sin(psi)
    eye=v(x,y,z)
    gate=np.exp(-((t-26.01)/.44)**2)
    roll+=gate*.34*sin(t*34.51)
    at+=gate*.029*cos(38.19*t)
    fly=smooth(31.5,35.32,t)
    aim=psi+np.radians(pan)
    d=math.atan2(z-at,distance)
    hd=continuum([[21.,10.51],[22.,11.64],[23.5,13.75],[25.,15.86],[26.,17.51],[28.,19.85],[29.,22.9],[30.3,25.8],[31.5,29.88],[32.86,44.],[34.,77.6],[35.4,130.],[36.,160.]])
    h=hd(t)[0]if np.ndim(hd(t)) else hd(t)
    height,theta,depression,skew,bank,fov=PATH(max(21.25,sweep))
    h=mix(h,height,fly)
    theta=mix(-.001003+(t-25.62)*.000027,theta,fly)
    a0=math.radians(skew)
    roll_object=math.radians(bank)
    dip=mix(d,math.radians(depression),fly)
    f=mix(hfov,fov,fly)
    # The target leaves the lower left naturally before the same horizon as the wide orbital camera.
    q=unit((cos(aim)*cos(dip),-sin(aim)*cos(dip),-sin(dip)))
    down=Lens(eye,eye+q,f,roll,near=.095,far=6550.,focus=np.linalg.norm(eye-(-.68,0.,2.85)),iris=.0029)
    N=v(0.,sin(theta),cos(theta));T=v(0.,cos(theta),-sin(theta));R=v(1.,0.,0.)
    angle=mix(aim+math.radians(25.3),a0,fly)
    fw=cos(dip)*T-sin(dip)*N
    tilt=mix(math.radians(roll),roll_object,fly)
    F=fw*cos(angle)+R*sin(angle)
    side=R*cos(angle)-fw*sin(angle)
    vert=np.cross(R,fw)
    X=cos(tilt)*side+sin(tilt)*vert
    Y=cos(tilt)*vert-sin(tilt)*side
    axis=np.column_stack((X,Y,F))@np.column_stack((down.right,down.up,down.forward)).T
    return down,axis,N*(6371.+h),h
class Wire:
    def __init__(self,r):
        self.r=r
        for key,file in [('planetTex','Earth.jpg'),('spaceTex','Starfield.png'),('weatherTex','Clouds_Mask.jpg'),('nightTex','Night.jpg')]:
            r.texture(key,TEX/('T_ORB_'+file),mono=key=='weatherTex')
        with Image.open(HOME/'Stencil.tga')as img:
            seal=r.ctx.texture(img.size,4,img.convert('RGBA').tobytes())
            seal.build_mipmaps();seal.anisotropy=8.;seal.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            r.bitmaps['seals']=seal
        self.inks=inks=create_finish(r.pal)
        self.car,self.stays,self.guides,self.hoop,self.booster=launch_gear(r,inks)
        self.visible=list(r.objects)
        r.sky()
        self.p=r.ctx.program(vertex_shader=wire_shades.code("plumes.vert"),fragment_shader=wire_shades.code("plumes.frag"))
        columns=engines();self.b=r.ctx.buffer(columns.tobytes())
        self.mesh=r.ctx.vertex_array(self.p,[(self.b,'3f 3f /i','foot','attr')]);self.n=len(columns)
        r.particles=self.streak
        r.globals.update(decal=inks['SEVprint'],coil=inks['Magnet02'],runner=inks['Cord02'])
    def streak(self,cam,t):
        if t<=30.79:return
        r=self.r
        r.atmos.use();r.ctx.enable_only(gl.BLEND);r.ctx.blend_func=gl.ONE,gl.ONE
        for k,a in r.globals.items():put(self.p,k,a)
        tex(self.p,'zRail',r.depth,1)
        put(self.p,'clock',float(t-10.))
        put(self.p,'remote',smooth(30.79,33.13,t))
        self.mesh.render(vertices=6,instances=self.n)
        r.ctx.disable(gl.BLEND)
    def animate(self,t):
        r=self.r
        cam,axis,planet,alt=frame(t)
        h=travelled(t)
        self.guides.model=transform((0.,0.,-(h%12.)))
        self.hoop.model=transform((-.68,.0,520.478-h))
        self.booster.model=transform((-.68,.0,1530.52-h))
        r.objects=[self.car,self.stays,self.guides,self.hoop,self.booster]
        solar=unit((.111,.98,.223))
        lamp=axis.T@solar
        gate=math.exp(-((t-26.015)/.251)**2)
        exposure=.617+.166*smooth(22.,24.11,t)-.208*smooth(29.55,33.48,t)
        r.globals.update(planetEye=planet,axis=axis,sun=lamp,solar=solar,altitude=float(alt),ascent=float(h),through=gate,exposure=exposure,
            drive=.532+.423*smooth(25.957,26.063,t)-.872*smooth(28.99,31.93,t),clearFilm=smooth(30.,32.5,t))
        near=mix(17.,42.,smooth(30.92,32.97,t))
        r.matrixlight(0,(-.68,0.,2.),near,148.)
        r.matrixlight(1,(-.68,0.,3.),91.,476.)
        return cam
def play(name,points,width=928,n=3,quality=0):
    folder=ROOT/'Review'/name
    folder.mkdir(parents=True,exist_ok=True)
    r=wire_shades.camera(width,quality)
    stage=Wire(r)
    for t in points:
        start=time.perf_counter()
        img=r.render(stage,t,n,shutter=.32)
        if r.ctx.error!='GL_NO_ERROR':raise ValueError('GPU')
        img.save(folder/('%06.2f.png'%t))
        print(t,round(time.perf_counter()-start,3),flush=True)
if __name__=='__main__':
    play(sys.argv[1],list(map(float,sys.argv[5:])),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
