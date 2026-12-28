"""Independent -game reproduction of a native key log in a private fixed-step UE process.
No changes to pawn, weapons, mission data, saves or viewport state. Only Input.+key,
Input.-key, a bounded list of read-only fields, and Shot on selected frames.
The full log, screenshot files, frame receipts and testing slot stay in the QA folder.
"""
from pathlib import Path
import sys
B=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(B/'Ground/B4'))
from desktop_check import Run
from standalone import *
import play_native as native
import collections
GUN='BP_PS_Bastion_C'
RELAY='BP_PS_Relay_C'
EXTRA='VanguardSunk VanguardSalvos BastionTotal BastionFrigates'.split()
FIELDS[RELAY]=frozenset(EXTRA)
POWER='Spent Remaining Strikes FlagHits AuxHits CoreHits NodeHits MachineHits SquadHits Points InTransit Winding CoreShot ShotClass Refusals'.split()
SUIT='BastionCredited BastionVisits OnBastion BastionNear BastionLeaving'.split()
FIELDS[GUN]=frozenset(POWER)
FIELDS[HERO]=FIELDS[HERO].union(SUIT)
native.SAMPLE=re.compile(native.SAMPLE.pattern.replace(b'|BP_PS_Pilot_C',b'|BP_PS_Pilot_C|BP_PS_Bastion_C|BP_PS_Relay_C'))
def snapshot_from(rev,project):
    assert rev.startswith('Battery')
    root=key(rev)
    allowed=[B/'Bastion/Stage/PolarShift_R4',B/'Bastion/Tests/PolarShift_R4',B/'StationMix/Stage/PolarShift_R4',B/'Apogee/Stage/PolarShift_R4',B.parent/'PolarShift_R4']
    assert project in allowed and project.resolve()==project
    new=not (root/'freeze.json').is_file()
    if new:root.mkdir(exist_ok=False,parents=True)
    else:expected=read(root/'freeze.json')
    hashes={}
    for sub in ['Config','Content','.']:
        for p in sorted((project/sub).glob('*' if sub=='.' else '**/*')):
            if not p.is_file()or (sub=='.' and p.suffix!='.uproject'):continue
            k=p.relative_to(project.parent)
            dest=root/k
            assert dest.resolve()==dest and dest.is_relative_to(root)
            h=digest(p)
            if new:
                dest.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(p,dest)
            elif expected['inputs'].get(k.as_posix())!=h:raise ValueError(('Snapshot version differs from source',rev,k))
            assert digest(dest)==h,k
            hashes[k.as_posix()]=h
    if new:save(root/'freeze.json',dict(tag=rev,status='ready',source=str(project),inputs=hashes))
    else:assert hashes==expected['inputs']
    print('Verified',len(hashes),'files in',root,flush=True)
class Battery(Run):
    def __init__(self,revision,token,tag,width=0,offset=3,more=False,quiet=False):
        self.order=['Orbit']; self.guide=tag;self.route=token[0]
        path=B/'Checks'/(tag+'.json')
        src=read(path);d=src['data']
        assert src['status']=='ok'and d['AtReturn']and all(d['assertions'].values())
        self.hz=round(d['frames']/d['seconds']);assert self.hz in(30,60)
        self.meta={'trace_sha256':digest(path)}
        self.rounds=len(d['activations'])
        self.loaded=d['activations'][0]['remaining']+1
        self.auxiliaries=d.get('AuxHits',0)
        self.video=width>0
        self.hud=not quiet
        keys=collections.defaultdict(list)
        for n,act,k,*values in d['keys']:
            assert act in ('press','release')
            keys[n].append(command(k,values[0]if act=='press'else None))
        for part in d['activations']:
            if 'arrived'not in part:raise AssertionError('missing confirmation')
        self.decks={'Orbit':(dict(keys),d['frames'])}
        self.axis_points={};self.offsets={'Orbit':offset}
        self.primer=None;self.primed=[];self.sparse=True;self.markers=[];self.current=None;self.follow={};self.readback=set()
        self.offset=0;self.cursor=-1;self.missed=[];self.order_errors=[]
        self.limit=4+math.ceil(d['frames']/self.hz)
        self.stage='Orbit';self.active=set();self.transition_releases=[]
        self.frames=collections.OrderedDict();self.planned={};self.starts={};self.ack=None
        self.receipts=0;self.read_pilot=False
        picks={v:'Orb_'+k for k,v in d['images'].items()}
        # Keep individual projectile, recoil, location, impact, fracture, rescue and return frames.
        if not picks:
            for i,event in enumerate(d['activations'],1):
                f=event['fired'];t=event['arrived']
                for k,s in [('Ready',f-int(1.1*self.hz)),('Power',f-2),('Launch',f+1),
                        ('Transit',f+int((t-f)*.6)),('Hit',t+2),('Shock',t+6),('Fall',t+self.hz),('Break',t+int(1.6*self.hz))]:
                    picks[s]='Orb_S'+str(i)+'_'+k
        if more:
            for i,event in enumerate(d['activations'],1):
                for sec in [-1.337,-.381,-.201,.061,.147,.315,.395,.487,.574,.725,.815,.90,1.099,1.308,1.444,1.648,1.93,2.109,2.392,2.617,2.867]:
                    tick=event['fired']+round(self.hz*sec)
                    picks.setdefault(tick,'Orb_'+str(i)+'_'+str(tick))
        self.shots={'Orbit':picks}
        self.exposed={};self.d3d12=self.video;self.width=width
        self.s=Session(revision,token,'Orbit',self.limit,self.hz)
        self.s.render=(width,width*9//16)if self.video else None
        self.s.gpu_details=self.video
    def material(self,cmds,world,index,frame):
        rows,key=super().material(cmds,world,index,frame)
        if world=='Orbit' and frame in self.readback:
            if index<4 or index%self.hz==0 or index in self.shots[world] or index>=self.decks[world][1]-4:
                rows=rows[:2]+monitor(HERO,*SUIT,'AtReturn','Rescued','Reentered','Downed','FleetOver','FleetScore','OfflineCount','ShieldLoss','RaidWave','Life','Checkpoint','TestVisit')+monitor(GUN,*POWER)+monitor(RELAY,*EXTRA)+rows[2:]
        return rows,key
    def score(self):
        raw=list(self.frames.values())
        unique=lambda k:list(dict.fromkeys(r[k] for r in raw if k in r))
        measure={k:unique(k)for k in ('Checkpoint','TestVisit','RaidWave','ShieldLoss','FleetOver','FleetScore','OfflineCount','Rescued','AtReturn','Reentered','Downed',*SUIT,*POWER,*EXTRA)}
        status=read(self.s.out/'process.json')
        def yes(k):return True in measure[k]
        def high(k):return max(measure[k]or[-1])
        verdict=dict(native_status=status['rc']==0,isolated=measure['TestVisit']==[True]and status['project_markers_preserved'],
            received=not self.missed and not self.order_errors,all_waves=[1,2,3,4]==[i for i in measure['RaidWave']if i>0],
            boarded=high('BastionVisits')>=1 and yes('OnBastion'),
            magazine=self.rounds in (3,5) and self.loaded in (3,5) and measure['Spent']==list(range(self.rounds+1)) and measure['Remaining']==[self.loaded-j for j in range(self.rounds+1)] and high('Strikes')==self.rounds,
            pair=high('FlagHits')==high('VanguardSunk')==high('BastionFrigates')==2 and high('AuxHits')==self.auxiliaries,
            credit=high('BastionCredited')==sum(high(k)for k in ('MachineHits','CoreHits','NodeHits')) and high('BastionTotal')==high('Points')==sum(high(k)for k in ('MachineHits','CoreHits','NodeHits','SquadHits','FlagHits','AuxHits')),
            closed=13<=high('FleetScore')==high('OfflineCount')<=16 and yes('FleetOver'),
            alive=not yes('Downed'),freed=yes('Rescued')and yes('Reentered')and yes('AtReturn'))
        print(measure,verdict,flush=True)
        save(self.s.out/'battery.json',dict(observed=measure,passed=verdict))
        return all(verdict.values())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('rev');p.add_argument('token');p.add_argument('tag')
    p.add_argument('--width',type=int,default=0);p.add_argument('--offset',type=int,default=3)
    p.add_argument('--more',action='store_true');p.add_argument('--source',choices=['Stage','Tests','Apogee','Live'],default='Stage')
    p.add_argument('--live-project',action='store_true')
    args=p.parse_args()
    source=(B.parent if args.source=='Live'else B/'Apogee/Stage' if args.source=='Apogee' else B/'Bastion'/args.source)/'PolarShift_R4'
    snapshot_from(args.rev,source)
    rec=Battery(args.rev,args.token,args.tag,args.width,args.offset,args.more)
    if args.live_project:
        assert args.source=='Live'and source.resolve()==B.parent/'PolarShift_R4'
        game=source/'PolarShift.uproject'
        assert game.is_file() and digest(game)==digest(rec.s.project)
        # UE loads the actual editable project's map, with the temporary save, log
        # and graphics output redirected under this specific test's own user directory.
        rec.s.project=game
        rec.s.markers=[source/'Saved/SaveGames'/name for name in ('PolarShiftR4_Visit.sav','PolarShiftR4_Verification.sav')]
        rec.s.before={f:digest(f)if f.exists()else None for f in rec.s.markers}
        save(rec.s.out/'markers.json',{str(f):h for f,h in rec.s.before.items()})
        save(rec.s.out/'live.json',dict(project=str(game),snapshot_sha256=digest(rec.s.root/'freeze.json'),export=str(rec.s.user)))
    rec.play()
    if args.live_project:snapshot_from(args.rev,source)
    if not rec.score():raise SystemExit(2)
