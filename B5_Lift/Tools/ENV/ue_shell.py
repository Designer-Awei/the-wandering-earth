"""A continuous curved-Earth datum shared by sky, the DEM and cloud transport.
Distances in the scattering integral are kilometres. All directions are world space.
"""
from ue_assets import *
from ue_flight import connected

# At low altitude the eye follows the local vehicle to the metre. During the
# compressed orbital section it departs along a curved observation arc.
GEOMETRY = """
float3 d=-normalize(Eye.xyz);
float pixelCone=max(.00004,max(length(ddx(d)),length(ddy(d))));
float3 sunDir=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*H),smoothstep(.074,.598,H)));
float3 up=normalize(float3(float2(-.137,-.028)*smoothstep(.32,1.,H),1.));
float3 E=normalize(cross(float3(0.,1.,0.),up));
float3 N=cross(up,E);
float2 lateral=float2(dot(E,d),dot(N,d));
float2 tangentSun=float2(dot(E,sunDir),dot(N,sunDir));
float mu=dot(d,up);
float sunUp=dot(up,sunDir);
float cosine=dot(d,sunDir);
float R=6371.;
float zEye=.074+(.001*Travel+Origin.z*.00001)+185.*pow(smoothstep(.426,1.,H),1.61);
float rr=R+zEye;
float b=mu*rr;
float2 xyEye=Origin.xy*.00001;
float closest=zEye*(2.*R+zEye);
float disc=b*b-closest;
float horizon=mu+sqrt(max(0.,closest))/rr;
float tLand=closest/max(.0001,-b+sqrt(max(0.,disc)));
float isLand=1.-smoothstep(-pixelCone*.78,pixelCone*.78,horizon);
"""
AIR = """
struct Daylight {
    float3 column(float elevation,float facing) {
        float2 h=float2(7.98,1.46);
        float2 curve=h/6371.;
        float2 w=rsqrt(facing*facing+curve*float2(.67,.69));
        float2 scale=exp(-max(0.,elevation)/h)*h;
        float2 through=scale*w;
        if (facing<0.) {
            float2 extra=min(float2(12.,12.),facing*facing*.5/curve);
            through=max(through,2.509*scale*exp(extra)*rsqrt(curve)-through);
        }
        return float3(through.x,through.y,smoothstep(-.005,.008,facing+sqrt(max(0.,elevation)*.0003139)));
    }
    float altitude(float h,float proj,float dist) {
        float q=dist*(2.*proj+dist);
        float radius=6371.+h;
        return h+q/(sqrt(max(1.,radius*radius+q))+radius);
    }
    float3 sunlight(float elevation,float facing){
        float3 path=column(elevation,facing);
        return exp(-float3(.0058,.01345,.0313)*path.x-.0062*path.y)*path.z;
    }
};
Daylight air;
"""
# Integrate the single scatter source against view and solar extinction. A
# non-uniform quadrature concentrates samples at low altitude and on the limb.
FAR = GEOMETRY+AIR+"""
float3 light=float3(0.,0.,0.);
float3 transmission=1.;
float farDis=b*b-(zEye-92.)*(2.*R+zEye+92.);
float airStart=zEye<92.?0.:max(0.,-b-sqrt(max(0.,farDis)));
float airEnd=max(.0,-b+sqrt(max(0.,farDis)));
if (horizon<0.)airEnd=min(airEnd,tLand);
if (farDis>0. && airEnd>airStart) {
    float3 betaR=float3(.0058,.01345,.0313);
    float3 betaM=float3(.0064,.0061,.0059);
    float phaseR=.059683*(1.+cosine*cosine);
    float phaseM=.03053*pow(max(.047,1.6084-1.56*cosine),-1.5);
    float3 tau=0.;
    float middle=clamp((-b-airStart)/(airEnd-airStart),0.,1.);
    float slope=lerp(.797,.921,smoothstep(40.,310.,airEnd-airStart));
    float a=airStart;
    [loop] for(int j=1;j<=13;++j) {
        float f=float(j)/13.;
        float u=lerp(f,f+f*(1.-f)*(2.*middle-1.),slope);
        float stop=lerp(airStart,airEnd,u);
        float t=.5*(a+stop);
        float z=max(.0,air.altitude(zEye,b,t));
        float muL=(rr*sunUp+t*cosine)/(R+z);
        float2 den=exp(-z/float2(7.98,1.46))*(stop-a);
        float3 densityR=betaR*den.x;
        float3 densityM=betaM*den.y;
        float3 absorb=densityR+densityM+float3(.00061,.00173,.00013)*max(.0,1.-abs(z-25.)/16.)*(stop-a);
        float3 solar=air.sunlight(z,muL);
        float3 bounce=float3(.046,.094,.154)*(.22+.78*smoothstep(-.088,.038,muL));
        light+=exp(-tau-.5*absorb)*((phaseR*densityR+.914*phaseM*densityM)*solar+phaseR*bounce*(densityR+densityM));
        tau+=absorb;
        a=stop;
    }
    light*=float3(17.7,17.5,17.15);
    transmission=exp(-tau);
}
float angle=length(d-sunDir);
float visibility=1.-smoothstep(.005-pixelCone,.005+pixelCone,angle);
float3 space=float3(.00094,.00148,.00342)+max(Stars.rgb-.0021,0.)*.388;
space+=(136.*visibility+1.72*exp(-angle*83.)+.033*exp(-angle*9.1))*float3(1.,.869,.678);
float3 back=space;
if (isLand>0.) {
    float t=min(sqrt(max(.0001,closest)),tLand);
    float2 geo=xyEye+t*lateral;
    float range=length(geo);
    float2 principal=float2(geo.y,-geo.x);
    float2 centre=float2(.296,.498);

    // Three scales in the tangent plane. Cross-fade the radiance, not
    // UV positions, to avoid radially stretching terrain under the rider.
    float2 axis=principal;
    float2 uv=centre+axis/821.;
    float2 uv2=centre+axis/83.;
    float2 uv3=centre+axis/2836.;
    float foot=max(.00015,4096.*pixelCone*t);
    float3 macro=Texture2DSampleLevel(Rocks,RocksSampler,uv,clamp(log2(foot/821.),0.,8.)).rgb;
    float3 fine=Texture2DSampleLevel(Rocks,RocksSampler,uv2,clamp(log2(foot/83.),0.,8.)).rgb;
    float3 farzone=Texture2DSampleLevel(Rocks,RocksSampler,uv3,clamp(log2(foot/2836.),0.,8.)).rgb;
    float3 base=lerp(lerp(fine,macro,smoothstep(11.,22.,range)),farzone,smoothstep(107.,228.,range));
    float snow=smoothstep(.076,.81,dot(base,float3(.31,.51,.18)));
    float3 rock=float3(.026,.044,.074)+float3(.292,.357,.474)*base;
    float3 landColor=rock+snow*float3(.213,.276,.319);
    float along=(rr*sunUp+cosine*t)/R;
    float3 direct=air.sunlight(0.,max(.09,along));
    float3 illumination=float3(.243,.321,.451)+direct*(.771+1.39*saturate(along));
    float twilight=smoothstep(-.269,.018,along);
    float3 land=landColor*illumination*(.46+.54*twilight);
    back=lerp(space,land,isLand);
}
float sunset=1.-smoothstep(.29,.615,H);
// A low sun colours the forward aureole, not the entire hemisphere.
float horizonWarm=sunset*(1.-smoothstep(.061,.646,mu))*(.34+.66*smoothstep(.0,.785,cosine));
light*=lerp(float3(1.,1.,1.),float3(1.378,.751,.458),horizonWarm);
// At steep elevation the path is short. Keep warm horizon scattering,
 // with very little diffuse light behind the first transfer girders.
float zenith=smoothstep(.172,.389,H)*smoothstep(.136,.851,mu);
light*=lerp(float3(1.,1.,1.),float3(.143,.251,.473),zenith);
float3 radiance=back*transmission+light;
radiance+=sunset*float3(.712,.273,.089)*exp(-abs(mu-.096)*4.21)*pow(saturate(cosine),3.94);
float rim=exp(-abs(horizon)*85.)*smoothstep(13.,71.,zEye);
radiance+=rim*float3(.046,.238,.669)*(.45+.55*saturate(cosine));
return max(.0,radiance);
"""

def geometry(s):
    return dict(Eye=s.node('CameraVectorWS',(-2107,-340)),Origin=s.node('CameraPositionWS',(-2113,-78)),
                H=connected(s,'Height',s.f('Height',.032),(-2251,1105)),
                Travel=connected(s,'Travel',s.f('Travel',0.),(-2241,1704)))

def tex_object(s,tx,name,y,volume=False):
    mode=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if volume else u.MaterialSamplerType.SAMPLERTYPE_COLOR
    return s.node('TextureObject',(-1511,y),texture=tx[name],sampler_type=mode)

def planet(s,tx,args,stars):
    return s.calc(FAR,dict(**args,Stars=stars,Rocks=tex_object(s,tx,'T_LFT_RegionalRock.jpg',3524)),
                  3,(-731,1130),'Spherical ground, exponential density and solar transmittance')

def sky(tx):
    from ue_fx import sample
    s=Shader('Stratos',unlit=True,two=True,sky=True)
    stars=sample(s,tx['T_ORB_Starfield.png'],s.node('TextureCoordinate'),'Catalog','COLOR',(-1271,-651))
    s.output(planet(s,tx,geometry(s),stars),'EMISSIVE_COLOR')
    return s.finish()
