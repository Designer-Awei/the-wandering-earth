"""Shared SH animation blueprint. Independent leg and torso layers are driven by actual movement."""
from dsl import *
from ps_clips import animpath
KEYS='Breath StrideForward StrideSide TravelAlpha RunAlpha LowAlpha ReverseAlpha LeftAlpha LateralAlpha DiagonalAlpha CarryLayer Compact SwingPhase ArmTravel SprintArm Zoom Air LiftPhase Landing LandPhase PitchUp PitchDown Pulse KickPhase Exchange ExtractPhase Switch EquipPhase FreeHands ParkLayer ParkPhase ParkAssist'.split()
OUTER='Outside StasisPhase GlideSuit BoostSuit ArrestSuit BankSuitL BankSuitR UpSuit DownSuit BodyPitch BodyYaw BodyRoll ClearL ClearR TurnCycle TurnLeftMix TurnAlpha AnchorLX AnchorLY AnchorLZ AnchorRX AnchorRY AnchorRZ'.split()
KEYS.extend(OUTER)
PARAMS={n:('float',0.,'Pose Drivers')for n in KEYS}
def logic(fp=False):
    clips=read(B/'Data/Actions.json')
    nodes=[];counter=0
    def write(name,s):
        nodes.append('(bind '+name+' '+s+')')
        return name
    def play(k,v=None):
        name='Seq'+str(len(nodes))+'_'+k
        t=0. if v is None else mul(me(v),clips[k[4:] if k.startswith('Free') else k]['seconds'])
        return write(name,call('SequenceEvaluator',kw('Sequence',ref(animpath(k))),kw('ExplicitTime',t),kw('bShouldLoop',False),kw('bUseExplicitFrame',False),kw('bTeleportToExplicitTime',True),kw('ReinitializationBehavior','ExplicitTime')))
    def blend(name,a,b,param):
        return write(name,call('TwoWayBlend',kw('A',a),kw('B',b),kw('Alpha',me(param))))
    def pace(k):
        forward=blend(k+'Forward',play(k+'Front','StrideForward'),play(k+'Back','StrideForward'),'ReverseAlpha')
        side=blend(k+'Side',play(k+'Right','StrideSide'),play(k+'Left','StrideSide'),'LeftAlpha')
        straight=blend(k+'Cardinal',forward,side,'LateralAlpha')
        left=blend(k+'AngleLeft',play(k+'FrontL','StrideForward'),play(k+'BackL','StrideForward'),'ReverseAlpha')
        right=blend(k+'AngleRight',play(k+'FrontR','StrideForward'),play(k+'BackR','StrideForward'),'ReverseAlpha')
        return blend(k+'Dir',straight,blend(k+'Angled',right,left,'LeftAlpha'),'DiagonalAlpha')
    def movement(prefix=''):
        # A second branch uses the exact same sample times and alpha values. These poses
        # retain the original gait and foot-IK targets, with both arms free to swing.
        def action(k,driver):return play(prefix+k,driver)
        def layer(k,a,b,driver):return blend(prefix+k,a,b,driver)
        still=layer('Stationary',action('Ready','Breath'),action('Fold','Breath'),'LowAlpha')
        swivel=layer('TurnSense',action('SwivelRight','TurnCycle'),action('SwivelLeft','TurnCycle'),'TurnLeftMix')
        still=layer('StationaryTurn',still,swivel,'TurnAlpha')
        upright=layer('Upright',pace(prefix+'Walk'),pace(prefix+'Run'),'RunAlpha')
        moving=layer('Step',upright,pace(prefix+'Low'),'LowAlpha')
        body=layer('Walking',still,moving,'TravelAlpha')
        body=layer('Flight',body,action('Lift','LiftPhase'),'Air')
        body=layer('Impact',body,action('Land','LandPhase'),'Landing')
        def suit(k):return action(k,'StasisPhase')
        float0=layer('FreeDrift',suit('Suspend'),suit('Coast'),'GlideSuit')
        float0=layer('Jet',float0,suit('Push'),'BoostSuit')
        for clip,key in [('ArcLeft','BankSuitL'),('ArcRight','BankSuitR'),('Ascend','UpSuit'),('Descend','DownSuit'),('Check','ArrestSuit')]:
            float0=layer('Outboard'+clip,float0,suit(clip),key)
        return layer('Vacuum',body,float0,'Outside')
    if not fp:body=movement()
    hand=blend('MovingHands',play('Ready','Breath'),play('Travel','SwingPhase'),'ArmTravel')
    hand=blend('FastHands',hand,play('Sprint','SwingPhase'),'SprintArm')
    hand=blend('LiftHands',hand,play('AirArms','LiftPhase'),'Air')
    hand=blend('FallHands',hand,play('Compress','LandPhase'),'Landing')
    hand=blend('FocusHands',hand,play('Focus','Breath'),'Zoom')
    recoil=blend('Feedback',play('Pulse','KickPhase'),play('AimedPulse','KickPhase'),'Zoom')
    hand=blend('PulseHands',hand,recoil,'Pulse')
    if not fp:hand=blend('LookUp',hand,play('TrackUp'),'PitchUp')
    if not fp:hand=blend('LookDown',hand,play('TrackDown'),'PitchDown')
    hand=blend('Cell',hand,play('Exchange','ExtractPhase'),'Exchange')
    hand=blend('Equip',hand,play('Switch','EquipPhase'),'Switch')
    layer='[(struct :`BranchFilters` [(struct :`BoneName` "spine_03" :`BlendDepth` 1)])]'
    final=hand if fp else write('BodyAndArms',call('LayeredBoneBlend',kw('BasePose',body),kw('BlendPoses_0',hand),kw('LayerSetup',layer),kw('BlendWeights_0',me('CarryLayer')),kw('bMeshSpaceRotationBlend',False)))
    # The compact variant has independent wrist and left-arm motion. On the full body it
    # inherits the torso counter-swing from the current locomotion or impact animation.
    solo=blend('MovingOne',play('SoloReady','Breath'),play('SoloTravel','SwingPhase'),'ArmTravel')
    solo=blend('FastOne',solo,play('SoloSprint','SwingPhase'),'SprintArm')
    solo=blend('LiftOne',solo,play('SoloAirArms','LiftPhase'),'Air')
    solo=blend('FallOne',solo,play('SoloCompress','LandPhase'),'Landing')
    solo=blend('FocusOne',solo,play('ShortFocus','Breath'),'Zoom')
    bump=blend('FeedbackOne',play('SoloPulse','KickPhase'),play('ShortBurst','KickPhase'),'Zoom')
    solo=blend('PulseOne',solo,bump,'Pulse')
    if not fp:solo=blend('LookUpOne',solo,play('SoloTrackUp'),'PitchUp')
    if not fp:solo=blend('LookDownOne',solo,play('SoloTrackDown'),'PitchDown')
    solo=blend('ChargeOne',solo,play('SoloExchange','ExtractPhase'),'Exchange')
    solo=blend('EquipOne',solo,play('SoloSwitch','EquipPhase'),'Switch')
    arms='[(struct :`BranchFilters` [(struct :`BoneName` "clavicle_l" :`BlendDepth` 1) (struct :`BoneName` "clavicle_r" :`BlendDepth` 1)])]'
    final=blend('Solo',final,solo,'Compact') if fp else write('CompactArms',call('LayeredBoneBlend',kw('BasePose',final),kw('BlendPoses_0',solo),kw('LayerSetup',arms),kw('BlendWeights_0',me('Compact')),kw('bMeshSpaceRotationBlend',False)))
    # Holstering is reversible. It has a dedicated clock and cannot overwrite the
    # active Switch, Exchange, or Compact curves retained by the equipped branch.
    parking=blend('ParkGrip',play('Switch','ParkPhase'),play('SoloSwitch','ParkPhase'),'Compact')
    # Only the primary device uses the supporting arm. The compact's left hand
    # stays at the suit seam while the right side lowers, avoiding a spurious reach.
    for h,pose,key in [('r',parking,'ParkLayer'),('l',play('Switch','ParkPhase'),'ParkAssist')]:
        mask=layer.replace('spine_03','clavicle_'+h)
        final=write('ParkArm_'+h,call('LayeredBoneBlend',kw('BasePose',final),kw('BlendPoses_0',pose),kw('LayerSetup',mask),kw('BlendWeights_0',me(key)),kw('bMeshSpaceRotationBlend',False)))
    relaxed=play('FreeReady','Breath') if fp else movement('Free')
    final=blend('Release',final,relaxed,'FreeHands')
    if not fp:
        # IK locators are animated relative to the motion root and survive cross-fades without the knee arc.
        final=write('ToComponent',call('LocalToComponentSpace',kw('LocalPose',final)))
        final=write('Momentum',call('ModifyBone',kw('ComponentPose',final),
            kw('BoneToModify',struct(BoneName=q('spine_01'))),
            kw('RotationMode','BMM_Additive'),kw('RotationSpace','BCS_ComponentSpace'),
            kw('Rotation',rot(me('BodyPitch'),me('BodyYaw'),me('BodyRoll'))),kw('Alpha',1.)))
        # Component-space shoulder clearance applies after suit lean and before boot IK.
        # Use the same rotation on the right arm helper chain to keep its socket aligned.
        for joint,key in [('upperarm_l','ClearL'),('upperarm_r','ClearR'),('upperarm_ik_r','ClearR')]:
            final=write('Cloth_'+joint,call('ModifyBone',kw('ComponentPose',final),
                kw('BoneToModify',struct(BoneName=q(joint))),
                kw('RotationMode','BMM_Additive'),kw('RotationSpace','BCS_ComponentSpace'),
                kw('Rotation',rot(0.,0.,me(key))),kw('Alpha',me('FreeHands'))))
        def target(bone):return struct(bUseSocket=False,BoneReference=struct(BoneName=q(bone)))
        for h in ['l','r']:
            final=write('Ground_'+h,call('TwoBoneIK',kw('ComponentPose',final),
                kw('IKBone',struct(BoneName=q('foot_'+h))),kw('EffectorLocationSpace','BCS_BoneSpace'),
                kw('EffectorLocation',vector(*(me('Anchor'+h.upper()+d)for d in 'XYZ'))),
                kw('EffectorTarget',target('foot_ik_'+h)),kw('JointTargetLocationSpace','BCS_BoneSpace'),
                kw('JointTarget',target('calf_'+h)),kw('bTakeRotationFromEffectorSpace',False),
                kw('bMaintainEffectorRelRot',False),kw('bAllowStretching',False)))
        final=write('ToLocal',call('ComponentToLocalSpace',kw('ComponentPose',final)))
    write('Root_0',call('Root',kw('Result',final)))
    return '(animgraph `AnimGraph`\n  '+'\n  '.join(nodes)+')\n'
def run():
    if ARG=='gloves':
        params={k:v for k,v in PARAMS.items() if k not in OUTER and k not in 'StrideForward StrideSide TravelAlpha RunAlpha LowAlpha ReverseAlpha LeftAlpha LateralAlpha DiagonalAlpha CarryLayer PitchUp PitchDown'.split()}
        bp=animation(GLOVE,params)
        out=graph(bp,logic(True),True)
        assert all(k in out for k in params)
        save(bp)
        return dict(path=GLOVE,clips=out.count('`SequenceEvaluator`'),blends=out.count('`TwoWayBlend`'),variables=list(params))
    if ARG!='read':
        bp=animation(ABP,PARAMS)
        source=logic()
        out=graph(bp,source,True)
        save(bp)
    else:
        bp=load(ABP,u.AnimBlueprint)
        out=tool(True,'Read',bp.get_path_name(),'',True).dsl
    assert out.count('`SequenceEvaluator`')==103 and 'spine_01'in out and 'clavicle_l' in out
    assert all(k in out for k in KEYS)
    return dict(path=ABP,clips=out.count('`SequenceEvaluator`'),blends=out.count('`TwoWayBlend`'),variables=KEYS)
