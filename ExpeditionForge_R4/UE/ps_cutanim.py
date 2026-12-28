"""An independent view of the shared skeleton. All transitions evaluate at the actor's game-time clocks."""
from dsl import *
from ps_clips import animpath
D17=BASE+'/Motion/ABP_D17'
D17_MESH=BASE+'/Character/SK_PS_Interdictor'
DRIVE='WatchPhase MoveT MoveMix MoveLeft FloatMix FloatT DriftSide SignalT SignalMix LetGoT LetGoMix StaggerT OverloadT LeftSide IsHeavy StaggerMix FallT CoastT DefeatMix'.split()
def source():
    clips={**read(B/'Data/Actions.json'),**read(B/'Data/Interception.json')}
    rows=[]
    def write(name,code):
        rows.append('(bind '+name+' '+code+')')
        return name
    def sample(k,v):
        t=mul(me(v),clips[k]['seconds'])
        return write('s'+k,call('SequenceEvaluator',kw('Sequence',ref(animpath(k))),kw('ExplicitTime',t),kw('bShouldLoop',False),kw('bUseExplicitFrame',False),kw('bTeleportToExplicitTime',True),kw('ReinitializationBehavior','ExplicitTime')))
    def pair(name,a,b,w):
        return write(name,call('TwoWayBlend',kw('A',a),kw('B',b),kw('Alpha',me(w))))
    def layer(name,base,new,driver,bone):
        f='[(struct :`BranchFilters` [(struct :`BoneName` "'+bone+'" :`BlendDepth` 2)])]'
        return write(name,call('LayeredBoneBlend',kw('BasePose',base),kw('BlendPoses_0',new),kw('LayerSetup',f),kw('BlendWeights_0',me(driver)),kw('bMeshSpaceRotationBlend',False)))
    move=pair('Move',sample('D17PaceR','MoveT'),sample('D17PaceL','MoveT'),'MoveLeft')
    rest=pair('Surface',sample('D17Watch','WatchPhase'),move,'MoveMix')
    float0=pair('Glide',sample('ArcRight','FloatT'),sample('ArcLeft','FloatT'),'DriftSide')
    body=pair('DriftBase',rest,float0,'FloatMix')
    # Keep the float layer on the legs while the face, elbows and shoulders perform the cue.
    upper=layer('Coasting',body,sample('SoloReady','WatchPhase'),'FloatMix','spine_01')
    cue=layer('Telegraph',upper,sample('D17Signal','SignalT'),'SignalMix','spine_01')
    relax=layer('Recover',cue,sample('D17Release','LetGoT'),'LetGoMix','spine_01')
    react=pair('Direction',sample('D17CheckR','StaggerT'),sample('D17CheckL','StaggerT'),'LeftSide')
    impact=pair('Response',react,sample('D17Overload','OverloadT'),'IsHeavy')
    live=layer('Contact',relax,impact,'StaggerMix','spine_01')
    land=pair('NoPower',sample('D17Fall','FallT'),sample('D17Float','CoastT'),'FloatMix')
    last=pair('Defeated',live,land,'DefeatMix')
    write('Root_0',call('Root',kw('Result',last)))
    return '(animgraph `AnimGraph`\n  '+'\n  '.join(rows)+')\n'
def run():
    bp=animation(D17,{k:('float',0.,'D17   /   Performance')for k in DRIVE})
    out=graph(bp,source(),True)
    assert all(k in out for k in DRIVE) and out.count('`SequenceEvaluator`')==13,out[-300:]
    save(bp)
    return dict(path=D17,clips=13,layers=out.count('`LayeredBoneBlend`'),drivers=DRIVE)
