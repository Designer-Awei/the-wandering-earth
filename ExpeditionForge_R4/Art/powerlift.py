"""Additional station 07 handling fixtures. Blender background entry.
Geometry shares the station's centimetre convention through shop.finish().
No changes to the original ICE meshes or to any imported Unreal material.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *

assert B.parent.name=='B5_Horizon'
(B/'Art/Hardware').mkdir(parents=True,exist_ok=True)

def export(name):
    obj=finish('Freight'+name)
    if name not in ('Bridge','Runway'):return obj
    # The bridge is 23 m wide. Rebase each face before quantising the UVs
    # so that the narrow edge bevels survive half-precision texture storage.
    mesh=obj.data
    uv=mesh.uv_layers.active
    for face in mesh.polygons:
        dominant=max(range(3),key=lambda index:abs(face.normal[index]))
        a,b=((1,2),(0,2),(0,1))[dominant]
        corners=[mesh.vertices[mesh.loops[i].vertex_index].co for i in face.loop_indices]
        l=min(p[a] for p in corners);low=min(p[b] for p in corners)
        for i,p in zip(face.loop_indices,corners):
            uv.data[i].uv=((p[a]-l)*1.27,(p[b]-low)*1.27)
    for v in mesh.vertices:v.co.x*=-1.;v.co.y*=-1.
    mesh.update()
    bpy.ops.export_scene.fbx(filepath=str(B/'Art/Hardware'/(obj.name+'.fbx')),use_selection=True,
        object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,
        mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,add_leaf_bones=False,
        bake_anim=False,path_mode='RELATIVE')
    for v in mesh.vertices:v.co.x*=-1.;v.co.y*=-1.
    mesh.update()
    return obj
def bolt(x,y,z,r=.013):
    tube((x+.003,y,z),r*1.43,.008,'Tar','X',16,.0004)
    tube((x-.003,y,z),r,.013,'Nickel','X',6,.0008)
def clamp_bar(x,y,z,w,h,material='Ochre'):
    steel((x,y,z),(.034,w,h),material,min(.01,h*.15))
def serial(s,x,y,z,w,h,m='White'):
    text(s,y,z,h,w,m,x)
def noseplate():
    # The local -X face looks down the driver's side of the truck.
    steel((.102,0.,-.038),(.276,.965,1.131),'Graphite',.047)
    steel((-.018,0.,.005),(.113,.918,1.056),'Ochre',.032)
    steel((-.067,0.,.002),(.042,.876,1.01),'Tar',.019)
    steel((-.088,0.,.008),(.024,.823,.943),'Steel',.008)
    steel((-.099,0.,.318),(.022,.802,.266),'Jet',.006)
    serial('应急电源',-.113,0.,.373,.69,.105)
    serial('ELEVATOR  /  AUX – 07',-.113,0.,.259,.68,.049,'IceLine')
    steel((-.108,0.,-.015),(.029,.72,.386),'Tar',.017)
    for s in (-1.,1.):
        y=s*.365
        for z in (-.419,.439,.165,-.226):
            bolt(-.115,y,z,.011)
        for z in (-.48,.42):
            steel((.033,.474*s,z),(.201,.061,.125),'Rubber',.012)
        tube((-.14,s*.286,-.104),.061,.042,'Steel','Y',24,.003)
        tube((-.14,s*.298,-.104),.029,.078,'Nickel','Y',16,.001)
        trace([(.032,y,-.497),(.027,y,-.638),(.05,y,-.691),(.187,y,-.641),(.243,y,-.444)],.014,'Rubber',True)
    for y in (-.188,-.125,-.062,0.,.062,.125,.188):
        clamp_bar(-.126,y,-.042,.02,.102,'Lead')
    clamp_bar(-.11,0.,-.284,.639,.06,'Tar')
    serial('解 锁     /     RELEASE',-.109,0.,-.376,.617,.066,'IceLine')
    for s in (-1.,1.):
        steel((-.125,.412*s,.014),(.064,.047,.361),'Rubber',.012)
        steel((-.152,.412*s,.018),(.024,.039,.191),'Ochre',.007)
    # Suspended relay box between axles 03 and 04. The upper clamps hook
    # around the sill at 3.1 m and the feed returns over the outside face.
    for sign in (-1.,1.):
        y=sign*.344
        steel((.082,y,.998),(.109,.105,1.348),'Graphite',.011)
        steel((.028,y,1.067),(.019,.059,.983),'Steel',.004)
        steel((.195,y,1.578),(.524,.167,.227),'Jet',.019)
        steel((-.067,y,1.578),(.017,.134,.196),'Steel',.003)
        steel((-.032,y,.549),(.139,.149,.081),'Lead',.006)
        for z in (1.527,1.631):bolt(-.082,y,z,.016)
        for z in (.71,1.27):
            steel((.055,y,z),(.11,.133,.077),'Lead',.009)
            bolt(-.004,y,z,.013)
    for z in (.664,1.392):
        steel((.103,0.,z),(.086,.756,.079),'Tar',.009)
    for n,y in enumerate((-.145,-.065,.055,.145)):
        tube((.039,y,.545),.046,.064,'Nickel','Z',8,.004)
        trace([(.039,y,.554),(.025,y,.751),(.042,y+.022,.873),
               (.011,y,1.357),(.063,y,1.549),(.409,y,1.593)],.023,
               'Ochre' if n==1 else 'Rubber',True)
        for z in (.74,1.29):tube((.023,y,z),.035,.035,'Steel','Z',12,.002)
    steel((.018,0.,.979),(.163,.746,.201),'Graphite',.01)
    steel((-.069,0.,.979),(.02,.721,.171),'Jet',.006)
    serial('07   /   AUX',-.081,0.,.976,.572,.093,'IceLine')
    for y in (-.318,.318):bolt(-.083,y,.976,.011)
    export('Console')
    if '--console-only' in sys.argv:return
    # A real hinged bail, with its origin at the actual pivot.
    for s in (-1.,1.):
        steel((-.009,s*.234,.122),(.044,.047,.26),'Rescue',.008)
        tube((0.,s*.23,0.),.04,.059,'Steel','Y',24,.002)
        tube((-.014,s*.227,.225),.037,.052,'Ochre','Y',24,.002)
    tube((-.014,0.,.225),.029,.471,'Ochre','Y',28,.002)
    tube((-.014,0.,.225),.031,.292,'Rubber','Y',28,.001)
    for i in range(-4,5):tube((-.014,.033*i,.225),.032,.015,'Graphite','Y',20,.0009)
    export('Lever')
    for i in range(8):
        steel((0.,.076*(i-3.5),0.),(.009,.060,.028),'IceLine',.002)
    export('Lamp')
def pad():
    steel((0.,0.,.106),(5.38,5.395,.19),'Tar',.046)
    steel((0.,0.,.612),(4.863,4.912,.984),'Graphite',.058)
    for s in (-1.,1.):
        for j in range(-2,3):
            steel((s*2.461,.934*j,.668),(.091,.877,.81),'Lead',.025)
            steel((.93*j,s*2.51,.619),(.882,.225,.768),'Steel',.024)
            for k in range(4):
                steel((.93*j,s*2.629,.438+k*.123),(.692,.091,.051),'Tar',.007)
        steel((s*2.3,0.,1.152),(.358,5.315,.232),'Steel',.038)
        steel((0.,2.454*s,1.121),(4.752,.182,.132),'Ochre',.013)
        for t in (-1.,1.):
            x,y=2.476*s,2.472*t
            steel((x,y,.817),(.441,.417,1.295),'Jet',.076)
            tube((x,y,.72),.136,1.178,'Nickel','Z',32,.014)
            for j in range(3):tube((x,y,.245+j*.41),.18,.13,'Ochre','Z',24,.008)
            steel((x,y,1.389),(.445,.46,.178),'Rubber',.033)
            steel((x,2.702*t,1.442),(.365,.14,.499),'Ochre',.038)
    for i in range(-3,4):
        steel((i*.64,0.,1.30),(.581,5.08,.224),'Steel',.032)
        steel((i*.64,0.,1.444),(.44,5.08,.073),'Rubber',.009)
    for i in range(-4,5):
        tube((i*.53,2.714,1.171),.064,.195,'Nickel','Y',8,.003)
    export('Receiver')
    # This plate faces +Y across the pedestrian lane when yaw = -90.
    steel((.035,0.,0.),(.164,2.181,.717),'Jet',.036)
    steel((-.047,0.,0.),(.026,2.05,.592),'Lead',.009)
    serial('末班电梯  /  应急电源',-.064,0.,.079,1.835,.187,'White')
    serial('POWER   INTAKE      07',-.065,0.,-.142,1.084,.083,'IceLine')
    for s in (-1,1):
        for t in (-1,1):bolt(-.065,s*.979,t*.24,.019)
    export('Plate')
    # Thin raised arrows, not big painted instructions in screen space.
    for x in (.0,2.2,4.4,6.6):
        for s in (-1,1):
            o=steel((x,.059*s,0.),(.219,.036,.01),'IceLine',.003)
            o.rotation_euler.z=.66*s
        for y in (-.615,.615):steel((x,y,0.),(.603,.022,.011),'IceLine',.003)
    export('Guide')
def crane():
    # Side runways and support brackets clear the existing high ICE cab.
    for s in (-1.,1.):
        y=s*11.42
        for j in range(10):
            x=(j-4.5)*3.4
            for z in (-.183,.179):
                steel((x,y,z),(3.397,.432,.077),'Steel',.014)
            steel((x,y,0.),(3.397,.129,.386),'Graphite',.012)
            steel((x,y-s*.208,.002),(3.372,.032,.097),'Ochre',.009)
        for j in range(-4,5):
            x=j*3.9
            steel((x,y,-.038),(.173,.479,.38),'Steel',.021)
            steel((x,y,.296),(.267,.53,.223),'Jet',.014)
            steel((x,y,.416),(.419,.74,.094),'Steel',.011)
        for t in (-1.,1.):
            steel((16.715*t,y,-.075),(.393,.602,.75),'Ochre',.043)
            steel((16.483*t,y,-.058),(.19,.578,.416),'Rubber',.023)
    export('Runway')
    # Twin rails straddle the payload. Nothing intersects its upper face.
    for s in (-1.,1.):
        x=s*2.85
        for j in range(8):
            y=(j-3.5)*2.937
            steel((x,y,0.),(.147,2.934,.254),'Steel',.014)
            steel((x,y,.147),(.314,2.923,.07),'Nickel',.011)
            steel((x,y,-.142),(.252,2.912,.053),'Tar',.009)
        for j in range(-7,8):
            steel((x+.085*s,j*1.49,.009),(.039,1.343,.144),'Ochre',.003)
        for t in (-1.,1.):
            steel((x,11.42*t,.16),(.314,.591,.314),'Lead',.029)
            tube((x,11.42*t,.175),.143,.343,'Steel','X',18,.005)
    for t in (-1.,1.):steel((0.,10.842*t,0.),(5.977,.21,.19),'Lead',.013)
    export('Bridge')
    for s in (-1.,1.):
        y=s*2.832
        steel((0.,y,0.),(5.797,.226,.203),'Steel',.016)
        steel((0.,y,-.113),(4.827,.26,.057),'Ochre',.007)
        for t in (-1.,1.):
            x=2.121*t
            steel((x,y,-.01),(.697,.354,.241),'Graphite',.025)
            tube((x,y,-.036),.119,.382,'Nickel','Y',32)
            for j in (-1.,1.):
                tube((x,y+.183*j,-.036),.124,.051,'Rubber','Y',32)
            steel((2.764*t,y,.025),(.337,.397,.327),'Ochre',.017)
    export('Carrier')
    # Rods telescope along Z, the bottom and top plates stay rigid.
    for x in (-2.121,2.121):
        for y in (-2.832,2.832):
            tube((x,y,.50),.054,1.,'Nickel','Z',16,.003)
            tube((x-.128,y,.50),.024,1.,'Rubber','Z',12,.001)
    export('Risers')
    for s in (-1.,1.):
        y=s*2.832
        steel((0.,y,0.),(4.624,.186,.215),'Steel',.037)
        steel((0.,y+.099*s,0.),(3.81,.042,.148),'Ochre',.014)
        for t in (-1.,1.):
            x=2.121*t
            steel((x,y,-.145),(.373,.314,.485),'Lead',.025)
            steel((x,s*2.602,-.3),(.325,.391,.154),'Ochre',.022)
            tube((x,y,-.182),.126,.423,'Steel','Y',24,.004)
            for k in (.194,.232):
                tube((x,y+k*s,-.182),.087,.046,'Nickel','Y',16,.002)
            for k in (-.136,.145):
                tube((x+k,y,-.091),.036,.446,'Jet','Y',8,.002)
            tube((x,y,.116),.092,.193,'Steel','Z',24,.005)
    export('Jaws')

noseplate()
if '--console-only' not in sys.argv:
    pad()
    crane()
