"""An unskipped seven chapter tour with extra observation time for the 54-second end title."""
from candidate import *
import runner,standalone
from runner import desktop_check as desk
EXTRA='AfterlightActive AfterlightRunning AfterlightBackup AfterlightPosition AfterlightAge AfterlightRestore PlayingReel AfterlightPreview'.split()
base=desk.quiet_rows
baseflight=desk.preflight
EXTRA_LENGTH=610
GAME=False
GUIDE=None
GLASS=False
VISOR='BP_PS_Visor_C'
RELAY='BP_PS_Relay_C'
HUDV='GlassOccupied GlassShown GlassAlarm GlassLock GlassFocus GlassVisible GlassLocate GlassSignal GlassLastStep GlassIdle GlassWait'.split()
def instrumentation(rev):
    file=key(rev)/'ExpeditionForge_R4/UE/glass_kit.py'
    if file.is_file()and 'GlassRegister'in file.read_text('utf8'):
        HUDV.extend('GlassRegister GlassStroke'.split())
        if 'GlassMasked'in file.read_text('utf8'):HUDV.append('GlassMasked')
        if 'GlassMapTime'in file.read_text('utf8'):
            HUDV.extend('GlassDist GlassHeading GlassScreenX GlassScreenY GlassTarget GlassMapTime GlassObjective GlassCard'.split())
            if 'GlassKeyY'in file.read_text('utf8'):HUDV.append('GlassKeyY')
HERO_UI='VoiceCode VoiceAge VoiceLength CanSync ThirdPerson QuietZone ActiveCharge Stowed Reloading Changing VehicleView Driving Zoom StepSeconds NearTruck InReach AtSwitch InSidePath AtReturn NearHatch AtMooring OnBastion BastionLeaving BastionAge BastionScope BastionNear BastionOffered BastionRelease RaidWave ShieldLoss FleetOver ThreatActive EvacClear Rescued ShellPressure HoldUse Life'.split()
DOCK_UI='BastionCount BastionReload BastionCycling BastionCharging BastionRunning BastionTracked BastionAirborne BastionComms BastionClass BastionHitAge'.split()
CREW='BP_PS_Rescue_C'
LINKED='HabPoint FollowSpan TowSpeed SweptContact SweptClear TrailDepth ContactCount Recoveries Detours'.split()
FIELD='SightCoupled SightForce SightSlot SightLast SightCount SightDX SightDY HoldAim Dings WoundAge ImpactLost ImpactLocated'.split()
def extended(test):
    # The native input record includes no events after its last command.
    # Validate extra *observations* separately from the original controls.
    save=test.decks.copy()
    try:
        for w,limit in test.tail.items():
            actions,count=test.decks[w]
            test.decks[w]=actions,count+limit
        return baseflight(test)
    finally:test.decks=save
def quiet(w,i):
    fields=base(w,i)
    if GLASS and w!='LFT' and i>=0 and (w!='Core'or i<1005):
        fields+=standalone.monitor(VISOR,*HUDV)
        fields+=standalone.monitor(standalone.HERO,*HERO_UI[:13])
        if w=='Orbit':
            fields+=standalone.monitor(standalone.HERO,*HERO_UI[17:])
            if 410<=i<=2050:fields+=standalone.monitor(RELAY,*DOCK_UI)
        elif w in ('Road','Breach'):fields+=standalone.monitor(standalone.HERO,*HERO_UI[13:17])
    if w=='Core' and i>=0:fields+=standalone.monitor(standalone.HERO,*EXTRA)
    if GAME and w in ('Breach','Orbit'):
        fields+=standalone.monitor(standalone.HERO,*FIELD,'CutAge','CutID','InCut')
        if w=='Orbit'and i>=2100:
            fields+=standalone.monitor(CREW,*LINKED)
            fields+=standalone.monitor(standalone.HERO,'HandoffAge','PassedOuter','PassedAft','CaptureAge','InnerClear','OuterClear')
            fields+=standalone.monitor('CapsuleComponent','RelativeLocation')
    if GAME and w=='Road'and i<1720:fields+=standalone.monitor(standalone.HERO,'VoiceCode','VoiceAge','Odometer','HeardSafety')
    return fields
class Longer(desk.Run):
    def __init__(self,*args):
        if GUIDE:args=(*args[:2],GUIDE,*args[3:])
        super().__init__(*args)
        # No changes to user input. Include the quiet tail in preflight so all
        # observations and screenshots are validated before the game starts.
        extra=EXTRA_LENGTH
        self.tail={'Core':extra*self.hz}
        if GAME:
            self.tail['Breach']=9*self.hz
            extra+=9
            for w,times in dict(Breach=[136,240,300,304,325,386,398,424,451,460,550,583,620,677,720,738,840,900,1200,1264,1281,1301,1324,1336,1368,1406,1429,1464,1487],
                  Road=[557,622,651,688,715,753,803,839,888,950,1200,1410,1521],
                  LFT=[126,136,145,156,169,184,196,216,248,259,307,2407,2422,2430,2443,2453,2462],
                  Orbit=[117,188,551,725,914,1067,1321,1952,2180,2302,2325,2350,2368,2385,2567,2755,2898,2935,2962,3004,3031,3054,3063,3135,3210,3231,3288],
                  Descent=[49,76,88,101,113,121,131,152,223,481,961,977,993,1022]).items():
                for i in times:self.shots.setdefault(w,{}).setdefault(i,'Trace_'+w+'_'+str(i).zfill(4))
            for w,times in dict(Road=[1040,1351,1742,2092,2490,2866,3235,3468,3727,3889],
                   Breach=[940,962,991,1030,1135,1244,1259,1270,1289,1350,1376,1393,1414,1441],
                   LFT=[27,66,116,199,278,342,423,503,707,813,1071,1234,1561,2122,2226,2304,2346,2503,2583,2637],
                   Orbit=[26,100,144,199,265,337,375,403,425,460,508,545,557,576,596,622,646,690,707,765,831,893,951,993,1031,1091,1112,1212,1277,1341,1382,1411,1450,1477,1490,1510,1542,1583,1610,1624,1645,1671,1690,1712,1750,1775,1795,1824,1856,1878,1901,2017,2256,2314,2405,2523,2781,2866,2906,2994,3105,3177,3339],
                   Descent=[18,65,318,911,1049], Return=[21,112,183,314,513,668,719,743],
                   Core=[28,101,184,218,255,499,577,614,691,768,811,836,877,901]).items():
                for i in times:self.shots.setdefault(w,{}).setdefault(i,'Trace_'+w+'_'+str(i).zfill(4))
        self.limit+=extra
        self.s.seconds=self.limit
        if GLASS:
            for w,times in dict(Road=[3517,3519,3521,3523,3533,3556,3938,3939],
                   Breach=[258,261,268,348,368,458,505,760,890,1258,1261,1263,1265],
                   LFT=[124,127,129,130,131,212,224,226,272,276,320,331,497,499,552,2351,2353,2355,2494],
                   Orbit=[172,174,175,176,177,178,184,216,251,260,284,301,316,323,331,335,352,478,550,553,555,556,560,
                       580,606,660,670,700,705,713,716,723,736,756,788,919,928,935,948,1002,1026,1040,1058,1074,1236,
                       1334,1354,1376,1398,1432,1494,1517,1563,1592,1606,1630,1641,1665,1681,1700,1733,1761,1772,
                       1808,1861,1865,1882,2043,2315,2316,2317,2318,2321,2902,2905,2907,3020,3072,3086,3341,3342,3343],
                   Descent=[78,79,80,981,982,983,985,1046,1047],
                   Return=[738,740,741,742,744],Core=[220,221,222,223,902,903]).items():
                for i in times:self.shots.setdefault(w,{}).setdefault(i,'Trace_'+w+'_'+str(i).zfill(4))
        for j,t in enumerate(x for x in (1.4,5.5,15.8,19.6,22.8,24.12,26.12,29.72,34.5,37.1,40.75,42.3,45.8,50.75,52.1,55.1,60.4,74.,86.,94.,115.,145.,179.,192.,210.,227.,243.,269.,295.,330.,360.,385.,412.,455.,490.,520.,567.) if x<extra+5):
            self.shots['Core'][904+int(self.hz*t)]='A%02d_Afterlight'% (14+j)
        if args[0]=='B5Final':
            # Keep the recorded game inputs unchanged. Only sample chapter boundaries
            # and the specific B5 / cabin / return / credits beats for review.
            keep={'Road':[557,3161,3889],'Breach':[240,940,1350,1505],
                  'LFT':[27,124,207,259,291,351,424,531,594,664,748,859,1039,1263,1409,1583,1648,1750,1794,1822,1882,1972,2165,2310,2430,2503,2637,2672],
                  'Orbit':[26,100,375,1450,2030,2710,3200],
                  'Descent':[18,79,151,318,961,1049],'Return':[112,719],'Core':[28,499,877]}
            endings={k:v for k,v in self.shots['Core'].items() if 'Afterlight' in v and k>904+48*self.hz}
            self.shots={w:{k:f'Trace_{w}_{k:04d}' for k in ks}for w,ks in keep.items()}
            self.shots['Core'].update(endings)
def start(o):
    global GAME,EXTRA_LENGTH,GUIDE,GLASS
    GAME=o.flight
    GLASS=o.glasslog
    GUIDE=o.guide
    EXTRA_LENGTH=o.tail if o.width else 14
    import play_native
    if GLASS:
        instrumentation(o.rev)
        if (key(o.rev)/'ExpeditionForge_R4/UE/glass_kit.py').is_file() and 'list(INDEX).index(n)'in (key(o.rev)/'ExpeditionForge_R4/UE/glass_kit.py').read_text('utf8'):
            HUDV.extend('GlassChoice GlassPinned GlassTracking GlassTurn'.split())
        play_native.SAMPLE=re.compile(play_native.SAMPLE.pattern.replace(b'|CapsuleComponent|',b'|BP_PS_Visor_C|BP_PS_Relay_C|CapsuleComponent|'))
        standalone.FIELDS[VISOR]=frozenset(HUDV)
        standalone.FIELDS[RELAY]=frozenset(DOCK_UI)
        standalone.FIELDS[standalone.HERO]=standalone.FIELDS[standalone.HERO]|frozenset(HERO_UI)
    if GAME:
        play_native.SAMPLE=re.compile(play_native.SAMPLE.pattern.replace(b'|BP_PS_Pilot_C|',b'|BP_PS_Pilot_C|BP_PS_Rescue_C|'))
        standalone.FIELDS[CREW]=frozenset(LINKED)
    standalone.FIELDS[standalone.HERO]=standalone.FIELDS[standalone.HERO]|frozenset(EXTRA+FIELD+'HandoffAge PassedOuter PassedAft CaptureAge InnerClear OuterClear VoiceCode VoiceAge Odometer HeardSafety'.split())
    desk.quiet_rows=quiet
    desk.preflight=extended
    desk.Run=Longer
    o.route='tour'
    runner.run(o)
def opts():
    cli=argparse.ArgumentParser()
    cli.add_argument('tag')
    cli.add_argument('--rev',default=CAND)
    cli.add_argument('--spec')
    cli.add_argument('--guide')
    cli.add_argument('--width',type=int,default=2560)
    cli.add_argument('--pack')
    cli.add_argument('--live',action='store_true')
    cli.add_argument('--flight',action='store_true')
    cli.add_argument('--glasslog',action='store_true')
    cli.add_argument('--tail',type=int,default=610)
    return cli.parse_args()
if __name__=='__main__':start(opts())
