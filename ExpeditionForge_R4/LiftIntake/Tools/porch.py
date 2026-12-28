from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

from walklift import *
import hashlib,shutil
assert SITE=='simulation' and ROOT.parent==(H/'Build').resolve() and ROOT.name.startswith('Sim')
assert '-psquality'in u.SystemLibrary.get_command_line().lower()
S=ROOT/'Saved/SaveGames/PolarShiftR4_Verification.sav'
GATE=Path('Content/Polar/B4/Maps/Levels/L_LFT.umap')
FROM=W/'PolarShift_R4'/GATE;TO=ROOT/GATE
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
class Porch(Lift):
    """C2 native play-through on a non-linked copy, including a physical missing
    L_LFT package, the prompt after rejection, and a valid single reattempt.
    The save and maps are never taken from a live play session."""
    def boot(self):
        assert not TO.exists()and TO.resolve().is_relative_to(ROOT)
        import walklift
        self.pad=walklift.DEST
        walklift.DEST='/Game/Polar/Maps/L_Breach'
        self.hall=walklift.DEST
        self.actions=read(B/'Ground/B4/Game/Segment01/BChain1/inputs.json')['decks']['Breach'][0]
        self.start=sha(S);self.test=0;self.notes=[]
        self.data.update(initial=self.start,origin=self.hall,entries=self.notes,source='Segment01/BChain1')
        self.near=0
        super().boot()
    def note(self,k):
        v=lambda m:get(self.p,m)
        rec=dict(kind=k,tick=self.n,pos=loc(self.p),digest=sha(S))
        if 'Pilot'in cl0(self.p):
            rec.update(pilot={s:v(s)for s in 'Life Chapter Checkpoint InStory EntryWarning SideRoute CanSync LogOK LogFailed SavedVisit JumpQueued JumpIssued Passage QuietZone'.split()})
        else:
            rec.update(travel={s:v(s)for s in 'B4Ticket B4Linked B4Local RideStage ReadyToRide OperatorID SuitRecord GearPrimary GearSecondary'.split()})
            rec.update(visit={s:get(v('Journal'),s) for s in 'Visit LiftPass LiftReceipts OffMain Pulled'.split()})
        stamp(k+' '+str(self.n))
        self.notes.append(rec);self.report('playing')
    def enter(self,w):
        self.w=w;self.p=G.get_player_pawn(w,0);self.c=G.get_player_controller(w,0)
        assert 'Pilot'in cl0(self.p)
        self.note('FromBase')
        self.flag('Goal',get(self.p,'Chapter')==2 and get(self.p,'TestVisit')and get(self.p,'AtReturnTrip')and get(self.p,'SavedVisit')==2)
        self.state=1
    def frame(self):
        self.n+=1
        w=EDITOR.get_game_world()
        pc=G.get_player_controller(w,0)
        pilot=G.get_player_pawn(w,0)
        if not pilot:return
        if 'Traveller'in cl0(pilot):
            self.p=pilot
            if self.test<4:self.test=4;self.tm=self.n
            if self.n-self.tm==2:self.note('Platform')
            if self.n-self.tm==3:keyevent(pc,w,'E',False)
            if self.n-self.tm<45:return
            self.note('Ready')
            self.flag('RealApproval',self.notes[-1]['visit']=={'Visit':3,'LiftPass':1,'LiftReceipts':0,'OffMain':True,'Pulled':False})
            self.flag('OnePlayer',len(G.get_all_actors_of_class(w,u.Character))==1 and get(pilot,'B4Ticket')and get(pilot,'B4Local')and get(pilot,'B4Linked'))
            self.flag('NoCarryUse',get(pilot,'RideStage')==0 and abs(loc(pilot)[0]+1152.)<3. and get(pilot,'B4UseReady'))
            self.flag('NoRepeat',get(G.get_game_instance(w),'LiftSerial')==1 and not get(G.get_game_instance(w),'LiftHandoff'))
            self.flag('NoEarlyReceipt',sha(S)==self.notes[-2]['digest']and sha(S)!=self.start)
            self.end();return
        p=self.p;v=lambda k:get(p,k)
        op=round(v('OpTime')*HZ)-1
        if self.n>=1630:
            self.note('Late')
            raise RuntimeError(self.notes[-1])
        if self.test==0:
            for cmd in self.actions.get(str(op),[]):
                assert re.fullmatch(r'Input\.[+-]key (?:W|MouseX|MouseY|LeftShift|E)(?: [-.0-9]+)?',cmd)
                u.SystemLibrary.execute_console_command(w,cmd,pc)
            if op==1302:self.note('Reaching')
            if v('JumpQueued'):
                self.note('Requested');self.test=1
                self.flag('AtDoor',v('SideRoute')and v('QuietZone')and v('CanSync')and v('Passage')==3)
                keyevent(pc,w,'E',False)
        elif self.test==1:
            if v('EntryWarning')>0.:
                self.note('Rejected')
                self.flag('NoBadSave',self.start==sha(S)and v('SavedVisit')==2 and not v('JumpIssued')and not v('JumpQueued')and not TO.is_file()and v('LogFailed'))
                self.test=2;self.tm=self.n
        elif self.test==2:
            age=self.n-self.tm
            if age==3:keyevent(pc,w,'MouseX',4.)
            if age==7:keyevent(pc,w,'MouseX',False)
            if age==9:
                self.note('BackInControl')
                self.flag('CanRetry',v('CanSync')and v('EntryWarning')>0. and self.start==sha(S))
            if age==28:
                if GPU:write_frame(w,pc,'01_TransferRecovery')
                assert not TO.exists()
                TO.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(FROM,TO)
                assert sha(FROM)==sha(TO)
                REG.scan_files_synchronous([str(TO)],True)
                self.flag('Replaced',len(REG.get_assets_by_package_name(self.pad))==1)
                self.note('Restored')
            if age==50:
                self.test=3;self.tm=self.n
                keyevent(pc,w,'E',1)
        elif self.test==3:
            if self.n-self.tm==3:self.note('Retry')
            # Input.+key is first polled on the next PlayerInput tick (1 or
            # 2 frames later in PIE). Measure the request edge separately.
            age=self.n-self.tm
            self.data.setdefault('retry',[]).append([age,v('JumpQueued'),v('JumpIssued'),v('Passage'),v('JumpAge'),self.start==sha(S)])
            if v('JumpQueued')and 'queued'not in self.data:self.data['queued']=age
            if 1<=age<22:
                self.flag('RepeatSafe',self.assertions.get('RepeatSafe',True) and self.start==sha(S)and not v('JumpIssued')
                  and ((age<=2 and 'queued'not in self.data)or (v('JumpQueued')and v('Passage')==3)))
            if age==21:
                log=self.data['retry']
                kept=[r[4]for r in log if r[1]]
                self.flag('QueuedOnce',1<=self.data.get('queued',0)<=3 and len(kept)>=19 and all(a<b for a,b in zip(kept,kept[1:])))
        if self.n%90==2:self.report('playing')
    def validate(self):
        self.data.update(passed=all(self.assertions.values()),failed=[k for k,b in self.assertions.items()if not b])
session=Porch()
try:session.boot()
except Exception:
    session.error=traceback.format_exc();session.release();raise

