"""Spatial checks on the evaluated Blender source. Measurements in metres.
Repeat periodic sectors locally, so no decimal precision is lost to world-scale axes.
"""
import bpy, math, json, pathlib, sys, os
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'Tools'/'ENV'/'Data'
CACHE=ROOT/'Unreal'/'Saved'/'EnvImport'
CACHE.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
I=Matrix.Identity(4)
tr=lambda a,b,c:Matrix.Translation((a,b,c))
rot=lambda a:Matrix.Rotation(math.radians(a),4,'Z')
parts={}
def bring(code,labels):
    d=json.loads((DATA/(code+'.json')).read_text())
    src=ROOT/d['source']
    with bpy.data.libraries.load(str(src),link=False) as (allparts,chosen):
        assert set(labels)<=set(allparts.objects),(code,set(labels)-set(allparts.objects))
        chosen.objects=labels.copy()
    for key,o in zip(labels,chosen.objects):
        parts[key]=o
        bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
class Body:
    def __init__(self,name):
        mesh=parts[name].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        self.key=name
        self.p=np.empty(len(mesh.vertices)*3,dtype='f')
        mesh.vertices.foreach_get('co',self.p)
        self.p=self.p.reshape((-1,3))
        mesh.calc_loop_triangles()
        self.faces=np.empty(len(mesh.loop_triangles)*3,dtype='i')
        mesh.loop_triangles.foreach_get('vertices',self.faces)
        self.faces=self.faces.reshape((-1,3))
        self.keys=np.empty(len(mesh.loop_triangles),dtype='i')
        mesh.loop_triangles.foreach_get('material_index',self.keys)
        self.col=[m.name.split('.')[0].removeprefix('MAT_') for m in mesh.materials]
        self.tree=None
    def points(self,m):
        a=np.array(m,dtype='f')
        return (self.p@a[:3,:3].T)+a[:3,3]
    def at(self,m=I):
        p=self.points(m)
        self.tree=BVHTree.FromPolygons(p,self.faces,all_triangles=True)
        self.box=(np.min(p,axis=0),np.max(p,axis=0))
        self.live=p
        return self
    def major(self):
        return np.sqrt(self.live[:,0]**2+self.live[:,1]**2)
cases=[];failures=[];gaps={}
def gap(key,metres):
    gaps[key]=round(float(metres),6)
    cases.append((key,int(metres<=0.)))
    if metres<=0.:failures.append((key,'radial collision',gaps[key]))
def check(key,a,b):
    pairs=[]
    if np.all(a.box[1]>=b.box[0]) and np.all(b.box[1]>=a.box[0]): pairs=a.tree.overlap(b.tree)
    cases.append((key,len(pairs)))
    if pairs:
        hits=Counter((a.col[a.keys[i]],b.col[b.keys[j]]) for i,j in pairs)
        pa=a.live[a.faces[list(set(i for i,j in pairs))]].reshape((-1,3))
        pb=b.live[b.faces[list(set(j for i,j in pairs))]].reshape((-1,3))
        start=np.round(np.maximum(pa.min(axis=0),pb.min(axis=0)),4)
        end=np.round(np.minimum(pa.max(axis=0),pb.max(axis=0)),4)
        failures.append((key,len(pairs),str(hits.most_common(6)),str(start),str(end)))
    return len(pairs)
def well():
    stages=[('Base',30.8,-43.1),('Middle',27.1,-25.6),('Upper',21.4,-9.39)]
    bring('COR-02',['MainSpindle','ThrustLink_0','ShaftBay_00']+[name+x for name,_,_ in stages for x in ('Rotor','_Wing_00','Index')])
    bring('COR-03',['Base_00_Caliper','Base_00_Ram']+[name+'_00_Support' for name,_,_ in stages])
    bring('COR-07',[name+'Filament' for name,_,_ in stages])
    jaw=Body('Base_00_Caliper').at()
    ram=Body('Base_00_Ram')
    shaft=Body('MainSpindle').at()
    for t in range(41):
        ram.at(tr(t*1.54/40,0.,0.))
        check('RamSlide.'+str(t),ram,jaw)
    for k,r,z in stages:
        v=Body(k+'_Wing_00')
        hub=Body(k+'Rotor').at()
        brace=Body(k+'_00_Support').at(tr(r,0.,0.))
        mark=Body(k+'Index').at()
        led=Body(k+'Filament').at()
        jaw.at(tr(r,0.,0.))
        w=Body(k+'Rotor').at(tr(0.,0.,z))
        check(k+'.Bore',w,shaft)
        for t in range(9):
            ram.at(tr(r+t*1.54/8.,0.,0.))
            check(k+'.Opening.Hub'+str(t),hub,ram)
            check(k+'.Opening.Led'+str(t),led,ram)
            check(k+'.Opening.Vane'+str(t),v.at(),ram)
            check(k+'.Opening.Index'+str(t),mark,ram)
        for i,obj in enumerate((jaw,brace,ram)):
            check(k+'.Hub'+str(i),hub,obj)
            check(k+'.Filament'+str(i),led,obj)
        for t in range(-10,11):
            v.at(rot(.75*t))
            for i,obj in enumerate((ram,jaw,brace)):
                check(f'{k}.Rotate{t}.{i}',v,obj)
        # The minimum radial gap between a free rotor and the parked tip.
        v.at()
        rad=max(x.major().max() for x in (hub,mark,v,led))
        for obj,suffix in ((ram,'stowed'),(jaw,'housing'),(brace,'brace')):
            gap(k+'.Sweep.'+suffix,obj.major().min()-rad)
        # Restrict static shaft radii to faces with an intersecting Z interval.
        q=shaft.live[shaft.faces,2]
        active=(q.max(axis=1)>=w.box[0][2])&(q.min(axis=1)<=w.box[1][2])
        outer=shaft.major()[shaft.faces[active]].max()
        # Account for the chord of the inside wall of the annulus.
        
        
        
        # Face-centred separating plane gives a lower bound on each triangle.
        p=w.live[w.faces,:2]
        center=p.mean(axis=1)
        direction=center/np.maximum(1.e-6,np.linalg.norm(center,axis=1)[:,None])
        inner=(p*direction[:,None,:]).sum(axis=2).min()
        gap(k+'.BoreRotation',inner-outer)
        print('TWE_GAP',k,'stowed tip',round(float(ram.major().min()-rad),4),'caliper',round(float(jaw.major().min()-rad),4),'support',round(float(brace.major().min()-rad),4))
def lever():
    bring('COR-04',['Plinth','Handle','Release'])
    base=Body('Plinth').at()
    handle=Body('Handle')
    button=Body('Release')
    for pitch in range(-18,33,2):
        handle.at(tr(-.074,.226,1.037)@Matrix.Rotation(math.radians(-pitch),4,'Y'))
        check('Handle.Plinth.'+str(pitch),base,handle)
        check('Handle.Button.'+str(pitch),button.at(tr(-.329,-.025,1.066)),handle)
def lift():
    bring('LFT-04',['N6','Cradle','Sensor','Plug','Shoe_1'])
    bring('LFT-01',['Panoramic','Handrail','Window','Floor'])
    eye=Body('Sensor')
    drone=Body('N6')
    trail=Body('Plug')
    sling=Body('Cradle').at()
    latch=Body('Shoe_1')
    fore=Body('Panoramic').at(tr(-1.451,1.417,0.))
    sill=Body('Window').at(tr(-1.451,1.417,0.))
    rx=lambda angle:Matrix.Rotation(math.radians(angle),4,'X')
    # Datum directly under N6. The body crosses Y before descending into the seat.
    for i in range(17):
        f=i/16
        root=tr(0.,.234*(1.-min(1.,2.5*f)),.831+1.559*(1.-f))
        drone.at(root)
        eye.at(root@tr(-.511,.083,-.018))
        trail.at(root@tr(.362,.46,-.162)@rx(37.6*f))
        for part in (drone,eye,trail):
            for fixed in (sling,fore,sill):
                check(f'N6.{part.key}.{fixed.key}.{i}',part,fixed)
        for sign in (1,-1):
            latch.at(tr(0.,1.325*sign,.398)@rot(0 if sign==1 else 180))
            for part in (drone,eye,trail):
                check(f'N6.{part.key}.Open{sign}.{i}',part,latch)
    for i in range(9):
        for sign in (1,-1):
            latch.at(tr(0.,sign*(1.325-.144*i/8),.398)@rot(0 if sign==1 else 180))
            for part in (drone,eye,trail,sling):
                check(f'N6.{part.key}.Shoe{sign}.{i}',part,latch)
    print('TWE_CLEARANCE Foot',round(float(drone.live[:,2].min()),6))
    # Test the actual attached sequence as well as the independent capture
    # and re-seat paths above. UE rotations are converted back to the
    # right-handed model-space basis instead of rotating the observer.
    import lift_path as route
    bring('LFT-01',['Repeater'])
    frame=tr(-1.451,1.417,0.)
    repeater=Body('Repeater').at(frame@parts['Repeater'].matrix_basis)
    grip=Body('Handrail').at(frame@parts['Handrail'].matrix_basis)
    for t in [0.,18.,19.66]+[19.77+i*.25 for i in range(73)]+[42.]:
        pos,angles,plug=route.inspector(t)
        pitch,yaw,roll=angles
        def local(p,y,r):
            return rot(-y)@Matrix.Rotation(math.radians(-p),4,'Y')@rx(r)
        align=frame@tr(*pos)@local(*angles)
        drone.at(align)
        float_amount=route.signal(t)['Float']
        angle=local(4.197*float_amount*math.cos(t*1.561),11.6*float_amount*math.sin(t*1.757),0.)
        eye.at(align@tr(-.511,.083,-.018)@angle)
        trail.at(align@tr(.362,.46,-.162)@rx(plug))
        for part in (drone,eye,trail):
            for fixed in (sling,fore,sill,repeater,grip):
                check(f'Transit.{part.key}.{fixed.key}.{t:.2f}',part,fixed)
        for sign in (1,-1):
            y=sign*(1.325-.144*route.signal(t)['Collar'])
            latch.at(tr(0.,y,.398)@rot(0 if sign==1 else 180))
            for part in (drone,eye,trail):
                check(f'Transit.{part.key}.Shoe{sign}.{t:.2f}',part,latch)
def cables():
    from sev_route import CX,RX,RY,GRIP,STROKE,STATIONS,station_z
    bring('LFT-02',['Sled','Mag_1_0','Reach_1_1','Lock_1_0','GuidePods','TractionBridge','Exchange_0','Claw_0_0','VectorBells'])
    bring('LFT-01',['Equipment_1','Washer','Handrail'])
    panel=Body('Equipment_1').at(tr(-.62,6.097,0.)@rot(90))
    arm=Body('Lock_1_0')
    car=Body('Sled').at()
    brackets=Body('GuidePods').at()
    track=Body('Mag_1_0').at(tr(CX,RY,-3.4))
    cable=Body('Reach_1_1').at(tr(CX,RY,0.))
    check('Car.GuideCord',brackets,cable)
    check('Car.Crossbeam',Body('TractionBridge').at(),cable)
    for side in (-1,1):
        x=CX+side*RX
        for j in range(14):
            arm.at(tr(x,GRIP-.591*j/13.,2.763))
            for fixed in (panel,car,track,cable,brackets):
                check(f'Car.{side}.{fixed.key}.{j}',arm,fixed)
        gap('Car.Bearing.'+str(side),float(track.box[0][1]-arm.at(tr(x,GRIP,2.763)).box[1][1]))
    # Sweep through the narrowest point of the fully deployed couplers.
    # A positive radial separation covers any Z of each pass.
    centre=tr(-CX,0.,0.)
    shell=max(float(np.linalg.norm(v.points(centre)[:,:2],axis=1).max())
              for v in (brackets,Body('VectorBells')))
    lane=Body('Exchange_0').at()
    gap('Car.Ring',float(lane.major().min())-shell)
    tip=Body('Claw_0_0').at(tr(19.43-2.61-STROKE,0,0))
    gap('Car.Boost',float(tip.major().min())-shell)
    for i in range(1,len(STATIONS)):
        gap('Car.Stack.'+str(i),station_z(i)-station_z(i-1)-80.)
    loose=Body('Washer')
    grip=Body('Handrail').at(tr(.88,2.65,1.11))
    from motion import ring
    for j in range(49):
        x,y,z,rx,ry,rz=ring(j/48.)
        mat=tr(x,y,z)@rot(rz)@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')
        check('Washer.'+str(j),loose.at(mat),grip)
def windshield():
    bring('ICE-02',['CabFrame','Windows','Wiper_L','Wiper_R','Yoke','Console','Auxiliaries','RearDisplay'])
    bring('ICE-04',['Rime'])
    c=Body('CabFrame').at()
    panel=Body('Console').at()
    side=Body('Auxiliaries').at()
    mirror=Body('RearDisplay').at()
    yoke=Body('Yoke')
    frame=tr(9.375,1.04,4.27)@Matrix.Rotation(.56,4,'Y')
    for j in range(13):
        yoke.at(frame@Matrix.Rotation(math.radians(15*j),4,'X'))
        check('Yoke.'+str(j),yoke,panel)
        check('Yoke.Aux.'+str(j),yoke,side)
        check('Yoke.Rear.'+str(j),yoke,mirror)
    glass=Body('Windows').at()
    frost=Body('Rime').at()
    left=Body('Wiper_L')
    right=Body('Wiper_R')
    for j in range(23):
        angle=math.radians(4*j)
        for sign,w in ((1.,left),(-1.,right)):
            w.at(tr(10.573,sign*.459,4.15)@Matrix.Rotation(-math.atan(.44/1.5),4,'Y')@Matrix.Rotation(sign*angle,4,'X'))
            for o in (c,glass,frost,mirror):
                check('Sweep.'+w.key+'.'+o.key+'.'+str(j),w,o)
        check('Blades.'+str(j),left,right)
def runninggear():
    # Check the real rolling tyre, not the nominal hub circle. Sample a full
    # tread pitch in steps and align the neighbouring tyres for sideways travel.
    bring('ICE-01',['Backbone','Roll_01_R','Steer_01_R','Steer_01_L'])
    chassis=Body('Backbone').at()
    turn=Body('Steer_01_L').at()
    wheel=Body('Roll_01_R').at()
    print('TWE_TIRE',np.round(wheel.box,4),'triangles',len(wheel.faces))
    rad=np.linalg.norm(wheel.p[:,(0,2)],axis=1)
    print('TWE_RADIUS',min(rad),max(rad),'contact',1.34-max(rad))
    for i in range(3):
        wheel.at(Matrix.Rotation(math.radians(2.7*i),4,'Y'))
        check('Wheel.Steer'+str(i),wheel,turn)
    for i,x in enumerate((8.45,5.1,1.75,-1.75,-5.1,-8.45)):
        for sign in (-1.,1.):
            turn=Body('Steer_01_L' if sign>0 else 'Steer_01_R')
            for yaw in (-20,-12,0,12,20):
                path=tr(x,sign*2.46,1.34)@rot(yaw)
                uid='.'+str(i)+'.'+str(int(sign))+'.'+str(yaw)
                check('Frame.Steer'+uid,turn.at(path),chassis)
                wheel.at(path)
                check('Frame.Tyre'+uid,wheel,chassis)
    gap('TyreEnvelope.CenterSpacing',3.35-2*max(np.linalg.norm(wheel.p,axis=1)))
def dumper():
    import quarry
    bring('ICE-01',['ServiceDeck','TipperCab','Hopper','Sleeve_L','Piston_L','FleetRoll_01_R','FleetSteer_01_L'])
    deck=Body('ServiceDeck').at()
    cab=Body('TipperCab').at()
    bed=Body('Hopper')
    tube=Body('Sleeve_L')
    rod=Body('Piston_L')
    carrier=Body('FleetSteer_01_L')
    tire=Body('FleetRoll_01_R')
    for a,x in enumerate(quarry.AXLES):
        for side in (-1.,1.):
            for yaw in (-16.,0.,16.):
                mx=tr(x,side*2.46,1.34)@rot(yaw)
                uid=f'{a}.{int(side)}.{int(yaw)}'
                for fixed in (deck,cab):
                    check('Hubs.'+fixed.key+uid,carrier.at(mx),fixed)
                    check('Fleet.'+fixed.key+uid,tire.at(mx),fixed)
    for j in range(19):
        angle=quarry.TILT*j/18.
        bed.at(tr(*quarry.BASE)@Matrix.Rotation(-math.radians(angle),4,'Y'))
        check('Hopper.Deck.'+str(j),bed,deck)
        check('Hopper.Cab.'+str(j),bed,cab)
        for side in (-1,1):
            lower,upper,q,span=quarry.joint(side,angle)
            tube.at(tr(*lower)@Matrix.Rotation(-q,4,'Y'))
            rod.at(tr(*upper)@Matrix.Rotation(math.pi-q,4,'Y'))
            uid=str(side)+'.'+str(j)
            check('Hoist.Casing.'+uid,tube,rod)
            for moving in (tube,rod):
                for fixed in (bed,deck,cab):
                    check('Jack.'+moving.key+'.'+fixed.key+'.'+uid,moving,fixed)
            if j in (0,18) and side==1:gap('Hoist.Insertion.'+str(j),5.177+5.039-span)
def orbit():
    # Both pressure shutters travel in a gap through the neck and collar.
    # Test the evaluated surfaces rather than their rigid-body proxies.
    bring('ORB-01',['Shutter_L','Shutter_R','Collar','Neck','Shroud','Loom','Tunnel','PressureDial'])
    bring('ORB-08',['Reel','Lanyard','Meter'])
    shells=[Body(key).at() for key in ('Collar','Neck','Shroud','Loom','Tunnel','PressureDial')]
    left,right=Body('Shutter_L'),Body('Shutter_R')
    gear=[Body(key).at(parts[key].matrix_world) for key in ('Reel','Lanyard','Meter')]
    for j in range(19):
        t=.81+1.443*j/18.
        left.at(tr(.068,t,1.77))
        right.at(tr(.068,-t,1.77)@rot(180.))
        if j>0:check('Airlock.Sides.'+str(j),left,right)
        for door in (left,right):
            for fixed in shells+gear:
                check('Airlock.'+door.key+'.'+fixed.key+'.'+str(j),door,fixed)
    for prop in gear:
        for fixed in shells:
            check('EVA.'+prop.key+'.'+fixed.key,prop,fixed)
    check('EVA.Leads',gear[0],gear[1])
    check('EVA.Separate',gear[0],gear[2])
    gap('Airlock.Travel',2.253-.81)
    # Sample locations on the handoff route with EVA suit clearance. This
    # includes visual geometry such as cables that have collision disabled.
    route=[(-3.207,.561,1.72),(-1.542,.54,1.77),(.9,0.,1.77),(1.63,0.,1.77),
           (4.2,1.033,1.762),(4.2,-1.05,1.762),(9.10,-1.18,1.56),(12.,-1.57,2.61)]
    for prop in gear:
        r=1e4
        for a,b in zip(route,route[1:]):
            for j in range(121):
                center=Vector(a).lerp(Vector(b),j/120.)
                for z in (-.56,-.28,0.,.28,.56):
                    hit=prop.tree.find_nearest(center+Vector((0.,0.,z)))
                    if hit[0] is not None:r=min(r,hit[3])
        gap('EVA.Route.'+prop.key,r-.34)
def run():
    kinds=os.getenv('TWE_MEASURE','ICE,COR,LFT,ORB').split(',')
    if 'ORB' in kinds:orbit()
    if 'COR' in kinds:well();lever()
    if 'LFT' in kinds:lift()
    if 'LFT' in kinds or 'RAIL' in kinds:cables()
    if 'ICE' in kinds or 'CAB' in kinds:windshield()
    if 'ICE' in kinds or 'WHEELS' in kinds:runninggear()
    if 'ICE' in kinds or 'DUMPER' in kinds:dumper()
    for error in failures[:11]:print('TWE_OVERLAP',error)
    print('TWE_GEOMETRY',len(cases),'failed',len(failures))
    (CACHE/'geometry.json').write_text(json.dumps(dict(cases=cases,failures=failures,metres=gaps),indent=1))
    if failures:raise RuntimeError('Inspect geometry.json')
if __name__=='__main__':run()
