"""SH07A pose graph. Free movement uses R4's optical walk/jog and weightless in-place cycles.
All 07A contact clips are explicit evaluators; advancing or rewinding the buckle cannot outrun camera time."""
from dsl import *
from ps_clips import animpath
from b4_assets import ROOT07,MOTION,AB07
VARS07='Still Pace Walk Run Reverse Lateral Left BoardAlpha BoardT BeltAlpha BeltT LockAlpha LockT AirAlpha AirT BerthAlpha BerthT RiseAlpha RiseT DriftAlpha GlideT Glide ReverseGlide ReachUp ReachDown RollLeft RollRight Turn Nod'.split()
def animlogic():
    nodes=[]
    def write(s): 
        n='Pose'+str(len(nodes));nodes.append('(bind '+n+' '+s+')')
        return n
    def play(k,x):
        path=animpath(k) if k.startswith('Free')else MOTION+'/AN_SH07A_'+k
        assert AS.does_asset_exist(path),path
        return write(call('SequenceEvaluator',kw('Sequence',ref(path)),kw('ExplicitTime',me(x)),
                          kw('bShouldLoop',False),kw('bUseExplicitFrame',False),kw('bTeleportToExplicitTime',True),kw('ReinitializationBehavior','ExplicitTime')))
    def blend(a,b,p):return write(call('TwoWayBlend',kw('A',a),kw('B',b),kw('Alpha',me(p))))
    def walk(k):
        x=blend(play('Free'+k+'Front','Pace'),play('Free'+k+'Back','Pace'),'Reverse')
        y=blend(play('Free'+k+'Right','Pace'),play('Free'+k+'Left','Pace'),'Left')
        return blend(x,y,'Lateral')
    final=blend(play('FreeReady','Still'),blend(walk('Walk'),walk('Run'),'Run'),'Walk')
    for k,p in [('Board','Board'),('Harness','Belt'),('Lock','Lock'),('Flight','Air'),('Berth','Berth'),('Release','Rise')]:
        final=blend(final,play(k,p+'T'),p+'Alpha')
    free=play('FreeSuspend','GlideT')
    for k,p in [('Coast','Glide'),('Check','ReverseGlide'),('Ascend','ReachUp'),('Descend','ReachDown'),('ArcLeft','RollLeft'),('ArcRight','RollRight')]:
        free=blend(free,play('Free'+k,'GlideT'),p)
    final=blend(final,free,'DriftAlpha')
    final=write(call('LocalToComponentSpace',kw('LocalPose',final)))
    # Separate head look from both the load response and the arm IK. The visor follows the actual head socket.
    for k,amt in [('neck_01',.39),('head',.61)]:
        final=write(call('ModifyBone',kw('ComponentPose',final),kw('BoneToModify',struct(BoneName=q(k))),
            kw('RotationMode','BMM_Additive'),kw('RotationSpace','BCS_ComponentSpace'),
            kw('Rotation',rot(mul(me('Nod'),amt),mul(me('Turn'),amt),0.)),kw('Alpha',1.)))
    final=write(call('ComponentToLocalSpace',kw('ComponentPose',final)))
    nodes.append('(bind Root_0 '+call('Root',kw('Result',final))+')')
    return '(animgraph '+l('AnimGraph')+'\n '+'\n '.join(nodes)+')\n'
def buildgraph():
    params={n:('float',0.,'07A pose')for n in VARS07}
    bp=animation(AB07,params)
    source=animlogic()
    compiled=graph(bp,source,True)
    assert all(k in compiled for k in VARS07)
    assert compiled.count(l('SequenceEvaluator'))==22,compiled.count(l('SequenceEvaluator'))
    assert compiled.count(l('TwoWayBlend'))==21
    save(bp)
    return dict(path=AB07,players=22,inputs=VARS07)

