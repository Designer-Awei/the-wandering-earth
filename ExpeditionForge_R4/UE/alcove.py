"""Local changes only to L_Orbit. Run via UE commandlet on the Horizon copy."""
import unreal as u
import json,os,math,sys,traceback,collections
from pathlib import Path
B=Path(__file__).resolve().parent.parent
H=B.parent;P=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert H.name=='B5_Horizon' and P in [H/'AlcoveSim/PolarShift_R4',H/'PolarShift_R4'], P
A=B/'Alcove'
D=A/'Proof'/os.getenv('ALCOVE_TAG','Integrated')
D.mkdir(exist_ok=True,parents=True)
ACTION=os.getenv('ALCOVE_ACTION','finish')
LEVEL=u.get_editor_subsystem(u.LevelEditorSubsystem)
ALL=u.get_editor_subsystem(u.EditorActorSubsystem)
ED=u.get_editor_subsystem(u.UnrealEditorSubsystem)
AS=u.EditorAssetLibrary; ML=u.MaterialEditingLibrary
V,R,C=u.Vector,u.Rotator,u.LinearColor
MAP='/Game/Polar/Maps/L_Orbit'
ROOT='/Game/Polar/AlcoveArt/'
def log(*m):u.log('ALCOVE '+' '.join(map(str,m)))
def write(name,obj):(D/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1,default=str),'utf8')
def get(o,k):return o.get_editor_property(k)
def props(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def xyz(v): return [round(t,2) for t in (v.x,v.y,v.z)]
def rot(r): return [round(t,2) for t in (r.roll,r.pitch,r.yaw)]
def vec4(c): return [round(t,4) for t in (c.r,c.g,c.b,c.a)]
def asset(obj):return obj.get_path_name().split('.')[0] if obj else ''
def scan():
 rec=[];mat={}
 for a in ALL.get_all_level_actors():
  if get(a,'hidden'): continue
  v=a.get_actor_location();o,r=a.get_actor_bounds(False)
  row=dict(label=a.get_actor_label(),kind=a.get_class().get_name(),p=xyz(v),r=rot(a.get_actor_rotation()),s=xyz(a.get_actor_scale3d()),origin=xyz(o),radius=xyz(r))
  lm=a.get_component_by_class(u.LightComponent)
  if lm:
   light={}
   for k in ('light_color','intensity','cast_shadows','source_width','source_height','attenuation_radius','source_radius','intensity_units','visible','volumetric_scattering_intensity'):
    try:light[k]=str(get(lm,k))
    except Exception:pass
   row['light']=light
  if not lm and (o.x-r.x>380 or o.x+r.x<-3800 or abs(o.y)-r.y>900 or abs(o.z-177)-r.z>1100):continue
  mesh=a.get_component_by_class(u.StaticMeshComponent)
  if mesh and mesh.static_mesh:
   row['asset']=asset(mesh.static_mesh)
   row['mats']=[m.get_name() if m else None for m in mesh.get_materials()]
   for m in mesh.get_materials():
    if not m or m.get_name() in mat:continue
    item=dict(ref=asset(m))
    if isinstance(m,u.MaterialInstance):
     item['parent']=asset(get(m,'parent'))
     for k in ['scalar','vector','texture']:
      value=get(m,k+'_parameter_values')
      item[k]={str(get(get(v,'parameter_info'),'name')):str(get(v,'parameter_value'))for v in value}
    mat[m.get_name()]=item
  if row['label'].startswith(('PS07_Bag','PS07_ORB_Kit','PS07_Pack','PS07_AftSeal','PS07_EVASeal','PS07_LFT_Handrail','AL_')):
   row['parts']=[]
   for c in a.get_components_by_class(u.PrimitiveComponent):
    row['parts'].append(dict(name=c.get_name(),mode=str(c.get_collision_enabled()),profile=str(c.get_collision_profile_name()),mesh=asset(c.static_mesh) if isinstance(c,u.StaticMeshComponent)else None))
   row['vars']={}
   for k in ('Span','PhaseOffset','X','Y','Z','Begin','Home','AngularRate','Pressure','TimeLag','TravelCM'):
    try:row['vars'][k]=str(get(a,k))
    except Exception:pass
  rec.append(row)
 write('report',dict(rows=rec,materials=mat))
 log('scanned',len(rec),len(mat))
def main():
 log('stage',ACTION)
 assert LEVEL.load_level(MAP)
 if ACTION=='scan':scan()
 else:
  script=B/'UE'/'alcove_art.py'
  exec(compile(script.read_text('utf8'),str(script),'exec'),globals())
  finish()
if __name__=='__main__':main()
