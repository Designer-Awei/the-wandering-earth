"""01/06. The same iceport, garage, colleague's two vehicles and departure doors on both visits."""
from journeyset import *
from ps_convoy import PARTS,partkey
import random
sys.path.insert(0,str(B));import roads as rd
def shift(a,delta):
    if isinstance(a,u.StaticMeshActor):comp(a).set_mobility(u.ComponentMobility.MOVABLE)
    scene(a,offset(a,delta),pose(a)[1]);return a
def radius(o,cm):
    props(comp(o),ld_max_draw_distance=float(cm))
    return o
def post(tag,p,sz,yaw=0.):
    x,y,z=p
    art('Pass'+tag,p,yaw,sz,tag)
    for side in [-1.,1.]:
        dx=side*82.*sz
        x0=x+23.*sz*math.cos(math.radians(yaw))-dx*math.sin(math.radians(yaw))
        y0=y+23.*sz*math.sin(math.radians(yaw))+dx*math.cos(math.radians(yaw))
        base=rd.route(x,1 if y>0 else 0)[1] if x<-19000. else 0.
        length=max(136.,z-base)+74.
        art('Conduit',(x0,y0,z-length*.5+16.*sz),(0.,90.,0.),(length/398.,sz*.317,.38*sz),tag+'Upright')
def terrain(s):
    o=module('Crosswind',geo('GlacierRim'),(0.,0.,0.),solid=True)
    comp(o).set_cast_shadow(False)
    o=art('Reflectors',(0.,0.,0.));comp(o).set_cast_shadow(False)
    for k,delta in [('Range03',(0.,18700.,0.)),('Range04',(-13200.,-25920.,0.)),('Range05',(0.,-11740.,0.)),('Cut_-2_1',(0.,-7320.,0.)),('Cut_-2_-1',(0.,8180.,0.))]:
        shift(s[k],delta)
    s.echo('Range03','West',(-58400.,-31820.,-410.))
    s.echo('Shelf','West',(-70320.,0.,-168.))
    # Preserve the existing power distribution corridor and extend it along the exposed line.
    for index in range(12):
        x=-70400.+4800.*index
        y,z,ang,pit=rd.route(x,0)
        a=s.echo('Way_00','Overhead'+str(index),(x+12300.,-2970.,z*.31))
        if index<11:s.echo('Cable_00','Feed'+str(index),(x+12300.,-2970.,z*.31))
    for index,x in enumerate(range(-70200,-2800,1720)):
        for j in (0,1):
            y,z,heading,pitch=rd.route(x,j);d=rd.width(x,j)
            split=rd.line(rd.B,x)-rd.line(rd.A,x)
            for t0 in [-1,1]:
                if t0==1-2*j and split<2296.:continue
                if j and t0==-1 and -46800.<x<-37600.:continue
                r0=tpl('ICE','Bollard',(x,y+t0*(d-72.),z-28.),(float(2*t0),pitch,heading),1.164)
                radius(r0,11280.)
                if index%3==0 and split>1850. and not(j and t0<0 and -49200.<x<-38350.):
                    radius(tpl('ICE','Curb',(x,y+t0*(d+46.),z-36.),(4.*t0,pitch,heading),(1.62,1.,1.061)),8231.)
    for i,tag in enumerate(('Ridge','Sluice')):
        y=-1131. if not i else 1131.
        post(tag,(-62060.,y,544.),1.96,14. if i==0 else -14.)
    # The gantry sits beyond the point at which the two roads separate.
    post('Ridge',(-54680.,-393.,677.),1.283,12.)
    post('Sluice',(-53342.,675.,451.),1.31,-9.)
    post('Stop',(-43583.,2706.,935.),1.28,10.)
    post('Gate',(2620.,-750.,501.),1.36,21.)
    # Snow particles are bounded, individually culled, and absent inside the warm hall.
    for n in ['Gust_02','Gust_03','Gust_06','Gust_13','Fall_3','Fall_4','Fall_5']:
        retire(s[n])
    for i,x in enumerate(range(-70900,-3700,3520)):
        gap=rd.line(rd.B,x)-rd.line(rd.A,x)
        for j in [0,1]if gap>2063. else [0]:
            y,z,h,p=rd.route(x,j)
            radius(tpl('ICE','Flurry',(x,y,z),h,(1.21,1.151,.94)),6051.)
        if i%2==0:
            y,z,h,p=rd.route(x,0)
            radius(tpl('ICE','Veil',(x,y,z+650.),(0.,0.,-11.+i*.41),(.962,.937,.914)),12710.)
    for k in ('Gust_01','Fall_2'):shift(s[k],(-547.,0.,0.))
def pocket(s):
    # Player can step off on the left of the shaded route, then walk the inspection flange.
    z=470.
    x=-41600.
    y=3910.
    for j in range(5):
        x0=x-814.+400.*j
        art('Rail',(x0,y-1055.,z+1.),0.,(1.,1.815,1.),'InspectDeck')
        art('Conduit',(x0,y-1357.,z+41.),0.,(1.01,1.,.913),'RailBay')
        block('BlockBay',(x0,y-1341.,z+51.),(407.,24.,119.))
    art('PassRidge',(x+753.,y-1231.,z+175.),0.,.726)
    post('Stop',(x+1168.,y-976.,z+287.),1.033)
    for x0 in [-42859.,-40250.]:
        stock('ServiceBin',x0,y-1214.,.861,z+2.)
        pin('Welcome',(x0,y-1225.,z+208.),(1.,.344,.084),36.,455.)
    for side in [-1,1]:
        block('EscortEnd',(x+side*1410.,y-812.,z+108.),(67.,1113.,603.))
        art('Conduit',(x+side*1410.,y-861.,z+71.),90.,(2.6,1.,.88),'Railing')
    # Safe walking volume. The truck controller uses the identical limits on re-entry.
    block('WalkLimit',(x,y+567.,z+101.),(3012.,43.,732.))
def crewdoor(k,x,y,h=0.,caption='Base'):
    # X = centre of the seal, h = facing direction of travel.
    c=math.cos(math.radians(h));s=math.sin(math.radians(h))
    def p(u0,v0,w):return (x+u0*c-v0*s,y+u0*s+v0*c,w)
    tpl('LFT','Aft',p(-417.,0.,-8.),h+180.)
    for side in [-1.,1.]:
        tpl('LFT','Leaf',p(15.,side*68.644,165.),h+180. if side<0 else h)
        pin('Ready'+k,p(-84.,side*191.,244.),(.296,.762,1.)if caption!='Core' else(1.,.341,.136),17.,336.)
    art('Pass'+caption,p(-73.,0.,369.),h,1.31,k+'Title')
    q0=block('Stop'+k,p(6.,0.,282.),(48.,1260.,737.))
    scene(q0,p(6.,0.,282.),(0.,0.,h))

def garage(s):
    # Relocate the original apron generators and road blocks to clear the crew lane between vehicles.
    for key,delta in [
            ('Block00',(650.,-238.,0.)),('Block01',(-256.,-302.,0.)),('Block02',(-1759.,-1110.,0.)),
            ('Block03',(156.,-1136.,0.)),('Block04',(-455.,-987.,0.)),
            ('UtilityVan_01',(47.,-631.,0.)),('UtilityVan_02',(1260.,1096.,0.))]:
        shift(s[key],delta)
    # Keep the team's entire portal, tipper, service deck, tarmac and machinery.
    for sign in [-1,1]:
        block('GarageSides',(10200.,sign*1356.,531.),(7600.,34.,1147.))
        for j in range(10):
            a=6850.+j*787.
            if not(sign==-1 and j in [1,2]):
                tpl('LFT','TechBay',(a,sign*1428.,-2.),90.*sign,(1.062,1.23,2.304))
            if j<9 and j%2==0:
                art('Conduit',(a,sign*1287.,532.),(0.,90.,0.),(2.85,1.913,1.32),'Harness')
        for h in (70.,995.):
            for j in range(3):
                art('Conduit',(7683.+j*2666.,sign*1304.,h),0.,(6.75,1.76,1.26),'FireMain')
        # A complete opaque end wall flanks the narrow buffer room.
        tpl('LFT','TechBay',(13241.,sign*875.,-11.),0.,(1.42,1.2,2.31))
        block('SidesEnd',(13210.,sign*927.,542.),(71.,1150.,1170.))
        tpl('LFT','TechBay',(13819.,sign*393.,-12.),sign*90.,(1.742,.91,1.045))
        block('BufferWall',(13810.,sign*352.,208.),(1263.,27.,491.))
    block('GarageEnd',(13210.,0.,738.),(83.,2776.,621.))
    tpl('LFT','TechBay',(13240.,0.,408.),0.,(1.22,1.168,1.39))
    block('GarageFront',(6190.,0.,540.),(42.,2851.,1174.))
    block('Cover',(10335.,0.,1172.),(7850.,2780.,35.))
    for i in range(10):
        x=6881.+792.*i
        tpl('LFT','Headlining',(x,0.,718.),0.,(1.048,2.334,.933))
        if i%2==0:
            # Recess the three banks above the emergency power bridge.
            high=x>=10049.
            art('Conduit',(x,0.,1075. if high else 1062.),90.,(6.754,1.6,.32 if high else 1.85),'Truss')
            for side in [-1.,1.]:
                light('Arc',(x,side*633.,1043.),(x+280.,side*457.,236.),(.51,.718,1.)if side==1 else(1.,.621,.339),1543.,426.,138.,1708.,side==1 and i==6)
        if i%2:pin('Stripe',(x,1211.,468.),(1.,.26,.046),129.,684.)
    # Pressure buffer on foot. Keep the last section of the vehicle lane clear of raised metalwork.
    for x in [13532.,14180.]:
        tpl('LFT','Floor',(x,0.,-.94),0.,(.953,.591,1.))
        tpl('LFT','Headlining',(x,0.,-4.),0.,(.958,.612,1.))
        light('Buffer',(x,-82.,366.),(x,0.,31.),(.714,.872,1.),164.,136.,114.,615.)
    for j in range(17):
        for sign in [-1,1]:
            tpl('LFT','Tile',(12875.+j*94.8,sign*64.,1.2),0.,(.994,1.108,1.))
    for n in range(14):
        art('Rail',(8770.+n*400.,0.,-.9),0.,(1.,1.481,.971),'Walkway')
    for x in [7421.,7964.,8497.]:
        art('Rail',(x,-704.,-.91),90.,(1.941,1.31,1.),'Walkway')
    crewdoor('BaseEntrance',14300.,0.,0.,'Base')
    crewdoor('Intake',7961.,-1259.,-90.,'Core')
    tpl('LFT','TechBay',(7970.,-1437.,410.),-90.,(2.31,1.,1.34))
    art('PassBase',(13120.,-15.,377.),0.,1.455,'Base')
    art('PassPark',(13146.,665.,594.),0.,2.41,'DockNo')
    art('PassGate',(6670.,671.,931.),180.,1.64,'Apron')
    art('PassCore',(8254.,-421.,363.),-120.,.874,'Relay')
    art('Conduit',(8254.,-421.,142.),(0.,90.,0.),(1.112,.697,.733),'Kiosk')
    pin('BayLight',(13134.,665.,670.),(1.,.42,.201),58.,568.)
    for x in (6937.,7650.):
        pin('Hold',(x,101.,637.),(1.,.33,.14),104.,640.)
    # Parked service truck has separate under-frame, tyre and tipper bounds.
    block('Fleet',(10940.,-672.,402.),(3140.,699.,824.))
    block('LockRear',(13193.,648.,327.),(191.,709.,932.))
    for x,y in [(6932.,-356.),(12241.,-1173.),(8632.,1123.),(6942.,-879.)]:
        stock('Lockers',x,y,.846)
    light('Maintain',(8058.,-856.,381.),(7961.,-1207.,72.),(1.,.559,.306),291.,256.,115.,702.)
    light('Sky',(9672.,358.,998.),(10288.,328.,239.),(.728,.873,1.),1771.,719.,215.,1963.)
def vehicle(s,ch):
    for name in PARTS:
        if name=='FreightShutter':continue
        a=s[name]
        assert get(comp(a),'mobility')==u.ComponentMobility.MOVABLE,name
        nocollide(comp(a))
    a=s['Backbone'];scene(a,(rd.START,0.,0.)if ch==1 else(rd.PAD,660.,0.),(0.,0.,0.))
    c=s['ICE_RearMonitor'].get_component_by_class(u.SceneCaptureComponent2D)
    props(c,capture_every_frame=False,capture_on_movement=False,lod_distance_factor=2.16,max_view_distance_override=3980.)
    tracks=s['ICE_TrackHistory'].get_component_by_class(u.InstancedStaticMeshComponent)
    tracks.clear_instances()
    shutter=s.echo('Closed','FrostSeal',(0.,1180.,1120. if ch==1 else 0.))
    comp(shutter).set_mobility(u.ComponentMobility.MOVABLE);nocollide(comp(shutter))
    parts={partkey(n):s[n] if n!='FreightShutter'else shutter for n in PARTS}
    unit0('HaulControls',TRUCK,(0.,0.,0.),AirColumn=s['Air_ICE'],Blindspot=s['ICE_RearMonitor'],**parts)
    # The pilot restores the precise parking transform from the itinerary at BeginPlay.
    return len(parts)
def run():
    out=dict(source=fingerprint(),levels=[])
    for i in ([1,6] if not ARG else [int(ARG)]):
        s=Set('ICE',i,(13949.,0.,101.,180.))
        if i==1:
            import summit
            terrain(s);pocket(s);summit.sky(s,True)
        garage(s);out['refs']=vehicle(s,i)
        o=s.save();out['levels'].append(o)
        control=next(a for a in ACTORS.get_all_level_actors()if a.get_class()==cl(TRUCK))
        for k in PARTS:assert get(control,partkey(k)),k
    out['intact']=fingerprint()
    return out

