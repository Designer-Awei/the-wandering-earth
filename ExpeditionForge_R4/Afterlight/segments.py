"""Additional route verification. Local UE input in an isolated verification save directory."""
import math,tour,playtest,shutil
from tour import *
import play_native as native
GUIDES={'A':'BatteryFlight01/AOrbitCool','B':'BatteryApogeeEnd/BThroughDirectCore'}
VARS='TagEye TagFrame GlassChoice GlassPinned GlassTurn GlassTracking'.split()
EXAM='TargetSpot LookHeading LookAngle CleanView ChartWithin ExitWithin GarageWithin CourseRate CourseStable CourseSelect CourseActual CourseAim SavedArc InBriefing FreezePose CanSync InSpace NearHatch CaptureAge InnerClear OuterClear VoiceCode VoiceAge HoldUse ObjectiveRange Stowed InReach DriftSpeed Braking TooQuick FlightHold Recapture BackedOff PhotoBusy Rescued PhotoLocked PhotoSteady PhotoKey PostcardOpen PhotoNotice PhotoResult PrintsHere'.replace(' BackedOff','').split()
PLAN={'Loss':('Breach',1484,[234,286,330,390,451,539,618,720,810,899,980,1051,1153,1190,1202,1225,1280,1330,1401,1473]),
      'AccessB':('Breach',1072,[521,522,883,891,893,897,901,911,922,931,942,964,977,997,1015,1036,1046,1056]),
      'SeatTurn':('LFT',290,[79,100,119,129,133,137,141,149,165,173,183,211,229,237,247,252,258,267,277]),
      'Access':('Breach',710,[512,521,526,532,536,541,552,565,581,590,596,605,621,642,651,658,661,675,688,692,696,705]),
      'Read':('Breach',469,[221,232,252,267,287,305,312,333,349,362,378,398,422,455]),
      'Sightline':('Orbit',403,[86,122,151,176,183,184,185,186,187,188,192,205,238,254,285,293,294,296,299,300,311,343,375,393]),
      'Portal':('Orbit',174,[31,45,57,84,116,138,165]),
      'SeatMap':('Descent',147,[12,24,35,45,58,71,84,95,134,144]),
      'Board':('LFT',157,[31,42,59,73,94,105,121,142]),
      'Relay':('Orbit',770,[455,546,562,606,613,623,638,655,664,676,687,701,718,732,746,761]),
      'TrimBook':('Core',766,[640,665,671,675,690,707,720,746,764]),
      'Resume':('Road',360,[29,43,68,80,92,98,102,104]),
      'Helm':('Core',836,[76,221,224,493,604,657,665,667,668,671,675,684,688,690,694,701,718,732,749,759,771,778,779,782,786,790,799,806,811,822]),
      'Bypass':('Breach',1011,[38,227,265,311,394,443,481,512,519,521,523,531,557,621,737,823,882,890,893,894,901,924,938,964]),
      'Hatch':('Orbit',496,[22,45,66,77,86,99,110,115,128,132,148,157,169,185,199,206,217,224,259,293,335,368,422,450,473,486]),
      'Map':('Breach',586,[42,121,220,266,270,311,326,343,374,403,440,463,502,521,540,554,564,580]),
      'Photo':('Orbit',2552,[423,555,621,690,1563,1678,1983,2180,2305,2314,2323,2350,2371,2390,2401,2421,2431,2440,2455,2468,2476,2499,2517,2536,2548])}
PLAN['Bearing']=('Descent',1687,[18,47,79,88,451,980,985,994,1008,1047,1081,1095,1110,1121,1138,1150,1182,1204,1229,1294,1335,1374,1437,1471,1493,1511,1534,1553,1570,1581,1602,1620,1640,1660,1685])
PLAN['Controls']=('Orbit',390,[29,45,61,77,95,114,128,153,171,188,204,224,247,269,299,312,331,355,375,388])
PLAN['RouteMap']=('Road',2334,[630,652,675,712,838,888,913,960,988,1014,1040,1105,1139,1192,1277,1325,1339,1355,1417,1502,1546,1572,1608,1701,1713,1741,1780,1915,2053,2084,2107,2140,2201,2275,2324])
def run(o):
    instrumentation(o.rev)
    standalone.PERMITTED=standalone.PERMITTED|{'Tab','F2','F4'}
    if o.type=='Controls':standalone.PERMITTED=standalone.PERMITTED|{'Three','Four','Five','Six','F5','F6'}
    if o.type=='RouteMap':EXAM.extend(['TruckX','TruckY','SavedBranch','CanPark','RoadSpeed','VehicleView','Driving'])
    if o.type=='Loss':EXAM.extend(['Life','WoundAge','Downed','InCut','BastionRelease'])
    if o.type=='Resume':EXAM.extend(['HasSave','SavedVisit','TestVisit','ContinueVisit','JumpQueued','HasBurn','InCut','LogFailed'])
    if o.type in ('Board','SeatTurn'):standalone.FIELDS[desk.RIDER]|=frozenset(['B4UseReady','ArrivalDoor','B4Paused','B4Ticket'])
    native.SAMPLE=re.compile(native.SAMPLE.pattern.replace(b'|CapsuleComponent|',b'|BP_PS_Visor_C|CapsuleComponent|'))
    standalone.FIELDS[VISOR]=frozenset(HUDV+VARS)
    standalone.FIELDS[standalone.HERO]|=frozenset(HERO_UI+EXAM)
    class Session(desk.Run):
        def material(self,cmds,world,index,frame):
            if o.video and index in self.shots[world]and index not in PLAN[o.type][2]and index%scene.hz:
                # Capture each intermediate frame without scheduling dozens
                # of state queries on the same frame. Key points still carry
                # both native controller and UI state.
                name=self.shots[world][index]
                self.exposed[frame]=dict(label=name,world=world,local=index)
                marker=standalone.FRAME_TAGS[frame%(len(standalone.FRAME_TAGS)-1)] if cmds else standalone.FRAME_TAGS[-1]
                return [marker]+cmds+['Shot filename='+name+'.png -nosuffix',standalone.FRAME_TAGS[0]],marker
            rows,label=super().material(cmds,world,index,frame)
            if frame in self.readback and (world==level or o.type=='Resume'):
                if o.type in ('Board','SeatTurn'):
                    queries=standalone.monitor(desk.RIDER,'B4UseReady','B4Paused','B4Ticket','B4Linked','Reachable','ArrivalDoor')
                else:
                    queries=standalone.monitor(standalone.HERO,*EXAM)
                    if not o.old:queries+=standalone.monitor(VISOR,*HUDV,*VARS)
                rows=rows[:2]+[q for q in queries if q not in rows]+rows[2:]
            return rows,label
    level,stop,stills=PLAN[o.type]
    rev=o.rev;tag=o.label
    if o.width:runner.device.free()
    scene=Session(rev,tag,GUIDES[tag[0]],o.width>0,o.width or 1920)
    s=scene.s
    if o.height:
        assert o.width in (1280,1920,2560,3840)and o.height in (720,1080,1440,2160)
        s.render=(o.width,o.height)
    try:
        commands={i:l[:]for i,l in scene.decks[level][0].items() if i<stop}
        def add(i,k,n,val=1.):
            commands.setdefault(i,[]).append(standalone.command(k,val))
            commands.setdefault(i+n,[]).append(standalone.command(k))
        if o.type=='Resume':
            commands={}
            add(37,'Enter',2);add(71,'Tab',15);add(103,'F10',1)
            name='PolarShiftR4_Verification.sav'
            src=B/'Ground/B4/Game/BatteryFlight03/ABefore/User/Saved/SaveGames'/name
            dst=s.user/'Saved/SaveGames'/name
            assert s.slot==name and src.is_file()and dst.resolve().is_relative_to(s.out.resolve())and not dst.exists()
            dst.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(src,dst)
            assert digest(dst)==digest(src)
        if o.type=='RouteMap':
            # Check the chart before and after each fork and while the truck
            # passes the threshold to the next surveyed waypoint.
            for i,n in [(651,33),(980,26),(1112,54),(1329,18),(1705,26),(2090,26)]:
                add(i,'Tab',n)
        if o.type=='Bearing':
            # Reach the return cabin normally and take the full 28 s trip.
            # Stay at the dismount point. Look back into the cabin, turn back,
            # wait out the former idle cycle, ask for the map, switch views and walk.
            commands={n:c for n,c in commands.items()if n<985}
            add(1084,'MouseX',6,286.)
            add(1141,'MouseX',6,-286.)
            add(1477,'Tab',27)
            add(1559,'V',3);add(1595,'V',3);add(1622,'W',59)
        if o.type=='Controls':
            commands={}
            for i,keyname in enumerate(('Three','Four','Five','Six','F5','F6')):
                add(31+16*i,keyname,3)
            add(144,'F1',3)
            for i,keyname in enumerate(('Three','Four','Five','Six','F5','F6')):
                add(170+14*i,keyname,3)
            add(261,'F1',4);add(289,'Tab',29);add(325,'W',48)
        if o.type=='Hatch':
            commands={}
            add(8,'W',144);add(15,'LeftShift',129)
            add(158,'F',22);add(191,'Tab',25);add(222,'F1',6);add(253,'F1',5)
            add(306,'MouseX',2,189.);add(311,'MouseX',2,-189.)
            add(438,'V',2);add(465,'V',3)
        if o.type=='SeatTurn':
            commands={n:s for n,s in commands.items()if n<130}
            commands[130]=[standalone.command('W')]
            add(143,'MouseX',6,286.);add(233,'MouseX',6,-286.);add(257,'E',3)
        if o.type=='Access':
            commands={n:s for n,s in commands.items()if n<=520}
            add(532,'MouseX',3,-121.);add(587,'MouseX',6,252.);add(649,'MouseX',6,-252.)
            add(691,'E',3)
        if o.type=='AccessB':
            commands={n:s for n,s in commands.items()if n<=892}
            add(905,'MouseX',3,-148.);add(946,'MouseX',6,252.);add(1005,'MouseX',6,-252.)
            add(1039,'E',3)
        if o.type=='Sightline':
            commands={}
            add(8,'W',124);add(15,'LeftShift',103);add(143,'F',33)
            add(183,'MouseX',6,286.)
            add(293,'MouseX',6,-286.)
        if o.type=='Loss':
            # The same pressure as the live game. No damage or retry states
            # are injected. Wait for the failure screen and press Continue.
            commands={};add(1200,'Enter',4)
        if o.type=='Read':
            add(247,'F2',5);add(317,'F2',5);add(352,'F2',5)
            add(375,'F1',6);add(406,'F1',5)
        if o.type=='Map':
            add(261,'Tab',47)
            add(375,'F1',6);add(406,'F1',5)
            add(473,'V',4);add(524,'V',5);add(535,'P',4);add(557,'P',4)
        if o.type in ('Portal','Board','SeatMap'):
            commands={}
            if o.type!='Board':add(14,'Tab',26)
            add(51,'F1',3);add(91,'F1',3)
            if o.type=='Portal':add(128,'F2',3);add(149,'F2',3)
        if o.type=='Relay':
            source=C/'Playtests/OrbitalKeys/dryshield.json'
            scene.meta['trace_sha256']=digest(source)
            keys=read(source)['data']['keys']
            commands={}
            for n,act,k,*vals in keys:
                if n<603:commands.setdefault(n,[]).append(standalone.command(k,vals[0] if act=='press' else None))
            add(607,'Tab',29);add(654,'F1',3);add(701,'F1',3)
        if o.type=='TrimBook':
            commands={n:s for n,s in commands.items()if n<680}
            add(681,'F1',3);add(729,'F1',4)
        if o.type=='Photo':
            # At the actual rendezvous stop: release the same controls,
            # settle normally, use K and check J without altering the pawn.
            # Direct load begins at rest in the connector. Use the verified
            # direct Orbit recording instead of the through-lift entry pose.
            source=B/'Checks/apogee-CinemaC.json'
            data=read(source)['data'];assert data['fixed_hz']==scene.hz==30
            scene.meta['trace_sha256']=digest(source)
            commands={}
            for n,act,k,*v in data['keys']:
                commands.setdefault(n,[]).append(standalone.command(k,v[0]if act=='press'else None))
            n=2335
            held=set()
            for f,ops in sorted(commands.items()):
                if f>=n:break
                for op in ops:
                    item,k=op.split()[:2]
                    if item=='Input.+key':held.add(k)
                    else:held.discard(k)
            commands={f:v for f,v in commands.items() if f<n}
            commands[n]=[standalone.command(k)for k in sorted(held)]
            add(2336,'F',42);add(2381,'K',13);add(2411,'K',63);add(2482,'J',34)
        if o.width and not o.old and o.video and o.type in ('Map','Sightline','Bearing'):
            bounds={'Map':(205,451),'Sightline':(81,349),'Bearing':(984,1686)}[o.type]
            stills=sorted(set(stills).union(range(*bounds)))
        if o.list:stills=list(map(int,o.list.split(',')))
        if o.extend:
            for item in o.extend.split(','):
                i,k,n=item.split('/');add(int(i),k,int(n))
        s.map=standalone.WORLDS[level];s.world=level
        scene.stage=level;scene.order=[level];scene.offsets={level:o.offset}
        scene.limit=math.ceil((stop+o.offset)/scene.hz)+1
        scene.decks={level:(commands,stop)};scene.axis_points={}
        scene.shots={level:{i:f'{o.type}_{i:04d}'for i in stills}}
        if o.type=='Resume':
            scene.order=['Road','Core']
            scene.offsets.update(Core=2);scene.decks['Core']=({},210)
            extra=[1,5,13,26,45,66,98,138,177]
            scene.shots['Core']={i:f'Restored_{i:04d}'for i in extra}
            stills=stills+extra
            standalone.save(s.out/'compatibility.json',dict(source='BatteryFlight03/ABefore',slot=name,hash=digest(src)))
        s.seconds=scene.limit
        runner.configure(s,o.pack,False)
        standalone.save(s.out/'control.json',dict(guide=GUIDES[tag[0]],revision=rev,hz=scene.hz,pictures=scene.shots[level],
            command_hash=scene.meta['trace_sha256'],issued_keys=commands,type=o.type,offset=o.offset,offsets=scene.offsets))
    except BaseException:
        s.script.clean();raise
    scene.play()
    proc=read(s.out/'process.json')
    seen=list(scene.frames.values())
    def uniq(k):
        out=[]
        for r in seen:
            if k in r and (not out or out[-1]!=r[k]):out.append(r[k])
        return out
    result=dict(native=(proc['rc']==0 and proc['project_markers_preserved'] and read(s.out/'TemporaryCleanup.json')['empty']),
        issues={k:v[:3] for k,v in proc['issues'].items() if k in ('script','failure','missing')and v},
        timely=not scene.missed and not scene.order_errors,images=len(list(s.out.glob('User/Saved/Screenshots/*/*.png'))),
        expected=len(stills)+(1 if o.type=='Photo'else 0) if o.width else 0,
        state={k:uniq(k) for k in ('Checkpoint','InSidePath','BypassStep','AtSwitch','ChartWithin','CourseSelect','SavedArc','GlassAlarm','GlassTurn','GlassPinned','GlassShown','GlassOccupied','GlassChoice','VoiceCode','Downed','PostcardOpen','Rescued','PrintsHere','PhotoKey','PhotoResult','PhotoBusy','FreezePose','InBriefing')})
    standalone.save(s.out/'Focus.json',result)
    if o.type=='Resume':
        assert list(scene.starts)==['Road','Core']
        assert True in uniq('TestVisit') and 7 in uniq('SavedVisit') and True in uniq('HasBurn') and True not in uniq('LogFailed')
    print(str(result)[:1153],flush=True)
    assert result['native']and not result['issues']and result['timely'] and result['images']==result['expected']
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('rev');p.add_argument('label');p.add_argument('type',choices=PLAN)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--height',type=int)
    p.add_argument('--video',action='store_true')
    p.add_argument('--list');p.add_argument('--extend');p.add_argument('--pack')
    p.add_argument('--old',action='store_true');p.add_argument('--offset',type=int,default=3)
    run(p.parse_args())
