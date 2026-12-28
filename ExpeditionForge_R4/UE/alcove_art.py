"""Palette and fixtures for the pressure transfer compartment, executed by alcove.py.

Existing complex shaders and grunge/lettering on the source meshes are retained.
Only placed component instances in this map acquire new material references.
"""
TOOLS=u.AssetToolsHelpers.get_asset_tools()
palette={
 # linear RGB, roughness, metallic, wear
 'Shell': (.342,.324,.270,.485,.09,.44),
 'Liner': (.432,.407,.348,.53,.09,.32),
 'Door': (.251,.246,.219,.42,.21,.35),
 'Guard': (.166,.171,.158,.49,.24,.41),
 'Grey': (.112,.122,.125,.475,.33,.47),
 'Rib': (.065,.071,.075,.397,.54,.44),
 'Steel': (.177,.184,.177,.347,.85,.45),
 'Silver': (.352,.343,.319,.306,.87,.27),
 'Nickel': (.24,.246,.243,.276,.90,.28),
 'Black': (.029,.033,.036,.394,.44,.37),
 'Seal': (.013,.014,.015,.74,.013,.21),
 'Rescue': (.225,.046,.023,.47,.18,.4),
 'Copper': (.331,.129,.046,.436,.44,.40),
 'Safety': (.462,.207,.05,.454,.19,.36),
 'LED': ((.94,.864,.695),1.8),
 'Edge': ((.731,.864,.915),1.52),
 'Warm': ((1.,.56,.22),1.28),
 'Window': ({},),
}
groups={
 'Shell':'CabinWhite White',
 'Liner':'Ivory FrostWhite Enamel',
 'Door':'',
 'Guard':'CabinIcePaint Cartridge Satin',
 'Grey':'Storm FlightMetal',
 'Rib':'Steel Slate Graphite BlueIron',
 'Steel':'CabinAlloy Etched Invar',
 'Silver':'CabinNickel Nickel',
 'Nickel':'Titan Titanium',
 'Black':'Navy CabinLead Jet Baffle',
 'Seal':'Rubber CabinRubber Seal',
 'Rescue':'Carmine CabinOrange Orange Rescue CabinRescue FlightRed',
 'Copper':'Binder Copper',
 'Safety':'Safety Ochre CabinOchre GripPaint',
 'LED':'CabinDay WhiteTube',
 'Edge':'CabinCold Cold CabinFloat AisleLamp',
 'Warm':'CabinHoney CabinWarm FlightLamp Warm Honey Tube',
 'Window':'Porthole',
}
remap={'MI_'+k:n for n,row in groups.items() for k in row.split()}
materials={}
def param(name,value):
 folder=ROOT.rstrip('/')
 parent=viewport_glass() if len(value)==1 else AS.load_asset('/Game/TWE/Environment/Materials/'+{6:'M_Hull',2:'M_Beacon'}[len(value)])
 assert parent,name
 n='MI_AL_'+name
 mat=AS.load_asset(ROOT+n) if AS.does_asset_exist(ROOT+n) else TOOLS.create_asset(n,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 mat.modify()
 ML.set_material_instance_parent(mat,parent)
 if len(value)==1 and hasattr(ML,'clear_all_material_instance_parameters'):ML.clear_all_material_instance_parameters(mat)
 if len(value)==6: col=value[:3]; scalars=dict(zip(('Rough','Metal','Wear','Ice'),(*value[3:],0.)))
 elif len(value)==2: col=value[0];scalars={'Glow':value[1]}
 else:col=None;scalars=value[0]
 if col:ML.set_material_instance_vector_parameter_value(mat,'Albedo',C(*col,1.))
 for k,v in scalars.items():ML.set_material_instance_scalar_parameter_value(mat,k,v)
 ML.update_material_instance(mat)
 assert AS.save_loaded_asset(mat,only_if_is_dirty=False),n
 return mat
def coat(a,moving):
 nos=0
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh:continue
  for i,src in enumerate(c.get_materials()):
   old=src.get_name() if src else ''
   key=remap.get(old)
   if not key: continue
   if moving and key=='Shell':key='Door'
   a.modify(); c.modify()
   c.set_material(i,materials[key])
   nos+=1
 return nos
# Intensities in the source fixture's own candela units. The orbit exterior,
# common lighting profile and sensor grade remain untouched.
cool=(.79,.894,1.);day=(1.,.954,.832);linen=(1.,.806,.595);fire=(1.,.466,.178)
lamps={
 'PS07_Deck0':(94,day),'PS07_Deck1':(68,linen),'PS07_Deck2':(91,cool),
 'PS07_Stars':(5.8,fire),'PS07_Desk':(10,cool),
 'PS07_WelcomeWarm':(9,linen),
 'MooringLamp_-1':(116,day),'MooringLamp_1':(65,cool),
 'ShaftWash':(252,cool),'Sealed':(25,day),
 'Port_-1':(6,fire),'Port_1':(4.5,cool),
 'PS07_Wheel-1':(11,fire),'PS07_Wheel1':(6,cool),
}
for ii in range(4):
 lamps['PS07_Welcome'+str(ii)]=((18,15,23,17)[ii],(cool,day,day,linen)[ii])
 lamps['Aisle_'+str(ii)]=((44,35,29,40)[ii],(day,linen,day,cool)[ii])
for side in (-1,1):
 for ii in range(3):
  lamps[f'RackWash_{side}_{ii}']=((6.8,3.1,5.4)[ii],linen if side<0 else cool)
def lamp(a,key):
 c=a.get_component_by_class(u.LightComponent)
 if c is None:return False
 p,rgb=lamps[key]
 a.modify();c.modify()
 c.set_light_color(C(*rgb,1.),True)
 c.set_intensity(p)
 if key in ('PS07_Deck0','Aisle_1','PS07_Welcome1'):
  c.set_cast_shadows(True)
 return True
def interior(l):
 return l in ('PS07_ORB_Collar','PS07_AirlockPassage','PS07_ORB_Kit0','PS07_ORB_Kit1','PS07_Tunnel_Approach','PS07_Collar_Approach',
     'PS07_Observe','PS07_ICE_Console','PS07_Shroud_Approach','PS07_Loom_Approach','PS07_PressureDial_Approach',
     'Loom','Shroud','Collar','PressureDial') or l.startswith(('PS07_LFT_','PS07_Awning','PS07_Locker_','PS07_Louver_','Louver_','Locker_'))
def viewport_glass():
 # A Fresnel-weighted two-pane reflection of this cabin's actual illuminated sills
 # and roof bays. No SceneCapture, second render target, time-based rain or SSR.
 name='M_AL_DoublePane'
 m=AS.load_asset(ROOT+name) if AS.does_asset_exist(ROOT+name) else TOOLS.create_asset(name,ROOT.rstrip('/'),u.Material,u.MaterialFactoryNew())
 assert m and asset(m)==ROOT+name
 m.modify()
 ML.delete_all_material_expressions(m)
 props(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 def node(name,x,y,**kw):
  o=ML.create_material_expression(m,getattr(u,'MaterialExpression'+name),x,y)
  assert o,name
  return props(o,**kw)
 code="""
float3 v=normalize(DirWS);
float3 pos=PointWS*.01;
float sidePane=step(5.13,abs(pos.y));
float3 normal=lerp(float3(-1,0,0),float3(0,-sign(pos.y),0),sidePane);
float facing=saturate(dot(normal,v));
float3 ray=reflect(-v,normal);
float fresnel=.035+.44*pow(1.-facing,4.18);
// Intersect the existing overhead diffuser rows at z=5.03 metres.
float3 ceilHit=pos+ray*(5.03-pos.z)/max(.042,ray.z);
float sq=abs(ceilHit.y);
float bayFall=smoothstep(-27.6,-26.6,ceilHit.x)*(1.-smoothstep(-9.7,-8.67,ceilHit.x))*smoothstep(.04,.14,ray.z);
float cell=abs(frac((ceilHit.x+11.7)/1.035+.5)-.5);
float diffuser=(1.-smoothstep(.16,.25,cell))*(1.-smoothstep(.16,.28,abs(sq-2.67)));
float blur=exp2(-5.2*abs(sq-2.67)-3.1*cell);
float roof=(.72*diffuser+.24*blur)*bayFall;
// Real strip lamps on the opposite sill. Parallax changes with the player view.
float3 edgeHit=pos+ray*(sign(ray.y)*5.31-pos.y)/(sign(ray.y+.00001)*max(.001,abs(ray.y)));
float edgeOk=smoothstep(-27.6,-26.9,edgeHit.x)*(1.-smoothstep(-9.6,-8.7,edgeHit.x));
float unit=abs(frac((edgeHit.x+11.74)/6.21+.5)-.5);
float dz=abs(edgeHit.z-3.97);
float strip=(1.-smoothstep(.27,.304,unit))*edgeOk*exp2(-18.*dz)*smoothstep(.066,.217,abs(ray.y));
// The inner laminate is cool near normal incidence, with a faint mineral edge.
float tint=.88+.12*saturate((pos.z+.8)*.22);
float3 color=float3(.060,.085,.099)*(.50+fresnel*1.6)*tint;
color+=float3(.636,.734,.82)*roof*(.39+fresnel)+float3(.82,.721,.597)*strip*(.28+fresnel);
float alpha=.119+.64*fresnel+.061*roof+.037*strip;
return float4(color,alpha);
"""
 args=[props(u.CustomInput(),input_name=n)for n in ('DirWS','PointWS')]
 q=node('Custom',-590,-32,description='Pressure glass - internal reflection',code=code,inputs=args,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
 for k,t,y in [('DirWS','CameraVectorWS',-114),('PointWS','WorldPosition',82)]:
  assert ML.connect_material_expressions(node(t,-925,y),'',q,k)
 for y,mask in [(-92,True),(84,False)]:
  out=node('ComponentMask',-270,y,r=mask,g=mask,b=mask,a=not mask)
  assert ML.connect_material_expressions(q,'',out,'')
  assert ML.connect_material_property(out,'',u.MaterialProperty.MP_EMISSIVE_COLOR if mask else u.MaterialProperty.MP_OPACITY)
 # Save the material graph here. Rendering on D3D12 performs compilation and validation.
 assert AS.save_loaded_asset(m,only_if_is_dirty=False)
 return m
def pull(meshName,spec):
 importFile=A/'Ribs'/(meshName+'.fbx')
 assert importFile.is_file()
 kind=u.FBXImportType.FBXIT_STATIC_MESH
 importUI=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,
  import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
 props(get(importUI,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,
       auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,
       normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 t=props(u.AssetImportTask(),filename=str(importFile),automated=True,destination_path=ROOT.rstrip('/'),
   destination_name=meshName,save=False,replace_existing=True,replace_existing_settings=True,options=importUI)
 TOOLS.import_asset_tasks([t])
 mesh=next(x for x in t.get_objects() if isinstance(x,u.StaticMesh))
 assert asset(mesh)==ROOT+meshName,(meshName,asset(mesh))
 slots=[str(get(k,'material_slot_name'))for k in get(mesh,'static_materials')]
 log('surface list',meshName,slots)
 assert set(slots)==set(spec['slots']),(meshName,slots,spec)
 for i,n in enumerate(slots):mesh.set_material(i,materials[n])
 assert AS.save_loaded_asset(mesh,only_if_is_dirty=False)
 return mesh
def fit():
 world=ED.get_editor_world()
 u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
 parts=json.loads((A/'Ribs/Parts.json').read_text('utf8'))
 fitted={}
 for key,item in parts.items():
  mesh=pull(key,item)
  label=key[3:]
  if key=='SM_AL_PressureDoor':
   count=0
   for a in ALL.get_all_level_actors():
    if a.get_actor_label() not in ('PS07_AftSeal','PS07_EVASeal'):continue
    parts=a.get_components_by_class(u.StaticMeshComponent)
    for c in parts:
     if c.get_name() not in ('LeftLeaf','RightLeaf'):continue
     assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
     a.modify();c.modify()
     c.set_static_mesh(mesh)
     for i,n in enumerate(get(mesh,'static_materials')):c.set_material(i,materials[str(get(n,'material_slot_name'))])
     count+=1
   assert count==4
   fitted[key]=dict(leaves=count,collision_unchanged=True)
   continue
  if key=='SM_AL_SoftKit':
   count=0
   for a in ALL.get_all_level_actors():
    if a.get_actor_label() not in ('PS07_Bag0','PS07_Bag1','PS07_Bag2'):continue
    c=next(c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Tote')
    assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    a.modify();c.modify()
    c.set_static_mesh(mesh)
    for i,n in enumerate(get(mesh,'static_materials')):
     m=materials[str(get(n,'material_slot_name'))]
     if str(get(n,'material_slot_name'))=='Canvas':
      k={'PS07_Bag0':'SageBag','PS07_Bag1':'BowWeave','PS07_Bag2':'BowWeave'}[a.get_actor_label()]
      m=AS.load_asset('/Game/TWE/Environment/Materials/MI_'+k)
     c.set_material(i,m)
    count+=1
   assert count==3
   fitted[key]=dict(dynamic_cargo=count,collision_unchanged=True)
   continue
  actor=next((x for x in ALL.get_all_level_actors() if x.get_actor_label()==label),None)
  if actor is None:
   actor=ALL.spawn_actor_from_class(u.StaticMeshActor,V(0,0,0),R())
   actor.set_actor_label(label)
  assert actor.get_class().get_name()=='StaticMeshActor'
  actor.modify()
  c=actor.static_mesh_component;c.modify()
  c.set_static_mesh(mesh)
  c.set_collision_profile_name('NoCollision')
  props(c,generate_overlap_events=False)
  actor.set_actor_enable_collision(False)
  loc,rad=actor.get_actor_bounds(False)
  center=xyz(loc);size=xyz(rad)
  fitted[key]=dict(center=center,radii=size,collision=False)
  log('placed',key,center,size)
  # Blender manifest uses export-space Y. Verify every placed import in UE coordinates.
  assert all(abs(center[i]-((1,-1,1)[i])*(v[0]+v[1])/2)<.6 and abs(size[i]-(v[1]-v[0])/2)<.6 for i,v in enumerate(item['bounds_cm'])),(key,center,size,item)
 # Scattered light from the two real sill emitters on the inspection bay.
 for s in (-1,1):
  label='AL_Sill'+('Port' if s<0 else 'Starboard')
  p=V(-1434,s*475,348)
  r=u.MathLibrary.find_look_at_rotation(p,V(-1434,s*221,-61))
  a=next((x for x in ALL.get_all_level_actors() if x.get_actor_label()==label),None)
  if a is None:a=ALL.spawn_actor_from_class(u.RectLight,p,r);a.set_actor_label(label)
  a.modify();a.set_actor_location_and_rotation(p,r,False,True)
  c=a.get_component_by_class(u.RectLightComponent);c.modify()
  c.set_mobility(u.ComponentMobility.MOVABLE)
  c.set_light_color(C(*((.87,.926,1.) if s<0 else (1.,.811,.58)),1.),True)
  props(c,intensity_units=u.LightUnits.CANDELAS,source_width=506.,source_height=17.,attenuation_radius=782.)
  c.set_intensity(32. if s<0 else 22.)
  c.set_cast_shadows(False)
 return fitted
def finish():
 assert P==H/'AlcoveSim/PolarShift_R4',P
 for name,value in palette.items():materials[name]=param(name,value)
 for k,n in [('Canvas','BowWeave'),('Tape','SageBag'),('Seam','Strap')]:
  materials[k]=AS.load_asset('/Game/TWE/Environment/Materials/MI_'+n)
  assert materials[k]
 log('palette',len(materials))
 rev=collections.Counter();lamps_done=[]; seals=[]
 for a in list(ALL.get_all_level_actors()):
  k=a.get_actor_label()
  if k in lamps and lamp(a,k):lamps_done.append(k)
  moving=k in ('PS07_AftSeal','PS07_EVASeal')
  if moving:
   for c in a.get_components_by_class(u.PointLightComponent):
    col=get(c,'light_color')
    warm=col.r>col.b
    a.modify();c.modify()
    c.set_light_color(C(*(fire if warm else cool),1.),True)
    if hasattr(c,'set_attenuation_radius'):c.set_attenuation_radius(205.)
    seals.append([k,c.get_name()])
  if moving or (isinstance(a,u.StaticMeshActor) and interior(k)):
   rev[k]+=coat(a,moving)
 log('modified',len(rev),sum(rev.values()),'lights',len(lamps_done),'seals',seals)
 added=fit()
 ALL.set_selected_level_actors([])
 assert LEVEL.save_current_level()
 write('art',dict(map=MAP,fixtures=lamps_done,seals=seals,changes=rev,assets=added,library=ROOT))
 log('saved',MAP,'details',added)
