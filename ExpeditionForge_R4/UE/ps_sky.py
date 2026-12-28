"""Day/night Earth shader. Input NASA files are imported unchanged and sampled on independent layers."""
from ps_models import *
C=u.LinearColor
SKY=MODELS+'/Astronomy'
def globe_data(s):
    src=LAB/'Orb'/('Sky'+s+'.jpg');dst=SKY+'/Sky'+s
    checks={'BlueMarble':'1684c4f8f51970dcb4a7451302bf3be17bed657aed9fece6f80d7b191e8afa3d','Clouds':'daddaad84d7a33bbbc86cdda3f591099f57cee8607b7bcf3b67eb7e4f7a1c793'}
    assert hashlib.sha256(src.read_bytes()).hexdigest()==checks[s]
    if AS.does_asset_exist(dst):
        t=load(dst)
        if s=='Clouds' and get(t,'address_y')!=u.TextureAddress.TA_MIRROR:
            return save(props(t,address_y=u.TextureAddress.TA_MIRROR))
        return t
    t=props(u.AssetImportTask(),filename=str(src),destination_name=src.stem,destination_path=SKY,automated=True,save=False)
    TOOLS.import_asset_tasks([t]);out=next(o for o in t.get_objects() if isinstance(o,u.Texture2D))
    props(out,compression_settings=T.TC_DEFAULT,srgb=True,never_stream=True,virtual_texture_streaming=False,address_y=u.TextureAddress.TA_MIRROR if s=='Clouds'else u.TextureAddress.TA_CLAMP)
    assert out.get_path_name().startswith(dst)
    return save(out)
class Cosmos(Shader):
    def __init__(self,n):
        super().__init__(n)
        props(self.obj,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
    def num(self,v,x,y):
        if isinstance(v,tuple):return self.node('Constant3Vector',x,y,constant=C(*v,1.))
        if isinstance(v,(int,float)):return self.node('Constant',x,y,r=v)
        return v
    def pair(self,k,a,b,x,y):
        out=self.node(k,x,y)
        self.input(self.num(a,x-190,y+133),out,'A')
        self.input(self.num(b,x-190,y+239),out,'B')
        return out
    def product(self,a,b,x,y):return self.pair('Multiply',a,b,x,y)
    def add(self,a,b,x,y):return self.pair('Add',a,b,x,y)
    def mix(self,a,b,alpha,x,y):
        out=self.node('LinearInterpolate',x,y)
        for i,k,v in [(0,'A',a),(1,'B',b),(2,'Alpha',alpha)]:self.input(self.num(v,x-200,y+152+116*i),out,k)
        return out
    def sat(self,a,x,y):return self.input(a,self.node('Saturate',x,y),'')
    def pow(self,a,p,x,y):return self.input(a,self.node('Power',x,y,const_exponent=p),'Base')
def globe():
    sh=Cosmos('PS_Globe');n=sh.node;add=sh.add;mul=sh.product
    def sample(s,xy,x,y):
        o=n('TextureSample',x,y,texture=globe_data(s),sampler_type=S.SAMPLERTYPE_COLOR)
        if xy is not None:sh.input(xy,o,'UVs')
        return o
    bottom=sample('BlueMarble',None,-2890,-1478)
    sky0=sample('Clouds',None,-2890,-1010)
    detail=sample('Clouds',n('TextureCoordinate',-3210,-546,u_tiling=7.,v_tiling=6.),-2890,-546)
    fine=sample('Clouds',n('TextureCoordinate',-3210,-98,u_tiling=22.,v_tiling=15.),-2890,-98)
    breakup=sample('Clouds',n('TextureCoordinate',-3210,329,u_tiling=52.,v_tiling=37.),-2890,329)
    incoming=n('TextureCoordinate',-3562,934,u_tiling=7.,v_tiling=6.)
    sxy=add(incoming,n('Constant2Vector',-3562,1247,r=.00174,g=-.00337),-3203,921)
    umbra=sample('Clouds',sxy,-2870,923)
    zn=n('PixelNormalWS',-2380,621)
    camera=n('CameraVectorWS',-2370,1026)
    key=sh.pair('DotProduct',zn,(-.704,-.519,.479),-2101,352)
    diffuse=sh.pow(sh.sat(add(mul(key,1.34,-1770,307),.09,-1513,258),-1286,290),.726,-1079,328)
    view=sh.sat(sh.pair('DotProduct',zn,camera,-2089,915),-1771,989)
    edge=sh.input(view,n('OneMinus',-1545,1138),'')
    atmosphere=sh.pow(edge,2.1,-1240,765)
    rim=sh.pow(edge,20.42,-1039,1153)
    shade=sh.pow(edge,6.2,-835,908)
    water=mul(bottom,(.72,.97,1.33),-2349,-1261)
    tint=add(water,(.003,.013,.046),-1855,-1285)
    raw=sh.mul(sky0,1.0,-2360,-860,'R')
    noise=sh.mul(detail,1.,-2281,-411,'R')
    high=sh.mul(fine,1.,-2351,-99,'R')
    vhigh=sh.mul(breakup,1.,-2362,113,'R')
    shadow=sh.mul(umbra,1.,-2350,1416,'R')
    wisps=mul(add(noise,.11,-1961,-427),add(mul(high,1.25,-1815,-183),.69,-1514,-6),-1145,29)
    mass=add(mul(sh.pow(raw,.727,-1723,-765),add(mul(wisps,1.09,-987,179),.327,-777,184),-512,-793),mul(wisps,.326,-582,222),-322,-657)
    density=sh.sat(mul(mass,add(mul(vhigh,.725,-1830,1393),.891,-1602,1354),-10,-602),279,-522)
    shadeMask=sh.sat(add(mul(shadow,-.51,-2064,1438),1.,-1791,1712),-1529,1751)
    tint=mul(tint,shadeMask,-1245,-1367)
    clouds=sh.mix(tint,(.699,.806,.94),density,462,-1247)
    air=add(mul(atmosphere,(.019,.098,.212),-702,163),mul(shade,(.129,.407,.696),-643,553),-390,63)
    light=add(mul(diffuse,1.30,-717,-171),.0135,-411,-285)
    floor=mul(add(clouds,air,-133,-761),light,67,-552)
    scattering=mul(mul(rim,(.238,1.389,3.67),-625,1084),add(.057,diffuse,-249,861),24,618)
    pix=add(floor,scattering,427,-36)
    sh.use(pix,'EMISSIVE_COLOR')
    return sh.done()
def stars():
    sh=Cosmos('PS_Eventide');n=sh.node
    tc=n('TextureCoordinate',-1862,0)
    uv=n('Constant2Vector',-1833,239,r=.5,g=.5)
    d=sh.pair('Distance',tc,uv,-1437,65)
    falloff=sh.input(sh.sat(sh.mul(d,2.,-1182,45),-927,42),n('OneMinus',-689,49),'')
    spot=sh.pow(falloff,3.52,-477,65)
    sh.use(sh.product(spot,(4.15,4.84,5.82),-207,42),'EMISSIVE_COLOR')
    sh.use(spot,'OPACITY')
    props(sh.obj,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=True)
    return sh.done()
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    a=globe();s=stars()
    data=read(B/'Data/Geo/Models.json')
    out=[]
    for name in ['SM_PS_Earth','SM_PS_Stars']:
        out.append(static(name,data[name],ARG=='replace'))
    return out

