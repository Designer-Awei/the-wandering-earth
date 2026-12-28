"""Alpine basin and service-road dressing in the departure map."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected

def cirque(tx):
    s=Shader('Cirque',unlit=True,two=True)
    w=s.node('WorldPosition',(-2386,138))
    view=s.node('CameraVectorWS',(-1223,1086))
    cam=s.node('CameraPositionWS',(-1240,1274))
    height=connected(s,'Travel',s.f('Travel',0.),(-2318,851))
    pt=s.calc('return Pos.xyz*.01+float3(0,0,Up);',dict(Pos=w,Up=height),3,(-2018,0),'Geodetic coordinates in metres')
    st=s.calc('return P.xy*float2(1.,-1.)/12160.+.50024414;',dict(P=pt),2,(-1789,-758),'3DEP / station earthworks')
    amps=sample(s,tx['T_LFT_Catchment_Mask.png'],st,'Grade','MASKS',(-1413,-1163))
    normals=sample(s,tx['T_LFT_Basalt_Mask.png'],st,'Ranges','MASKS',(-1407,-853))
    seam=s.calc('return float2(.91*P.x+.131*P.y, .127*P.x-.79*P.y+P.z*.611)/152.;',dict(P=pt),2,(-1738,-387))
    crest=s.calc('return float2(.711*P.x-.74*P.y,.31*P.x+.617*P.y+.4*P.z)/63.5;',dict(P=pt),2,(-1710,-85))
    inset=s.calc('return P.xy/288.;',dict(P=pt),2,(-1778,247))
    cover=s.calc('return (P.xy+P.zz*float2(.561,-.879))/29.2;',dict(P=pt),2,(-1778,497))
    stone=sample(s,tx['T_PH_Moraine_Color.jpg'],seam,'Schist','COLOR',(-1231,-527))
    snow=sample(s,tx['T_PH_Powder_Color.jpg'],crest,'Ice','COLOR',(-1269,-212))
    noise=sample(s,tx['T_SH_Field.png'],inset,'Noise','MASKS',(-1311,77))
    rock=sample(s,tx['T_PH_Moraine_Color.jpg'],cover,'Schist','COLOR',(-1276,382))
    uv=s.calc('return float2(P.x-192.,-P.y+48.)/1792.+.5;',dict(P=pt),2,(-1761,891))
    yard=sample(s,tx['T_LFT_Roads_Mask.png'],uv,'Yard','MASKS',(-1141,843))
    layers=s.calc('return float2(P.x*.77+.817*P.y,-P.z+.114*P.x-.092*P.y)/104.;',dict(P=pt),2,(-1742,1101))
    face=sample(s,tx['T_PH_Moraine_Color.jpg'],layers,'Schist','COLOR',(-1102,1603))
    grains=sample(s,tx['T_PH_Grit_Color.jpg'],cover,'Talus','COLOR',(-1351,2016))
    # Project bedding obliquely down the slope. In the foreground use the
    # full resolution normal, preserving the same phase as the colour and AO.
    slab=s.calc('return float2(.453*P.x-.825*P.y+.081*P.z,-P.z-.293*P.x-.218*P.y)/258.8+.071*Jitter.gb;',dict(P=pt,Jitter=noise),2,(-1772,2392))
    breaks=sample(s,tx['T_PH_Moraine_Grain.jpg'],slab,'GullyNormal','NORMAL',(-1182,2361))
    occlusion=sample(s,tx['T_PH_Moraine_Mask.jpg'],slab,'GullyOcclusion','MASKS',(-1191,2636))
    frost=sample(s,tx['T_PH_Powder_Grain.jpg'],crest,'RimeNormal','NORMAL',(-1247,2900))
    col=s.calc("""
float3 n=normalize(float3(Nor.xy*2.-1.,Nor.z));
float3 d=-normalize(Eye);
float range=length((Pos.xyz-Camera.xyz)*.01);
float moss=dot(Rubble,float3(.33,.48,.19));
float ice=dot(Packed,float3(.33,.48,.19));
float grain=dot(Crag,float3(.33,.48,.19));
float pattern=.96*(moss-.18)+.78*(grain-.16)+.43*(F.g-F.b)+.32*(F.r-.5);
float micro=clamp(.64+.65*ice+.27*pattern,.53,1.26);
float talus=dot(Bare,float3(.316,.49,.194));
float chips=dot(Gravel,float3(.33,.48,.19));
float snowFace=(.41*F.b+.59*F.r)+pattern*.85+(talus-.17)*1.81+chips*.73-.657;
float scree=smoothstep(.33,.821,Grade.r+pattern*.62+snowFace*(.24+.34*(1.-n.z)));
float shard=1.-smoothstep(.21,.91,n.z);
float3 darkRock=float3(.27,.291,.316)*(.121+1.84*moss+.984*grain)+.164*Rubble;
float3 powder=float3(.783,.882,.945)*micro;
darkRock=lerp(darkRock,Bare*float3(.751,.897,1.14)+.376*Gravel,shard*.74);
float relief=smoothstep(.166,.714,1.-n.z)+.464*smoothstep(.09,.53,1.-n.z);
float face=saturate(relief*.86+smoothstep(17.,148.,Local.z)*.18);
float2 glaze=lerp(Bedding.xy,Crust.xy*.541,scree*.617);
float ridgeEdge=dot(glaze,float2(-.938,.347));
float fissure=saturate(1.93*(1.-Cavity.r)+.12*abs(ridgeEdge));
float exposed=face*(.096+fissure*.468+smoothstep(-.217,.275,ridgeEdge)*.364);
scree=saturate(scree-exposed*saturate(1.806-scree*1.156)+.282*max(-ridgeEdge,0.)*face);
float3 frostTint=float3(.728,.841,1.02)*smoothstep(.14,.87,-ridgeEdge)*.187;
float3 albedo=lerp(darkRock,powder+frostTint*face,scree);
float crevice=clamp(1.+.871*ridgeEdge-.697*fissure,.141,1.571);
albedo*=lerp(1.,crevice,face*.878);
float2 edge=abs(Plan.xy-.5);
float valid=1.-smoothstep(.453,.499,max(edge.x,edge.y));
float lane=valid*smoothstep(.17,.87,Yard.r+.219*(chips-.144)+.226*(F.g-.5));
float wear=valid*smoothstep(.11,.947,Yard.b+pattern*.24);
float hard=valid*Yard.g;
float3 gravel=float3(.161,.172,.188)+Gravel*.796;
float tire=smoothstep(.841,1.051,Yard.r);
float3 asphalt=lerp(gravel*1.316,gravel*.813,tire)+powder*(.187+.193*F.g);
albedo=lerp(albedo,gravel+powder*(.171+.241*F.g),wear);
albedo=lerp(albedo,asphalt,lane);
float forward=saturate(dot(d,normalize(float3(1.,.05,.116))));
float shade=pow(saturate(Grade.b*1.15),1.72)*(.39+.57*n.z);
float rim=saturate(dot(n,normalize(float3(-.71,-.339,.579))));
float3 ambient=float3(.101,.157,.236)*(.418+.42*rim+.54*shade);
float3 sun=Grade.g*float3(1.832,1.097,.569)*(.73+.34*Grade.b+.282*pattern);
float3 col=albedo*(sun*(1.-.87*hard)+ambient*(1.-hard*.73))*(.57+.468*shade);
float scoops=pow(saturate(1.27*Grade.b-.195),2.97);
float returnLight=saturate(.73*n.y+.497*n.z-.42*n.x+.487*ridgeEdge);
col*=1.-.276*face*(1.-scoops);
col+=albedo*face*(.138+.711*scoops)*returnLight*float3(.127,.164,.22);
float iceLight=pow(saturate(1.-abs(dot(n,d))),3.9);
col+=iceLight*float3(.871,.54,.277)*(.041+.241*Grade.g)*pow(forward,5.)*face;
col*=saturate(1.23-.281*shard+.58*(talus-.172)+.297*pattern);
col+=float3(.097,.126,.181)*pow(saturate(1.-dot(-d,n)),3.2)*(.12+.349*scree)*(.482+.518*crevice);
float longFog=(1.-exp(-.000164*range))*smoothstep(211.,701.,range);
float3 shadowAir=float3(.183,.262,.352)+pow(forward,10.)*float3(.503,.246,.131);
col=lerp(col,shadowAir,longFog*.73);
return max(.0,col);
""",dict(Eye=view,Camera=cam,Pos=w,Nor=normals,Grade=amps,Rubble=stone,Packed=snow,F=noise,Crag=rock,Yard=yard,Plan=uv,Bare=face,Gravel=grains,Bedding=breaks,Cavity=occlusion,Crust=frost,Local=pt),3,(-637,-228),'Snow catchments / exposed stone / low-angle penumbra')
    from ue_shell import planet
    alt=connected(s,'Height',s.f('Height',.032),(-2039,3384))
    empty=s.node('Constant3Vector',(-1011,3206),constant=color((0.,0.,0.)))
    distance=planet(s,tx,dict(Eye=view,Origin=cam,H=alt,Travel=height),empty)
    out=s.calc("""
float range=length((Cam.xy-P.xy)*.01);
float edge=smoothstep(3120.,5840.,range)*smoothstep(.295,.417,H);
return lerp(NearRock,FarRock,max(edge,smoothstep(.47,.559,H)));
""",dict(NearRock=col,FarRock=distance,H=alt,P=w,Cam=cam),3,(-301,41),'Local 3DEP to orbital geodesic')
    s.output(out,'EMISSIVE_COLOR')
    return s.finish()

def fleet(s):
    from layout_wheel import light_group
    parts={}
    for item in s.data['ICE-01']['instances']:
        if item.get('zone')!='Fleet':continue
        parent=parts.get(item['parent'])
        name='Freight_'+item['label'] if parent else 'N37Truck'
        transform=dict(p=item['p'],q=item['q']) if parent else dict(p=(60.48,12.36,-10.694),yaw=-90.)
        a=s.part('ICE-01',item['key'],**transform,label=name,folder='54_Valley/Freight',
                move=True,parent=parent or s.actors['District'],collide=False)
        parts[item['label']]=a
        a.static_mesh_component.set_editor_property('lighting_channels',light_group(1))
        a.static_mesh_component.set_cull_distance(145700.)
    def lamp(name,p,rgb,power,radius,aim,parent,angle):
        a=s.lamp('Road_'+name,p,rgb,power,radius,aim,angle,.43,False,parent=parent,scatter=0.)
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    for sign in (-1,1):
        lamp('Cab'+str(sign),(17.32,2.13*sign,4.86),(1.,.734,.421),1789.,46.,(39.,2.78*sign,.28),parts['ServiceDeck'],28.)
        lamp('Throw'+str(sign),(45.39,19.74*sign,6.8),(.689,.839,1.),14313.,53.,(65.,16.*sign,-8.),s.actors['District'],39.)
    for j in range(-2,3):
        y=j*44.+18.
        lamp('Span'+str(j),(59.32,y,3.5),(1.,.667,.33),4318.,32.,(62.41,y+3.2,-10.71),s.actors['District'],58.)

    from pass_layout import CRANES
    for j,(x,y,angle,scale) in enumerate(CRANES):
        a=s.part('ICE-08','Crane',p=(x,y,-63.271),yaw=angle,scale=(scale,)*3,
                 label=f'Handler_{j}',folder='54_Valley/Freight',move=True,parent=s.actors['District'],collide=False)
        a.static_mesh_component.set_editor_property('lighting_channels',light_group(1))
        a.static_mesh_component.set_cull_distance(266700.)
