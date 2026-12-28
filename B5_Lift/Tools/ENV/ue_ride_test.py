"""Local PIE regression for B4. Stimulates real keys, observes world state.
Run in a fresh editor process. This never writes pawn variables or seeks the sequence.
"""
import json,math,os,sys,traceback,time,statistics
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_assets import BASE,CACHE,load,MAT
import ride_spec as spec
import lift_path as flight
sub=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
game=u.GameplayStatics
out=Path(os.getenv('TWE_OUT',CACHE/'RideCheck'))
out.mkdir(exist_ok=True,parents=True)
width=int(os.getenv('TWE_WIDTH','1920'))
duration=float(os.getenv('TWE_UNTIL','43.4'))
cues=os.getenv('TWE_FRAMES','')
wanted={a:float(b) for a,b in (pair.split(':') for pair in cues.split(',') if pair)}
report=dict(stages=[],shots={},events=[],samples=[],checks={},ok=False)
def xyz(v):return [round(x,4) for x in (v.x,v.y,v.z)]
def rot(v):return [round(x,4) for x in (v.pitch,v.yaw,v.roll)]
def log(*args):u.log('TWE_RIDE '+' '.join(str(x) for x in args))
def timeline(player):
    q=player.get_current_time()
    return (q.time.frame_number.value+q.time.sub_frame)*q.rate.denominator/q.rate.numerator
def check(key,ok):
    report['checks'][key]=bool(ok)
    if not ok:raise AssertionError('Failed '+key)
def run():
    if not level.load_level(spec.MAP):raise RuntimeError('Cannot load '+spec.MAP)
    level.editor_set_game_view(True)
    u.AutomationLibrary.finish_loading_before_screenshot()
    for _ in range(17):yield
    sky=load(MAT+'/MPC_LFT_Altitude')
    panel=load('/Game/TWE/Gameplay/LFT/MPC_LFT_Cabin')
    level.editor_request_begin_play()
    for _ in range(420):
        yield
        world=sub.get_game_world()
        if world and game.get_player_pawn(world,0):break
    else:raise RuntimeError('PIE session did not open')
    pc=game.get_player_controller(world,0)
    pawn=game.get_player_pawn(world,0)
    cam=game.get_player_camera_manager(world,0)
    def cmd(value):u.SystemLibrary.execute_console_command(world,value,pc)
    for c in ('r.ScreenPercentage 100','r.VSync 0','r.HighResScreenshotDelay 12','DisableAllScreenMessages'):cmd(c)
    actors={a.get_actor_label():a for a in game.get_all_actors_of_class(world,u.Actor)}
    craft=game.get_actor_of_class(world,u.LevelSequenceActor)
    player=craft.sequence_player
    def get(k):return pawn.get_editor_property(k)
    def loc(k):return xyz(actors[k].get_actor_location())
    def scalar(k,bus=sky):return round(u.MaterialLibrary.get_scalar_parameter_value(world,bus,k),6)
    def press(k,down=True):
        c=('Input.+key ' if down else 'Input.-key ')+k
        cmd(c)
        report['events'].append([round(t,4),c])
        log('key',round(t,3),c)
    report.update(pawn=pawn.get_class().get_name(),viewport=list(pc.get_viewport_size()))
    check('Traveller',report['pawn']=='BP_LFT_Traveller_C')
    check('Unattended safe',not craft.playback_settings.auto_play)
    check('No cut track',not player.get_sequence().find_tracks_by_type(u.MovieSceneCameraCutTrack))
    check('Controls',not (pc.is_move_input_ignored() or pc.is_look_input_ignored() or craft.playback_settings.disable_movement_input))
    for _ in range(12):yield
    log('started',report['pawn'],report['viewport'],get('Gimbal'),get('LiftBar'),get('TripPlayer'))
    mixdown=os.getenv('TWE_MIXDOWN','')
    if mixdown:
        if '-deterministicaudio' not in u.SystemLibrary.get_command_line().lower():
            raise RuntimeError('Read the engine offline mixer only')
        log('Output',u.AudioMixerLibrary.stop_recording_output.__doc__[:143])
        log('Wav types',dir(u.AudioRecordingExportType)[:7])
        u.AudioMixerLibrary.start_recording_output(world,109.)
    begin=game.get_time_seconds(world)
    inputs=iter([(.09,'E',True),(.22,'E',False),(.46,'W',True)])
    instruction=next(inputs,None)
    substage='Far'
    clock0=time.monotonic()
    t=0.;lastseq=0.;s0=-1;lastsample=-.21;lastinfo=-1.2
    previous=None;lastcamera=None;dt=[];path=[];cooldown=0
    peak=0.;t0=0.;seated=0.;orbit=0.;frames=0;started=False;letgo=False
    target=pawn
    from sky_path import VIEWS
    views=[pawn]+[actors['View_'+name] for name,_,_ in VIEWS]
    switches=[(float(at),key) for at,key in (r.split(':') for r in os.getenv('TWE_LENSES','').split(',') if r)]
    report['switches']=[]
    release_key=None
    expected=0
    tap_started=-1.
    max_mount_error=0.
    seat_offset=None
    last_lens=0
    gaze=os.getenv('TWE_GLANCE','V')
    looking_at_flower=0;key_released=False
    exit_car=os.getenv('TWE_UNSEAT','0')=='1'
    after=iter([(.62,'E',True),(.753,'E',False),(4.647,'E',True)])
    floating=iter([(.49,'W',True),(2.093,'W',False),(2.781,'F',True),(3.179,'F',False),
        (3.369,'W',True),(9.171,'W',False)])
    next_after=next(after,None)
    next_float=next(floating,None)
    off_key=None;coasting=None;held=False
    eyes=os.getenv('TWE_LOOK','0')=='1'
    offsets=[]
    keys=iter([(17.33,'Right',True),(17.96,'Right',False),(18.97,'V',True),(19.03,'V',False),(19.86,'Down',True),(20.23,'Down',False),(20.68,'V',True),(20.78,'V',False)])
    look_key=next(keys,None)
    # Exercise processed device axes through PlayerController, exactly like
    # the key tests. Mouse deltas are counts, not a per-second turn rate.
    mouse_test=os.getenv('TWE_RIDE_AXES')=='1'
    devices={2:('MouseY',-66,4),4:('MouseX',20,9),7:('MouseY',20,3)}
    axis_frame={};axis_history={}
    if mouse_test:report['axes']=axis_history
    while True:
        yield
        if cooldown:
            cooldown-=1
            if cooldown==0:game.set_game_paused(world,False)
            continue
        t=game.get_time_seconds(world)-begin
        if time.monotonic()-clock0>max(135.,duration*5.):raise TimeoutError('PIE timeout')
        frames+=1
        if not pc or game.get_player_controller(world,0)!=pc or game.get_player_pawn(world,0)!=target:
            raise RuntimeError('Local player changed')
        if player.get_active_camera_component():raise RuntimeError('Camera takeover')
        st=int(get('RideStage'))
        seq=timeline(player)
        head=xyz(cam.get_camera_location())
        look=rot(cam.get_camera_rotation())
        lens=int(get('LensIndex'))
        if lens not in range(len(views)) or pc.get_view_target()!=views[lens]:
            raise RuntimeError('View diverged '+str((seq,lens,pc.get_view_target())))
        if st not in (4,5):
            if lens:raise RuntimeError('Exterior outside passenger phase')
            expected=0
        if lens!=last_lens:
            for who in ('PressureCoat','Helmet07A'):
                if bool(actors[who].get_editor_property('hidden')) != (lens==0):
                    raise RuntimeError('Passenger visibility '+str((who,lens,seq)))
            report['switches'].append([round(seq,3),last_lens,lens,st])
            log('lens',st,round(seq,3),last_lens,lens)
            last_lens=lens
        if switches or release_key or expected:
            if release_key and t-tap_started>.171:
                press(release_key,False)
                if lens!=expected:raise RuntimeError('Tap '+release_key+' expected '+str(expected)+' got '+str(lens))
                release_key=None
            if st==4 and switches and seq>=switches[0][0] and not release_key:
                _,release_key=switches.pop(0)
                tap_started=t
                expected={'C':(lens+1)%4,'Gamepad_RightShoulder':(lens+1)%4,'V':0,'One':1,'Two':2,'Three':3}[release_key]
                press(release_key)
        if not release_key and lens!=expected:raise RuntimeError('Uncommanded view change')
        body=xyz(pawn.get_actor_location())
        if not lens:
            seat_offset=[x-y for x,y in zip(head,body)]
            passenger=head
        else:
            passenger=[x+y for x,y in zip(body,seat_offset)]
            max_mount_error=max(max_mount_error,math.dist(head,xyz(views[lens].get_actor_location())))
        if lens==2 and st==4 and 28.15<seq<29.34:
            report['portrait_fov']=round(float(cam.get_fov_angle()),3)
            if not 35.8<report['portrait_fov']<41.:raise RuntimeError('Portrait zoom missed '+str(report['portrait_fov']))
        ratio=get('Harness')
        if st<4 and (seq>1.e-4 or player.is_playing()):raise RuntimeError('Early departure')
        if seq<lastseq-.0002:raise RuntimeError('Timeline reversed')
        if st!=s0:
            log('stage',st,round(t,3),head,look,round(seq,3))
            report['stages'].append([st,round(t,4),head,look])
            if st<s0:raise RuntimeError('Reversed state')
            s0=st;t0=t
        s=t-t0
        if mouse_test and st in devices and (st!=4 or seq>=3.04) and (st!=2 or s>.389):
            axis,amount,ticks=devices[st]
            frame=axis_frame.get(st,0)
            if frame<=ticks*2+5:
                if frame==0:cmd('Input.+key '+axis+' '+str(amount))
                if frame==ticks:cmd('Input.-key '+axis)
                if frame==ticks+2:cmd('Input.+key '+axis+' '+str(-amount))
                if frame==ticks*2+2:cmd('Input.-key '+axis)
                axis_frame[st]=frame+1
                trace=axis_history.setdefault(st,[])
                # Read the final pitch of the actual camera for the stop
                # test. In flight take out authored head movement.
                measured=get('TurnHead') if st==4 else look[0]
                trace.append([frame,round(measured,5),round(get('PanX' if axis=='MouseX' else 'PanY'),4)])
                if frame==ticks*2+5:
                    log('Mouse',st,str(trace))
                    if st==2:
                        ups=[r[0] for r in trace if r[2]>1.]
                        check('Mouse leaves lower pitch stop immediately',min(r[1] for r in trace)<-80.8 and
                              bool(ups) and max(trace[j][1] for j in [ups[0],ups[0]+1])>-78.)
                    else:
                        # Injection is applied on the following input tick.
                        # Check the number and size of actual device samples
                        # and the resulting camera travel in both directions.
                        peak=max(v[1] for v in trace)-trace[0][1]
                        dx=[v[2] for v in trace if abs(v[2])>.0001]
                        expected_step=amount*.07*1.32
                        active=sum(v>.0001 for v in dx)
                        check('Equal mouse samples '+str(st),ticks-1<=active<=ticks and len(dx)==active*2 and
                              max(abs(abs(v)-expected_step) for v in dx)<.004)
                        check(('Right then left in flight' if st==4 else 'Up then down in zero gravity'),
                              abs(peak-active*expected_step)<.018 and abs(trace[-1][1]-trace[0][1])<.018)
        if st==0:
            if instruction and t>=instruction[0]:
                press(*instruction[1:])
                instruction=next(inputs,None)
            if get('Reachable') and substage=='Far':
                press('W',False);substage='Close';near=t
            if substage=='Close' and t-near>.43:
                press('E');substage='Sitting'
            if t>8.2:raise RuntimeError('Cannot reach seat, eye '+str(head))
        if st==1:
            if substage=='Sitting' and s>.09:
                press('E',False);press('SpaceBar');substage='Brace'
            if t>12.:raise RuntimeError('Seat failed to settle')
        if st==2:
            if substage=='Brace' and s>.27:
                check('Held during sit cannot buckle',ratio==0.)
                press('SpaceBar',False);substage='Wait'
            if substage=='Wait' and s>(1.1 if mouse_test else .49):
                press('SpaceBar');substage='Release'
            if substage=='Release':
                peak=max(peak,ratio)
                if ratio>.346:
                    press('SpaceBar',False);substage='Return'
            if substage=='Return' and ratio<.001:
                check('Belt retracts before lock',.31<peak<.9 and not player.is_playing())
                substage='Ready';rest=t
            if substage=='Ready' and t-rest>.46:
                press(os.getenv('TWE_BUCKLE','LeftMouseButton'));substage='Belt'
            if s>7.:raise RuntimeError('Could not latch '+substage)
        if st==3 and not letgo:
            check('Full tension required',abs(ratio-1.)<.0001)
            press(os.getenv('TWE_BUCKLE','LeftMouseButton'),False);letgo=True
        if st==3:
            if s>3.08 and looking_at_flower==0:
                check('Waits at 07B for player look',get('FlightTime')<.001 and not get('FacingOut') and 106.<look[1]<123.)
                press(gaze)
                looking_at_flower=s
            if looking_at_flower and s-looking_at_flower>(.096 if gaze=='V' else 1.014) and not key_released:
                press(gaze,False)
                key_released=True
            if s>7.6:raise RuntimeError('Did not turn to side window')
        if st==4:
            if not started:
                started=True
                check('Door only after fastening',letgo)
                check('Turned to window on request',key_released and get('WindowTurn')>.995 and abs(look[1])<13.5)
            if eyes:
                if look_key and seq>=look_key[0]:
                    press(*look_key[1:])
                    look_key=next(keys,None)
                offsets.append((seq,get('TurnHead'),get('NodHead')))
            if s>65.:raise RuntimeError('Flight failed to finish')
        if st==5:
            orbit=s
            if exit_car and next_after and s>next_after[0]:
                if next_after[0]>4.:
                    check('E blocked before pressure equalisation',ratio>.999 and get('ArrivalDoor')>.999)
                    check('Both leaves open',abs(loc('Entry_1')[1]+100*spec.GATE_OPEN)<.01 and abs(loc('Entry_-1')[1]-100*spec.GATE_OPEN)<.01)
                    check('Petal keeps floating',math.dist(loc('LoosePetal'),spec.unreal(flight.petal(42.)[0]))>4.)
                press(*next_after[1:]);next_after=next(after,None)
            if exit_car and s>6.:raise RuntimeError('Cannot leave the seat')
        if st==6:
            if not held:
                press('E',False);held=True
            if s>5.7:raise RuntimeError('Did not lift free of seat')
        if st==7:
            if next_float and s>next_float[0]:
                if 2.<next_float[0]<2.4:off_key=head.copy()
                if 2.6<next_float[0]<2.9:coasting=head.copy()
                if 3.<next_float[0]<3.3:report['brake']=xyz(pawn.get_velocity())
                press(*next_float[1:]);next_float=next(floating,None)
        phase=('Walk','Sit','Belt','Lock','Fly','Dock','Release','Glide')[st]
        sample=s if st!=4 else seq
        if st==2:sample=ratio if substage=='Belt' else -1.
        if t-lastsample>=.139 or st!=previous:
            record=dict(t=round(t,5),state=st,seat=round(get('Settling'),4),hold=round(ratio,5),time=round(seq,6),
                    eye=head,aim=look,lens=lens,roll=rot(actors['Seat_07A'].get_actor_rotation())[2],arc=rot(actors['Bar_07A'].get_actor_rotation())[2],
                    marker=scalar('Page',panel),value=scalar('Meter',panel),raw=round(get('FlightTime'),6),
                    fields={k:scalar(k) for k in ('Seconds','Height','Travel','Glide','Climb','ThroughCloud','Released','DockMix')},
                    pos={k:loc(k) for k in ('Seat_07A','Entry_1','Jetway','District','CloudScout_0','CloudScout_1','CounterCar','FeedHead_L','Link_SpinKeel','HighClamps','Capture_L','Pin_R','LoosePetal','Airlock','Courier_1','N37Truck','Tending','ServicePanels')})
            if 'ThermalLeafL' in actors:
                for k in ('SEVThrust','Induction'):record['fields'][k]=scalar(k)
                for k in ('ThermalLeafL','ThermalLeafR','Exchange_0','Exchange_1','Exchange_2',
                          'Ram_0_0','Ram_1_0','Ram_2_0','Claw_0_0','Claw_1_0','Claw_2_0'):
                    record['pos'][k]=loc(k)
            report['samples'].append(record);lastsample=t
            if t-lastinfo>(.79 if st<4 else 3.33):
                log(round(t,2),phase,head,look,'pull',round(ratio,2),'track',round(seq,2),'MPC',record['fields']['Seconds'],'page',record['marker'])
                lastinfo=t
        previous=st;lastseq=seq
        if path and t>path[-1][0] and st==4:dt.append(1000.*(t-path[-1][0]))
        path.append((t,seq,passenger,look,loc('District')[2]))
        for name,due in list(wanted.items()):
            if name.split('_')[0]!=phase or sample<due:continue
            wanted.pop(name)
            file=out/(name+'.png')
            report['shots'][name]=[round(t,4),round(seq,4),head,look]
            game.set_game_paused(world,True)
            cooldown=5
            cmd('HighResShot '+str(width)+'x'+str(round(width*9/16))+' filename="'+file.as_posix()+'"')
            break
        if st==7 and s>=9.78:break
        if not exit_car and (duration<42. and seq>=duration or st==5 and orbit>max(duration-42.,.52)):break
        if t>108.:raise TimeoutError('Ride timeout')
    if seq>12.4:
        passage={}
        for i in range(2):
            name='CloudScout_'+str(i)
            measures=[s for s in report['samples'] if s['state']==4 and 8.7<s['time']<11.71]
            cross=next((pair for pair in zip(measures,measures[1:]) if pair[0]['pos'][name][2]<=148.<pair[1]['pos'][name][2]),None)
            check('Overtake_'+str(i),cross is not None)
            a,b=cross
            p,q=a['pos'][name],b['pos'][name]
            f=(148.-p[2])/(q[2]-p[2])
            delta=b['time']-a['time']
            crossing=a['time']+f*delta
            location=[round((u+f*(v-u))*.01,4) for u,v in zip(p,q)]
            vel=[(v-u)*.01/delta for u,v in zip(p,q)]
            vel[2]+=(b['fields']['Travel']-a['fields']['Travel'])/delta
            speed=math.hypot(*vel)
            check('Climbing_'+str(i),speed>116. and vel[2]>94.)
            # The timeline plays at 0.76. Report actual player time and
            # speed separately from the curve's authored seconds.
            dt_game=b['t']-a['t']
            rate=delta/dt_game
            elapsed=a['t']+f*dt_game-next(t0 for st,t0,*_ in report['stages'] if st==4)
            check('Speed in game_'+str(i),speed*rate>103. and vel[2]*rate>69.)
            passage[str(i)]=dict(time_s=round(elapsed,4),position_m=location,
                ground_speed_m_s=round(speed*rate,2),lateral_m_s=round(vel[1]*rate,2),
                sequence_time_s=round(crossing,4),observed_rate=round(rate,4))
        report['overtake']=passage
        check('Staggered diagonal pass',.52<passage['1']['sequence_time_s']-passage['0']['sequence_time_s']<1.47 and
              1.1<passage['1']['time_s']-passage['0']['time_s']<1.46 and
              passage['0']['lateral_m_s']*passage['1']['lateral_m_s']<0.)
    report['frames']=frames
    jumps=sorted([(math.dist(a[2],b[2]),a[0],b[0],a[2],b[2]) for a,b in zip(path,path[1:])],reverse=True)
    report['longest_steps']=jumps[:6]
    report['forward']=dict(peakBeforeLetGo=peak,largestRise=max(b[4]-a[4] for a,b in zip(path,path[1:])),
                           maxEyeJump=max(math.dist(a[2],b[2]) for a,b in zip(path,path[1:])))
    if dt:
        dt.sort()
        report['PIE_ms']=dict(median=statistics.median(dt),p95=dt[math.ceil(.95*len(dt))-1],mean=statistics.mean(dt))
    if mixdown:
        u.AudioMixerLibrary.stop_recording_output(world,u.AudioRecordingExportType.WAV_FILE,mixdown,'')
        for _ in range(96):yield
    if eyes:
        sweep=max(x[1] for x in offsets)
        nod=min(x[2] for x in offsets)
        report['look_range']=[round(sweep,3),round(nod,3)]
        log('Manual look after recenter',report['look_range'])
        check('Can look around',sweep>27. and nod<-16.)
        check('Directional input breaks recenter',max(x[1] for x in offsets if 17.35<x[0]<17.61)>8.)
        check('Recenter',max(abs(x) for x in offsets[-1][1:])<.77)
    for _ in range(12):yield
    check('Reached target',seq>=min(duration,41.96))
    check('Player retains control',game.get_player_camera_manager(world,0)==cam and pc.get_view_target()==views[expected])
    check('Every manual request sampled',not switches and not release_key)
    if report['switches']:
        report['mount_error_cm']=round(max_mount_error,4)
        check('Exterior mount aligned',max_mount_error<4.)
        check('Passenger visible only from outside',True)
        if exit_car:check('Back in seat before unfastening',pc.get_view_target()==pawn and get('LensIndex')==0)
    else:check('No camera ownership change',pc.get_view_target()==pawn)
    check('Cannot board from far end',report['stages'][1][1]>3.7)
    check('No unexpected scene reversal',report['forward']['largestRise']<.007)
    airborne=[r for r in report['samples'] if r['state']==4]
    if 'ThermalLeafL' in actors and seq>41.9:
        from sev_route import STATIONS,STROKE
        report['SEV02']=[]
        for n,at in enumerate(STATIONS):
            samples=[r for r in airborne if abs(r['time']-at)<.54]
            origin='Exchange_'+str(n)
            check('Through relay '+str(n+1),samples[0]['pos'][origin][2]>0>samples[-1]['pos'][origin][2])
            closest=min(samples,key=lambda r:abs(r['pos'][origin][2]))
            box=closest['pos']['Ram_'+str(n)+'_0']
            claw=closest['pos']['Claw_'+str(n)+'_0']
            reach=math.dist(box,claw)*.01
            f=closest['fields']
            report['SEV02'].append(dict(time=closest['time'],thrust=f['SEVThrust'],induction=f['Induction'],reach=round(reach,4)))
            check('Relay deployed '+str(n+1),abs(reach-2.61-STROKE)<.025 and min(f['SEVThrust'],f['Induction'])>.94)
        check('Boarding cover sealed',all(abs(q['pos']['ThermalLeafL'][1])<.3 for q in airborne if 2.45<q['time']<39.8))
        check('Boarding cover open at dock',abs(loc('ThermalLeafL')[1])>218. and abs(loc('ThermalLeafR')[1])>218.)
        check('Cold approach',not any(q['fields']['SEVThrust']>.005 for q in airborne if q['time']>35.7))
    check('Bar down, backrest reclined',all(abs(r['arc']-spec.RECLINE)<.07 and abs(r['roll']-spec.RECLINE)<.07 for r in airborne))
    if seq>3.35:
        check('Hatch seals before travel',all(abs(r['pos']['Entry_1'][1]+100.*spec.GATE_CLOSED)<.01 for r in airborne if r['time']>1.03) and loc('FeedHead_L')[1]<-550.)
        check('Ramp retracted',loc('Jetway')[0]<-855.)
    if seq>27.8:
        during=[r for r in airborne if 20.7<r['time']<27.7]
        if not during:raise RuntimeError('Missing cislunar passage')
        near=min(during,key=lambda r:abs(r['time']-25.34))
        check('Maintenance tender arrives across the sun',
              near['pos']['Tending'][0]>4200. and abs(near['pos']['Tending'][1]-1612.3)<218. and
              abs(near['pos']['Tending'][2]-388.7)<106.)
        check('Tender wings stay attached',all(math.dist(r['pos']['Tending'],r['pos']['ServicePanels'])<.5 for r in during))
        check('Tender clears passenger and lines',all(r['pos']['Tending'][0]>3800. for r in during))
    if seq>41.95:
        check('Reached all phases',[x[0] for x in report['stages']]==list(range(8 if exit_car else 6)))
        check('Reception bridge level',abs(loc('Airlock')[2])<.12)
        check('Petal starts in flower',math.dist(report['samples'][0]['pos']['LoosePetal'],loc('WindowRose'))<.002)
        check('Valley departure and N37 pass',not any(k in actors for k in ('MaritimeLayer','SurfaceWater','Tug_0')) and
              'TerminalFoot' in actors and 'Trunk_0' in actors and 'TractionBridge' in actors and
              airborne[-1]['pos']['N37Truck'][1]-airborne[0]['pos']['N37Truck'][1]>14000.)
        check('Traffic follows road',abs(airborne[-1]['pos']['Courier_1'][0]-airborne[0]['pos']['Courier_1'][0])>9000.)
        if exit_car:
            check('Release finished',abs(record['arc']+94.)<.01 and abs(record['roll'])<.01 and record['hold']<.001)
            check('Inertial drift',off_key[0]-coasting[0]>19.)
            check('Handhold brakes',math.dist(report['brake'],[0,0,0])<1.)
            check('Through open doors',-1240.<head[0]<-762. and abs(head[1])<141. and 116.<head[2]<347.)
        check('Approach complete',abs(scalar('DockMix')-1.)<.001 and abs(loc('HighClamps')[2]+100.*flight.optical(42.))<.7)
        check('Terminal held',not player.is_playing() and abs(scalar('Seconds')-42.)<.001)
    # Movement measured against the simulated tick interval. A screenshot can
    # stretch a frame by a factor of 6; do not compare such a frame to 60 Hz.
    speeds=[math.dist(b[2],a[2])/(b[0]-a[0]) for a,b in zip(path,path[1:]) if b[0]-a[0]>.002]
    report['forward']['top_speed_cm_s']=round(max(speeds),5)
    check('Continuous walk and sit',all(math.dist(a[2],b[2])<=1.51+max(.0,b[0]-a[0])*424. for a,b in zip(path,path[1:])))
    if os.getenv('TWE_RESET_TEST')=='1':
        # Refresh after the screenshot/mixdown drain so the tap gets its own ticks.
        t=game.get_time_seconds(world)-begin
        press('R')
        for _ in range(580):
            yield
            if game.get_time_seconds(world)-begin-t>=.381:break
        press('R',False)
        check('Quick tap does not reset',get('RestartHold')>.1 and game.get_player_pawn(world,0)==pawn)
        for _ in range(200):
            yield
            if get('RestartHold')<.001:break
        check('Reset hold backs out',get('RestartHold')<.001)
        t=game.get_time_seconds(world)-begin
        press('R')
        for _ in range(1200):
            yield
            now=sub.get_game_world()
            if not now:continue
            new=game.get_player_pawn(now,0)
            if new and new!=target:break
        else:raise RuntimeError('Replay did not restart level')
        world=now;pc=game.get_player_controller(now,0)
        press('R',False)
        for _ in range(21):yield
        report['restart']={'stage':new.get_editor_property('RideStage'),'pull':new.get_editor_property('Harness'),'loc':xyz(new.get_actor_location()),
            'player':new.get_class().get_name(),'manual':not game.get_actor_of_class(now,u.LevelSequenceActor).sequence_player.is_playing()}
        check('Restart returns to pier',abs(report['restart']['loc'][0]-spec.START[0]*100.)<2. and report['restart']['stage']==0 and report['restart']['pull']==0. and report['restart']['manual'])
        check('Reset material state',scalar('Page',panel)==8. and scalar('Seconds')==0. and scalar('SeatLock',panel)==0.)
        log('Replay valid',report['restart'])
    check('All stills requested',not wanted)
    check('All stills written',all((out/(k+'.png')).is_file() for k in report['shots']))
    log('end',frames,report.get('PIE_ms'),report['forward'])
    level.editor_request_end_play()
    for _ in range(180):
        yield
        if not level.is_in_play_in_editor():break
    for _ in range(15):yield
    level.editor_set_game_view(False)
    report['ok']=True
    log('COMPLETE')
def tick(dt):
    try:next(gen);return
    except StopIteration:pass
    except Exception:
        report['error']=traceback.format_exc()
        u.log_error('TWE_RIDE_FAILURE '+report['error'])
        if level.is_in_play_in_editor():level.editor_request_end_play()
    (out/'result.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
gen=run()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
