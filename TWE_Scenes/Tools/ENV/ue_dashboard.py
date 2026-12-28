"""Physical dashboard, updated by scalar parameters on the console material."""
from ue_assets import *
from ue_fx import sample
READOUT="""
float index=floor(UV.x*2.)+floor(UV.y*2.)*2.;
float2 p=frac(UV*2.)*float2(1024.,512.);
float3 orange=float3(1.536,.614,.147);
float3 active=float3(.596,.976,1.179);
float3 pen=float3(.227,.648,.78);
float3 rgb=Face;
float yaw[6]={A1,A2,A3,A4,A5,A6};
float kph=clamp(abs(Kph),0.,99.);
float supply=clamp(Pressure,0.,6.);
float dist=clamp(Gap,0.,999.);
float smoothPx=max(.687,fwidth(p.y)*.612);
if(index<2.5) {
    bool brake=index>.5&&index<1.5;
    bool guide=index>1.5;
    float value=round(guide?dist:(brake?supply*10.:kph));
    float2 size=guide?float2(79.,151.):float2(81.,142.);
    float2 ctr=guide?float2(796.,262.):float2(258.,268.);
    float2 q=(p-ctr)/size;
    float n=guide?3.:2.;
    float slot=q.x+.5*n;
    slot+=brake?(q.x<0.?.102:-.102):0.;
    float pos=floor(slot);
    float divisor=(pos<n-2.)?100.:((pos<n-1.)?10.:1.);
    float digit=fmod(floor((value+.001)/divisor),10.);
    float2 mapped=float2((digit+clamp(frac(slot),.023,.977))*.1,clamp(.5+q.y,.016,.984));
    float mask=step(0.,slot)*step(slot,n)*step(abs(q.y),.484);
    if(brake&&abs(q.x)<.102)mask=0.;
    float mip=clamp(log2(max(.5,1.524*smoothPx)),0.,5.);
    float glyph=Texture2DSampleLevel(Digits,DigitsSampler,mapped,mip).r;
    float dotMark=brake?1.-smoothstep(5.1-smoothPx,7.+smoothPx,length(p-float2(258.,301.))):0.;
    rgb+=active*max(dotMark,mask*glyph);
    if(!guide) {
        float read=brake?supply/6.:kph/55.;
        float2 axis=p-float2(258.,282.);
        float len=length(axis);
        float a=frac(atan2(axis.y,axis.x)*.159154943-.405);
        float arc=smoothstep(179.-smoothPx,181.+smoothPx,len)*(1.-smoothstep(185.-smoothPx,188.+smoothPx,len));
        rgb+=arc*step(a,.69*saturate(read))*(read>.81?orange:pen);
        float2 dir=float2(cos((.405+.69*saturate(read))*6.2831853),sin((.405+.69*saturate(read))*6.2831853));
        float width=3.7+.17*max(.0,171.-len);
        float pointer=1.-smoothstep(width-smoothPx,width+smoothPx,abs(dot(axis,float2(-dir.y,dir.x))));
        pointer*=smoothstep(132.-smoothPx,135.+smoothPx,dot(axis,dir))*(1.-smoothstep(185.,191.,len));
        rgb=lerp(rgb,orange,pointer);
        int row=clamp((int)floor((p.y-166.)/43.),0,5);
        if(abs(p.y-189.-43.*row)<8.4&&p.x>=602.&&p.x<946.) {
            float u=p.x-602.;
            int k=clamp((int)floor(u/12.),0,28);
            float measure=brake?supply*28./6.:14.+yaw[row]*.7;
            float begin=brake?0.:14.;
            if(frac(u/12.)<.65 && k>=min(begin,measure)&&k<=max(begin,measure))
                rgb=lerp(pen,orange,brake?step(24.,k):step(11.,abs(k-14.)));
        }
    }
    else if(Gap<=0.&&p.x>681.&&p.x<931.&&p.y>352.&&p.y<404.)rgb+=float3(.037,.397,.228);
} else {
    float col=clamp(round((p.x-244.)/110.),0.,5.);
    int i=5-int(col);
    float angle=radians(yaw[i]);
    float2 off=float2(p.x-244.-col*110.,abs(p.y-274.)-79.);
    float2 local=float2(off.x*cos(angle)+(p.y<274.?-off.y:off.y)*sin(angle),
                        (p.y<274.?-off.y:off.y)*cos(angle)-off.x*sin(angle));
    float2 joint=abs(local)-float2(32.,13.);
    float tire=length(max(joint,.0))+min(max(joint.x,joint.y),.0)-3.;
    float mark=1.-smoothstep(-smoothPx,smoothPx,tire);
    float centerLine=1.-smoothstep(2.2,4.7+smoothPx,abs(local.y));
    float3 enamel=lerp(pen,orange,smoothstep(.7,8.,abs(yaw[i])));
    rgb=lerp(rgb,enamel*(.49+.619*centerLine),mark);
}
return rgb*Gain;
"""
def display(tx):
    s=Shader('DriveGlass',unlit=True,two=True)
    uv=s.node('TextureCoordinate',(-1729,-631))
    face=sample(s,tx['T_ICE_Instruments_Panel.png'],uv,'Face','COLOR',(-1286,-656))
    nums=s.node('TextureObjectParameter',(-1266,-379),texture=tx['T_COR_Numeric_Panel.png'],parameter_name='Digits',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    s.n=3
    params=dict(Face=face,Digits=nums,UV=uv,Kph=s.f('SpeedKph',0.),Pressure=s.f('SupplyMPa',4.1),Gap=s.f('RearDistance',70.45),Gain=s.f('Gain',1.123))
    params.update({f'A{k}':s.f(f'Steer{k:02d}',0.) for k in range(1,7)})
    s.output(s.calc(READOUT,params,3,(-511,0),'Driving display | metres to last axle, speed, circuit, alignment'),'EMISSIVE_COLOR')
    return s.finish()
