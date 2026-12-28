from dsl import *
def run():
    r={};p=BASE+'/_Probe/'
    def test(name,func):
        try:
            v=func();r[name]=v or 'ok';log('Pass '+name)
        except Exception as ex:r[name]=traceback.format_exc();log('No '+name+' '+str(ex)[:250])
        dump(B/'Data/Prove.json',r)
    a=animation(p+'ABP_T',{'TestFloat':('float',0.)})
    layer='(animgraph `AnimGraph` (bind Lower (`SequenceEvaluator` :`Sequence` '+ref(IDLE)+' :`ExplicitTime` (`self.TestFloat`))) (bind Upper (`SequenceEvaluator` :`Sequence` '+ref(IDLE)+')) (bind Joined (`LayeredBoneBlend` :`BasePose` Lower :`BlendPoses_0` Upper :`LayerSetup` [(struct :`BranchFilters` [(struct :`BoneName` "spine_01" :`BlendDepth` 1)])] :`BlendWeights` [1.0])) (bind Root_0 (`Root` :`Result` Joined)))'
    test('layer',lambda:graph(a,layer,True))
    b=setupbp(p+'BP_Pilot',u.Character,{'MoveAlpha':('float',0.),'Flag':('bool',False)},['Poll','TestTrace','Sync'])
    def comp():
        sub(b,'Boom',u.SpringArmComponent)
        sub(b,'Sight',u.CameraComponent,'Boom')
        sub(b,'Sleeves',u.SkeletalMeshComponent,'Sight')
        capsule=cdo(b).capsule_component
        capsule.set_capsule_size(38.,92.)
        c=cdo(b).character_movement
        props(c,nav_agent_props=props(get(c,'nav_agent_props'),can_crouch=True),crouched_half_height=62.)
        return propertyset(c,'nav_agent_props crouched_half_height')
    test('components',comp)
    t=fn('Poll',bind('(dx dy)',call('PlayerController.GetInputMouseDelta',pc())),put('MoveAlpha',plus('dx','dy')),put('Flag',pressed('W')),user('AddMovementInput',user('GetActorForwardVector'),choose(me('Flag'),1.,0.),False),seton('CharacterMovementComponent',me('CharacterMovement'),'MaxWalkSpeed',317.))
    test('poll',lambda:graph(b,t,False,False))
    t=fn('Sync',bind('inst',cast(p+'ABP_T',call('SkeletalMeshComponent.GetAnimInstance',me('Mesh')))),seton(p+'ABP_T','inst','TestFloat',me('MoveAlpha')))
    test('sync',lambda:graph(b,t,False,False))
    t=fn('TestTrace',bind('(hit good)',sysop('LineTraceSingle',user('K2_GetActorLocation'),tuple3(400,50,120),q('TraceTypeQuery1'),False,'_',q('None'),True)),bind('(valid initial t dist loc impact norm inorm phys actor)',g('BreakHitResult','hit')),iff('good',[put('MoveAlpha','dist'),put('Flag',call('Actor.ActorHasTag','actor',q('Polar')))]))
    test('trace',lambda:graph(b,t,False,False))
    t='\n'.join([ev('self.ReceiveTick',put('MoveAlpha','DeltaSeconds')),ev('self.ReceiveBeginPlay',user('Poll')),onkey('SpaceBar',[user('Jump')],[user('StopJumping')]),onkey('LeftControl',[user('Crouch','false')],[user('UnCrouch','false')])])
    test('key',lambda:graph(b,t,False,False))
    h=setupbp(p+'BP_UI',u.HUD,{'Point':('float',0.)})
    t=ev('self.ReceiveDrawHUD',bind('pawn',cast(p+'BP_Pilot',user('GetOwningPawn'))),put('Point',call(p+'BP_Pilot.MoveAlpha','pawn')),user('DrawRect',color(1.,0.,0.),me('Point'),0.,'SizeX','SizeY'))
    test('hud',lambda:graph(h,t,False,False))
    return list(r)
