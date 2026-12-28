from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

"""Read a real C2>3 book. Exercise the complete trip, an unavailable
destination, recovery, then C4 under a second click. Only the isolated project
is permitted to run this fixture. It puts back a verified missing file with its
original project-relative name. No deletion, renaming or overwriting.
"""
from walklift import *
import hashlib,shutil
assert SITE=='simulation'and ROOT.parent==(H/'Build').resolve()and ROOT.name.startswith('Sim')
assert '-psquality' in u.SystemLibrary.get_command_line().lower()
S=ROOT/'Saved/SaveGames/PolarShiftR4_Verification.sav'
WORLD=Path('Content/Polar/Maps/L_Orbit.umap')
HOME=W/'PolarShift_R4'
SRC=HOME/WORLD;DST=ROOT/WORLD
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def safe(o,k):
    try:return get(o,k)
    except Exception:return None
def pull(o,keys):return {k:get(o,k)for k in keys.split()}
PILOT='B4Ticket B4Local B4Linked B4Inside B4Leaving B4Issued B4Retry B4Run B4Transfers B4Messages B4Time RideStage ArrivalDoor EyeYaw EyePitch OperatorID SuitRecord GearPrimary GearSecondary GearSidearm GearLeft'
INSTANCE='LiftStage LiftNotifiedRun LiftReportedStage LiftDriftWindow LiftActive LiftHandoff LiftAuthorized LiftSerial LiftAcknowledged LiftAcknowledgements LiftStageChanges LiftNotifications LiftTravelFailed LiftFailures LiftElapsed LiftHeading LiftPitch'
BOOK='Version Visit OperatorID SuitRecord LiftPass LiftReceipts Pulled OffMain GearPrimary GearSecondary GearSidearm GearLeft PilotGain ElevatorSeconds WallSeconds'
class Guard(Lift):
    def hold_media(self):
        # Restrict ONLY this expendable slot to shared reads, preserving all
        # existing file bytes and attributes. UE must see a real failed write.
        import ctypes as api
        from ctypes import wintypes as win
        assert S.is_file()and S.resolve()==S and S.stat().st_nlink==1
        assert S.is_relative_to(ROOT)and S.name=='PolarShiftR4_Verification.sav'
        io=api.WinDLL('kernel32',use_last_error=True)
        io.CreateFileW.argtypes=[win.LPCWSTR,win.DWORD,win.DWORD,win.LPVOID,win.DWORD,win.DWORD,win.HANDLE]
        io.CreateFileW.restype=win.HANDLE;io.CloseHandle.argtypes=[win.HANDLE]
        self.io=io
        self.access=io.CreateFileW(str(S),0x80000000,1,None,3,128,None)
        assert self.access not in (None,-1,api.c_void_p(-1).value)
        assert sha(S)==self.data['preDigest']
        self.note('MediaBusy')
    def restore_media(self):
        if getattr(self,'access',None):
            assert self.io.CloseHandle(self.access)
            self.access=None
    def release(self):
        self.restore_media()
        super().release()
    def enter(self,w):
        super().enter(w)
        self.gi=G.get_game_instance(w);self.mode=-1;self.obs=[];self.newn=0
        self.data.update(preDigest=sha(S),history=self.obs,missingDirect=not DST.is_file())
        book=get(self.p,'Journal')
        self.ori=self.data['record']=pull(book,BOOK)
        self.flag('Ticket',get(self.p,'B4Ticket')and self.ori['Visit']==3 and self.ori['LiftReceipts']==0)
        self.flag('Routable',not DST.exists() if 'missing'in self.plan else DST.exists())
        self.tick0=0
    def note(self,msg):
        info=dict(kind=msg,frame=self.n,location=loc(self.p),meta=pull(self.gi,INSTANCE),digest=sha(S))
        if 'Traveller'in cl0(self.p):info['rider']=pull(self.p,PILOT)
        else:info['orb']=pull(self.p,'Chapter SavedVisit B4Received B4LoadNumber Life Equipped LookAngle LookHeading InSpace ClockAtLift OperatorID SuitRecord ShoulderFlip LuxCharge IonCharge IsIon Checkpoint')
        if 'Traveller'not in cl0(self.p):
            info.update(flight=rpy(get(self.p,'BodyFrame')),tilt=get(self.p,'FlightTilt'),head=rpy(self.c.get_control_rotation()),
                cam=rpy(G.get_player_camera_manager(self.w,0).get_camera_rotation()),velocity=xyz(get(self.p,'Inertia')))
        self.obs.append(info);stamp(msg+' '+str(self.n))
        self.tick0=self.n
        self.report('playing')
    def exercise(self,i,t,n,keys,shot,final):
        k=lambda v:get(self.p,v)
        a=lambda v:get(self.gi,v)
        live=self.gi
        self.flag('LiftEvent',self.assertions.get('LiftEvent',True)and a('LiftReportedStage')==i and a('LiftStageChanges')==i+1 and a('LiftNotifiedRun')==a('LiftSerial'))
        self.flag('DriftHook',self.assertions.get('DriftHook',True)and bool(a('LiftDriftWindow'))==(i==7))
        if 'early'in self.plan and i>=2 and i<7:
            # Fault fixture only. Bench the real movable test box over
            # the seat from stage 2 to stage 7. No save or pawn edits.
            if not hasattr(self,'aligned'):
                self.aligned=True
                ct=k('B4Gate');ct.set_mobility(u.ComponentMobility.MOVABLE)
                assert ct.get_owner().set_actor_location(V(24.,-19.,121.),False,True)
                self.note('MovedProbeOntoChair')
            self.flag('SeatCannotExit',self.assertions.get('SeatCannotExit',True)and not k('B4Leaving') and not k('B4Issued') and not a('LiftHandoff'))
            if i==5 and t>.5 and t<4.13:
                keys['E']=1.
                if k('ArrivalDoor')>=.9999:self.flag('HeldE',not k('ReleasedChair')and i==5)
            if i==6 and not hasattr(self,'released'):
                self.released=True
                self.note('Unlocked')
                self.flag('ReleaseAfterNewPress',self.events[-1][0]-self.events[-2][0]>=int(HZ*4.27))
            if i>=3:
                box=k('B4Gate')
                delta=self.p.get_actor_location()-box.get_owner().get_actor_location()
                inside=all(abs(a0)<r for a0,r in zip(xyz(delta),xyz(box.get_scaled_box_extent())))
                self.flag('ProbeOverlaps',self.assertions.get('ProbeOverlaps',True)and inside)
        if i!=7:return False
        if self.mode<0:
            self.note('Unbuckled')
            if 'media'in self.plan:self.hold_media()
            self.flag('NoEarlyTravel',n>0 and self.data['preDigest']==sha(S) and (bool(k('B4Leaving')and k('B4Inside')) if 'early'in self.plan else not a('LiftHandoff')and not k('B4Inside')))
            self.mode=0
        if self.mode==0 and k('B4Inside'):
            self.note('CrossInside');self.mode=1;keys.clear()
            self.flag('Inside',k('RideStage')==7 and k('ArrivalDoor')>=.9999 and k('B4Local')and k('B4Ticket'))
        if self.mode<1:return False
        keys.clear()
        if self.mode==1:
            if 'missing'in self.plan and k('B4Retry'):
                self.note('MapPreflightRejected');self.mode=2;keys['F']=1
                self.flag('Blocked',not k('B4Leaving')and not k('B4Issued')and not a('LiftHandoff')and a('LiftActive')and sha(S)==self.data['preDigest'])
            elif 'missing'not in self.plan and k('B4Leaving'):
                if 'error'in self.plan:self.mode=4
                else:self.mode=7
        elif self.mode==2:
            age=(n-self.tick0)/HZ
            shot('22_retry',age>.33)
            if age<.33:keys['F']=1
            elif age<.55:keys['Up']=1;keys['Right']=1
            elif age<1.:keys['F']=1
            elif age>1.1:
                self.flag('AimAfterReject',abs(k('EyePitch')-self.obs[-1]['rider']['EyePitch'])>6.)
                self.note('RetryPossible')
                assert not DST.exists() and DST.resolve().is_relative_to(ROOT)
                shutil.copy2(SRC,DST)
                assert sha(SRC)==sha(DST)
                REG.scan_files_synchronous([str(DST)],True)
                self.flag('Remount',len(REG.get_assets_by_package_name('/Game/Polar/Maps/L_Orbit'))==1)
                self.note('NativeMapRestored');self.mode=3
        elif self.mode==3:
            if n-self.tick0>3:keys['E']=1
            if k('B4Leaving'):
                self.note('RetryEngaged');self.mode=4 if 'error'in self.plan else 7
        elif self.mode==4:
            if k('B4ExitTime')>.118:
                # Simulated backend error only. The real missing map path is
                # exercised independently above without mutating any flags.
                self.data['failureEnum']=[x for x in dir(u.TravelFailure)if x.isupper()]
                self.gi.call_method('HandleTravelError',(u.TravelFailure.PACKAGE_MISSING,))
                self.note('InjectedTravelErrorEvent');self.mode=5
        elif self.mode==5:
            if k('B4Retry')and not k('B4Leaving'):
                self.flag('Recovery',k('B4Inside')and not k('B4Issued')and not a('LiftTravelFailed')and sha(S)==self.data['preDigest'])
                self.note('ReleasedAgain');self.mode=6
        elif self.mode==6:
            if n-self.tick0>13:keys['E']=1
            if k('B4Leaving'):self.note('FinalAttempt');self.mode=7
        elif self.mode==7:
            # Keep asking repeatedly while the transition is already queued.
            if n%3!=2:keys['E']=1
            self.flag('BeforeAcknowledgement',self.assertions.get('BeforeAcknowledgement',True)and self.data['preDigest']==sha(S) and k('B4Transfers')<=1)
            if k('B4Issued'):self.note('Sent');self.mode=8
        if n-self.tick0>HZ*5:raise RuntimeError(('waiting at port',self.mode,k('B4Inside'),k('B4Retry'),k('B4Leaving')))
        return False
    def frame(self):
        w=EDITOR.get_game_world()
        if not w:return
        p=G.get_player_pawn(w,0);c=G.get_player_controller(w,0)
        if not p or not c:return
        if 'Traveller'in cl0(p):return super().frame()
        assert 'BP_PS_Pilot'in cl0(p)and'L_Orbit'in path(w),path(w)
        self.p=p;self.w=w;self.c=c;self.n+=1;self.newn+=1
        if self.newn==1:
            self.note('Accepted')
            self.r0=self.data['bookUponArrival']=pull(get(p,'Journal'),BOOK)
            self.flag('Commit',self.r0['Visit']==4 and self.r0['LiftPass']==2 and self.r0['LiftReceipts']==1)
            self.flag('SameRoute',all(self.ori[k]==self.r0[k]for k in 'OperatorID SuitRecord Pulled OffMain GearPrimary GearSecondary GearLeft GearSidearm'.split()))
            self.flag('Timing',abs(self.r0['ElevatorSeconds']-get(p,'ClockAtLift'))<.01 and self.r0['ElevatorSeconds']>80.)
            self.flag('Movement',get(p,'InSpace')and str(p.character_movement.movement_mode).find('NONE')>=0)
            self.flag('StationRole',len(G.get_all_actors_of_class(w,u.Character))==1 and p.get_controller()==c and 'Visor'in cl0(c.get_hud()))
            self.flag('Unloaded',not G.get_all_actors_with_tag(w,'ENV_Ascent') and not G.get_all_actors_with_tag(w,'B4_PortTransfer'))
            # Vacuum zeroes additive (ground) LookAngle and rotates the entire frame.
            # Test body and the actual player camera, in local station coordinates.
            close=lambda a,b:abs((a-b+180.)%360.-180.)<.16
            r=get(p,'BodyFrame')
            self.flag('Facing',close(r.pitch,get(self.gi,'LiftPitch'))and close(r.yaw,get(self.gi,'LiftHeading'))) 
            for k in list(self.k):keyevent(c,w,k,False)
            self.k={}
        if self.newn==4:
            self.note('CameraReady')
            rot=G.get_player_camera_manager(w,0).get_camera_rotation()
            self.flag('VisibleDirection',abs(rot.pitch-get(self.gi,'LiftPitch'))<.52 and abs((rot.yaw-get(self.gi,'LiftHeading')+180.)%360.-180.)<.52)
        if self.newn==6:keyevent(c,w,'W',1.)
        if self.newn==26:keyevent(c,w,'W',False)
        if self.newn==33:keyevent(c,w,'F',1.)
        if self.newn==44:keyevent(c,w,'F',False)
        if self.newn==46 and GPU:write_frame(w,c,'23_station')
        testing='media'in self.plan
        if testing:
            pending=get(p,'ArrivalNeedsSave')
            acknowledged=get(self.gi,'LiftAcknowledgements')
            self.flag('OneInMemory',self.assertions.get('OneInMemory',True)and acknowledged==1)
            if self.newn in [1,2,5,25,60,62,69,72,88,111,119,120,121,122,124,134,150,198]:
                self.data.setdefault('saveAttempts',[]).append([self.newn,pending,acknowledged,get(p,'SavedVisit'),
                    get(p,'LogOK'),get(p,'LogFailed'),round(get(p,'ArrivalRetry'),4),sha(S)])
            if 2<=self.newn<=72:
                self.flag('BusyRetries', self.assertions.get('BusyRetries',True) and pending and get(p,'LogFailed')
                    and not get(p,'LogOK')and sha(S)==self.data['preDigest'])
                if self.newn==72:self.restore_media()
            if not pending and 'wroteUponRelease' not in self.data:
                self.data['wroteUponRelease']=self.newn
                self.flag('AutoCommit',self.newn>72 and self.newn<155 and get(p,'SavedVisit')==4 and get(p,'LogOK') and not get(p,'LogFailed'))
                self.writtenDigest=sha(S)
        if self.newn==(198 if testing else 61):
            self.note('Controlled')
            self.flag('UsefulMotion',loc(p)[0]-self.obs[-2]['location'][0]>26.)
            if testing:
                self.flag('Stable',not pending and sha(S)==getattr(self,'writtenDigest','')!=self.data['preDigest'])
                book=G.load_game_from_slot('PolarShiftR4_Verification',0)
                self.flag('InFile',bool(book)and get(book,'Visit')==4 and get(book,'LiftReceipts')==1)
            else:self.flag('Stable',self.obs[-1]['digest']==self.obs[-2]['digest']!=self.data['preDigest'])
            self.flag('ReceiptOnce',get(self.gi,'LiftAcknowledgements')==1 and get(self.gi,'LiftAcknowledged')==1 and get(self.gi,'LiftNotifications')==8)
            self.flag('Clear',not any(get(self.gi,'Lift'+q)for q in ['Active','Handoff','TravelFailed','Authorized','DriftWindow']) and get(self.gi,'LiftStage')==-1)
            self.end()
    def validate(self):
        self.data.update(passed=all(self.assertions.values()),failed=[k for k,b in self.assertions.items()if not b])
        self.data['totalFrames']=self.n
session=Guard()
try:session.boot()
except Exception:
    session.error=traceback.format_exc();session.release();raise

