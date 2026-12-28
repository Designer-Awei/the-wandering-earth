"""Cargo apron dressing. Use the team's modular fixtures throughout.
Collision for small hardware is defined only by rg_layout.solids.
"""
from journeyset import *
from math import ceil
import rg_layout as layout

COOL=(.671,.807,1.)
AMBER=(1.,.514,.218)
SERVICE=(.116,.749,.983)
WHITE=(.904,.932,1.)

def centres(a,b,n):
    width=(b-a)/float(n)
    for i in range(n):
        yield a+(i+.5)*width,width

def perimeter(s):
    # The ascent car's two low sections are joined through a tall, wider airlock.
    # Every join is flush. Avoid thin steps whose collision normal can stall walking.
    for j,(a,b,h,z) in enumerate(layout.ROOMS):
        centre=(a+b)*.5
        block('Walk_%s'%j,(centre,0.,-15.),(b-a,2.*h,30.))
        block('Roof_%s'%j,(centre,0.,z+15.),(b-a,2.*h,30.))
        for k in (-1,1):
            block('Limit_%s_%s'%(j,k),(centre,k*(h+17.),.5*z),(b-a,34.,z+10.))
        if j:
            _,_,prev,top=layout.ROOMS[j-1]
            narrow=min(prev,h)
            tall=max(z,top)
            # Return walls face into the wider of the two spaces.
            sense=-1 if h>prev else 1
            for k in (-1.,1.):
                block('Return_%s_%s'%(j,int(k)),(a+15.*sense,k*.5*(h+prev),tall*.5),
                      (30.,abs(h-prev),tall+20.))
                width=abs(h-prev)
                n=max(1,round(width/400.))
                for y,span in centres(narrow,narrow+width+3.,n):
                    art('Bulkhead',(a+sense*24.,k*y,0.),180. if sense<0 else 0.,
                        (1.,span/400.,(tall+70.)/728.),'Flank')
            low=min(z,top)
            block('Header_%d'%j,(a+15.*sense,0.,(low+tall)*.5),(30.,2.*narrow,tall-low))
            for y,span in centres(-narrow-8.,narrow+8.,max(1,round(2.*narrow/716.))):
                tpl('LFT','TechBay',(a+64.*sense,y,low-12.),180. if sense<0 else 0.,
                    (.772,span/774.,(tall-low+128.)/500.))
                art('Conduit',(a+11.*sense,y,low+18.),90.,(span/400.,.757,.592),'OverheadSupply')
    # Reuse the team's closed leaves on the back of the unloading dock.
    for key in ('Aft','Entry_1','Entry_-1'):
        s.echo(key,'Inner',(-8620.,0.,0.))
    block('Inner',(-9082.,0.,218.),(84.,1120.,446.))
    block('Outer',(-440.,0.,214.),(111.,1130.,448.))

def collar(s,section):
    a,b,h,z=layout.ROOMS[section]
    n=round((b-a)/790.)
    for i,(x,w) in enumerate(centres(a,b,n)):
        f=w/776.
        for k in (-1,1):
            key='Equipment_'+str(-k)
            s.echo(key,'Col%d_%d'%(section,i),(x+62.,0.,0.),(1.,f,1.))
        for key in ('Floor','Headlining','Trim','Emergency'):
            s.echo(key,'Col%d_%d'%(section,i),(x+62.*f,0.,0.),(f,1.,1.))
        if section==0 and i==1:
            s.echo('SuspendedDust','Case',(x+62.*f,0.,0.),(f,1.,1.))
        for k in (-1,1):
            col=COOL if section==0 or k<0 else (1.,.726,.477)
            light('Cove_%s_%s_%s'%(section,i,k),(x,k*292.,391.),(x+55.,k*37.,93.),
                  col,248.,213.,61.,756.,i==1 and k==1 and not section)
    # Matching tread plates under the two opening shots, and the last lift bay.
    # Reuse the complete 4 m deck panels for the remaining rooms.
    rows=int(round((b-a)/94.9))
    for j,(x,w) in enumerate(centres(a,b,rows)):
        for k in range(10):
            s.echo('Tread_0_%02d'%k,'Col%d_%02d'%(section,j),(x+357.8,0.,0.),(w/94.9,1.,1.))

def hall(section):
    a,b,h,z=layout.ROOMS[section]
    nx,ny=max(1,round((b-a)/400.)),max(1,round(2.*h/400.))
    for ix,(x,w) in enumerate(centres(a,b,nx)):
        for y,d in centres(-h,h,ny):
            art('Deck',(x,y,0.),0.,(w/400.,d/400.,1.),'SteelDeck')
            art('Truss',(x,y,0.),0.,(w/400.,d/400.,(z+8.)/718.),'Busway')
        for k in (-1,1):
            art('Bulkhead',(x,(h+21.)*k,0.),k*90.,(1.,w/400.,(z+24.)/716.),'Workshop')
        if section==2 or ix in (0,4,9):
            for y,d in centres(-h,h,ny):
                if section==1 and ix==4 and y>804.:continue
                art('Rib',(x,y,0.),0.,(1.,d/400.,(z+10.)/712.),'Beam')
    # Deck paint separates the orange transfer lane from blue service clearance.
    for x,w in centres(a,b,nx):
        if section==1:
            art('LineJump',(x,-104.,.235),0.,(w/400.,1.11,1.),'ApronStripe')
            art('LineLow',(x,-1294.,.247),0.,(w/400.,.803,1.),'ServiceStripe')
            art('LineRun',(x,718.,.214),0.,(w/400.,.942,1.),'TruckStripe')
        else:
            art('LineJump',(x,-104.,.235),0.,(w/400.,1.11,1.),'ApronStripe')

def shell(s):
    # Two exterior condensation cards on the source lift can graze the new room.
    for key in ('Bank_05','Bank_19'):
        if key in s.lookup:retire(s[key])
    perimeter(s)
    for section in (0,3):collar(s,section)
    for section in (1,2):hall(section)
    for x,w in centres(-8942.,-7150.,5):
        art('Rail',(x,127.,1.17),0.,(w/400.,1.,.738),'DeliveryRail')
    for x,w in centres(-1630.,-498.,3):
        art('Rail',(x,16.,1.183),0.,(w/400.,.847,.716),'LiftRail')
    for x,w in centres(-7020.,-2581.,11):
        art('Rail',(x,1280.,.513),0.,(w/400.,.972,.848),'HeavyRail')

def hardware():
    import rg_vehicle
    rg_vehicle.park()
    # One overhead maintenance gallery crossing the freight turntable, with a
    # central deck, two guard rails, a trussed underside and anchored end posts.
    for y,len0 in centres(-1810.,1810.,9):
        for key in ('BridgeTruss','Tread','BridgeRail'):
            tpl('COR',key,(-3710.,y,783.),90.,(len0/425.,.538,.535),label='Crosswalk_'+key)
    for k in (-1,1):
        for x in (-6952.,-3710.,-2665.):
            art('Frame',(x,k*1810.,0.),0. if k>0 else 180.,(.993,.687,1.426),'TransferFoot')
        # Suspended pipe distribution on the long sides. Limit low posts to
        # the wall itself and keep the route by the lorry clear.
        for x,w in centres(-7162.,-2468.,8):
            art('Conduit',(x,k*1684.,576. if k<0 else 703.),0. if k>0 else 180.,
                (w/400.,1.,1.),'Cableway')
    for x,y,w,d,h in layout.BARRIERS:
        for k in (-1,1):
            # The bay's display is on the -X face. The pair shares a back.
            tpl('LFT','TechBay',(x,y-k*.123*d,0.),-90.*k,(d/124.,w/777.,(h-26.)/517.),
                label='ServiceCabinet')
        art('Conduit',(x,y,h-21.),0.,(w/400.,.82,.386),'OverloadBus')
    for i,(x,_,z) in enumerate(layout.TERMINALS):
        # Both signs and the actual console face +Y toward the service aisle.
        tpl('COR','Plinth',(x+8.8,-1702.,0.),-90.,(.907,.924,.94),label='PanelDesk%d'%i)
        tpl('ORB','Kit1' if i==0 else 'Kit0',(x,-1726.,166.),90.,(.902,.946,.933),
            label='PanelControls%d'%i)
        art('SignSIDE' if i==0 else 'SignVolt',(x,-1726.,245.),-90.,.743,'PanelLabel%d'%i)
        light('Task_%d'%i,(x-16.,-1531.,219.),(x,-1690.,114.),(.807,.924,1.),96.,134.,42.,383.)
    # A tall, illuminated vertical on the near edge of each service cabinet.
    for j,(x,y,w,d,h) in enumerate(layout.BARRIERS):
        art('Conduit',(x-.5*w-3.,y,(h-6.)*.5),(0.,90.,0.),((h-6.)/400.,.529,.299),'Upright')
        pin('Breaker_%d'%j,(x-.5*w-72.,y-95.,183.),SERVICE,9.71,332.,14.)
    art('SignSIDE',(-6485.,-936.,232.),0.,.455,'ServiceEntrance')
    art('SignBay',(-2481.,0.,685.),0.,1.31,'LiftHeading')
    art('SignWall',(-3862.,-339.,721.),0.,.811,'LoadTag')
    # Side pillars close the accidental gap around the two moving gate feet.
    for side in (-1,1):
        art('Dock',(-752.,side*348.,.72),0.,(.584,.736,1.467),'Clamp_'+str(side))
        tpl('LFT','TechBay',(-734.,side*348.,183.),0.,(.701,.497,.337),
            label='ReleaseActuator'+str(side))
        art('Conduit',(-744.,side*186.,250.),(0.,90.,0.),(.403,.384,.345),'LockConductors')
        art('Frame',(-752.,side*488.,0.),0. if side>0 else 180.,(.533,.677,.775),'ArchPost')
        pin('Arch'+str(side),(-874.,side*304.,231.),(.09,.575,1.),15.,375.)
    # The cabin's original bilingual UP / ASCENT stencil is the final marker.

def loads():
    import rg_equipment
    for row in layout.CARGO:
        rg_equipment.place(*row)
    for j,(x,y,w,d,h,r) in enumerate(layout.PADS):
        stop=tpl('ICE','ApronBlock',(x,y,0.),r,(w/202.,d/82.,h/96.),label='Hardstop%d'%j)
        # Only the chocks beside the recently arrived snow tractor are still
        # frosted. Reuse the barrier's own weathered metal cap in dry aisles.
        if j>=2:
            c=comp(stop)
            ids={c.get_material(i).get_name():i for i in range(c.get_num_materials()) if c.get_material(i)}
            for coat,metal in [('MI_Snow','MI_Lead'),('MI_Salt','MI_Oxide'),('MI_DirtyPowder','MI_Lead')]:
                if coat in ids and metal in ids:c.set_material(ids[coat],c.get_material(ids[metal]))
    for key,x,y,w,d,h,r in layout.solids():
        b=block('Shape_'+key,(x,y,h*.5),(w,d,h))
        if r:
            scene(b,(x,y,h*.5),(0.,0.,r))

def lamps():
    # Fixture and reflected light are paired. Shadowed emitters protect
    # contact around the choreography, the apron axis and the guarded aperture.
    for name,x,y,z,rgb,lux,size,shadow in (
        ('Inspection',-6754.,-229.,524.,(.928,.787,.625),645.,946.,True),
        ('Hoist',-5607.,-171.,628.,(.634,.834,1.),914.,1196.,True),
        ('Racking',-4551.,327.,494.,(1.,.626,.359),697.,976.,False),
        ('Threshold',-3118.,-114.,569.,(.611,.796,1.),834.,1068.,True),
        ('Exit',-1973.,86.,401.,(.923,.772,.605),392.,888.,True)):
        light(name,(x,y,z),(x+116.,y*.25,93.),rgb,lux,316.,113.,size,shadow)
    for j,x in enumerate((-6723.,-5668.,-4560.,-3495.,-2661.)):
        light('Safe_%s'%j,(x,-1511.,399.),(x-205.,-1217.,61.),(.437,.734,1.),
              409. if j in (1,3) else 289.,225.,69.,764.)
        light('Freight_%s'%j,(x,710.,535.),(x+154.,1191.,256.),(1.,.588,.284),
              468. if j in (1,3) else 351.,231.,67.,938.)
        if j%2==0:
            pin('Pilot_%s'%j,(x,-642.,219.),COOL,16.,516.,19.)
        else:
            pin('Bed_%s'%j,(x,741.,124.),AMBER,14.,542.,24.)
    # A third depth plane and light around the exit station keep targets readable.
    light('Triage',(-5239.,837.,528.),(-4856.,394.,86.),(.928,.83,.757),418.,249.,64.,1051.)
    light('PanelRim',(-2145.,-425.,432.),(-2389.,0.,103.),(.527,.765,1.),253.,266.,61.,814.)
    light('LiftRim',(-1138.,196.,336.),(-1446.,-48.,165.),(1.,.625,.321),182.,165.,52.,646.)
    for k in (-1,1):
        pin('Transit_%s'%k,(-7364.,k*418.,195.),AMBER if k>0 else COOL,18.,444.,19.)
        pin('Exit_%s'%k,(-2580.,k*702.,269.),AMBER,22.,653.,21.)

def receiving():
    # Match the offset of the three close cameras; the loader and the first
    # carrier are placed in ps_breach. Keep both practical sources on the case.
    for name,x,y,z,col,power,r,size in (
        ('Knuckles',-2712.,-234.,204.,(.413,.643,1.),4.93,194.,27.),
        ('GripEdge',-2679.,-379.,179.,(1.,.507,.276),4.71,171.,17.),
        ('Glint',-2120.,224.,212.,(.34,.629,1.),13.,371.,43.),
        ('CaseLight',-2794.,-336.,172.,(.68,.846,1.),14.39,228.,34.)):
        pin(name,(x+layout.OFFSET,y,z),col,power,r,size)
    light('CrateKey',(-8041.,-115.,304.),(-8202.,-335.,81.),(.62,.813,1.),285.,154.,61.,549.,True)
    light('Counter',(-7150.,-118.,323.),(-7470.,71.,122.),(.475,.725,1.),132.,129.,46.,586.)
    light('Rim',(-6910.,129.,321.),(-7446.,30.,154.),(1.,.59,.263),294.,232.,45.,834.)

def place(s):
    shell(s)
    hardware()
    loads()
    lamps()
    receiving()

