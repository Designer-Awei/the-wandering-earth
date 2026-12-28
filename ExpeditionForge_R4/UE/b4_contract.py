"""R4 itinerary. Only identifiers, scalar selections and a local vector cross maps.
The approach, physical ride and berth form a two-step commit. Visit=3 lasts
until the new station map owns an initialized, locally controlled pilot.
"""
from sector import *
BOX=GAME+'/BP_PS_Session'
RACK='/Game/TWE/B5'
TRAVELLER='/Game/TWE/Gameplay/LFT/BP_LFT_Traveller'
PANEL='/Game/TWE/Gameplay/LFT/BP_LFT_CabinHUD'
ASCENT=RACK+'/Maps/Levels/L_LFT'
ARRIVAL=BASE+'/Maps/L_Orbit'
DASH=me('DisplayConfig')
CAP=me('Journal')
TEAM='B4   Expedition'
def gl(k,box=DASH):return call(BOX+'.'+k,box)
def putg(k,v,box=DASH):return seton(BOX,box,k,v)
def mark(k,book=CAP):return call(BOOK+'.'+k,book)
def stamp0(k,v,book=CAP):return seton(BOOK,book,k,v)
def selected(p):
    vars0(p,'OperatorID SuitRecord GearPrimary GearSecondary',TEAM,INT,0)
    vars0(p,'GearSidearm GearLeft',TEAM,FLAG,False)
    vars0(p,'PilotGain',TEAM)
def journal(p):
    selected(p)
    vars0(p,'LiftPass LiftReceipts',TEAM,INT,0)
    vars0(p,'ElevatorSeconds',TEAM)
    # v4 is additive. An absent flag on a legacy itinerary means keep its default health.
    vars0(p,'TransferVitals',TEAM,FLAG,False)
    vars0(p,'TransferLife TransferEnergy',TEAM)
    vars0(p,'TransferSource TransferDestination',TEAM,INT,0)
def record():
    # Keep the inventory left by the player even when the character is
    # temporarily unarmed. The cabin never owns a second live shooting rig.
    m0=me('Chapter')
    return [
        iff(ist(m0,[1,2,4,5,6,7]),[
            stamp0('OperatorID',47),stamp0('SuitRecord',1),
            stamp0('GearPrimary',me('LuxCharge')),stamp0('GearSecondary',me('IonCharge')),
            stamp0('GearSidearm',me('IsIon')),stamp0('GearLeft',me('ShoulderFlip')),stamp0('PilotGain',me('LookScale'))]),
        iff(eq(m0,1),[stamp0('TransferVitals',False),stamp0('TransferSource',0),stamp0('TransferDestination',0)]),
        iff(both(eq(m0,2),eq(me('Passage'),3),either(me('ClearedFront'),me('SideRoute'))),[
            stamp0('TransferLife',me('Life')),stamp0('TransferEnergy',me('Energy')),
            stamp0('TransferSource',2),stamp0('TransferDestination',4),stamp0('TransferVitals',True)]),
        iff(ist(m0,[1,2]),[
            stamp0('LiftPass',m('SelectInt',1,0,eq(m0,2))),stamp0('LiftReceipts',0),stamp0('ElevatorSeconds',0.)]),
        iff(both(eq(m0,4),me('B4Received')),[
            stamp0('LiftPass',2),stamp0('LiftReceipts',1),stamp0('ElevatorSeconds',me('ClockAtLift'))])]
def pilotfields(p):
    vars0(p,'EntryWarning',TEAM)
    vars0(p,'JumpIssued B4Pending B4Received ArrivalNeedsSave RestoreGear',TEAM,FLAG,False)
    vars0(p,'ClockAtLift ArrivalRetry',TEAM)
    vars0(p,'OperatorID SuitRecord B4LoadNumber',TEAM,INT,0)
def validbook(j=CAP):
    return both(eq(mark('Version',j),4),eq(mark('Visit',j),3),either(mark('Pulled',j),mark('OffMain',j)),
        le(mark('LiftPass',j),1),eq(mark('LiftReceipts',j),0),
        either(inv(mark('TransferVitals',j)),both(eq(mark('TransferSource',j),2),eq(mark('TransferDestination',j),4),gt(mark('TransferLife',j),0.))),
        ist(mark('OperatorID',j),[0,47]),ist(mark('SuitRecord',j),[0,1]))
def pullgear():
    return [
        put('B4Received',both(eq(mark('LiftPass'),2),eq(mark('LiftReceipts'),1))),
        put('ClockAtLift',mark('ElevatorSeconds')),
        iff(both(eq(me('Chapter'),4),mark('TransferVitals'),eq(mark('TransferDestination'),4),
                 eq(mark('TransferSource'),2),gt(mark('TransferLife'),0.)),[
            put('Life',clamp(mark('TransferLife'),.001,100.)),put('Energy',clamp(mark('TransferEnergy'),0.,100.))]),
        iff(both(eq(mark('OperatorID'),47),eq(mark('SuitRecord'),1)),[
            put('OperatorID',mark('OperatorID')),put('SuitRecord',mark('SuitRecord')),
            put('LookScale',clamp(mark('PilotGain'),.0175,.485)),
            put('ShoulderFlip',mark('GearLeft')),put('IsIon',mark('GearSidearm')),
            put('LuxCharge',m('Clamp',mark('GearPrimary'),0,me('MaxLux'))),
            put('IonCharge',m('Clamp',mark('GearSecondary'),0,me('MaxIon'))),
            put('RestoreGear',True)])]
def prep():
    # Only BP_PS_Pilot in the actual ORB world can acknowledge a handoff.
    return [put('OperatorID',47),put('SuitRecord',1),
        iff(isvalid(DASH),[
            put('B4Pending',both(eq(me('Chapter'),4),me('InStory'),me('InSpace'),
                gl('LiftHandoff'),inv(gl('LiftTravelFailed')),eq(gl('LiftStage'),7),gl('LiftAuthorized'),
                user('IsLocallyControlled'),ne(gl('LiftAcknowledged'),gl('LiftSerial')),
                m('EqualEqual_ObjectObject',g('GetPlayerPawn',0),call('ActorComponent.GetOwner',me('CharacterMovement'))))),
            iff(inv(eq(me('Chapter'),4)),[putg('LiftHandoff',False),putg('LiftAuthorized',False)])])]
def accept():
    return [iff(me('RestoreGear'),user('Install')),
        iff(both(me('B4Pending'),me('AtReturnTrip'),isvalid(DASH)),[
            put('B4LoadNumber',gl('LiftSerial')),put('ClockAtLift',gl('LiftElapsed')),
            put('TotalJourney',plus(me('TotalJourney'),me('ClockAtLift'))),
            put('BodyFrame',rot(gl('LiftPitch'),gl('LiftHeading'))),put('Inertia',unit(gl('LiftMomentum'),152.)),
            put('LookHeading',gl('LiftHeading')),put('LookAngle',gl('LiftPitch')),
            user('K2_SetActorRotation',me('BodyFrame'),False),
            call('Controller.SetControlRotation',user('GetController'),me('BodyFrame')),
            put('B4Received',True),put('B4Pending',False),put('ArrivalNeedsSave',True),put('ArrivalRetry',0.),
            putg('LiftHandoff',False),putg('LiftAuthorized',False),putg('LiftAcknowledged',me('B4LoadNumber')),
            putg('LiftMomentum',vector()),putg('LiftAcknowledgements',plus(gl('LiftAcknowledgements'),1)),
            putg('LiftStage',-1),putg('LiftActive',False),user('ConfirmOrbit')])]
def confirm():
    return fn('ConfirmOrbit',
        iff(both(me('ArrivalNeedsSave'),me('B4Received'),eq(me('Chapter'),4),inv(me('JumpQueued'))),[
            put('ArrivalRetry',minus(me('ArrivalRetry'),me('StepSeconds'))),
            iff(le(me('ArrivalRetry'),0.),[
                put('ArrivalRetry',2.001),user('RecordItinerary'),
                iff(me('LogOK'),[put('ArrivalNeedsSave',False),put('SavedVisit',4),put('HasSave',True)])])]))
def resultpath(short):
    # Use the registry rather than a blocking second world load. Map names
    # are constants and also explicitly listed in DefaultGame/MapsToCook.
    return call('AssetRegistry.K2_GetAssetByObjectPath',call('AssetRegistryHelpers.GetAssetRegistry'),sysop('MakeSoftObjectPath',ref(short)),True,False)
def checkmap(short,name):
    return [bind('mapref'+name,resultpath(short)),bind('mapok'+name,call('AssetRegistryHelpers.IsValid','mapref'+name))]

def firelock():
    # Run at most once even if the engine queues travel over consecutive frames.
    # A rejected save or a missing map returns to the same usable prompt.
    retry=[put('JumpQueued',False),put('Passage',0),put('JumpAge',0.),put('ContinueVisit',False),
           put('JumpIssued',False),put('LogFailed',True),put('EntryWarning',4.6)]
    authorized=either(both(me('ContinueVisit'),me('HasSave'),eq(me('SavedVisit'),3),isvalid(CAP)),
                      both(eq(me('Chapter'),2),inv(me('ContinueVisit')),gt(me('Life'),0.),either(me('ClearedFront'),me('SideRoute'))))
    process=[iff(inv(me('ContinueVisit')),user('RecordItinerary'))]
    pending=[*checkmap(ASCENT,'Lift'),
        iff(both('mapokLift',authorized),[
            *process,
            iff(isvalid(CAP),iff(both(either(me('ContinueVisit'),me('LogOK')),validbook()),warp(ASCENT),retry),retry)
        ],retry)]
    present=[*process,*(iff(eq(me('Passage'),i),warp(storyworld(i))) for i in range(1,len(MAIN)) if i!=3)]
    return fn('ChangeLocation',iff(inv(me('JumpIssued')),[
        put('JumpIssued',True),iff(eq(me('Passage'),3),pending,present)
    ],iff(gt(me('JumpAge'),3.965),retry)))

