"""Focused interactive runs of native campaign routes using real controller inputs and test slots only."""
import math,sys,re,shutil
from tour import *
from pathlib import Path
import play_native as native
def main(rev,tag,mode,pack='',width='1600'):
    width=int(width)
    kind={'through':['Breach','LFT','Orbit'],'deck':['Descent'],'restart':['Road','LFT','LFT','Orbit'],'restore':['Road','Orbit'],
          'petal':['Road','LFT','Orbit'],'missing':['Road','LFT'],'gate':['Road','LFT','Orbit']}[mode]
    guide='BatteryFlight01/AOrbitCool'
    if width:runner.device.free()
    standalone.FIELDS[standalone.RIDER]|=frozenset('SH07Fitted B4UseReady OperatorID SuitRecord TransferLife TransferEnergy GearPrimary GearSecondary GearLeft GearSidearm B4Retry B4Warning'.split())
    standalone.FIELDS[standalone.HERO]|=frozenset('Energy LuxCharge IonCharge ShoulderFlip'.split())
    base=desk.quiet_rows
    def readfields(world,i):
        x=base(world,i)
        if i<0:return x
        if i%18==0 or i<4:
            if world=='LFT':x+=standalone.monitor(standalone.RIDER,'OperatorID','SuitRecord','TransferLife','TransferEnergy','GearPrimary','GearSecondary','GearLeft','GearSidearm','B4Retry','B4Warning','SH07Fitted')
            if world in ('Breach','Orbit'):x+=standalone.monitor(standalone.HERO,'Energy','LuxCharge','IonCharge','ShoulderFlip','IsIon','ClearedFront')
        return x
    desk.quiet_rows=readfields
    scene=desk.Run(rev,tag,guide,bool(width),width or 1920)
    s=scene.s
    try:
        level=kind[0]
        s.map=standalone.WORLDS[level];s.world=level
        scene.stage=level;scene.order=kind
        scene.offsets={k:0 for k in kind};scene.offsets[level]=3
        scene.decks={k:scene.decks[k] for k in kind}
        if level=='Road':
            idx=4 if mode=='restore'else 3
            folder=desk.ROOT/'Records'/guide
            src=folder/f'visit{idx}_{idx:02d}.sav'
            if mode=='restore':src=desk.ROOT/'Game/B5Cabin/AThrough/User/Saved/SaveGames'/s.slot
            dest=s.user/'Saved/SaveGames'/s.slot;dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(src,dest)
            scene.decks['Road']=({37:['Input.+key Enter 1'],39:['Input.-key Enter'],91:['Input.+key F10 1'],94:['Input.-key F10']},111)
            scene.offsets[kind[1]]=2
        if 'Orbit'in kind:
            scene.decks['Orbit']=({17:['Input.+key W 1'],62:['Input.-key W','Input.+key F 1'],95:['Input.-key F']},153)
            scene.offsets['Orbit']=2
        if mode=='deck':
            scene.decks['Descent']=({i:c for i,c in scene.decks['Descent'][0].items() if i<820},986)
        if mode=='missing':
            h0,n=scene.decks['LFT'];h0=dict(h0)
            h0[2750]=['Input.+key E 1'];h0[2754]=['Input.-key E']
            h0[2800]=['Input.+key R 1'];h0[2846]=['Input.-key R']
            scene.decks['LFT']=(h0,2930)
        scene.shots={k:{i:f'{k}_{i:04d}'for i in v} for k,v in dict(Breach=[274,681,1043,1325,1431,1512],LFT=[7,124,150,201,244,335,424,560,701,881,951,1264,1648,1945,2030,2110,2140,2175,2233,2351,2445,2513,2616,2664,2681],Orbit=[3,57,104,145],Descent=[5,45,79,102,190,497,768,933,970,983],Road=[51,88]).items()if k in kind}
        if mode=='petal':
            # A real mouse pan in the packaged game, from the rose to the window.
            # Number keys and C are deliberately released during this recording.
            h0,n=scene.decks['LFT']
            h0={k:list(v)for k,v in h0.items() if not (1480<=k<2260)}
            h0[1482]=['Input.+key V 1'];h0[1485]=['Input.-key V']
            def ease(x):
                x=min(1.,max(0.,x))
                return x*x*(3.-2.*x)
            def gaze(k):
                return (107.*ease((k-1510)/116.)-113.*ease((k-1740)/330.)+6.*ease((k-2090)/100.))
            for k in range(1510,2199,6):
                step=(gaze(k+6)-gaze(k))/(6*.07*1.32)
                h0[k]=['Input.-key MouseX']
                if abs(step)>.0005:h0[k].append(standalone.check(standalone.command('MouseX',step)))
            h0[2200]=['Input.-key MouseX']
            for cmds in h0.values():
                for cmd in cmds:standalone.check(cmd)
            scene.decks['LFT']=(h0,n)
            scene.shots={'LFT':{j:'Rose%04d'%j for j in range(1635,2235)},'Road':{},'Orbit':{}}
        scene.limit=math.ceil(sum(v[1]for v in scene.decks.values())/scene.hz)+6
        s.seconds=scene.limit
        runner.configure(s,None if pack=='none' else pack or None,False)
        standalone.save(s.out/'control.json',dict(guide=guide,revision=rev,hz=scene.hz,pictures=scene.shots,offsets=scene.offsets,mode=mode))
    except BaseException:
        s.script.clean();raise
    scene.play()
    p=read(s.out/'process.json')
    print('exit',p['rc'],'markers',p['project_markers_preserved'],'timing',scene.missed[:2],scene.order_errors[:2],scene.starts)
    assert p['rc']==0
if __name__=='__main__':main(*sys.argv[1:])
