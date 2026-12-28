"""Real-time voxel transport for the continuous B4 ascent.
The shell mesh bounds a single full-resolution forward pass. The shape
of every cloud is evaluated along the view and light rays in world space.
"""
from ue_assets import *
from ue_flight import connected
from ue_shell import GEOMETRY,AIR,geometry,tex_object
from ue_sunrise import scattering

DENSITY = """
struct CloudMass {
    // Optical fade and early out have the same support. Fade the
    // premultiplied integral, not extinction (an optically thick bank
    // would stay opaque until the last few frames).
    float valleyWeight(float h) {return 1.-smoothstep(.517,.577,h);}
    // Keep sampling surfaces in cloud space. Clip the first and last
    // segments rather than rescaling every interval to the visible range.
    // A predictor and a midpoint evaluation invert one step of the map.
    float valleyPhase(float t,float radial,float vz,float eye) {
        float anchor=vz>0.?eye-318.:318.-eye;
        return 24.26015132*log2(1.+t*radial/49.)+.081*(abs(vz)*t+anchor);
    }
    float valleyStep(float t,float radial,float vz,float part) {
        float l=49.+t*radial;
        float slope=.081*abs(vz);
        float delta=part/max(.001,slope+35.*radial/l);
        return part/max(.001,slope+35.*radial/(l+.5*delta*radial));
    }
    // On the curved shell, sample at integer values of
    // S = 47 ln(1+r/L) + .42 r + 17 (top-z) r/(L+r).
    // The linear term bounds spacing even at the far tangent, where
    // height along the ray stops being monotonic. r and z are in km.
    float arcPhase(float r,float z) {
        return 32.57791749*log2(1.+r/2.32)+.42*r+17.*(2.14-z)*r/(2.32+r);
    }
    float arcSlope(float r,float z,float dr,float dz) {
        float invR=rcp(r+2.32);
        return .42*dr+(dr*(47.+17.*(2.14-z)*2.32*invR)-17.*r*dz)*invR;
    }
    float arcStep(float r,float z,float dr,float dz,float part) {
        float mid=.5*part/max(.043,arcSlope(r,z,dr,dz));
        float dm=dz+mid*(1.-dz*dz)/(6371.+z);
        return part/max(.043,arcSlope(r+dr*mid,z+.5*mid*(dz+dm),dr,dm));
    }

    // The mantle over the rail yard has a smooth, wind-aligned spine.
    // Only the perimeter of each bank erodes. Preserve its dense interior.
    float local(Texture3D vol,SamplerState vs,float3 p,float footprint,float seconds) {
        if(p.z< -25.5 || p.z>545.)return 0.;
        float4 basin=vol.SampleLevel(vs,p*float3(.000247,.000297,.001141)+float3(.69,.71,.43),max(.28,log2(.081*footprint)));
        float2 w=float2(.824*p.x-.567*p.y,.567*p.x+.824*p.y);
        w+=(basin.ar-.5)*float2(168.,115.);
        float4 stream=vol.SampleLevel(vs,float3(w*float2(.00013,.000291),.122+p.z*.00028)+.327,
                                      max(.23,log2(.071*footprint)));
        float4 hull=vol.SampleLevel(vs,p*float3(.000916,.00108,.00165)+float3(.31,.66,.093),
                                    max(.0,log2(.31*footprint)));
        // The green and blue bands already live in the 3D hull sample.
        // Displace the condensation surface with these co-moving scales.
        // Fade the smaller band on long ray steps to avoid breaking up a
        // distant bank into a repeated pattern of little isolated holes.
        float subcell=(hull.b-.50)*(1.-smoothstep(3.1,14.,footprint));
        float swell=(hull.g-.50)*48.+subcell*18.+(hull.a-.50)*47.;
        float3 offset=(hull.agr-.50)*float3(52.,57.,24.);
        offset.z-=swell;
        float3 q=p+offset;
        float2 xy=q.xy;
        float z=q.z;
        float index=length(xy);
        float breach=smoothstep(11.42,17.54,seconds);
        float loopback=smoothstep(171.,871.,index);
        float kink=(149.*(basin.g-.5)+44.*(hull.g-.5))*loopback;
        float side=abs(xy.y-.193*xy.x-9.+kink);
        float flank=smoothstep(28.,224.,side+index*.034);
        float valley=smoothstep(118.,611.,index);
        float corridor=(1.-smoothstep(21.,123.+.193*index,side))*smoothstep(15.,136.,xy.x)*(1.-breach);
        float lift=.63*(stream.r-.49)+.29*(stream.a-.47)+.33*(basin.r-.49)+.11*(basin.a-.47);
        float rise=lift*valley;
        float crest=136.+176.*flank+31.*valley+327.*rise+95.*(hull.r-.5)+12.*(hull.g-.5)-151.*corridor;
        float fall=smoothstep(crest-42.,crest+34.,z);
        float fill=smoothstep(39.,103.,z)*(1.-fall);
        float bridge=1.-smoothstep(8.,39.,abs(z-127.+xy.x*.106-xy.y*.098));
        bridge*=1.-smoothstep(52.,164.,index);
        fill=max(fill*(.39+.61*saturate(1.5*flank+.85*valley)),.844*bridge);
        float leading=q.x-.157*q.y-58.*(seconds-13.17)-111.*(hull.g-.5);
        float shelf=(1.-smoothstep(-207.,164.,leading))*(1.-smoothstep(914.,1916.,index));
        shelf*=smoothstep(-8.,65.,z)*(1.-smoothstep(127.,242.,z-97.*(hull.a-.5)));
        fill=max(fill,shelf);
        float backfill=smoothstep(.28,.85,breach+.24*(basin.a-.5));
        fill=max(fill,backfill*smoothstep(41.,93.,z)*(1.-smoothstep(101.,197.,z-75.*(basin.r-.5))));
        if (fill<.007)return 0.;
        float core=fill+.45*rise+.217*(hull.r-.5)+.117*(hull.a-.5)+.125*subcell;
        float rim=1.-smoothstep(.52,1.08,core);
        if(footprint<16. && rim>.001) {
            float4 edge=vol.SampleLevel(vs,(p+offset*.83)*float3(.00471,.00483,.00591)+.78,max(.0,log2(1.17*footprint)));
            float rough=dot(edge.rgb-.5,float3(.564,.317,.146));
            if(footprint<5.2) {
                float4 fil=vol.SampleLevel(vs,(p+(edge.gar-.5)*5.+offset*.31)*float3(.012,.011,.016),max(.0,log2(footprint*3.6)));
                rough+=dot(fil.rgb-.5,float3(.247,.157,.083))*(1.-smoothstep(1.28,5.2,footprint));
            }
            float detail=rough*rim*(1.-smoothstep(6.5,16.,footprint));
            // Move the edge of the plume as well as the extinction inside.
            // Leave dense centres and the fixed marching phase alone.
            float edgeBand=smoothstep(.03,.25,fill)*(1.-smoothstep(.64,.92,fill));
            fill=saturate(fill+.684*detail*edgeBand);
            core+=detail;
        }
        return fill*(.06+.94*smoothstep(.081,.862,core))*(.812+.188*flank);
    }

    // Two observed coverage fields determine only how quickly buoyant
    // cells can grow over each horizontal location. They never colour,
    // occlude or composite a pixel. The extinction samples below are 3-D.
    float hydro(Texture2D front,SamplerState fs,Texture2D cells,SamplerState cs,float2 xy,float width) {
        float2 axis=float2(.946*xy.y-.324*xy.x,-.946*xy.x-.324*xy.y);
        float r=length(axis);
        float2 f0=float2(.515,.626)+axis/3193.;
        float2 f1=float2(.511,.504)+axis/1091.;
        float2 ca=float2(.445,.742)+axis/536.;
        // A forming front spans many neighbouring columns. Let the
        // water content vary on that scale. Shorter waves break its edge
        // in three dimensions, never the entire depth of a column.
        float regional=smoothstep(12.,146.,r);
        float reach=max(width,1.1+regional*5.3);
        float f=front.SampleLevel(fs,f0,log2(reach*1.48)).g;
        float j=front.SampleLevel(fs,1.-abs(frac(f1*.5)*2.-1.),log2(reach*5.61)).g;
        float c=cells.SampleLevel(cs,1.-abs(frac(ca*.5)*2.-1.),log2(reach*9.93)).g;
        float a=smoothstep(18.,556.,r);
        float mainFront=lerp(.62*sqrt(f)+.38*sqrt(j),.93*sqrt(f)+.07*sqrt(j),a);
        float water=lerp(mainFront,sqrt(c),lerp(.223,.071,regional));
        return saturate(water);
    }
    // High sheared ice in the sunward sky. A turbulent upper layer, in
    // the same coordinates as the lower deck, can be crossed from below.
    float upper(Texture3D vol,SamplerState vs,float3 p,float width) {
        if (p.z<1.142 || p.z>2.137)return .0;
        float2 q=float2(.938*p.x+.347*p.y,.938*p.y-.347*p.x);
        float range=dot(q,q);
        if(range<3. || range>1681.)return 0.;
        float4 cell=vol.SampleLevel(vs,float3(q*float2(.037,.071),p.z*.226)+float3(.19,.36,.104),
                                   max(.0,log2(width*5.31)));
        float z=1.649+.359*(cell.a-.5)+.263*(cell.r-.5)+.121*sin(.229*q.x-.117*q.y);
        float h=p.z-z;
        float band=1.-smoothstep(.035,.285,abs(h));
        if(band<.005)return 0.;
        float3 coordIce=float3(q.yx*.196+cell.ab*.162,h*.41);
        float4 silk=vol.SampleLevel(vs,coordIce*float3(1.43,.591,1.34),max(.0,log2(width*19.7)));
        float convective=cell.r*.58+cell.g*.278+silk.r*.413+silk.g*.12+silk.b*.122;
        float veil=smoothstep(.562,.899,convective+band*.088);
        if(veil<.002)return 0.;
        float3 trail=float3(q.x*.391+q.y*.086,q.y*.528,h*.964)+silk.arg*float3(.124,.193,.216);
        float4 gust=vol.SampleLevel(vs,trail,max(.0,log2(width*47.)));
        float cut=.243*(gust.g-.5)+.396*(gust.r-.5)+.137*(gust.b-.5);
        float coverage=veil*smoothstep(.638,.937,convective+band*.064+cut);
        float core=smoothstep(.041,.338,abs(q.y)/max(1.,q.x));
        return coverage*band*(.095+.222*core)*smoothstep(3.,47.,range)*(1.-smoothstep(369.,1681.,range));
    }

    // Cumulus lifting off the foothills. They use smaller horizontal
    // cells and a lower inversion than the synoptic weather system.
    // Both receive the same solar shadow tracing as the curved deck.
    bool outside(float3 p) {
        // No body below the local gap radius. The narrow foothill cells
        // cannot reach the ice layer, which is integrated separately.
        float r2=dot(p.xy,p.xy);
        return r2<3.77 || (r2<=94. && (p.z>1.472 || p.z<.147));
    }
    float uplift(Texture3D vol,SamplerState vs,float3 p,float water,float width) {
        if(p.z>1.472 || p.z<.147)return .0;
        float4 hill=vol.SampleLevel(vs,p*float3(.084,.119,.253)+.23,max(.0,log2(width*16.3)));
        float3 q=p+float3(.39,.44,.19)*(hill.arg-.5);
        float4 lobes=vol.SampleLevel(vs,q*float3(.367,.391,.665)+.41,max(.0,log2(width*64.)));
        float altitude=p.z+.101*(lobes.a-.5);
        float growth=.311*(water-.47)+.701*(hill.r-.5)+.226*(hill.g-.5)+.16*(lobes.r-.5);
        float base=.233+.084*(hill.a-.5);
        float cap=.581+1.36*growth+.233*(lobes.g-.5);
        float cloud=smoothstep(base-.056,base+.093,altitude)*(1.-smoothstep(cap-.14,cap+.21,altitude));
        if(cloud<.003)return 0.;
        float3 warp=(lobes.agr-.5)*float3(.085,.086,.046)+.24*(q-p);
        float4 wisp=vol.SampleLevel(vs,(p+warp)*float3(.978,1.137,1.652),max(.0,log2(width*171.)));
        float volume=.184+growth+.256*(lobes.g-.5)+.121*(lobes.b-.5);
        float margin=1.-smoothstep(.042,.37,volume);
        volume+=margin*dot(wisp.rgb-.5,float3(.191,.133,.064));
        if(width<.068) {
            float4 edge=vol.SampleLevel(vs,(p+warp*.64+wisp.agr*.019)*3.971,max(.0,log2(width*547.)));
            volume+=dot(edge.rgb-.5,float3(.123,.087,.054)*margin)*(1.-smoothstep(.017,.068,width));
        }
        return cloud*smoothstep(-.134,.345,volume+.18*(cloud-.87));
    }
    float density(Texture3D vol,SamplerState vs,float3 p,float water,float width) {
        float d2=dot(p.xy,p.xy);
        if(outside(p))return 0.;
        float basin=1.-smoothstep(94.,673.,d2);
        float lower=0.;
        if(basin>.001)lower=uplift(vol,vs,p,water,width)*smoothstep(3.77,17.41,d2);
        if(basin>.999)return lower;
        float2 curl=float2(.817*p.x-.577*p.y,.577*p.x+.817*p.y);
        float3 drift=float3(curl,p.z)*float3(.00472,.00497,.065)+float3(.363,.793,.149);
        float4 synoptic=vol.SampleLevel(vs,drift,max(.0,log2(.986*width)));
        float twist=smoothstep(123.,862.,length(p.xy));
        float2 distort=(synoptic.ag-.5)*(5.37+4.74*twist)+twist*float2(9.11*sin(.0136*p.y+.0027*p.x),6.723*cos(.0161*p.x-.0071*p.y));
        float3 coord=float3(p.xy+distort+p.z*float2(.48,-.32),p.z)*float3(.0197,.0216,.182)+float3(.16,.22,.58);
        float4 body=vol.SampleLevel(vs,coord,max(.0,log2(5.37*width)));
        // Resolve the main ridge and prevailing flow before shaping the
        // towers. Preserve long, continuous fronts and quiet clearings.
        float regional=smoothstep(354.,9100.,d2);
        float mask=(1.36+.29*twist)*(water-.329)+.331*(synoptic.r-.5)+.088*(synoptic.g-.5);
        mask+=twist*(.143*(synoptic.a-.5)-.026);
        float localWeather=1.-smoothstep(267.,1704.,d2);
        mask+=localWeather*(.133*(body.b-.5)-.229);
        float depth=saturate(.425+mask+lerp(.316,.168,regional)*(body.r-.5)+.102*(body.a-.5));
        float z=p.z+(body.g-.5)*.098+(body.b-.5)*.022;
        float cap=.374+(.968+.202*localWeather)*depth*depth+.162*depth;
        cap+=.216*(body.a-.5)+.264*(body.g-.5)+.188*(synoptic.g-.5);
        cap+=localWeather*(.413*(body.r-.52)+.253*(body.b-.51)-.112);
        float base=.236+.113*(1.-depth);
        float thick=smoothstep(base-.059,base+.163,z)*(1.-smoothstep(cap-.209,cap+.237,z));
        if (thick<.003 || depth<.115)return lower*basin;
        float3 shift=(body.arg-.5)*float3(.946,1.047,.207);
        float4 towers=vol.SampleLevel(vs,float3(curl+distort*.283,p.z)*float3(.052,.057,.289),
                                      max(.0,log2(width*12.7)));
        shift+=.214*(towers.agr-.5);
        float4 lobes=vol.SampleLevel(vs,(p+shift)*float3(.105,.114,.291),max(.0,log2(width*29.2)));
        // Coverage defines the body. At cloud edges, add gently tapered
        // erosion. Small cells must not punch through an opaque core.
        float coverage=(depth-.395)*1.27+.092*(body.g-.5)+.121*(thick-.73);
        coverage+=dot(towers.rga-.5,float3(.209,.095,.079));
        float fringe=1.-smoothstep(.057,.352,abs(coverage));
        coverage+=fringe*dot(lobes.rgb-.5,float3(.151,.081,.045));
        if(width<.185 && fringe>.001) {
            float4 breakup=vol.SampleLevel(vs,(p+shift*.47+lobes.gar*.092)*float3(.411,.481,.648),max(.0,log2(width*126.)));
            coverage+=dot(breakup.rgb-.5,float3(.103,.069,.046))*fringe*(1.-smoothstep(.041,.185,width));
        }
        float core=thick*smoothstep(-.248,.263,coverage)*(.417+.489*depth);
        return lerp(core,lower,basin);
    }
    float shell(Texture3D vol,SamplerState vs,Texture2D front,SamplerState fs,
                Texture2D cells,SamplerState cs,float3 p,float width) {
        if(outside(p))return 0.;
        return density(vol,vs,p,hydro(front,fs,cells,cs,p.xy,width),width);
    }
};
CloudMass mass;
"""

LOW = """
float4 proj=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip);
// An unoccupied sky pixel stores a practically infinite linear Z.
float sceneMetres=min(14900.,SceneZ*.01/max(.076,proj.w));
if(sceneMetres<=5.)return 0.;
float3 observer=Origin.xyz*.01+float3(0.,0.,Travel);
float3 path=0.;
float through=1.;
float along=saturate(cosine);
float toward=pow(along,6.);
float discLight=1./(1.+223.*max(.0,1.-cosine));
float3 under=float3(.020,.041,.081);
float3 scatter=float3(.202,.127,.097);
float3 beam=float3(2.84,1.406,.477);
float3 wind=float3(2.03,-5.06,.421)*(Clock-9.);
float valleyWeight=mass.valleyWeight(H);
float distantLight=smoothstep(.331,.417,H);
if (valleyWeight>0.) {
    float vz=abs(d.z)<.00001?.00001:d.z;
    float2 span=(float2(-12.,526.)-observer.z)/vz;
    float start=max(4.,min(span.x,span.y));
    float end=min(min(max(span.x,span.y),sceneMetres),5950.);
    float section=max(.0,end-start);
    if(section>.01) {
        // The car moves vertically. Use fixed planes of world altitude,
        // mixed with logarithmically spaced cylinders about the guideway.
        // The phase of a descending ray at a fixed point no longer changes
        // with the observer's height. Integrate partial segments at both ends.
        float radial=length(d.xy);
        float first=start;
        float phase=mass.valleyPhase(start,radial,d.z,observer.z-wind.z);
        float part=1.-frac(phase);
        [loop] for (int j=1;j<=271;++j) {
            if(first>=end)break;
            float ds=min(end-first,mass.valleyStep(first,radial,d.z,part));
            float t=first+.5*ds;
            first+=ds;
            part=1.;
            if(ds<.00008)continue;
            float3 p=observer+t*d-wind;
            float width=max(.174,max(pixelCone*t*1.08,ds*.214));
            float density=mass.local(Vapor,VaporSampler,p,width,Clock);
            float depth=.0247*density*ds*(1.-smoothstep(2340.,5930.,length(p.xy)));
            if(depth<.00014) continue;
            // Merge adjacent shadow intervals once the valley is well
            // below the camera. Retain total length and first moment of
            // the extinction quadrature. Primary ray positions never move.
            float shade=(2.96+10.6*distantLight)*density
                       +(32.1+28.*distantLight)*mass.local(Vapor,VaporSampler,p+sunDir*(28.+10.*distantLight),max(width,2.77+2.21*distantLight),Clock)
                       +(126.+44.*distantLight)*mass.local(Vapor,VaporSampler,p+sunDir*(182.-21.84*distantLight),max(width,13.),Clock);
            [branch] if(distantLight<1.) {
                shade+=(1.-distantLight)*(10.6*mass.local(Vapor,VaporSampler,p+sunDir*6.27,max(width,.96),Clock)
                                        +72.*mass.local(Vapor,VaporSampler,p+sunDir*78.,max(width,6.7),Clock));
            }
            float direct=exp(-.046*shade);
            float indirect=exp(-.011*shade);
            float sky=saturate((p.z-53.)/294.);
            float penumbra=1.-exp(-2.7*density-.32);
            float fromAbove=smoothstep(.17,.73,-d.z);
            float3 source=under*(1.11+.97*sky)+scatter*indirect*(.499+.637*toward+.172*sky);
            source+=fromAbove*(float3(.065,.058,.096)+float3(.227,.147,.103)*indirect)*(.39+.71*sky);
            source+=beam*direct*(.243+.126*fromAbove+.542*toward+1.346*discLight)*(.594+.64*penumbra);
            float haze=1.-exp(-t*.000165);
            source=lerp(source,float3(.178,.213,.282)+float3(.613,.312,.122)*toward,haze);
            float absorbed=1.-exp(-depth);
            path+=through*absorbed*source;
            through*=1.-absorbed;
            if (through<.007)break;
        }
    }
}
"""
# Solve the entry and exit of the curved shell, including the case of a
# rider below its base. No random offset, dither mask or temporal stipple.
HIGH = """
// Keep a second integral for the local valley. From above the cap
// it is the regional deck that must receive light first.
float3 valleyRadiance=valleyWeight*path;
float valleyVisibility=lerp(1.,through,valleyWeight);
path=0.;
through=1.;
float top=2.14;
float cTop=(zEye-top)*(2.*R+zEye+top);
float dTop=b*b-cTop;
float bottom=.148;
float cBase=(zEye-bottom)*(2.*R+zEye+bottom);
float dBase=b*b-cBase;
if((valleyVisibility>.007 || zEye>.33) && dTop>0. && (cTop<=0. || b<0.) && sceneMetres>8.) {
    float exitTop=-b+sqrt(dTop);
    float nearTop=cTop>0.?cTop/max(.0001,exitTop):0.;
    float start=max(0.,nearTop);
    float end=exitTop;
    if (cBase>=.0 && dBase>0. && b<0.)end=min(end,cBase/(-b+sqrt(dBase)));
    if (cBase<.0)start=max(.0,-b+sqrt(max(0.,dBase)));
    if (horizon<0.)end=min(end,tLand);
    // True scene-depth occlusion at the ship and in the valley. At long
    // range the DEM has become a geodesic projection in its own shader.
    float remote=smoothstep(.413,.521,H)*smoothstep(.33,.714,sceneMetres/max(100.,Travel))
                *(1.-smoothstep(-.035,.021,d.z));
    float skyPixel=smoothstep(9720.,10460.,sceneMetres);
    float solid=min(end,sceneMetres*.001);
    end=lerp(solid,end,max(remote,skyPixel));
    end=min(end,start+lerp(41.,129.,smoothstep(2.4,53.,zEye)));
    float span=end-start;
    // Bound the empty cylinder under the cable. At the first
    // possible intersection even the upper ice must be 1.73 km
    // from its axis. Keep the same radii on both sides of the bound.
    float3 advect=(Clock-9.)*float3(.0033,-.0091,.0002);
    float clearRun=max(0.,1.72-length(xyEye-advect.xy))/max(.0001,length(lateral));
    [branch] if(span>.0007 && end>clearRun) {
        float tMid=.5*(start+end);

        float apparent=(rr*sunUp+tMid*cosine)/(R+2.);
        float3 sdir=normalize(float3(tangentSun,apparent));
        float high=smoothstep(.389,.782,H);
        float heightPhase=smoothstep(.346,.752,H);
        float warm=1.-smoothstep(.283,.674,H);
        float3 groundTint=lerp(float3(.041,.051,.091),float3(.038,.073,.161),heightPhase);
        float3 shadowTint=lerp(float3(.492,.189,.126),float3(.326,.425,.645),heightPhase);
        float3 sunlight=lerp(float3(2.53,1.073,.327),float3(1.581,1.469,1.364),heightPhase);
        float terminator=.283+.717*smoothstep(-.236,.061,apparent);
        float widthSky=lerp(.106,.023,smoothstep(9.,146.,zEye));
        float airView=exp(-abs(horizon)/widthSky);
        float3 veil=lerp(float3(.396,.458,.646)+toward*float3(.621,.284,.082),
                        float3(.123,.366,.716)+toward*float3(.446,.326,.264),high);
        float3 ambient=groundTint+shadowTint*(.136+.126*heightPhase);
        // Use the same family of surfaces below, within and above the deck.
        float horizontal=length(lateral);
        float last=max(start,clearRun);
        float r=last*horizontal;
        float h0=air.altitude(zEye,b,last);
        float phase=mass.arcPhase(r,h0);
        float part=1.-frac(phase);
        [loop] for(int k=1;k<=174;++k) {
            if(last>=end)break;
            float ds=min(end-last,mass.arcStep(r,h0,horizontal,(b+last)/(R+h0),part));
            float t=last+.5*ds;
            last+=ds;
            r=last*horizontal;
            h0=air.altitude(zEye,b,last);
            part=1.;
            if(ds<.00001)continue;
            float3 p=float3(xyEye+t*lateral,air.altitude(zEye,b,t))-advect;
            if(p.z>2.136 || dot(p.xy,p.xy)<2.99)continue;
            bool iceOnly=mass.outside(p);
            if(iceOnly && p.z<1.142)continue;
            // The projected width of a pixel on the shell grows toward
            // tangency. Filter the 3-D erosion and weather together.
            float incidence=abs(b+t)/(R+p.z);
            float grazing=min(7.7,rsqrt(.0067+incidence*incidence));
            float width=max(.0019,max(t*pixelCone*(.72+.479*grazing),ds*.274));
            float cover=mass.hydro(Front,FrontSampler,Cells,CellsSampler,p.xy,width);
            float ice=mass.upper(Vapor,VaporSampler,p,width);
            float den=mass.density(Vapor,VaporSampler,p,cover,width)+ice;
            float opacity=den*ds*5.47;
            if (opacity<.00024)continue;
            // The first shadow interval includes the view sample. Reuse
            // it to estimate near extinction without a fourth density trace.
            float shade=.026*(den-ice)
                       +.220*mass.density(Vapor,VaporSampler,p+.14714*sdir,cover,max(width,.039))
                       +.657*mass.density(Vapor,VaporSampler,p+.563*sdir,cover,max(width,.132))
                       +1.454*mass.shell(Vapor,VaporSampler,Front,FrontSampler,Cells,CellsSampler,p+1.563*sdir,max(width,.163));
            if(ice>.002)shade+=ice*.286+mass.upper(Vapor,VaporSampler,p+.426*sdir,max(width,.076));
            float lit=exp(-shade*lerp(4.48,3.45,high));
            float soft=exp(-shade*lerp(.986,.793,high));
            float rim=lerp(.763,1.16,exp(-2.107*den));
            float3 source=ambient*(.66+.469*saturate(p.z*.541))+shadowTint*soft*(.448+.235*toward);
            source+=sunlight*lit*(.538+.427*toward+1.617*discLight)*rim;
            // Light scattered down into the cap softens the dark
            // underside seen through gaps from the orbital cameras.
            float skylight=saturate(.23+.711*p.z);
            source+=high*skylight*float3(.118,.127,.151)*(.67+.33*soft);
            source*=terminator;
            float inAir=min(t,63./max(.214,abs(mu)*5.39));
            float haze=1.-exp(-.0178*inAir);
            haze=lerp(haze,.112+.868*airView,smoothstep(7.,86.,zEye));
            source=lerp(source,veil,haze);
            float lower=1.-smoothstep(.91,2.62,zEye);
            if(ice>.0)source=lerp(source,float3(.512,.229,.116)+beam*(.077+.231*lit+.274*discLight),warm*saturate(ice/max(.01,den)));
            float shut=smoothstep(11.,24.73,t)*(1.-smoothstep(26.46,39.7,t));
            float shift=1.-smoothstep(21.,39.81,t)*lower;
            shift*=1.-lower*shut*.469;
            opacity*=shift;
            float absorbed=1.-exp(-opacity);
            path+=through*absorbed*source;
            through*=1.-absorbed;
            if(through<.006)break;
        }
    }
}
float aboveValley=smoothstep(.313,.812,zEye)*smoothstep(.013,.217,-d.z);
path=lerp(valleyRadiance+valleyVisibility*path,path+through*valleyRadiance,aboveValley);
through*=valleyVisibility;
// At altitude, trace the illumination received by the terrain below
// visible breaks in the cloud cover. This is actual 3-D transmittance,
// projected towards the low sun. Leave the airborne foreground untouched.
if(through>.001 && horizon<-.008 && H>.34 && sceneMetres>1260.) {
    float clear=smoothstep(1380.,2651.,sceneMetres)*smoothstep(.342,.517,H)*smoothstep(.009,.084,-horizon);
    float2 soil=xyEye+tLand*lateral;
    float groundLight=max(.197,(rr*sunUp+cosine*tLand)/R);
    float3 beamDir=float3(tangentSun/groundLight,1.);
    float groundWidth=max(.029,tLand*pixelCone);
    float shadow=0.;
    [loop]for(int k=0;k<4;++k){
        float z=.294+.279*float(k);
        float3 above=float3(soil,0.)+z*beamDir-float3(.0033,-.0091,.0002)*(Clock-9.);
        shadow+=mass.shell(Vapor,VaporSampler,Front,FrontSampler,Cells,CellsSampler,above,max(.059,groundWidth));
    }
    float extinct=.359*clear*(1.-exp(-shadow*1.23));
    path+=float3(.042,.067,.119)*extinct*through;
    through*=1.-extinct;
    // Integrate the diffuse sky contribution on the clear part of the
    // diagonal path. A shadowed valley never goes to space black.
    float column=rcp(max(.304,sqrt(max(0.,disc))/R));
    float fill=clear*smoothstep(3.6,48.,zEye)*(1.-exp(-.287*column));
    path+=float3(.151,.246,.397)*fill*through;
    through*=1.-fill;
}
return float4(path/max(1.-through,.00001),saturate(1.-through));
"""

def volume(tx):
    s=Shader('Stratum','TRANSLUCENT',unlit=True,two=True)
    s.a.set_editor_properties(dict(disable_depth_test=True,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF))
    args=geometry(s)
    args.update(SceneZ=s.node('SceneDepth'),Clock=connected(s,'Seconds',s.clock(),(-2529,2446)),
        Vapor=tex_object(s,tx,'Convection3D',-911,True),
        Front=tex_object(s,tx,'T_LFT_WeatherFront.jpg',-1312),
        Cells=tex_object(s,tx,'T_LFT_WeatherCells.jpg',-1738))
    out=s.calc(GEOMETRY+AIR+DENSITY+LOW+HIGH,args,4,(-783,83),'B4 / Beer-Lambert integration of local and curved cloud volumes')
    return scattering(s,out)
