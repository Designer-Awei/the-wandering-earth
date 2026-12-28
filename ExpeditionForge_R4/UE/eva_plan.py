"""Play-space coordinates (cm) and integration points for the exterior detachments.
This module has no Unreal imports at module load. The CPU route checks use it too.
The detachments never contribute to RaidWave, Losses, the arrays, or the rescue.
"""
from typing import NamedTuple

SQUAD='/Game/Polar/Logic/BP_PS_EVASquad'
RED_MESH='/Game/Polar/Character/EVA/SK_PS_CordRed'
BLUE_MESH='/Game/Polar/Character/EVA/SK_PS_CordBlue'
ROSTER=tuple('Eva'+role+str(i) for role in ('Red','Blue') for i in range(1,9))
SCORES='EvaRedDown EvaBlueDown EvaMarks EvaPilotKills EvaSalvos EvaCrossHits EvaPilotHits'
def relay(P):
    from sector import vars0,INT,REAL,BL,u
    tag='R4   EVA perimeter'
    vars0(P,SCORES,tag,INT,0)
    P['EvaLockTime']=(REAL,-30.,tag)
    P['EvaVoiceClock']=(REAL,-30.,tag)
    for key in ROSTER:P[key]=(BL.get_object_reference_type(u.Actor),None,tag)
    return P
def target(part):
    from sector import call,q
    return call('Actor.ActorHasTag',part,q('PS_EVAFoe'))
def hit(part,point,amount):
    from sector import bind,cast,seton,g,pc,put,iff,me,eq,call,play,m
    def f(key):return call(SQUAD+'.'+key,'evaContact')
    idx=m('Percent_IntInt',me('Combo'),3)
    def note(n):return play('D17Contact'+str(n)+'Vac',.543,1.018)
    return [
        bind('evaContact',cast(SQUAD,part)),seton(SQUAD,'evaContact','LastContact',point),
        g('ApplyDamage',part,amount,pc(),g('GetPlayerCharacter',0),'_'),
        put('MarkTier',1),put('CutInterrupted',f('PreviousCue')),
        iff(me('CutInterrupted'),put('CutAgeFx',0.)),
        iff(f('Dormant'),[put('DropAge',0.),put('MarkTier',3)],
            iff(f('ArcBreak'),[put('TearAge',0.),put('MarkTier',2)],
                iff(eq(idx,0),note(0),iff(eq(idx,1),note(1),note(2)))))]
class Lane(NamedTuple):
    # Staging, first check, sustained orbit and relief/second orbit. All are
    # centres of mass, not feet. Opposite teams always have different lanes.
    home:tuple
    breach:tuple
    patrol:tuple
    flank:tuple
    deploy:float
    offset:float
    period:float
    hp:float
    bank:float
    rival:int

# Bay A opens at 8420,-1080,900. Bay B opens at 9920,2140,1550.
# Separate release lanes clear the escort. Four are already off-station.
RED=(
 Lane((8460,-1280,966),(7140,-1440,952),(4950,-1660,793),(5940,-1620,1592),3.07,.13,3.89,3.69,-13.,1),
 Lane((8630,-990,817),(7330,-1160,815),(5640,-986,367),(6910,-2110,503),3.30,.95,3.57,3.39,19.,2),
 Lane((8550,-875,1100),(6880,-345,1403),(5130,449,1412),(5440,-982,-154),3.57,2.25,3.79,3.79,-19.,3),
 Lane((8490,-1128,1257),(6680,-563,1630),(6470,-511,1947),(7570,567,2200),3.93,3.44,3.73,3.44,11.,4),
 Lane((10492,3065,1334),(7890,1817,1284),(6427,2026,772),(4870,1420,951),.60,4.94,3.87,3.96,-14.,5),
 Lane((10831,3697,1747),(8070,2159,1470),(6790,1739,1930),(5917,2029,1667),.21,.48,3.62,3.49,23.,6),
 Lane((10246,1437,214),(8620,853,-200),(6930,539,-949),(4910,615,358),1.18,3.07,4.02,3.55,17.,7),
 Lane((10314,1738,565),(8418,1017,154),(5770,1339,-286),(6419,921,-631),1.66,5.72,3.84,3.15,-21.,8))
# Do not fly through the airlock corridor, turret deck or moored skiff.
BLUE=(
 Lane((2830,-1247,1191),(3410,-1780,753),(4190,-1786,1137),(3920,-1940,174),.19,3.21,3.42,4.68,-8.,1),
 Lane((3560,-2089,370),(3840,-1280,-156),(4230,-1010,-457),(3730,-695,379),.22,4.73,3.78,4.19,-20.,2),
 Lane((3960,-316,1837),(4300,-1021,1788),(4360,-750,1581),(3976,-334,2080),1.20,1.32,3.58,4.32,-27.,3),
 Lane((3482,-1742,1868),(4090,-1944,1897),(4590,-2065,2270),(4561,-893,1979),.76,2.15,3.31,4.93,12.,4),
 Lane((3570,1733,801),(4140,1833,1210),(3920,1775,964),(4050,2584,870),.81,5.74,3.57,4.37,23.,5),
 Lane((2990,2511,1701),(3460,2190,1573),(4510,2270,1841),(4236,1545,1666),.45,.24,3.47,4.62,13.,6),
 Lane((4035,640,-718),(4230,330,-493),(4530,630,-696),(4133,915,-505),.15,1.65,3.67,4.33,-17.,7),
 Lane((3615,1360,-43),(3840,1650,108),(4230,1191,227),(4067,1583,-133),1.28,2.65,3.79,4.36,21.,8))

