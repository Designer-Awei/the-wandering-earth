"""Drive two first-person gloves, wrist cuffs and variable exposed belt webbing.
These are relative transforms on the physical chair, with fixed-dimension hardware.
"""
from ue_nodes import *
from ride_spec import SEAT,unreal

HIDDEN=('FlightSuit','InertiaReel','LatchL','LatchR','GloveL','GloveR','ArmL','ArmR','TapeL','TapeR')

def hide(g,key,value):
    g.do('Actor.SetActorHiddenInGame',self=g.get('Suit'+key),bNewHidden=value)
def setp(g,key,p):
    g.do('Actor.K2_SetActorRelativeLocation',self=g.get('Suit'+key),NewRelativeLocation=p)
def aim(g,key,p,q,length):
    p=g.vec(*p)
    r=g.k('FindLookAtRotation',Start=p,Target=q)
    distance=g.k('Vector_Distance',V1=p,V2=q)
    scale=g.vec(g.mul(distance,1./length),1.,1.)
    pose=g.k('MakeTransform',Location=p,Rotation=r,Scale=scale)
    g.do('Actor.K2_SetActorRelativeTransform',self=g.get('Suit'+key),NewRelativeTransform=pose)

def show(g):
    g.guard(g.both(g.ge(g.get('Settling'),.574),g.no(g.get('InSeat'))))
    g.put('InSeat',True)
    for name in HIDDEN:hide(g,name,False)
def latch(g):
    g.guard(g.both(g.ge(g.get('RideStage'),3),g.no(g.get('Checked'))))
    g.put('Checked',True)
    hide(g,'Confirmed',False)
def align(g):
    g.guard(g.both(g.get('InSeat'),g.lt(g.get('RideStage'),4)))
    sit=g.ease(g.get('Settling'),.526,1.)
    x,y,z=unreal(SEAT)
    setp(g,'FlightSuit',g.vmix((x-19.,y+8.,z+13.),(x,y,z),sit))
    g.put('Reeled',g.ease(g.get('Harness')))
    g.put('Parked',g.ease(g.get('LockAge'),.087,.849))
    g.call('LeftGlove','RightGlove')
def pull(g,side=1):
    sig='L' if side>0 else 'R'
    n=g.get('Reeled')
    park=g.get('Parked')
    # The receiver and its mate are deliberately asymmetric about the centreline.
    join=5.36 if side>0 else -2.83
    tuck=g.k('Sin',A=g.mul(n,3.141593))
    buckle=g.vec(g.mix(side*18.1,join,n),g.add(g.mix(34.1,35.8,n),g.mul(tuck,1.52)),g.add(g.mix(24.2,25.7,n),g.mul(tuck,3.552)))
    setp(g,'Latch'+sig,buckle)
    aim(g,'Tape'+sig,(side*27.6,27.,24.9),buckle,25.)
    # Retract fingers slightly before parking hands on the arm rests. The
    # elbow does not translate. The flexible pressure sleeve compresses.
    x=g.mix(30.9*side,join+side*11.61,n)
    h=g.add(g.mix(31.6,32.84,n),g.mul(tuck,3.624))
    h=g.add(h,g.mul(g.k('Sin',A=g.mul(park,3.141593)),4.731))
    approach=g.add(g.mix(23.76,24.633,n),g.mul(tuck,1.41))
    pos=g.vec(g.mix(x,side*35.21,park),g.mix(approach,19.24,park),g.mix(h,35.01,park))
    setp(g,'Glove'+sig,pos)
    rot=g.rot(g.mix(-3.3,6.4,park),g.mul(park,-side*23.48),g.mul(park,-side*8.7))
    g.do('Actor.K2_SetActorRelativeRotation',self=g.get('SuitGlove'+sig),NewRelativeRotation=rot)
    aim(g,'Arm'+sig,(side*31.7,-1.43,34.8),pos,25.2)
def fit(variables,rig,funcs,flow):
    variables['bool']+=' InSeat Checked'
    variables['float']+=' Reeled Parked'
    for x in (*HIDDEN,'Confirmed'):rig['Suit'+x]=x
    funcs.update(SuitUp=show,Engage=latch,FitHarness=align,LeftGlove=pull,RightGlove=lambda g:pull(g,-1))
    flow.extend(['SuitUp','Engage','FitHarness'])
