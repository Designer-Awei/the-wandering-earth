"""UE -game with variable DeltaSeconds (no benchmark, time dilation, fixed FPS or skip).
Use the game's stock frame limiter and an authentic C2→3 local checkpoint with L,
then observe 07A→airlock. The 7-world separate replay tests the uninterrupted route.
No desktop keystrokes, network, PII, save editing, video recording or source changes.
"""
from pathlib import Path
import sys
B=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(B/'Ground/B4'))
sys.dont_write_bytecode=True
import standalone as env
from play_native import FRAME,SAMPLE,value
from standalone import *
import gzip,csv,statistics
def open_game(s,options):
    assert s.script.file.as_posix().isascii() and s.script.file.is_file()
    # Stock settings from DefaultEngine.ini, with no scaling overrides.
    flags=['-game','-RenderOffscreen','-NoSound','-PSQuality','-SaveToUserDir',
      '-UserDir='+s.user.as_posix()+'/','-NoLiveCoding','-NoSplash','-unattended','-NoP4',
      '-NoAnalytics','-NoAssetRegistryCache','-NoCrashDialog','-NoLoadingScreen','-NoAutoSave',
      '-NoSourceControl','-NoScreenMessages','-NoLogThread','-stdout','-FullStdOutLogOutput',
      '-abslog='+s.log.as_posix(),'-csvCaptureFrames='+str(options.frames),'-ExitAfterCsvProfiling',
      '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False',
      '-csvExecCmds=r'+str(options.period)+':exec '+s.script.file.as_posix(),
      '-NoGamepad','-NoHMD','-NoRemoteControl','-NoOSC','-NoSteam','-D3D12','-Windowed','-ForceRes',
      '-ResX='+str(options.width),'-ResY='+str(options.width*9//16)]
    if options.fixed:
        assert options.photos and options.ordinary and not options.sparse and not options.reenter
        flags+=['-UseFixedTimeStep','-FixedSeed','-FPS=30']
    if options.trace:
        target=s.out/'Ride.utrace'
        assert target.resolve().is_relative_to(s.out) and not target.exists()
        assert shutil.disk_usage(target.parent).free>30*2**30
        # The TraceLog writer on this UE build narrows TCHARs to bytes.
        # Stage inside an owned, empty ASCII temp directory; SaveGames
        # and other QA artifacts remain under the project workspace.
        tmp=Path(tempfile.gettempdir()).resolve()
        folder=Path(tempfile.mkdtemp(prefix='PolarLiftTiming_',dir=str(tmp))).resolve()
        assert folder.parent==tmp and folder.as_posix().isascii() and ' ' not in folder.as_posix()
        s.timing=folder/'Ride.utrace'
        flags+=['-trace=cpu,frame,gpu,bookmark,rendercommands,rhicommands','-tracefile='+s.timing.as_posix(),'-NoTraceTail']
    # Read-only comparison of synchronization strategies. Flags affect only
    # this independent Unreal process, never the game or engine .ini files.
    if options.sync:
        mode={'previous':'r.GTSyncType=1','wait':'r.OneFrameThreadLag=0',
            'present':'r.D3D12.PresentOnSubmissionThread=1','half':'t.MaxFPS=60',
            'offscreen':'r.FinishCurrentFrame=1','fence':'r.GTSyncType=2'}[options.sync]
        flags+=['-ini:Engine:[SystemSettings]:'+mode]
    if options.mix:
        flags.remove('-NoSound')
        # Use the normal engine audio thread and codecs. Send it to the UE
        # non-realtime sink so the isolated test never changes desktop audio.
        flags+=['-NonRealtimeAudio','-AudioMixer']
    if options.profile:flags.append('-csvGpuStats')
    if options.allocator:
        flags+=['-ini:Engine:[SystemSettings]:r.GPUSkin.BoneTransformAllocationMode=0']
    if options.compute:
        flags+=['-ini:Engine:[/Script/Engine.RendererSettings]:r.SkinCache.CompileShaders=1']
    if options.trial:
        trial=B/'LiftIntake/Build/Sim/PolarShift.uproject'
        assert trial.is_file()
        assert not (trial.parent/'Saved/SaveGames/PolarShiftR4_Visit.sav').is_file()
        s.project=trial
    if options.ordinary:
        assert options.trial and s.project.resolve()==(B/'LiftIntake/Build/Sim/PolarShift.uproject').resolve()
        assert s.slot=='PolarShiftR4_Visit.sav' and s.user.resolve().is_relative_to(ROOT/'Game')
        assert (s.user/'Saved/SaveGames'/s.slot).is_file()
        assert '-SaveToUserDir' in flags
        flags.remove('-PSQuality')
    args=[str(UE),str(s.project),*flags]
    save(s.out/'launch.json',dict(entry='project setting',title=s.project.name,
        test=s.token,frames=options.frames,period=options.period,flags=flags,revision=s.root.name,
        sha256=digest(s.root/'freeze.json')))
    info=subprocess.STARTUPINFO();info.dwFlags|=subprocess.STARTF_USESHOWWINDOW;info.wShowWindow=subprocess.SW_HIDE
    rd,wr=pipe_to_logs()
    s.start=time.monotonic()
    with wr:
        s.process=subprocess.Popen(args,cwd=s.project.parent,creationflags=subprocess.CREATE_NO_WINDOW,
          startupinfo=info,stdin=subprocess.DEVNULL,stdout=wr,stderr=subprocess.STDOUT)
    print('UE 5.9 fixed 30 Hz' if options.fixed else 'UE 5.9 variable Hz',s.token,s.process.pid,flush=True)
    return rd

class Run:
    def __init__(self,opt):
        assert 60<=opt.frames<=15000 and 1<=opt.period<=8
        self.opt=opt
        s=self.job=Session(opt.revision,opt.token,'Road',600,hz=30)
        src=ROOT/'Records'/opt.guide/'visit3_03.sav'
        assert src.resolve().is_relative_to(ROOT/'Records') and src.stat().st_size>999
        original=read(src.parent/'meta.json')
        assert original['complete']
        saved=next(row['journal'] for row in original['maps'] if row['ch']==3)
        assert saved['Visit']==3 and saved['LiftPass']==1 and not saved['LiftReceipts']
        if opt.ordinary:
            assert opt.trial and opt.revision=='B4Final04'
            isolated=B/'LiftIntake/Build/Sim'
            assert isolated.resolve()==isolated and isolated.is_dir()
            assert not (isolated/'Saved/SaveGames/PolarShiftR4_Visit.sav').exists()
            runtime={key:h for key,h in read(s.root/'freeze.json')['inputs'].items()if key.startswith('PolarShift_R4/')}
            assert len(runtime)==1800
            for name,h in runtime.items():
                f=isolated/Path(name).relative_to('PolarShift_R4')
                assert f.resolve().is_relative_to(isolated)and digest(f)==h,name
            s.slot='PolarShiftR4_Visit.sav'
            if opt.reenter:
                assert re.fullmatch('[AB][A-Za-z0-9_]{2,24}',opt.reenter)
                previous=s.out.parent/opt.reenter
                info=read(previous/'journey.json')
                assert info['rc']==0 and all(info['checks'].values())
                src=previous/'User/Saved/SaveGames'/s.slot
                assert src.resolve().is_relative_to(ROOT/'Game') and info['after']==digest(src)
            paths=[v/'Saved/SaveGames'/s.slot for v in [isolated,B.parent/'PolarShift_R4']]
            s.before.update({v:digest(v)if v.exists()else None for v in paths})
        self.slot=s.user/'Saved/SaveGames'/s.slot
        self.slot.parent.mkdir(exist_ok=True,parents=True)
        assert not self.slot.exists()
        shutil.copy2(src,self.slot)
        self.checkpoint=digest(src)
        self.visits=[];self.keys={};self.observations=[];self.history=[]
        self.images={}
        self.silence=None;self.pulses=[]
        self.frame=None;self.last=-1;self.previous=None;self.start=0.;self.map='';self.warmed=0;self.lens=-1
        self.rec={};self.transition=[];self.efforts=[];self.watch=0.;self.lastSample=-1
    def header(self):
        return monitor(COMMON,ACK)
    def select(self,buttons):
        target=dict.fromkeys(buttons.split(),1.)
        turn=[command(k)for k in self.keys if k not in target]+[command(k,x)for k,x in target.items() if self.keys.get(k)!=x]
        if turn:self.history.append([self.frame,self.map,turn])
        self.keys=target
        return turn
    def issue(self,world):
        # Only UE getall, optional labeled still frames and native key edges are used.
        hdr=self.header()
        if world!=self.map:
            self.visits.append([world,self.frame])
            self.map=world;self.previous=None;self.rec={};self.warmed=0
            print('New world',self.frame,world,flush=True)
        d=self.rec;self.warmed+=1
        req=[];buttons=''
        if world=='Road':
            req=monitor(HERO,'Chapter','HasSave','SavedVisit','OpTime')
            if d.get('HasSave')and 1.45<d.get('OpTime',0.)<2.22:buttons='F10' if self.opt.reenter else 'L'
            if self.opt.ordinary:req+=monitor(HERO,'TestVisit')
        elif world=='LFT':
            req=monitor(RIDER,'RideStage','B4Time','FlightTime','LensIndex')
            st=d.get('RideStage',-1);sec=d.get('B4Time',0.)
            ft=d.get('FlightTime',0.)
            if st!=self.previous:
                print('Stage',st,round(sec,3),round(ft,3),self.frame,flush=True)
                self.transition.append([self.frame,st,sec,ft]);self.previous=st;self.start=sec
            age=sec-self.start
            if st==0:
                req+=monitor(RIDER,'B4Ticket','B4Linked','Reachable')
                if sec>1.5:buttons='E'if d.get('Reachable')else'W'
            if st==1:buttons='SpaceBar'if age>1.1 else''
            if st==2:
                req+=monitor(RIDER,'Harness','PullReady')
                if age<.36 or 1.0<age<1.69 or age>2.65:buttons='SpaceBar'
            if st==3 and age>3.69:buttons='V'
            if st==4:
                scheme=[(1.47,'One'),(3.65,'Two'),(6.15,'Three'),(8.12,'V'),(12.7,'C'),(15.15,'V'),
                    (21.28,'Two'),(23.87,'V'),(26.,'Two'),(31.12,'V'),(32.18,'One'),(34.84,'Three'),(38.5,'V')]
                if self.opt.sparse:
                    done=getattr(self,'inflight',0)
                    if done<len(scheme) and ft>=scheme[done][0]:
                        self.inflight=done+1
                        self.hold_camera=(scheme[done][1],sec+.34)
                    if hasattr(self,'hold_camera') and sec<self.hold_camera[1]:buttons=self.hold_camera[0]
                else:
                    for t,entry in scheme:
                        if t<=ft<t+.425:buttons=entry;break
            if st==5:
                req+=monitor(RIDER,'ArrivalDoor')
                if age>.53 and age<1.34:buttons='E'
                if age>4.36 and d.get('ArrivalDoor',0.)>=.9999:buttons='E'
            if st==7:
                req+=monitor(RIDER,'B4Local','B4Messages','B4Inside','B4Leaving','B4Transfers')
                if .4<age<.56:buttons='SpaceBar'
                if .64<age<.85:buttons='LeftControl'
                if .9<age<1.36:buttons='F'
                if age>1.68:buttons='W'
        elif world=='Orbit':
            req=monitor(HERO,'Checkpoint','B4Received','SavedVisit','NearHatch','InSpace','OpTime')
            cp=d.get('Checkpoint',0)
            if cp>=4:buttons='F'
            elif d.get('NearHatch'):buttons='F E'
            elif d.get('OpTime',0.)>.37:buttons='W'
            if self.warmed%40>0 and cp>=4:req=monitor(HERO,'Checkpoint','OpTime')
        if self.warmed<=4 or (self.opt.deep and self.warmed%24==0):
            req+=monitor('CapsuleComponent','RelativeLocation')
            req+=monitor('CharacterMovementComponent','MovementMode')
        if self.opt.photos and world=='LFT' and self.warmed>3:
            for tag,stage,second in [('Aisle',0,5.31),('Settled',2,.65),('Harness',2,3.85),('Jets',4,2.32),('Shuttle',4,13.13),('Window',4,18.57),('FaceA',4,28.28),('FaceB',4,28.93),('FaceC',4,29.33),('FaceD',4,30.04),('Ring',4,40.39),('Berth',5,3.92),('Rising',6,2.52),('Inside',7,1.57),('Transit',7,4.29),('Bay',7,5.62)]:
                if st!=stage or tag in self.images:continue
                clock=ft if stage==4 else age
                if second<=clock<=second+.34:
                    req.append('Shot filename=QA_'+tag+'.png -nosuffix')
                    self.images[tag]=dict(frame=self.frame,st=st,sec=sec,mpc=ft,lens=d.get('LensIndex'))
                    break
        edges=self.select(buttons)
        # GETALL iterates every UObject once per requested attribute. In the
        # timing run leave the game unobserved between lens and flight events.
        # Frame boundary notifications come from the UE CSV system itself.
        if self.opt.sparse and world=='LFT':
            periods=0
            if st==4 and .23<ft<41.23 and not self.opt.photos:
                # Wake ahead of all three stations, every key press and berth.
                # No writes to the game clock or simulated DeltaSeconds.
                next_event=next(q for q in [1.47,3.65,6.15,8.12,12.7,13.88,15.15,21.28,23.26,23.87,26.0,31.12,32.18,33.72,34.84,38.50,41.30] if ft<q)
                periods=min(1.15,max(0.,(next_event-ft)/.76-.345))
                if buttons:periods=min(.105,periods)
            if st==7:
                if .20<age<1.68:req=monitor(RIDER,'RideStage','B4Time')
                if 1.7<age<5.48:
                    periods=max(0.,5.54-age)
                if age>=5.48:req=monitor(RIDER,'RideStage','B4Time')
            # Deliver every key transition in a monitored command. Otherwise
            # CSV can see its boundary line before exec reads the input file.
            # A CSV header is decoded before its own property values. After a
            # quiet span, wait for a complete observation before going quiet
            # again so camera keys cannot step across an unobserved interval.
            recent=self.observations and self.observations[-1]['frame']==self.frame-self.opt.period
            if periods>=.098 and not edges and recent:
                self.silence=(self.frame,None,periods,hdr+req)
                self.pulses.append([self.frame,st,sec,ft,periods,edges])
                self.job.script.set(edges)
                return
        self.job.script.set(hdr+req+edges)
    def note(self):
        if 'world'not in self.fresh:return
        self.observations.append(self.fresh)
        self.rec.update(self.fresh)
        if self.frame-self.last>=500:
            self.last=self.frame
            save(self.job.out/'progress.json',dict(frame=self.frame,state=self.rec,visits=self.visits))
    def trace(self,line):
        found=FRAME.search(line)
        if found:
            if self.frame is not None:self.note()
            self.frame=int(found.group(1))
            now=time.monotonic()
            self.fresh=dict(frame=self.frame,wall=round(now-self.job.start,6))
            if self.silence:
                mark,deadline,delta,resume=self.silence
                if deadline is None and self.frame>mark:
                    self.job.script.set([])
                    self.silence=mark,now+delta,delta,resume
                elif deadline is not None and now>=deadline:
                    self.job.script.set(resume)
                    self.silence=None
            return
        if self.frame is None:return
        packet=SAMPLE.search(line)
        if not packet:return
        owner,level,q=[x.decode()for x in packet.groups()[:3]]
        if not q.startswith((HERO+'_',RIDER+'_','PlayerController_')):return
        world=level[2:];key=q.split('.')[-1]
        if owner==COMMON and key==ACK:
            self.fresh['world']=world
            self.issue(world)
        elif self.map==world:
            self.fresh[key]=value(packet.group(4))
    def play(self):
        s=self.job
        try:
            s.script.set(self.header())
            rd=open_game(s,self.opt)
            with rd:
                for line in rd:
                    self.trace(line)
                    if time.monotonic()-s.start>615.:raise TimeoutError('Run exceeded its QA horizon')
            rc=s.finish()
            if self.opt.trace:
                tmp=Path(tempfile.gettempdir()).resolve()
                f=s.timing
                assert f.is_file() and f.stat().st_size>2048 and f.resolve()==f and f.name=='Ride.utrace'
                assert f.parent.parent==tmp and re.fullmatch('PolarLiftTiming_[a-zA-Z0-9_-]+',f.parent.name)
                out=s.out/'Ride.utrace'
                assert not out.exists() and out.resolve().is_relative_to(s.out)
                shutil.copyfile(f,out)
                assert digest(out)==digest(f)
                save(s.out/'tracecopy.json',dict(sha256=digest(out),size=out.stat().st_size,source=f.parent.name))
                f.unlink()
                if not any(f.parent.iterdir()):f.parent.rmdir()
            if self.frame is not None:self.note()
            with gzip.open(s.out/'native.jsonl.gz','wt',encoding='utf8')as c:
                for r in self.observations:c.write(json.dumps(r,separators=(',',':'))+'\n')
            summary=report(s.out,self.observations,self.visits,self.transition)
            if self.opt.photos:
                for tag,obs in self.images.items():
                    image=next(s.user.rglob('QA_'+tag+'.png'))
                    obs.update(sha256=digest(image),image=image.relative_to(s.out).as_posix())
                summary['visuals']=self.images
            summary.update(unobservedWindows=self.pulses,rc=rc,actions=self.history,prior=self.checkpoint,after=digest(self.slot))
            trace=s.log.read_text('utf8',errors='replace')
            actual=re.findall(r'CSVEvent "Cmd: (Input\.[^"]+)" \[Frame (\d+)\]',trace)
            wanted=[(q,f+self.opt.period)for f,_,keys in self.history for q in keys]
            seen=[(q,int(f))for q,f in actual]
            summary['deliveries']=dict(expected=wanted,observed=seen,exact=seen==wanted)
            summary['checks']['keysReceived']=[q for q,f in seen]==[q for q,f in wanted]
            if self.opt.reenter:
                ranks=[name for name,frame in self.visits]
                assert self.opt.ordinary and 'LFT'not in ranks
                summary['checks']={k:v for k,v in summary['checks'].items()if k in ('control','ticket','keysReceived')}
                summary['checks'].update(direct=ranks==['Road','Orbit'],sameReceipt=summary['prior']==summary['after'])
            if self.opt.ordinary:
                readback=[r for r in self.observations if r.get('world')=='Road' and r.get('TestVisit') is False and r.get('HasSave')]
                summary['checks'].update(slot=any(r.get('SavedVisit')==(4 if self.opt.reenter else 3)for r in readback))
                if not self.opt.reenter:summary['checks']['advance']=summary['after']!=summary['prior']
                summary.update(verificationSlot=False,userFolder=str(s.user),project=str(s.project))
            if self.opt.sparse and not self.opt.reenter:
                summary['checks']['allCamerasSent']=getattr(self,'inflight',0)==13
            if self.opt.mix:summary['checks']['mixer']="platform API: 'NonRealtime'" in trace and 'render mode: NonRealtime'in trace
            save(s.out/'journey.json',summary)
            print(summary['checks'],summary.get('flight'),flush=True)
            assert not rc and all(summary['checks'].values())
        finally:
            if hasattr(s,'process') and s.process.poll()is None:
                s.process.terminate();s.process.wait(timeout=25)
            s.script.clean()


def report(root,rows,maps,transition):
    stages=[r[1]for r in transition if r[1]>=0]
    lift=[r for r in rows if r['world']=='LFT'and 'RideStage'in r]
    fly=[r for r in lift if r['RideStage']==4 and 'FlightTime'in r]
    landing=[r for r in lift if r['RideStage']==5]
    orbit=[r for r in rows if r['world']=='Orbit'and 'Checkpoint'in r]
    tests=dict(order=[q[0] for q in maps][:3]==['Road','LFT','Orbit'],
               stages=stages==list(range(8)),
               linked=any(q.get('B4Linked') and q.get('B4Ticket')for q in lift),
               clock=bool(fly)and all(a['FlightTime']<=b['FlightTime']for a,b in zip(fly,fly[1:])),
               cameras={q.get('LensIndex')for q in fly}>={0,1,2,3},
               berth=bool(landing)and 41.95<=landing[0]['FlightTime']<42.18,
               eightMessages=bool(lift)and max(r.get('B4Messages',0)for r in lift)==8,
               ticket=any(r.get('B4Received')and r.get('InSpace') and r.get('SavedVisit')==4 for r in orbit),
               control=any(r['Checkpoint']>=4 for r in orbit))
    stats={'states':transition,'visits':maps,'checks':tests,'samples':len(rows)}
    if not fly or not landing:return stats
    f0=fly[0];l0=landing[0]
    stats['time']={'active':l0['B4Time']-f0['B4Time'],'wall':l0['wall']-f0['wall'],'mpc':l0['FlightTime'],'frames':l0['frame']-f0['frame']}
    boosts=[]
    for fence in [13.88,23.26,33.72]:
        q=next(r for r in fly if r['FlightTime']>=fence)
        boosts.append(dict(station=fence,world=q['B4Time']-f0['B4Time'],wall=q['wall']-f0['wall'],frame=q['frame']))
    stats['boost']=boosts
    samples={}
    csv.field_size_limit(64*1024*1024)
    candidates=list(root.rglob('Profile*.csv'))
    if not candidates:return stats
    profile=max(candidates,key=lambda p:p.stat().st_size)
    with profile.open(encoding='utf-8-sig',errors='replace')as f:
        table=csv.reader(f)
        fields=next(table)
        columns={k:fields.index(k)for k in ['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','RHI/DrawCalls','RHI/PrimitivesDrawn'] if k in fields}
        for n,row in enumerate(table):
            try:q={k:float(row[i])for k,i in columns.items()}
            except (ValueError,IndexError):continue
            if not q.get('FrameTime',0.)>0.:continue
            samples[n]=q
    if not samples:return stats
    def pct(data,rate):
        if not data:return None
        values=sorted(data)
        return round(values[min(len(values)-1,math.ceil(rate*len(values))-1)],4)
    def section(lo,hi):
        selected=[(i,data)for i,data in samples.items()if lo<=i<hi];dt=[d['FrameTime']for i,d in selected]
        if not dt:return None
        return dict(frames=len(dt),first=lo,last=hi-1,mean=round(statistics.mean(dt),4),fps=round(1000./statistics.mean(dt),3),p50=pct(dt,.5),p95=pct(dt,.95),
            p99=pct(dt,.99),peaks=sorted(((d['FrameTime'],i)for i,d in selected),reverse=True)[:10],
            over_33=sum(x>100./3. for x in dt),over_50=sum(x>50. for x in dt),
            medians={k:pct([d[k]for i,d in selected],.5)for k in columns})
    stats.update(flight=section(f0['frame'],l0['frame']),operational=section(lift[0]['frame']+60,lift[-1]['frame']-1),
        profiler=profile.name,byPhase={str(a[1]):section(a[0],b[0]) for a,b in zip(transition,transition[1:]) if a[1]>=0},
        cameraCuts=[[r['frame'],r.get('LensIndex'),r['FlightTime']]for j,r in enumerate(fly)if j==0 or r.get('LensIndex')!=fly[j-1].get('LensIndex')],
        shotSwitches=0)
    return stats
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('revision')
    parser.add_argument('token')
    parser.add_argument('--width',type=int,choices=[1280,1600,1920,2560],default=1600)
    parser.add_argument('--frames',type=int,default=10800)
    parser.add_argument('--period',type=int,default=4)
    parser.add_argument('--guide',default='Axis02/APrime3Cool')
    parser.add_argument('--allocator',action='store_true',help='Temporary 5.9 buffer diagnosis in the disposable copy')
    parser.add_argument('--compute',action='store_true')
    parser.add_argument('--sync',choices=['previous','wait','present','half','offscreen','fence'])
    parser.add_argument('--trace',action='store_true',help='Write a local UE Insights CPU and RHI trace to this specific QA run')
    parser.add_argument('--mix',action='store_true',help='Full audio mixer with engine non-realtime endpoint, silent on desktop')
    parser.add_argument('--trial',action='store_true')
    parser.add_argument('--fixed',action='store_true',help='30 Hz simulation for capture-only interactive timecode. Not a performance capture.')
    parser.add_argument('--ordinary',action='store_true',help='Only in private Sim, in a separate new user directory. Exercise normal save slot.')
    parser.add_argument('--reenter',help='Reopen the untouched result of a prior ordinary test with F10.')
    parser.add_argument('--profile',action='store_true')
    parser.add_argument('--photos',action='store_true')
    parser.add_argument('--sparse',action='store_true',help='Leave gap between nonessential observer pulses during flight and drift')
    parser.add_argument('--deep',action='store_true',help='Extra component samples every 24 queries, for alignment only. Increases CPU cost in standalone.')
    args=parser.parse_args()
    assert not args.reenter or (args.ordinary and args.trial)
    Run(args).play()

