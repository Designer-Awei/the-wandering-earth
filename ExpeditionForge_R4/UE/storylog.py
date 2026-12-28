"""Commit at successful transfers. QA and user campaigns use separate slots."""
from story import *
import b4_contract as b4
J=me('Journal')
live=q('PolarShiftR4_Visit');test=q('PolarShiftR4_Verification')
def readfield(k):return call(BOOK+'.'+k,J)
def writefield(k,v):return seton(BOOK,J,k,v)
def declare1(p):
    b4.pilotfields(p)
    p['Journal']=(sceneclass(BOOK),None,'20   Itinerary')
    vars0(p,'SavedVisit SavedCourse SavedBranch','20   Itinerary',INT,0)
    vars0(p,'HasSave TestVisit LogFailed LogOK AtReturnTrip FromCore ClearedEarlier FollowedEarlier IsPassenger PhotoMade HasBurn SavedArc ContinueVisit','20   Itinerary',FLAG,False)
    for k,d in [('LotX',10875.),('LotY',660.),('LotYaw',0.),('TotalJourney',0.),('LastSave',0.),('PastCorrection',0.)]:p[k]=(REAL,d,'20   Itinerary')
def retrieve(slot):
    return [bind('foundSlot'+('QA'if slot==test else 'Live'),g('DoesSaveGameExist',slot,0)),
        iff('foundSlot'+('QA'if slot==test else 'Live'),[bind('history'+('QA'if slot==test else 'Live'),g('LoadGameFromSlot',slot,0)),put('Journal',cast(BOOK,'history'+('QA'if slot==test else 'Live')))])]
def readlog():
    return fn('GetItinerary',
        bind('parameters',sysop('GetCommandLine')),
        put('TestVisit',sysop('ParseParam','parameters',q('PSQuality'))),
        iff(me('TestVisit'),retrieve(test),retrieve(live)),
        iff(isvalid(J),[
            put('HasSave',both(eq(readfield('Version'),4),ge(readfield('Visit'),2),le(readfield('Visit'),7))),
            iff(me('HasSave'),[
                put('SavedVisit',readfield('Visit')),
                iff(both(inv(ismap(1)),either(eq(C,me('SavedVisit')),both(me('B4Pending'),b4.validbook()))),[
                    *b4.pullgear(),
                    put('AtReturnTrip',True),
                    put('LotX',clamp(readfield('ParkingX'),10100.,11560.)),
                    put('LotY',clamp(readfield('ParkingY'),495.,815.)),put('LotYaw',clamp(readfield('ParkingYaw'),-7.,7.)),
                    put('SavedBranch',readfield('SelectedRoad')),put('TotalJourney',readfield('WallSeconds')),
                    put('FromCore',readfield('CameFromObservation')),put('HasBurn',readfield('IsIgnited')),
                    put('SavedArc',readfield('ChartComplete')),put('SavedCourse',readfield('Arc')),
                    put('PastCorrection',readfield('ArcCorrection')),put('IsPassenger',readfield('GotPassenger')),
                    put('ClearedEarlier',readfield('Pulled')),put('FollowedEarlier',readfield('OffMain')),put('PhotoMade',readfield('TookPhoto'))])
            ])]))
def writelog():
    def store(k,n):
        return [bind('stored'+n,g('SaveGameToSlot',J,k,0)),put('LogOK','stored'+n),put('LogFailed',inv('stored'+n))]
    return fn('RecordItinerary',
        iff(inv(isvalid(J)),[bind('createBook',g('CreateSaveGameObject',classpath(BOOK))),put('Journal',cast(BOOK,'createBook'))]),
        iff(isvalid(J),[
            *b4.record(),writefield('Version',4),writefield('Visit',m('SelectInt',me('Passage'),C,WAIT)),
            writefield('ParkingX',me('LotX')),writefield('ParkingY',me('LotY')),writefield('ParkingYaw',me('LotYaw')),
            writefield('SelectedRoad',me('SavedBranch')),
            writefield('WallSeconds',plus(me('TotalJourney'),A)),
            iff(ismap(1),[*(writefield(k,False)for k in ['Pulled','OffMain','ReachedWindow','WalkedOutside','TookPhoto','GotPassenger','CameFromObservation','InService','FadedOut','IsIgnited','ChartComplete']),
                writefield('ArcCorrection',0.),writefield('Arc',0)]),
            iff(ismap(2),[writefield('Pulled',me('ClearedFront')),writefield('OffMain',me('SideRoute'))]),
            iff(ismap(4),[writefield('GotPassenger',me('Rescued')),writefield('WalkedOutside',me('ChoseAirlock')),writefield('ReachedWindow',me('StarLook')),writefield('TookPhoto',me('PhotoMade'))]),
            iff(ismap(7),[writefield('IsIgnited',me('HasBurn')),writefield('CameFromObservation',eq(me('Passage'),6)),
                writefield('ChartComplete',me('SavedArc')),writefield('Arc',me('SavedCourse')),writefield('ArcCorrection',me('PastCorrection'))]),
            iff(me('TestVisit'),store(test,'QA'),store(live,'Live')),put('LastSave',A)
        ],put('LogFailed',True)))
def resume():
    return fn('ContinueJourney',
        iff(both(ismap(1),me('HasSave'),inv(WAIT),either(tap('F10'),tap('L'))),[
            put('ContinueVisit',True),put('Passage',me('SavedVisit')),put('JumpQueued',True),put('JumpAge',0.),play('Latch',.45,1.11)]))
def funcs():return [readlog(),writelog(),resume(),b4.confirm()]

