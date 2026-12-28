"""Mutually exclusive camera layers for the expedition, workshop and four free-view sites."""
from glass_watch import *
from glass_flight import CAN
import glass_flight,glass_orbit,glass_watch
def clear():
    return [put('GlassIdle',0.),put('GlassWait',0.),put('GlassLocate',0.),put('GlassLock',0),
            put('GlassOccupied',False),put('GlassChoice',0),put('GlassKeyY',0.),put('GlassShown',False),put('GlassPinned',False),
            put('GlassSignal',-1),put('GlassAlarm',False),put('GlassFocus',False),put('GlassLastMap',-2),
            put('GlassRegister',0),put('GlassStroke',0.),put('GlassTracking',False),put('GlassMasked',False)]
def flags():
    return pilotfn('CheckTransfer',
        branch([(gt(P('EntryWarning'),0.),pad('NoLift',mid(),yy(148.))),
            (P('ArrivalNeedsSave'),pad('StationRetry',mid(),yy(148.)))],
            iff(P('LogFailed'),pad('LogError',mid(),yy(148.)))))
def records():
    # Keep the original route, crew and activity results. No mission title,
    # clock, or navigation input survives under these final state readouts.
    def summary(name,story):
        metrics=[('RecordTime',least(999.,P('OpTime')),3),('RecordTouch',least(999.,fInt('TotalHits')),3),
            ('RecordOff',fInt('OfflineCount'),2)]
        if not story:metrics.append(('RecordSuit',HP,3))
        stats=[]
        for j,(key,value,width) in enumerate(metrics):
            x=mid(145.*(j-(len(metrics)-1)*.5))
            stats.extend([stamp(key,x,midy(160.)),*number_at(value,x,midy(189.),.94,width)])
        return pilotfn(name,
            user('DrawRect',color(.003,.01,.018,.552),0.,0.,W,H),
            iff(P('Downed'),view('NoSignal',Paper,102.),
                iff(EVA,view('RescueDone',Paper,102.),view('Sent',Paper,102.))),*stats,
            iff(inv(pressed('Enter')),iff(P('Downed'),announce('TryAgain',255.),announce('ContinueWork',255.))))
    return [summary('RecoverReadout',True),summary('Debrief',False),
        pilotfn('EndJourney',
            user('DrawRect',color(.003,.012,.018,.175),0.,0.,W,H),
            view('Complete',Paper,209.,1.05),
            branch([(eq(P('SavedBranch'),1),stamp('IcePass',mid(-168.),midy(267.))),
                    (eq(P('SavedBranch'),2),stamp('IceBay',mid(-168.),midy(267.)))],
                    stamp('NoPath',mid(-168.),midy(267.))),
            iff(P('IsPassenger'),view('Returned',Paper,267.),view('NoCrew',Paper,267.)),
            stamp('ArcLive',mid(168.),midy(267.)),
            announce('DeckReturn',333.,cond=both(gt(AT,.342),inv(pressed('Enter')))))]
def intro():
    # A short, once-per-entry hint, timed only while a map can be opened.
    # Never comes back after first use, even after a camera change or cut.
    return pilotfn('MapKeyHint',
        iff(both(lt(me('GlassMapTime'),5.1),inv(SIT),inv(MOUNT),inv(P('PhotoBusy')),
                 inv(me('GlassAlarm')),inv(both(ch(7),ge(STEP,3))),
                 either(ch(1),both(P('TestVisit'),either(ch(2),ch(4))))),[
            put('GlassMapTime',plus(me('GlassMapTime'),clamp(P('StepSeconds'),0.,.08))),
            iff(ge(me('GlassMapTime'),.65),stamp('TabGuide',mid(),sc(38.),.91))]))
def normal():
    drivers=[(ch(1),user('ConvoyGlass')),(ch(2),user('BreachGlass')),
        (either(ch(3),ch(5)),user('CabinGlass')),(ch(4),user('IslandGlass')),
        (ch(6),user('GarageGlass'))]
    return pilotfn('Headset',
        iff(both(inv(DRIVE),inv(SIT),inv(MOUNT),inv(both(ch(7),ge(STEP,3)))),[
            iff(both(ch(4),inv(P('PhotoBusy'))),user('StoppingRange')),
            iff(either(ch(2),ch(4)),user('SuitGlass'))]),
        branch(drivers,user('IgnitionGlass')),user('MapKeyHint'),
        iff(both(either(ch(2),ch(4)),inv(P('QuietZone')),inv(MOUNT),inv(P('PhotoBusy')),
            le(P('BastionRelease'),0.)),user('HandControls')),
        iff(P('IsSlow'),pad('SlowMotion',mid(),yy(98.))),
        user('CheckTransfer'))
def minimal():
    # F2 in the story hides ordinary instructions and locators. Keep dialogue,
    # the active reticle, critical warnings and any modal that takes input.
    # The real photo shutter and visits to free-view sites still have clean frames.
    portable=both(inv(MOUNT),inv(P('QuietZone')),le(P('BastionRelease'),0.),
          inv(either(P('Reloading'),P('Changing'),P('ObserverCamera'),P('FreezePose'),
                     P('PhotoBusy'),P('OrbitActive'))),lt(P('Stowed'),.11))
    return pilotfn('MinimalFlight',
        user('ReadOpticalState'),
        iff(both(inv(P('FreezePose')),lt(P('Fading'),.548)),[
            iff(both(ch(7),ge(STEP,3)),user('IgnitionGlass')),
            iff(both(either(ch(2),ch(4)),inv(P('PhotoBusy'))),[
                iff(ch(4),user('StoppingRange')),
                iff(inv(MOUNT),user('SuitGlass')),
                iff(portable,user('SightMarks')),
                iff(both(ch(4),MOUNT,isvalid(LINK),gt(P('BastionAge'),.823),
                         inv(P('FleetOver')),inv(P('BastionLeaving'))),stamp('Sight',mid(),midy(),.933))]),
            user('CheckTransfer')]),
        iff(BUSY,user('RadioReadout')))
def chart_target():
    # Tab is a separate layer. Resolve the same physical objective from this
    # frame's live state, including turns taken while the map remains open.
    return pilotfn('ChartPosition',
        put('GlassObjective',P('TargetSpot')),
        iff(both(ch(1),DRIVE),user('RoadLandmark')),
        iff(ch(4),branch([(le(STEP,3),put('GlassObjective',glass_orbit.INNER_BEACON)),
                          (ph(6),put('GlassObjective',vector(512.,0.,177.))),
                          (both(ph(7),P('Rescued')),put('GlassObjective',glass_orbit.RETURN_BEACON))],
            iff(both(ph(7),glass_orbit.OFFER),put('GlassObjective',P('BastionHandle'))))))
def bridge():
    openchart=both(pressed('Tab'),inv(both(ch(7),ge(STEP,3))),inv(SIT))
    return pilotfn('JourneyReadout',
        branch([(P('InBriefing'),[*clear(),user('JourneyManual')]),
            (P('Downed'),[*clear(),user('RecoverReadout')]),
            (CUT,[*clear(),user('ReelReadout')]),(P('JumpQueued'),clear()),(P('CleanView'),user('MinimalFlight'))],
            [user('ReadOpticalState'),
             iff(P('FreezePose'),[*clear(),*pad('LockCam',mid(),yy(79.))],
                iff(openchart,[put('GlassMapTime',6.),put('GlassLocate',3.46),put('GlassIdle',0.),user('ChartPosition'),user('RouteChart')],
                    iff(lt(P('Fading'),.548),user('Headset')))),
             iff(BUSY,user('RadioReadout'))]))
def missions():
    cue=branch([(both(PORT,inv(EVA),ph(0)),announce('Activate',121.,cond=CAN)),
              (both(PORT,either(EVA,ge(STEP,2))),announce('Hold',121.,cond=CAN)),
              (both(EVA,P('InReach'),P('TooQuick'),inv(P('Braking'))),announce('Brake',119.))],
               iff(both(WANT,inv(UNDER),inv(P('Traversing')),inv(me('GlassAlarm'))),pin(17)))
    return pilotfn('WorkGlass',
        iff(either(P('Downed'),P('Delivered')),[*clear(),user('Debrief')],
            iff(P('HintsHidden'),[*clear(),page('keys',mid(-317.),midy(-326.))],[
                user('ReadOpticalState'),
                iff(pressed('Tab'),put('GlassLocate',2.85)),
                iff(EVA,user('StoppingRange')),
                iff(P('HoldingLink'),[view('Tug',Paper,113.,.89),put('GlassOccupied',True)],cue),
                user('SuitGlass'),user('HandControls')])))
def scenery():
    return pilotfn('VisitSite',
        iff(P('ShowCameras'),clear(),iff(P('HintsHidden'),[
            *clear(),user('DrawRect',color(.002,.006,.011,.36),0.,0.,W,H),
            page('siteHelp',mid(-386.),midy(-309.))],[
            user('ReadOpticalState'),iff(EVA,user('StoppingRange')),user('HandControls')])))
def roam():
    return pilotfn('Outpost',
        iff(P('FreezePose'),[*clear(),*pad('LockCam',mid(),yy(79.))],[
            iff(P('InGallery'),user('VisitSite'),user('WorkGlass')),
            iff(both(P('IsSlow'),inv(P('HintsHidden')),inv(P('ShowCameras'))),pad('SlowMotion',mid(),yy(86.)))]))
def paint():
    # Keep the practice overlay without the retired map switcher.
    training=[user('Header'),user('SightMarks'),user('ChargeDisplay'),user('Stance')]
    return iff(P('InStory'),user('JourneyReadout'),iff(either(P('InGallery'),P('InField')),user('Outpost'),training))
def functions0():
    return [*glass_watch.funcs(),*glass_flight.funcs(),*glass_orbit.funcs(),
        flags(),intro(),normal(),minimal(),bridge(),missions(),scenery(),roam(),*records(),
        postcard(),shutter(),manual(),movie(),afterlight(),aircalls(),
        chart_target(),overlay_map(),*[survey(int(k[4:]),me('GlassObjective'),
            both(glass_orbit.OFFER,inv(glass_orbit.BASE)))for k in GUIDE]]
