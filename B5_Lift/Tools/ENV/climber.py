"""LFT-02. Orbital guide cables, pressure car fairings, release shoes and departure tower."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flightkit import *
palette('RailLamp','ec472b',0,.248,6.,shader='Diagnostic',scalar={'Secured':0.,'Guide':1.})
def hull(a):
    m=Mesh()
    # Structural tie bands around layered crown and belly, interrupted at the side pickups.
    for side in both():
        z=2.516+side*3.401
        for off,w,d,h,mat in [(0.,8.324,12.984,.524,'Petrol'),(.266,8.17,12.742,.099,'Titan'),(.539,7.924,12.33,.478,'Satin'),(.813,7.62,12.087,.163,'Recess'),(.931,7.382,11.88,.131,'Iron')]:
            m.chamfer((-.556,0,z+side*off),(w,d,h),.729,mat)
        for j in range(15):
            y=-5.712+j*.816
            m.box((3.461,y,z+.181*side),(.213,.759,.698),'Iron' if j%4 else 'Etched')
            for i in range(3):m.box((3.566,y,z+side*(.02+i*.161)),(.093,.617,.063),'Recess')
            m.box((3.389,y,z+.673*side),(.216,.09,.449),'Titan')
            if j%3==2:m.box((3.691,y,z+.451*side),(.113,.574,.073),'Warm' if side<0 else 'WhiteTube')
        for s in both():
            for j in range(6):
                x=j*1.038-3.091
                m.chamfer((x,5.994*s,z),(.874,.441,.804),.083,'Slate')
                m.cyl((x,6.239*s,z),.112,.173,'Titan',16,'Y')
                m.cyl((x,6.359*s,z),.079,.098,'Petrol',8,'Y')
            for j in range(4):
                y=(.712+j*1.307)*s
                m.chamfer((-.65,y,z+side*.976),(5.961,1.206,.259),.138,'Iron')
                for k in range(18):m.box((-3.267+k*.312,y,z+side*1.177),(.172,1.066,.233),'Etched',rot(.184*side,'Y'))
            for x in (-3.684,2.391):
                m.cyl((x,2.247*s,z+1.421*side),.246,1.014,'Petrol',20)
                m.cyl((x,2.247*s,z+1.889*side),.231,.091,'Satin',20)
                m.cyl((x,2.247*s,z+1.957*side),.136,.077,'Marker',20)
                spar=[(x,2.247*s,z+1.243*side),(x,2.987*s,z+.613*side),(x,3.119*s,z+.556*side)]
                hardline(m,spar,.062,'Etched')
        m.chamfer((-.537,0,z+1.431*side),(4.731,3.313,.769),.358,'Petrol')
        for i in both():
            m.cyl((-.52+1.014*i,0,z+1.893*side),.906,.243,'Slate',48)
            grill(m,(-.52+1.014*i,0,z+side*2.028),.889,rot(0 if side>0 else pi,'X'))
    for sy in both():
        for x in (-3.603,2.421):
            m.chamfer((x,6.062*sy,2.568),(.893,.967,6.724),.181,'Iron')
            m.chamfer((x,6.611*sy,2.639),(.702,.351,5.397),.09,'Satin')
            for j in range(9):
                z=j*.621+.014
                m.box((x,6.804*sy,z),(.447,.046,.518),'Slate' if j not in (2,3) else 'Safety')
                for dx in (-.133,.133):m.cyl((x+dx,6.841*sy,z),.041,.079,'Petrol',6,'Y')
            m.cyl((x-.387,6.422*sy,2.534),.109,6.751,'Recess',16)
            m.rod((x+.389,sy*6.454,-.911),(x+.381,sy*6.431,6.018),.042,'Carmine',12)
        m.chamfer((-.631,6.241*sy,2.639),(4.616,.198,5.997),.071,'Etched')
        # Carriage pressurised wall ends at 6.3225 m. Four hydraulic glands
        # remain outside it and retain 70 mm of engagement at full extension.
        for rank in (0,1):
            with m.at(tf((-.514,sy*6.34,.46+rank*4.361),rz=0 if sy>0 else pi)):
                for t in both():
                    m.box((t*1.292,.131,0.),(.893,.255,1.317),'Iron')
                    for d in both():
                        m.box((t*1.291,.251,d*.536),(.867,.135,.124),'Etched')
                    for j in range(7):
                        m.box((t*1.317,.279,.13*(j-3)),(.797,.099,.064),'Petrol',rot(-.237,'X'))
                    for d in both():
                        x=t*.646
                        with m.at(tr((x,0,d*.347))@rot(-pi*.5,'X')):
                            m.ring((0,0,.316),.109,.181,.629,'Iron',28)
                            m.ring((0,0,.047),.113,.221,.092,'Satin',24)
                            m.ring((0,0,.417),.111,.205,.088,'Petrol',24)
                            m.ring((0,0,.609),.112,.183,.044,'Safety',26)
                            m.ring((0,0,.646),.109,.162,.07,'Soot',26)
                            m.ring((0,0,.677),.11,.146,.019,'Titan',26)
                            for th in angles(9):
                                m.cyl(circle(.196,th,.111),.016,.05,'Iron',6)
                        m.rod((t*1.044,.249,d*.498),(t*.798,.512,d*.412),.053,'Etched',11)
                # Fixed work luminaire clears the moving shoe at both ends.
                # The two white blades point laterally across the four gland seals.
                hand=-1 if rank else 1
                for sign in both():
                    x=1.377*sign
                    with m.at(tr((x,.36,.898*hand))@rot(hand*.226,'X')):
                        m.box(ZERO,(.736,.54,.146),'Petrol')
                        m.box((0.,.034,-hand*.07),(.662,.391,.068),'Soot')
                        for j in range(3):
                            m.box((0.,.068+.084*(j-1),-hand*.112),(.561,.066,.029),'WhiteTube')
                        for j in both():
                            m.box((j*.289,-.184,.048*hand),(.102,.289,.151),'Etched')
                            sockethead(m,(j*.301,.081,.094*hand),.022,'Titan','Z',hand)
                            m.box((j*.31,.216,-hand*.126),(.029,.197,.124),'Iron')
                        m.box((0.,.293,0.),(.621,.039,.053),'Safety')
                m.box((0,.179,0.),(.712,.337,1.276),'Ceramic')
                for j in range(6):
                    m.box((0,.366,.137*(j-2.5)),(.591,.081,.061),'Petrol')
        for j in range(2):
            y=sy*6.59;z=1.937+j*1.169
            m.box((-.56,y-.142*sy,z),(4.363,.28,1.106),'Petrol')
            for k in range(3):
                x=-2.039+k*1.471
                m.box((x,y+.044*sy,z),(1.391,.13,.976),'Slate' if j%2 else 'Ivory')
                for d in both():m.box((x+d*.61,y+.117*sy,z),(.056,.124,.861),'Iron')
        for k in range(3):
            y=sy*(5.294+.24*k)
            m.cyl((3.331,y,2.578),.104,5.969,'Petrol',16)
            for j in range(8):m.cyl((3.331,y,.321+j*.624),.139,.092,'Etched',12)
        m.box((3.619,sy*5.612,2.483),(.239,.739,3.941),'Petrol')
        for j in range(13):
            m.box((3.781,sy*5.601,.736+j*.282),(.147,.612,.183),'Titan')
        for j in (0,1,2,3,4):
            y=sy*(.94+j*1.046)
            for z in (.206,4.914):
                m.rod((3.196,y-.398,z),(3.703,y-.398,z-.016),.033,'Titan')
                m.rod((3.196,y+.398,z),(3.703,y+.398,z-.016),.033,'Titan')
                m.rod((3.703,y-.398,z-.016),(3.703,y+.398,z-.016),.036,'Etched')
    m.box((3.451,0,5.493),(.132,2.391,1.156),'Petrol')
    atlas(m,6,(3.532,0,5.484),(0,2.193,0),(0,0,1.064),'Stencil')
    # Full-depth passage from the loading sleeve to the two pressure leaves.
    for d in both():
        m.box((-4.876,3.658*d,2.538),(.333,4.315,6.721),'Iron')
    m.box((-4.876,0,-.349),(.333,3.002,.941),'Iron')
    m.box((-4.876,0,4.699),(.333,3.002,2.399),'Iron')
    for i in range(8):
        y=(i-3.5)*1.334
        for z in (1.09,4.169):
            if abs(y)<2.32:continue
            cap(m,(-5.087,y,z),(.391,1.284,2.927),'Slate' if i%2 else 'Petrol')
            for j in range(7):m.box((-5.312,y,z+.326*(j-3)),(.126,.919,.149),'Etched')
    for x,w,h,dep,ring,mat in [(-4.917,2.974,3.298,.316,.173,'Petrol'),(-5.137,2.874,3.244,.176,.183,'Etched'),(-5.247,2.825,3.214,.071,.098,'CapSeal')]:
        frame8(m,x,0,1.824,w,h,dep,ring,mat,.246,.264)
    m.box((-5.16,0,4.538),(.389,4.319,1.791),'Petrol')
    atlas(m,24,(-5.365,0,4.534),(0,-3.544,0),(0,0,1.762),'Stencil')
    a.one('Sled',m,bevel=.013,segments=1,collision='complex')
def locks(a):
    # All movement is radial along the local Y of a shoe. Z reference matches the car.
    m=Mesh()
    # Backshell glides over the fixed sleeves. Local Y=+0.790 faces
    # the comb rail, with 1 mm clearance and a named datum behind the shoe.
    m.chamfer((0,.567,0),(3.407,.193,1.231),.086,'Iron')
    m.chamfer((0,.619,0),(2.911,.151,1.181),.063,'Slate')
    for sign in both():
        x=sign*1.29
        for d in both():
            z=d*.295
            with m.at(tr((x,.506,z))@rot(sign*pi*.5,'Y')):
                m.cyl(ZERO,.244,.656,'Petrol',38)
                m.cyl((0,0,.281),.237,.132,'FlightMetal',36)
                m.ring((0,0,.346),.16,.212,.035,'Titan',36)
                m.cyl((0,0,.349),.146,.082,'Baffle',27)
                m.cyl((0,0,.392),.101,.031,'Inconel',16)
                m.cyl((0,0,.412),.047,.018,'Soot',8)
                for th in angles(9):sockethead(m,circle(.183,th,.367),.013,'Iron','Z')
            m.cyl((sign*.646,.153,.347*d),.093,.76,'Titan',30,'Y')
            m.cyl((sign*.646,.478,.347*d),.127,.054,'Petrol',26,'Y')
        for j in range(5):
            m.box((sign*1.187,.695,.183*(j-2)),(.469,.041,.131),'Ceramic')
    for j in range(7):
        x=.216*(j-3)
        m.box((x,.697,0),(.172,.122,1.226),'Etched')
        m.box((x,.764,0),(.144,.052,1.073),'Safety' if j%3 else 'Iron')
    for d in both():
        m.box((0,.574,d*.641),(2.244,.217,.115),'Petrol')
        for j in range(8):m.box(((j-3.5)*.249,.617,d*.71),(.116,.133,.071),'RailLamp' if j in (1,6) else 'Satin')
    a.part('Shoe',m,.005,1,sockets={'Lock_Face':[0,.751,0]},collision='complex')
    for d in both():
        for k in range(2):
            a.instance('Shoe',tf((-.514,d*7.182,.46+4.361*k),rz=0 if d>0 else pi),f'Lock_{d}_{k}',movable=True)
def guides(a):
    m=Mesh()
    for x in (-.861,.861):
        m.cyl((x,0,6.),.341,12.,'Petrol',36)
        for t in angles(16):
            with m.at(tr((x,0,0))@rot(t)):
                m.cyl((.326,0,6.),.052,12.001,'Titan' if cos(t)>.43 else 'Etched',10)
        for i in range(3):
            z=4.*i+.178
            m.cyl((x,0,z),.418,.259,'Soot',24)
            m.cyl((x,0,z+.134),.426,.049,'Etched',24)
            if i==1:m.cyl((x,0,z-.166),.412,.131,'Safety',24)
    for side in both():
        for i in range(6):
            z=i*2.+.167
            m.beam((.853*side,0,z),(-.859*side,0,z+1.97),.096,.113,'Iron')
            m.cyl((.83*side,-.297,z),.059,.246,'Titan',10,'Y')
        m.box((.529*side,-.211,6),(.128,.197,12),'Slate')
    m.box((0,-.329,6),(.754,.124,12.),'Iron')
    for k in range(24):
        m.box((0,-.399,.24+.5*k),(.721,.084,.364),'Ceramic')
        m.box((0,-.447,.14+.5*k),(.581,.036,.091),'Etched')
    a.part('Rail',m)
    m=Mesh()
    for i in both():
        m.cyl((i*.861,0,0),.344,1257,'Petrol',16)
        m.cyl((i*.861,-.24,0),.118,1257,'Etched',12)
    m.box((0,0,0),(1.926,.353,1257.),'Iron')
    a.part('Ribbon',m)
    m=Mesh()
    for d in both():
        m.cyl((.073*d,0,0),.049,1751.,'Petrol',16)
        m.cyl((.089*d,-.016,0),.038,1751.,'Etched',10)
    a.part('Stay',m)
    for d in both():
        for j in range(-7,8):
            a.instance('Rail',tf((-.514,d*8.438,-3.4+j*12),rz=0 if d>0 else pi),f'Mag_{d}_{j}',movable=True)
        for s in both():a.instance('Ribbon',tr((-.514,d*8.438,2.6+s*718.485)),f'Reach_{d}_{s}')
        for j in range(2):
            a.instance('Stay',tr((5.177+.544*j,d*(5.729+.37*j),0)),f'Outer_{d}_{j}')
    m=Mesh()
    for side in both():
        x=4.237;y=side*5.641
        for z in (-1.17,5.983):
            m.box((x,y,z),(3.392,.686,.521),'Iron')
            for k in range(2):
                m.cyl((5.177+.544*k,side*(5.729+.37*k),z),.287,.948,'Petrol',20)
                for d in both():
                    m.cyl((5.177+.544*k,side*(5.729+.37*k),z+.461*d),.237,.151,'Titan',20)
            m.rod((2.771,side*4.133,z),(5.419,y,z),.096,'Etched')
            m.rod((2.798,side*4.736,z+.649),(5.211,y,z),.097,'Titan')
    a.one('Bridle',m)
def launch():
    a=Asset('LFT-02','Machinery','Railcar')
    from sev_car import build_sev
    build_sev(a)
    from outrigger import dress
    dress(a)
    from inland import valley
    valley(a)
    from aeroshell import vehicle
    vehicle(a)
    from pilgrim import shore
    shore(a)
    from launchworks import gantry
    gantry(a)
    from interchange import track
    track(a)
    from reception import terminal
    terminal(a)
    from causeway import viaduct
    viaduct(a)
    from landing import arrive
    arrive(a)
    from transfer_wrap import wrap_berth
    wrap_berth(a)
    from service_ferry import machine
    machine(a)
    from launch_infrastructure import install
    install(a)
    a.finish(((0,0,2.43),23.8))
if __name__=='__main__':
    launch();save_palette()
