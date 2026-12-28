"""Generation-time import and Blueprint sound events. No Python audio at runtime."""
import json
from ue_nodes import *
from ue_assets import task,save,BASE,DATA,dirty

def prepare():
    bank=json.loads((DATA/'B4.acoustic.json').read_text(encoding='utf8'))
    for name,info in bank.items():
        src=BASE/'Resources'/'Audio'/'LFT'/(name+'.wav')
        dest=PATH+'Audio'
        stamp=dirty(src,dest+'/'+name,('cabinsound1',info))
        if not stamp:continue
        wave=task(src,dest)
        if not isinstance(wave,u.SoundWave):raise TypeError(str(wave))
        wave.set_editor_properties(dict(looping=info['loop'],compression_quality=88))
        save(wave);stamp()
    u.log('TWE_RIDE_SOUNDS '+str(len(bank)))

def footfall(g):
    g.guard(g.eq(g.get('RideStage'),0))
    speed=g.k('Vector_Distance2D',V1=g.node('self.GetVelocity'),V2=(0.,0.,0.))
    g.guard(g.ge(speed,37.))
    dist=g.put('Stride',g.add(g.get('Stride'),g.mul(speed,g.get('StepTime'))))
    g.guard(g.ge(dist,85.4))
    g.put('Stride',g.sub(g.get('Stride'),85.4))
    g.put('StrideNo',g.choose(g.eq(g.get('StrideNo'),2),0,g.op('Add_IntInt',g.get('StrideNo'),1)))
    g.call('Treads')
def treads(g):
    g.flow0=g.guard(g.eq(g.get('StrideNo'),1))
    g.play('S_LFT_Step1',.694)
    g.flow=g.flow0
    nextpin=g.guard(g.eq(g.get('StrideNo'),2))
    g.play('S_LFT_Step2',.662)
    g.flow=nextpin;g.play('S_LFT_Step0',.715)
def ratchet(g):
    recoil=g.guard(g.get('Tighten'))
    # Teeth correspond to belt travel, not keyboard repeat speed.
    limit=g.sub(g.get('Harness'),g.get('LastNotch'))
    g.guard(g.either(g.no(g.get('WasPulling')),g.ge(limit,.081)))
    g.put('WasPulling',True)
    g.put('LastNotch',g.get('Harness'))
    g.play('S_LFT_Ratchet',.861,g.mix(.926,1.261,g.get('Harness')))
    g.flow=recoil
    g.guard(g.get('WasPulling'))
    g.put('WasPulling',False)
    g.guard(g.ge(g.get('Harness'),.067))
    g.play('S_LFT_Recoil',g.mix(.51,.934,g.get('Harness')))
def triggered(g,flag,input_,minimum,clip,volume=1.):
    g.guard(g.both(g.no(g.get(flag)),g.ge(g.get(input_),minimum)))
    g.put(flag,True)
    if clip=='Cabin':
        audio=g.do(GS+'SpawnSound2D',Sound=asset(PATH+'Audio/S_LFT_Cabin'),VolumeMultiplier=volume,bPersistAcrossLevelTransition=False)
        g.put('CabinTone',audio)
    else:g.play('S_LFT_'+clip,volume)

def cues(variables,funcs,flow):
    prepare()
    variables['float']+=' Stride LastNotch'
    variables['bool']+=' WasPulling InCabin PassedCloud Approaching'
    variables['int']+=' StrideNo'
    variables[u.AudioComponent]='Bed CabinTone'
    funcs.update(Footsteps=footfall,Treads=treads,Ratchet=ratchet,
            LifeSupport=lambda g:triggered(g,'InCabin','Settling',.14,'Cabin',.674),
            Transfer=lambda g:triggered(g,'PassedCloud','FlightTime',11.,'Transfer'),
            Approach=lambda g:triggered(g,'Approaching','FlightTime',27.,'Berth'))
    flow.extend(('Footsteps','LifeSupport','Transfer','Approach'))
    if 'Equalize' in funcs:
        variables['bool']+=' Equalized ReleasedChair'
        funcs.update(PressureHatch=lambda g:triggered(g,'Equalized','DockAge',.091,'Unseal',.94),
                     ReleaseBelt=lambda g:triggered(g,'ReleasedChair','StandAge',.014,'LetGo',.82))
        flow.extend(('PressureHatch','ReleaseBelt'))
