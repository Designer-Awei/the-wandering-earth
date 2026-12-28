"""Launch-pad steam. One bounded optical integral in the moving port frame."""
import os

from sev_route import CX, RX, JET
from ue_assets import MAT, TEX, Shader, load, u
from ue_flight import connected
from ue_shell import tex_object
from ue_sunrise import scattering


DECK = -7.555  # Top of the caisson in inland.podium, metres.
SIZE = (70., 80., 32.)
NAME = 'LaunchVapor'

# Sample an advected 3-D field in metres, below the turbulent mixing layer
# of the individual jets. The pressure front slows as its circumference
# grows. Spent steam lifts and drifts away even after the pad stops feeding.
WASH = """
struct PadAtmosphere {
    float2 jets;
    float2 wind;
    float age, radius, lift, feed, residue, bleed, head, baseMip, ventAge;

    float density(Texture3D field, SamplerState smp, float3 p, float shadowMip) {
        // Neither the folded distance to the bells nor the gantry locations
        // are used for the texture coordinates. The four wakes must not mirror.
        float z=p.z;
        float2 planar=p.xy-wind*saturate(z*.114);
        float2 q=abs(planar)-jets;
        float r=length(q);
        float2 mast=float2(p.y>0.?12.16:12.94,p.y>0.?10.904:-8.156);
        float side=sign(mast.y);
        float run=(p.y-mast.y)*side;
        float outflow=clamp(run,0.,14.);
        float2 duct=float2(p.x-mast.x+.132*outflow,
                           z-4.24-outflow*(.128+.031*outflow));
        float width=.58+.289*outflow;
        float valve=smoothstep(-.67,.19,run)*(1.-smoothstep(head*.57,head,run))*bleed;
        float pipe=valve*exp2(-dot(duct,duct)/(2.4*width*width));
        pipe*=1.-smoothstep(12.2,17.83,z);
        float wake=residue*(1.-smoothstep(.79*radius,1.42*radius,r))
                  *(1.-smoothstep(lift,1.84*lift,z));
        if(wake+pipe<.001)return 0.;

        // The outer rim curls upwards and back towards the hot centre.
        // Ease through the symmetry planes to keep transport continuous.
        float crest=smoothstep(.33,.92,r/radius);
        float2 radial=q*clamp(planar*.29,-1.,1.)*rsqrt(dot(q,q)+3.4);
        float2 drift=radial*(.47*radius-crest*min(z,1.13*lift)*.64);
        float3 v=float3(planar-drift,z-age*2.83-crest*.47*lift);
        float3 vent=p-float3(-.92,side*6.28,1.96)*ventAge;
        v=lerp(v,vent,saturate(valve)*(1.-smoothstep(.22,1.,wake)));
        float4 n=field.SampleLevel(smp,v*.032+float3(.317,.845,.53),baseMip+shadowMip);
        float4 curl=field.SampleLevel(smp,v*.081+n.arg*.225+
                    float3(.414,.271,-.118*age),baseMip+1.13+shadowMip);
        float billow=dot(n.agr-.5,float3(.73,.52,1.06))
                    +dot(curl.rgb-.5,float3(.59,.34,.22));
        float rr=r/radius+.216*(n.g-.5)+.188*(curl.r-.5);
        float h=z/lift+.247*(n.a-.5)+.184*(curl.g-.5);
        float2 roll=(float2(rr,h)-float2(.708,.567))*float2(2.83,1.79);
        float crown=exp2(-1.28*dot(roll,roll));
        float sheet=exp2(-h*h*9.1)*(1.-smoothstep(.51,1.2,rr))*feed;
        float vapor=saturate(.98*crown+.83*sheet-.176+billow*.67);
        // A trough between the blast trenches keeps the centreline clear.
        float trough=lerp(1.,smoothstep(2.14,10.73,abs(p.y)),smoothstep(1.22,6.35,z));
        float steam=.461*wake*vapor*trough;
        steam+=.652*pipe*saturate(.73+billow)*saturate(1.09-.051*outflow);
        float2 margin=float2(35.,40.)-abs(p.xy);
        float sideFade=smoothstep(.4,5.1,min(margin.x,margin.y));
        return steam*sideFade*smoothstep(0.,.44,z)*(1.-smoothstep(23.,30.9,z));
    }
};

// Draw the exit faces only. Inside, outside and during a crossing the same
// path is evaluated once, up to the first opaque surface along that pixel.
if(Face>0. || Clock<1.27 || Clock>=9.07)return 0.;
float3 d=-normalize(Eye.xyz);
float3 cam=(Origin.xyz-Pivot.xyz)*.01+float3(0.,0.,16.);
PadAtmosphere fog;
fog.jets=float2(@RX@,@JET@);
fog.age=max(0.,Clock-2.39);
fog.ventAge=Clock-.92;
fog.wind=float2(-.862,1.36)*fog.age;
fog.radius=1.47+17.89*(1.-exp(-.821*fog.age));
fog.lift=1.19+7.34*(1.-exp(-1.12*fog.age))+1.42*fog.age;
fog.feed=Throttle*(1.-smoothstep(4.39,6.25,Clock));
fog.residue=smoothstep(2.393,2.731,Clock)*(1.-smoothstep(4.92,8.89,Clock));
fog.bleed=smoothstep(1.27,1.66,Clock)*(1.-smoothstep(2.87,4.13,Clock));
fog.head=1.31+13.52*saturate((Clock-1.27)*.703);
// Exclude empty space above the rolling front. Before ignition the only
// support is around the low gantry outlets, on the far side of the car.
float3 low=float3(1.-36.*smoothstep(1.87,2.39,Clock),-40.,0.);
float3 high=float3(35.,40.,min(31.,max(18.,1.86*fog.lift)));
float3 inv=(step(0.,d)*2.-1.)/max(abs(d),.00001);
float3 a=(low-cam)*inv,b=(high-cam)*inv;
float3 tn=min(a,b),tf=max(a,b);
float first=max(.03,max(tn.x,max(tn.y,tn.z)));
float last=min(tf.x,min(tf.y,tf.z));
float4 clipRay=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip);
float endT=min(last,SceneZ*.01/max(.076,clipRay.w));
if(first>=endT)return 0.;

// Fixed pad-space phase and partial end segments. Changing the opaque depth
// never changes the samples in front of it. No per-frame screen noise.
float pitch=max(.309,(last-first)/64.);
fog.baseMip=max(.12,log2(2.74*pitch));
float phase=dot(cam,d);
float edge=(floor((first+phase)/pitch)+1.)*pitch-phase;
float3 sun=normalize(float3(1.,.061,.189));
float facing=saturate(dot(d,sun));
float3 beam=float3(1.933,1.114,.527)*(.271+.742*pow(facing,5.)+.82*pow(facing,46.));
float3 path=0.;
float trans=1.;
float startT=first;
[loop] for(int k=0;k<66 && startT<endT;++k) {
    float stopT=min(endT,edge);
    float ds=max(.0,stopT-startT);
    float3 p=cam+d*(.5*(stopT+startT));
    float sigma=fog.density(Vapor,VaporSampler,p,0.);
    if(sigma>.001) {
        float n1=fog.density(Vapor,VaporSampler,p+sun*1.48,.62);
        float n2=fog.density(Vapor,VaporSampler,p+sun*4.67,1.14);
        float light=exp(-1.16*sigma-2.84*n1-4.12*n2);
        float2 burner=abs(p.xy)-fog.jets;
        float heat=fog.feed*exp2(-dot(burner,burner)*.085-p.z*.121);
        float3 shade=float3(.095,.105,.129)*(.64+.72*saturate(p.z*.143));
        float3 source=shade+beam*light+float3(4.26,1.32,.216)*heat;
        float opacity=1.-exp(-sigma*ds);
        path+=trans*opacity*source;
        trans*=1.-opacity;
        if(trans<.009)break;
    }
    startT=stopT;
    edge+=pitch;
}
return float4(path/max(1.-trans,.00001),saturate(1.-trans));
"""


# Four small optical domains at the guide seals. Steam rises during blowdown
# and turns down the side as the car accelerates. Preserve the portal through
# the centre of the moving car and never accumulate mist at the seat.
SEAL_SIZE=(7.4,8.4,7.8)
VENT = """
if(Face>0. || Clock<1.247 || Clock>=15.9)return 0.;
float time=Clock;
float3 d=-normalize(Eye.xyz);
float3 c=(Origin.xyz-Pivot.xyz)*.01;
float3 b=float3(3.7,4.2,3.9);
float3 inv=(step(0.,d)*2.-1.)/max(abs(d),.00001);
float3 aa=(-b-c)*inv,bb=(b-c)*inv;
float3 enter=min(aa,bb),leave=max(aa,bb);
float begin=max(.0,max(enter.x,max(enter.y,enter.z)));
float endT=min(leave.x,min(leave.y,leave.z));
float4 clipRay=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip);
float endClip=min(endT,SceneZ*.01/max(.044,clipRay.w));
if(begin>=endClip)return 0.;
float speed=smoothstep(2.718,5.973,time);
float phase=dot(Pivot.xy,float2(.00269,.00137));
float lag=.147*sin(phase);
float valve=smoothstep(1.45+lag,1.78+lag,time)*(1.-smoothstep(4.94+lag,7.19,time));
valve+=.67*smoothstep(7.7,8.55,time)*(1.-smoothstep(9.24,11.88+lag,time));
valve+=.27*smoothstep(12.98,13.89,time)*(1.-smoothstep(14.07,15.77,time));
if(valve<.001)return 0.;
float3 beam=normalize(float3(1.,.061,.189));
float light=.745+1.221*pow(saturate(dot(beam,d)),3.);
float3 color=0.;
float trans=1.;
float stepM=max(.132,(endT-begin)/29.);
float clockSpace=dot(c,d);
float next=(floor((begin+clockSpace)/stepM)+1.)*stepM-clockSpace;
float t=begin;
[loop] for(int k=0;k<31 && t<endClip;++k){
    float stop=min(endClip,next);
    float3 p=c+d*((t+stop)*.5);
    p.xy*=-sign(Pivot.xy);
    float3 delta=b-abs(p);
    float rim=smoothstep(.0,.79,min(delta.x,min(delta.y,delta.z)));
    float run=clamp(p.y-.381,0.,4.);
    float offset=.216+.289*run+.172*run*speed;
    float3 uv=(p-float3(-.22,3.04,1.97-5.618*speed)*time)*.135+phase;
    float4 flow=Vapor.SampleLevel(VaporSampler,uv,1.75);
    float4 detail=Vapor.SampleLevel(VaporSampler,uv*2.87+.211*flow.arg+.078*time,2.47);
    float3 u=p+offset*((flow.rgb-.5)*1.064+.586*(detail.rgb-.5));
    float2 jet=float2(u.x+.409+.139*run,u.z-.319-.363*run+.194*speed*run*run);
    float lateral=exp2(-1.353*dot(jet,jet)/(offset*offset))*smoothstep(.17,.753,u.y);
    float2 axis=float2(length(u.xy)-1.011,u.z-.364+.41*speed);
    float lip=exp2(-dot(axis,axis)*5.481);
    float f=saturate(.66+dot(flow.agr-.5,float3(.88,1.48,.951))+dot(detail.arg-.5,float3(.676,.548,.57)));
    float extinction=valve*rim*f*(lateral*(1.56-.153*run)+.784*lip);
    float absorb=1.-exp(-extinction*(stop-t));
    float3 scatter=float3(.166,.182,.216)+float3(.584,.419,.252)*light*exp(-extinction*1.024);
    color+=scatter*trans*absorb;
    trans*=1.-absorb;
    t=stop;next+=stepM;
}
return float4(color/max(.0001,1.-trans),1.-trans);
"""


def material(name, code, label):
    current = load(MAT+'/M_'+name)
    if current and os.getenv('TWE_REFRESH') != '1' and name not in os.getenv('TWE_SHADERS','').split(','):
        return current
    field = load(TEX+'/V_LFT_Convection')
    if not field:
        raise RuntimeError('LaunchVapor needs V_LFT_Convection from ue_density.build_volume')
    u.log('TWE_SHADER '+name)
    s = Shader(name, 'TRANSLUCENT', unlit=True, two=True)
    s.a.set_editor_properties(dict(disable_depth_test=True,
                                   translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF))
    args = dict(Eye=s.node('CameraVectorWS'), Origin=s.node('CameraPositionWS'),
                Pivot=s.node('ObjectPositionWS'), SceneZ=s.node('SceneDepth'),
                Face=s.node('TwoSidedSign'),
                Vapor=tex_object(s, {'Convection3D':field}, 'Convection3D', -1190, True),
                Clock=connected(s, 'Seconds', s.f('Seconds',0.), (-2221,875)),
                Throttle=connected(s, 'SEVThrust', s.f('SEVThrust',0.), (-2221,1453)))
    return scattering(s, s.calc(code, args, 4, (-801,40), label))


def envelope(s, name, mat, xyz, size, sector, parent=None, order=0):
    from ue_levels import spawn, set_parent
    if name in s.actors:
        raise ValueError('Duplicate actor '+name)
    proxy = spawn(u.StaticMeshActor, name, sector, xyz, tags=('LFT-02',name))
    c = proxy.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube.Cube'))
    c.set_cast_shadow(False)
    c.set_collision_profile_name('NoCollision')
    proxy.set_actor_enable_collision(False)
    c.set_material(0,mat)
    c.set_cull_distance(22500.)
    c.set_editor_property('translucency_sort_priority',order)
    proxy.set_actor_scale3d(u.Vector(*size))
    if parent is not None: set_parent(proxy,parent)
    s.actors[name] = proxy
    return proxy


def mount(s):
    from sev_route import RY
    main=material(NAME, WASH.replace('@RX@',str(RX)).replace('@JET@',str(JET)),
                  'Port / deluge, exhaust roll and gantry relief')
    pad=envelope(s,NAME,main,(CX,0.,DECK+SIZE[2]*.5),SIZE,'54_Valley/Boarding',s.actors['District'])
    valve=material('SealMist',VENT,'Bearing bleed, roll-off in the ascent slipstream')
    for i in (-1,1):
        for j in (-1,1):
            envelope(s,f'SealMist_{i}_{j}',valve,(CX+i*RX,j*RY,6.16),SEAL_SIZE,'25_Launch/Guides',order=1)
    return pad
