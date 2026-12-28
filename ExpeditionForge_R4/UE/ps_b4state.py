"""Expand current game instance without copying any transient world objects."""
from b4_contract import *
def announce():
    # One authoritative main-mission callback per change, including stage
    # zero at possession. Exposes an optional branch only after release.
    phase=me('LiftStage')
    return fn('OnLiftStageChanged',
        iff(both(me('LiftActive'),ge(phase,0),le(phase,7),
            either(ne(me('LiftNotifiedRun'),me('LiftSerial')),ne(me('LiftReportedStage'),phase))),[
            put('LiftNotifiedRun',me('LiftSerial')),put('LiftReportedStage',phase),
            increment('LiftStageChanges'),put('LiftDriftWindow',both(me('LiftAuthorized'),eq(phase,7))),
            iff(me('LiftAuthorized'),increment('LiftNotifications'))]))
def run():
    p={};t='B4   Airlock'
    vars0(p,'LiftActive LiftHandoff LiftAuthorized LiftTravelFailed LiftDriftWindow',t,FLAG,False)
    vars0(p,'LiftSerial LiftAcknowledged LiftStageChanges LiftAcknowledgements LiftFailures LiftNotifications LiftNotifiedRun',t,INT,0)
    p['LiftStage']=(INT,-1,t)
    p['LiftReportedStage']=(INT,-1,t)
    vars0(p,'LiftElapsed LiftHeading LiftPitch',t)
    vars0(p,'LiftMomentum',t,VEC,None)
    # Early references let the editor compile the high-altitude material on
    # the road, before it is needed. No level, actors, emitters or MPC values.
    for part in ['Stratos','Stratum']:
        p['Lift'+part]=(BL.get_object_reference_type(u.MaterialInterface),load(RACK+'/Environment/Materials/MI_'+part),'B4   Material warm-up')
    session=setupbp(BOX,u.GameInstance,p,['OnLiftStageChanged'])
    graph(session,form([announce(),ev('self.HandleTravelError',
        iff(me('LiftHandoff'),[put('LiftTravelFailed',True),put('LiftHandoff',False),put('LiftFailures',plus(me('LiftFailures'),1))]))]))
    defaults(session,p);save(session)
    assert 'GraphicsChoice'in [str(k)for k in BL.list_member_variable_names(session,False)]
    return dict(game=BOX,added=list(p),story=ARRIVAL,level=ASCENT)

