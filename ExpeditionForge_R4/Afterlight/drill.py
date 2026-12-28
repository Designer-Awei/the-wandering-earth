"""Render the alternative EVA branch with UE inputs. No save, checkpoint or actor edits."""
from tour import *
from runner import prove_game as pr
import math,play_native
def scope(o):
    instrumentation(o.rev)
    standalone.PERMITTED=standalone.PERMITTED|{'Tab','F2','F4'}
    if o.width:runner.device.free()
    keyname=o.route
    play_native.SAMPLE=re.compile(play_native.SAMPLE.pattern.replace(b'|CapsuleComponent|',b'|BP_PS_Visor_C|CapsuleComponent|'))
    standalone.FIELDS[VISOR]=frozenset(HUDV+['GlassChoice','GlassPinned','GlassTracking','GlassGate'])
    standalone.FIELDS[RELAY]|=frozenset(DOCK_UI)
    standalone.FIELDS[standalone.HERO]|=frozenset(HERO_UI+['PressUse','PostcardOpen','PhotoBusy','PhotoKey','PhotoNotice','Recapture','Braking','DriftSpeed','SightCoupled','WoundAge','PhotoLocked','PhotoSteady'])
    class Take(pr.Battery):
        def material(self,cmds,world,index,frame):
            # Between telemetry anchors only the screenshot and receipt are
            # necessary. The whole run still delivers every input on its own step.
            if o.clip and index in self.shots['Orbit']and index not in self.checkpoints and index%self.hz:
                name=self.shots['Orbit'][index]
                self.exposed[frame]=dict(label=name,world=world,local=index)
                tag=standalone.FRAME_TAGS[frame%(len(standalone.FRAME_TAGS)-1)] if cmds else standalone.FRAME_TAGS[-1]
                return [tag]+cmds+['Shot filename='+name+'.png -nosuffix',standalone.FRAME_TAGS[0]],tag
            rows,label=super().material(cmds,world,index,frame)
            if frame in self.readback and world=='Orbit'and index in self.shots['Orbit']:
                queries=standalone.monitor(standalone.HERO,*HERO_UI,'PressUse','PostcardOpen','PhotoBusy','PhotoKey','PhotoNotice','Recapture','Braking','DriftSpeed','SightCoupled','WoundAge','PhotoLocked','PhotoSteady')
                queries+=standalone.monitor(RELAY,*DOCK_UI)
                if not o.old:queries+=standalone.monitor(VISOR,*HUDV,'GlassChoice','GlassPinned','GlassTracking')
                rows=rows[:2]+[k for k in queries if k not in rows]+rows[2:]
            return rows,label
    handoff=keyname in ('dryshield','drycore')
    source=C/'Playtests/OrbitalKeys'/(keyname+'.json') if handoff else B/f'Checks/{keyname}.json'
    scene=Take(o.rev,o.label,'bchoice-FiveMixedC'if handoff else keyname,o.width,offset=o.offset)
    s=scene.s
    try:
        d=read(source)['data']
        if handoff:
            assert d['fixed_hz']==scene.hz and d['assertions']['dismounted'] and all(d['assertions'].values())
            import collections
            rows=collections.defaultdict(list)
            for n,act,k,*values in d['keys']:
                assert act in ('press','release')
                rows[n].append(standalone.command(k,values[0]if act=='press'else None))
            scene.decks={'Orbit':(dict(rows),d['frames'])}
            scene.guide=keyname;scene.meta['trace_sha256']=digest(source)
            scene.limit=3+math.ceil(d['frames']/scene.hz);s.seconds=scene.limit
        if o.list:
            shots=list(map(int,o.list.split(',')))
        elif handoff:
            i=d['dry'];f=d['activations'][-1]['fired'];leave=d['dismounted']
            shots=[f+x for x in (-161,-123,-91,-68,-54,-51,-32,-11,-2,0,1,4)]
            shots.extend([636,778,982,1101,1221,1334,1409])
            shots.extend(i+x for x in (-1,2,4,6,11,24,31,46,57,60,61,62,63,65,69))
            shots.extend(leave+x for x in (-7,-3,-1,0,2,6,11,18,30,43,47,48,50,63,85,101))
        else:
            shots=[72,142,183,186,201,240,257,276,296,311,323,337,355,374,422,439,452,463,476,480,490,505]
            for c in d['activations']:
                a=c['fired'];b=c['arrived']
                shots.extend([a-63,a-42,a-11,a-2,a+1,b+4,b+17,a+63,a+84,a+93])
            for n,act,k,*v in d['keys']:
                if k=='E' and act=='press':shots.extend([n+x for x in (-6,-2,0,1,5,11,18,25,41)])
            shots.extend([1213,1233,1251,1268,1281,1293,1301,1345,1400,1480,1640,1840,2000,2200,2395,2550,2750,2900,3012,3188,3355,3595,3811,3945,4105,4254])
        if o.extend:
            table,old=scene.decks['Orbit'];table=dict(table)
            for op in o.extend.split(','):
                n,k,span=op.split('/')
                for f,val in [(int(n),1.),(int(n)+int(span),None)]:
                    table.setdefault(f,[]).append(standalone.command(k,val))
            scene.decks['Orbit']=table,old
        if o.stop:
            total=o.stop
            scene.decks['Orbit']={n:v for n,v in scene.decks['Orbit'][0].items() if n<total},total
            scene.limit=3+math.ceil(total/scene.hz);s.seconds=scene.limit
        else:total=d['frames']
        scene.checkpoints=set(shots)
        if o.clip:
            a,b=map(int,o.clip.split('/'))
            assert 0<=a<b<=total and b-a<=600 and o.width>0
            shots.extend(range(a,b))
        r=set(range(0,total,6))if not o.width else set(shots)
        scene.shots={'Orbit':{i:f'Focus_{i:04d}'for i in sorted(r) if 0<=i<total}}
        runner.configure(s,o.pack,False)
        standalone.save(s.out/'control.json',dict(guide=keyname,revision=o.rev,hz=scene.hz,pictures=scene.shots['Orbit'],command_hash=digest(source),extra=o.extend,offset=o.offset))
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
                issues={k:v[:3] for k,v in proc['issues'].items() if k in ('script','failure','missing') and v},
                timely=not scene.missed and not scene.order_errors,images=len(list(s.out.glob('User/Saved/Screenshots/*/*.png'))),
                expected=len(scene.shots['Orbit']) if o.width else 0,
                state={k:uniq(k) for k in ('Checkpoint','RaidWave','OnBastion','BastionLeaving','BastionCount','BastionCredited','ShieldLoss','BastionClass','BastionTracked','Rescued','Reentered','AtReturn','Downed','PhotoBusy','PhotoKey','InBriefing','GlassLock','GlassShown','GlassOccupied','GlassChoice','GlassAlarm')})
    standalone.save(s.out/'Focus.json',result)
    print(str(result)[:1375],flush=True)
    assert result['native'] and not result['issues'] and result['timely'] and result['images']==result['expected']
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('rev');p.add_argument('label')
    p.add_argument('--route',default='bchoice-FiveMixedC')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--clip');p.add_argument('--list');p.add_argument('--extend');p.add_argument('--pack')
    p.add_argument('--old',action='store_true')
    p.add_argument('--offset',type=int,default=3);p.add_argument('--stop',type=int)
    scope(p.parse_args())
