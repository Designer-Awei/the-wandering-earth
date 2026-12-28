"""R4 exterior rendezvous. Coordinates in UE centimetres, y starboard, z up.
Pure data shared between the environment, dispatch actors, pilot, cartography & QA.
"""
from typing import NamedTuple
# Only the narrow validation cylinder is allowed to complete a pressure cycle.
EXIT=(-3400.,0.,177.)
ENTRY=(-1091.,0.,177.)
HELM=(-1196.,310.,176.)
PORT=(-1178.,-333.,139.)
CATCH=(-412.,0.,177.)
TETHER=(1032.,-59.,207.)
REQUEST=(179.,0.,177.)
HOMING=(418.,0.,177.)
RESCUE=(7572.,3027.,-635.)
BAY=(7802.,3027.,-683.)
CABLE=(6280.,-4780.,0.)
PIVOT=(4680.,30.,300.)
# Evac perimeter, not a movement rail. Keep the mooring accessible all round.
CENTRE=(2630.,0.,200.)
RANGE=(9900.,9100.,7550.)
FLAGSHIP=(15880.,625.,790.)
FREEZONES=(1,3,5,6,7)
class Wing(NamedTuple):
    wave:int
    slot:int
    # 1 interceptor, 2 torpedo boat, 3 escort, 4 radiator, 5 core
    model:int
    berth:tuple
    # sine path amplitude x, y, z
    travel:tuple
    delay:float
    shift:float
    speed:float
    strength:float
    hit:float
    lock:float
    period:float
    approach:tuple
    @property
    def capital(self):return self.model>=4
# Slots 1-3 are the last screen on wave 3. Slots 4-6 are live shield feeds.
# Destroying the feeds exposes 7. The core pins the player with a slow rail volley.
WINGS=[
 Wing(1,1,1,(4430.,-305.,461.),(379.,620.,482.),.06,.15,.67,3.8,6.2,1.08,5.02,(13431.,-3891.,4781.)),
 Wing(1,2,1,(3950.,-1765.,-90.),(688.,872.,576.),.73,3.24,.536,4.,6.6,1.19,5.46,(13143.,-4926.,-3765.)),
 Wing(1,3,1,(5450.,1460.,1670.),(1215.,1478.,581.),1.65,2.61,.576,3.8,6.3,1.02,5.75,(16140.,7547.,2168.)),
 Wing(1,4,1,(6550.,-1545.,-705.),(1050.,1575.,778.),3.35,3.24,.61,4.2,6.6,.978,5.21,(15968.,-9310.,-5216.)),
 Wing(2,1,2,(5477.,536.,-324.),(1090.,1542.,950.),.05,1.58,.489,6.8,9.,1.195,5.36,(14650.,9483.,-8830.)),
 Wing(2,2,1,(4820.,-2865.,1540.),(1585.,687.,1284.),.41,2.193,.715,4.4,6.4,.86,4.62,(10428.,-11581.,7482.)),
 Wing(2,3,2,(7470.,-601.,1962.),(1241.,1724.,835.),1.36,.194,.472,7.6,8.6,1.11,5.875,(14919.,-3305.,10321.)),
 Wing(2,4,1,(4842.,2462.,363.),(776.,1467.,1534.),2.27,4.9,.608,4.5,6.9,.958,5.13,(8619.,11261.,-4974.)),
 Wing(2,5,1,(3280.,-995.,1412.),(1378.,1674.,1277.),3.71,2.462,.734,4.2,6.8,.88,5.62,(143.,8281.,8630.)),
 Wing(3,1,3,(6170.,-1038.,-1051.),(1366.,2010.,764.),.2,1.228,.587,5.7,7.4,.964,4.79,(12736.,-3674.,-3780.)),
 Wing(3,2,3,(4553.,683.,1768.),(1330.,2420.,1022.),1.31,.457,.687,5.7,7.2,.934,4.31,(13570.,-2563.,3739.)),
 Wing(3,3,3,(7146.,2149.,288.),(1677.,1501.,1774.),2.48,3.921,.653,5.7,7.1,.94,4.73,(13625.,4183.,783.)),
 # Placements tied to the bow profile. Exposed along -X with overlapping decks behind.
 Wing(3,4,4,(13340.,-1785.,1103.),(0.,0.,0.),0.,0.,0.,8.5,0.,2.,6.,(0.,0.,0.)),
 Wing(3,5,4,(13340.,3035.,1103.),(0.,0.,0.),0.,1.,0.,8.5,0.,2.,6.,(0.,0.,0.)),
 Wing(3,6,4,(13190.,625.,2605.),(0.,0.,0.),0.,2.,0.,8.5,0.,2.,6.,(0.,0.,0.)),
 Wing(3,7,5,(12980.,625.,790.),(0.,0.,0.),0.,3.,0.,17.5,13.5,1.889,7.048,(0.,0.,0.))]
TOTAL=len(WINGS)
END_OF_WAVE={i:sum(w.wave<=i for w in WINGS)for i in (1,2,3)}
PER_WAVE={i:sum(w.wave==i for w in WINGS)for i in (1,2,3)}
def relay(P):
    from sector import vars0,VEC,INT,FLAG,REAL,BL,u
    tag='R4   Rescue dispatch'
    vars0(P,'RaidWave WaveKills NodeLoss LastShooter',tag,INT,0)
    vars0(P,'Severed Nominal PilotInVacuum LockArmed SignalAttached CrewInSeal OutriderVisible',tag,FLAG,False)
    vars0(P,'FiringLine SeekerOrigin ContactBurst WatchPoint',tag,VEC,None)
    vars0(P,'FleetClock RaidAge ClearanceTime CollapseAge LinkAge DangerStrength WingIntegrity',tag,REAL,0.)
    P['LastStrikeTime']=(REAL,-99.,tag)
    P['RendezvousTime']=(REAL,-99.,tag)
    for i in range(1,8):
        P['Contact'+str(i)]=(BL.get_object_reference_type(u.Actor),None,tag)
    return P

