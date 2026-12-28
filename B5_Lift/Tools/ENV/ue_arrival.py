"""B4 pressure equalisation, passenger-controlled release and inertia inside the car."""
import ride_spec as spec, lift_path as trajectory
from ue_nodes import *
from ue_fit import HIDDEN,hide

def slide(g):
    g.guard(g.ge(g.get('RideStage'),5))
    age=g.put('DockAge',g.add(g.get('DockAge'),g.get('StepTime')))
    t=g.saturate(g.sub(age,.052),.0,8096.)
    # After the last sequence sample the air current still turns the blade.
    # Match the sampled position and Euler angles exactly at hand-over.
    pt,angles=trajectory.petal(trajectory.DURATION)
    p=spec.unreal(pt)
    def sin(rate):return g.k('Sin',A=g.mul(t,rate))
    def orbit(r,a):return g.mul(a,sin(r))
    x=g.add(p[0],g.mul(g.sub(g.k('Cos',A=g.mul(t,.379)),1.),14.73))
    y=g.add(p[1],g.add(orbit(.413,19.371),orbit(.161,27.71)))
    z=g.add(p[2],g.add(orbit(.714,8.171),orbit(.371,7.114)))
    target=g.get('RedPetal')
    g.do('Actor.K2_SetActorRelativeLocation',self=target,NewRelativeLocation=g.vec(x,y,z))
    g.do('Actor.K2_SetActorRelativeRotation',self=target,NewRelativeRotation=g.rot(
        g.add(angles[0],g.sub(orbit(.583,21.712),g.mul(t,7.84))),
        g.add(angles[1],g.add(orbit(.314,17.),g.mul(t,12.18))),
        g.add(angles[2],orbit(.867,32.316))))
    # The lower pier has long since fallen away. These are the same two
    # physical leaves, now lined up with the upper pressure sleeve.
    door=g.put('ArrivalDoor',g.ease(age,1.341,3.646))
    for d,label in ((-1,'OuterLeaf'),(1,'InnerLeaf')):
        y=g.mix(-100.*spec.GATE_CLOSED*d,-100.*spec.GATE_OPEN*d,door)
        g.do('Actor.K2_SetActorRelativeLocation',self=g.get(label),NewRelativeLocation=g.vec(-448.2,y,172.9))
    g.guard(g.eq(g.get('RideStage'),5))
    ready=g.ge(g.get('ArrivalDoor'),.9999)
    prompt=g.choose(g.lt(g.get('DockAge'),13.37),10,15)
    g.put('Prompt',g.choose(ready,prompt,g.choose(g.lt(g.get('DockAge'),2.907),5,15)))
    g.guard(g.both(ready,g.either(g.down('E',True),g.down('Gamepad_FaceButton_Bottom',True))))
    g.put('StepIn',g.here())
    g.put('FirstLook',g.eye())
    g.put('Prompt',15)
    g.put('RideStage',6)

def release(g):
    g.guard(g.eq(g.get('RideStage'),6))
    t=g.put('StandAge',g.add(g.get('StandAge'),g.get('StepTime')))
    # Unload shoulder pads before hands move. Follow a separate wrist motion,
    # retract the lap webbing and reach for the inboard rail.
    tilt=g.sub(1.,g.ease(t,0.,1.105))
    g.put('Tilt',tilt)
    g.put('Harness',g.sub(1.,g.ease(t,1.206,1.933)))
    rot=g.mul(tilt,spec.RECLINE)
    g.do('Actor.K2_SetActorRelativeRotation',self=g.get('Gimbal'),NewRelativeRotation=g.rot(0.,0.,rot))
    angle=g.mul(-94.,g.ease(t,.079,1.247))
    g.do('Actor.K2_SetActorRelativeRotation',self=g.get('LiftBar'),NewRelativeRotation=g.rot(0.,0.,angle))
    g.put('Reeled',g.ease(g.get('Harness')))
    g.put('Parked',g.add(g.sub(1.,g.ease(t,.41,1.186)),g.ease(t,1.934,2.61)))
    g.call('LeftGlove','RightGlove','LeaveSuit')
    step=g.ease(t,2.008,4.288)
    front=g.vmix(g.get('StepIn'),spec.seated(),g.ease(t,.0,1.174))
    arc=g.vec(60.7,.2,118.5)
    end=g.vec(-87.,-11.6,125.3)
    g.locate(g.vmix(g.vmix(front,arc,step),g.vmix(arc,end,step),step))
    head=g.turn(g.get('FirstLook'),g.rot(-58.27,91.),g.ease(t,0.,1.473))
    head=g.turn(head,g.rot(-5.9,129.),g.ease(t,1.68,3.19))
    head=g.turn(head,g.rot(-2.,180.),g.ease(t,2.79,4.286))
    g.look(head)
    g.guard(g.ge(g.get('StandAge'),4.29))
    g.put('EyeYaw',180.)
    g.put('EyePitch',-2.)
    g.do('self.SetActorEnableCollision',bNewActorEnableCollision=True)
    comp=g.get('CharacterMovement')
    for k,v in [('MaxStepHeight',0.),('MaxFlySpeed',152.),('MaxAcceleration',179.),('BrakingDecelerationFlying',16.)]:
        g.do('set CharacterMovementComponent.'+k,self=comp,**{k:v})
    g.do('CharacterMovementComponent.SetMovementMode',self=comp,NewMovementMode='MOVE_Flying')
    g.put('RideStage',7)
    g.put('Prompt',11)

def conceal(g):
    g.guard(g.ge(g.get('StandAge'),1.197))
    hide(g,'Confirmed',True)
    g.guard(g.both(g.ge(g.get('StandAge'),2.78),g.no(g.get('LeftChair'))))
    g.put('LeftChair',True)
    for name in HIDDEN:hide(g,name,True)

def glide(g):
    g.guard(g.eq(g.get('RideStage'),7))
    t=g.put('FloatAge',g.add(g.get('FloatAge'),g.get('StepTime')))
    # A gentle shove carries the passenger beyond the point of key release.
    # The CharacterMovement collision capsule now belongs to the pressure car.
    y=g.put('EyeYaw',g.k('NormalizeAxis',Angle=g.add(g.get('EyeYaw'),g.get('PanX'))))
    p=g.put('EyePitch',g.saturate(g.add(g.get('EyePitch'),g.get('PanY')),-84.,84.))
    g.look(g.rot(p,y))
    f=g.k('GetForwardVector',InRot=g.rot(p,y))
    r=g.k('GetRightVector',InRot=g.rot(0.,y))
    for direction,axis in ((f,g.axis('W','S')),(r,g.axis('D','A')),((0.,0.,1.),g.axis('SpaceBar','LeftControl'))):
        g.do('self.AddMovementInput',WorldDirection=direction,ScaleValue=axis)
    bay=g.lt(g.k('BreakVector',InVec=g.here()).at('X'),-641.)
    g.put('Prompt',g.choose(bay,12,g.choose(g.lt(t,11.2),11,15)))
    g.guard(g.down('F'))
    g.do('CharacterMovementComponent.StopMovementImmediately',self=g.get('CharacterMovement'))

def arrival(variables,rig,funcs,flow):
    variables['float']+=' ArrivalDoor StandAge FloatAge'
    variables['bool']+=' LeftChair'
    funcs.update(Equalize=slide,Unfasten=release,LeaveSuit=conceal,Drift=glide)
    rig.update(InnerLeaf='Entry_1',OuterLeaf='Entry_-1',RedPetal='LoosePetal')
    flow.extend(('Equalize','Unfasten','Drift'))
