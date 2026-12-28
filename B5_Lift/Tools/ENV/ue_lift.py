"""Ascent. Looking past the rail car, into the lower stratosphere."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected
def lift(kind,tx):
    if kind=='Fibre':
        from ue_sunrise import trail
        return trail(tx)
    if kind=='Stratum':
        from ue_cloud import volume
        return volume(tx)
    if kind=='Stratos':
        from ue_shell import sky
        return sky(tx)
    if kind=='DustMotes':
        s=Shader(kind,'ADDITIVE',unlit=True,two=True)
        st=s.node('TextureCoordinate')
        t=s.clock()
        s.output(s.calc("""
float2 seed=floor(UV*.5);
float a=dot(seed,float2(2.117,3.841));
float b=sin(.794*T+a);
float h=cos(.392*T+a);
return float3(7.31*h,6.719*sin(a+T*.29),12.3*b+7.412*h);
""",dict(UV=st,T=t),3,(-438,611),'Dust drift in cm'),'WORLD_POSITION_OFFSET')
        s.output(s.calc("""
float2 seed=floor(UV*.5);
float2 p=(UV-2.*seed)*2.-1.;
float a=dot(seed,float2(2.117,3.841));
float shaft=.083+.59*saturate(sin(1.173*T+a));
return pow(saturate(1.-dot(p,p)),2.849)*shaft*D*smoothstep(37.,128.,Dist)*(1.-smoothstep(511.,844.,Dist));
""",dict(UV=st,T=t,D=s.f('Density',.691),Dist=s.node('PixelDepth')),1,(-477,33),'Lens falloff'),'OPACITY')
        s.output(s.tint('Tone',(.59,.694,.891)),'EMISSIVE_COLOR')
        return s.finish()
    if kind=='Defrost':
        s=Shader(kind,mode='TRANSLUCENT',unlit=True,two=True)
        tex=s.node('TextureCoordinate')
        s.output(s.calc("""
float y=abs(ST.y-.5);
float wire=abs(frac(y*71.)-.5);
float aa=min(.49,max(.023,fwidth(y)*52.));
float fine=1.-smoothstep(.018-aa,.061+aa,wire);
float fade=1.-smoothstep(127.,462.,Depth);
return saturate(smoothstep(.422,.449,y)*fine*fade*.44);
""",dict(ST=tex,Depth=s.node('PixelDepth')),1),'OPACITY')
        s.output(s.tint('Tint',(.032,.041,.056)),'EMISSIVE_COLOR')
        return s.finish()
    if kind in ('Diagnostic','Fault'):
        s=Shader(kind,unlit=True,two=True)
        if kind=='Diagnostic':
            base=s.f('Secured',0.)
            a=connected(s,'Collar',base,(-1899,648))
            b=connected(s,'Released',base,(-1899,1176))
            c=s.calc('return lerp(float3(9.71,.23,.048),float3(.156,4.751,3.617),saturate(lerp(Clamped,Free,External)));',
                     dict(Clamped=a,Free=b,External=s.f('Guide',0.)))
        else:
            c=s.calc('float a=saturate(Active)*smoothstep(-.81,.81,sin(Clock*8.2));return lerp(float3(.042,.011,.01),float3(9.47,.344,.071),a);',dict(Active=connected(s,'Fault',s.f('Alarm',1.)),Clock=s.clock()))
        s.output(c,'EMISSIVE_COLOR')
    elif kind=='Embers':
        s=Shader(kind,mode='ADDITIVE',unlit=True,two=True)
        st=s.node('TextureCoordinate');tm=s.clock()
        init="""
float2 seed=floor(UV*.5);
float r=frac(seed.x*.517+seed.y*.692);
float th=frac(seed.y*.3761)*6.283;
float p=frac(Clock*1.17+frac(seed.y*.1703)*.26);
"""
        s.output(s.calc(init+"""
float v=(1.-(1.-p)*(1.-p))*.731;
return float3(cos(th)*71.*v,sin(th)*v*82.,p*(273.+153.*r)-611.*p*p);
""",dict(UV=st,Clock=tm),3,(-742,146),'Connector discharge'),'WORLD_POSITION_OFFSET')
        s.output(s.calc(init+"""
float spark=smoothstep(-.23,.51,sin(Clock*6.22))*saturate((.571-p)*4.);
float2 l=(UV-2.*seed)*2.-1.;
return spark*(1.-smoothstep(.045,1.04,dot(l,l)))*Active;
""",dict(UV=st,Clock=tm,Active=connected(s,'Spark',s.f('Alarm',1.))),1,(-334,-42)),'OPACITY')
        s.output(s.tint('Tint',(28.,9.966,2.417)),'EMISSIVE_COLOR')
    else: raise KeyError(kind)
    return s.finish()
