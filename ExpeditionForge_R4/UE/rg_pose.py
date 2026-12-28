"""A full-body on-foot layer for the blockade crew. The original authored
D17 close-up and pressure-suit performances are preserved at zero weights.
"""
from sector import *
from ps_clips import animpath
from ps_cutanim import DRIVE
ASSET=BASE+'/Motion/ABP_PS_FreightCrew'
EXTRA='GaitT GaitWeight GaitFast GaitBack GaitLeft GaitAcross FoldWeight CoverWeight'.split()

# Slots are level-bound. Spread neighbours across different weight shifts.
# All other worlds, including vacuum actors, retain their original tracks.
TAKES={'FoldLeft':('FDRecline',[1,4,7]),'FoldRight':('FDRight',[2,5,10]),'FoldForward':('FDBrace',[3,8])}
def drivers():
    return {**{x:me(x)for x in EXTRA},**{x:choose(ist(me('TacticalId'),ids),1.,0.)for x,(_,ids)in TAKES.items()}}

def source():
    clips={**read(B/'Data/Actions.json'),**read(B/'Data/Interception.json'),**read(B/'Data/Settles.json')}
    items=[]
    def add(name,src):
        items.append('(bind '+name+' '+src+')')
        return name
    def sample(seq,param):
        pt=mul(me(param),float(clips[seq]['seconds']))
        return add('q'+str(len(items))+seq,call('SequenceEvaluator',
            kw('Sequence',ref(animpath(seq))),kw('ExplicitTime',pt),
            kw('bShouldLoop',False),kw('bUseExplicitFrame',False),
            kw('bTeleportToExplicitTime',True),kw('ReinitializationBehavior','ExplicitTime')))
    def mix2(name,a,b,w):
        return add(name,call('TwoWayBlend',kw('A',a),kw('B',b),kw('Alpha',me(w))))
    def upper(name,a,b,w):
        branch='[(struct :`BranchFilters` [(struct :`BoneName` "spine_01" :`BlendDepth` 2)])]'
        return add(name,call('LayeredBoneBlend',kw('BasePose',a),kw('BlendPoses_0',b),
            kw('LayerSetup',branch),kw('BlendWeights_0',me(w)),kw('bMeshSpaceRotationBlend',False)))
    def directional(code):
        longitudinal=mix2(code+'FB',sample(code+'Front','GaitT'),sample(code+'Back','GaitT'),'GaitBack')
        lateral=mix2(code+'LR',sample(code+'Right','GaitT'),sample(code+'Left','GaitT'),'GaitLeft')
        return mix2(code+'Cardinal',longitudinal,lateral,'GaitAcross')
    opening=mix2('OpeningPass',sample('D17PaceR','MoveT'),sample('D17PaceL','MoveT'),'MoveLeft')
    rest=mix2('Breathing',sample('D17Watch','WatchPhase'),opening,'MoveMix')
    low=mix2('WaitingLow',rest,sample('Fold','WatchPhase'),'FoldWeight')
    low=upper('LowReady',low,sample('D17Watch','WatchPhase'),'CoverWeight')
    lower=mix2('ChangingSpeed',directional('Walk'),directional('Run'),'GaitFast')
    travel=upper('Handling',lower,sample('SoloTravel','GaitT'),'GaitWeight')
    base=mix2('WeightShift',low,travel,'GaitWeight')
    drift=mix2('Floating',sample('ArcRight','FloatT'),sample('ArcLeft','FloatT'),'DriftSide')
    space=mix2('SuitTravel',base,drift,'FloatMix')
    coasting=upper('CoastArms',space,sample('SoloReady','WatchPhase'),'FloatMix')
    onset=upper('Focus',coasting,sample('D17Signal','SignalT'),'SignalMix')
    recoil=upper('Pulse',onset,sample('D17Release','LetGoT'),'LetGoMix')
    light=mix2('ReactToSide',sample('D17CheckR','StaggerT'),sample('D17CheckL','StaggerT'),'LeftSide')
    react=mix2('Contact',light,sample('D17Overload','OverloadT'),'IsHeavy')
    caught=upper('Interrupt',recoil,react,'StaggerMix')
    support=sample('D17Fall','FallT')
    for key,(clip,_)in TAKES.items():
        support=mix2('Settle'+key,support,sample(clip,'FallT'),key)
    land=mix2('LosePower',support,sample('D17Float','CoastT'),'FloatMix')
    final=mix2('Lower',caught,land,'DefeatMix')
    add('Root_0',call('Root',kw('Result',final)))
    return '(animgraph `AnimGraph`\n  '+'\n  '.join(items)+')\n'

def run():
    values={k:('float',0.,'D17   /   Freight')for k in DRIVE+EXTRA+list(TAKES)}
    bp=animation(ASSET,values)
    result=graph(bp,source(),True)
    assert all(k in result for k in values)
    assert result.count('`SequenceEvaluator`')==24+len(TAKES),result[-310:]
    save(bp)
    return dict(asset=ASSET,clips=24+len(TAKES),weights=len(values))

