"""Kinematic packet in millimetres. The source CAD is SI. Rig & object matrices in Blender are metres.
Link locations / axes trace to ROS-Industrial abb_irb6700_support, see THIRD_PARTY.md.
This file computes a new animation in a VFX skeleton. No field-robot control instructions.
"""
from pathlib import Path
from math import sin, cos, atan2, radians, degrees, pi
from mathutils import Vector as V, Matrix
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'Cache'/'Upstream'/'abb_irb6700_support'
EVIDENCE=ROOT/'Sources'/'abb_irb6700_support'
I=Matrix.Identity(4)
def T(*v):
    return Matrix.Translation(v[0] if len(v)==1 else v)
def R(axis,d):return Matrix.Rotation(radians(d),4,axis)
def X(d):return R('X',d)
def Y(d):return R('Y',d)
def Z(d):return R('Z',d)
WORLD=Z(-90)
HEIGHT=184.
JOINT_NAMES=['root','Turntable','Shoulder','Elbow','Roll','Bend','Flange','Counterbalance','Slide']
JAWS=['Jaw_L','Jaw_R']
PARENTS={key:(None,'root','Turntable','Shoulder','Elbow','Roll','Bend','Turntable','Counterbalance')[i] for i,key in enumerate(JOINT_NAMES)}
PARENTS.update({n:'Flange' for n in JAWS})
CAD=['base_link','link_1','link_2','link_3','link_4','link_5','link_6','cylinder','piston']
BIND=(0.,-26.,53.,-12.,36.,10.)
def to_meters(m):
    m=m.copy()
    m.translation*=.001
    return m
def fk(q=BIND,aperture=158.):
    root=I
    table=T(0,0,HEIGHT+780)@Z(q[0])
    shoulder=table@T(320,0,0)@Y(q[1])
    elbow=shoulder@T(0,0,1125)@Y(q[2])
    roll=elbow@T(0,0,200)@X(q[3])
    bend=roll@T(1142.5,0,0)@Y(q[4])
    flange=bend@T(200,0,0)@X(q[5])
    anchor=table@T(-349,-194,-142)
    # Xacro has an approximate mimic ratio. Close the linkage analytically on
    # the measured clevis pin instead, so the rod never tears out of its eye.
    alpha=.20897
    eye=V((471*cos(alpha)-669,-194,471*sin(alpha)-142))
    aim=anchor.inverted()@(shoulder@eye)
    cylinder=anchor@Y(degrees(alpha-atan2(aim.z,aim.x)))
    slide=cylinder@Z(-90)@X(degrees(alpha))@T(0,aim.length-471,0)
    assert (slide@V((0,471,0))-shoulder@eye).length<.003
    m=dict(zip(JOINT_NAMES,(root,table,shoulder,elbow,roll,bend,flange,cylinder,slide)))
    for name,sgn in zip(JAWS,(1,-1)):
        m[name]=flange@T(221,0,sgn*(aperture*.5+46))@X(0. if sgn>0 else 180.)
    return m
def cad_space(name,q):
    return {k:v for k,v in zip(CAD,[T(0,0,HEIGHT) if n=='root' else q[n] for n in JOINT_NAMES])}[name]
def origin(name):return dict(zip(CAD,JOINT_NAMES))[name]
def world(obj):return to_meters(WORLD@obj)

# Animation timing. The pose solves a vertical approach into empty space.
# Poses are visual examples for an engine, without a machine protocol or target prop.
def ease(frm,entry,exit):
    t=min(1.,max(0.,(frm-entry)/(exit-entry)))
    return t*t*t*(10+t*(6*t-15))
def motion(frm):
    from math import sqrt,acos,hypot
    approach=ease(frm,1,49)*(1.-ease(frm,111,151))
    drop=ease(frm,42,63)*(1.-ease(frm,104,123))
    grip=ease(frm,63,74)*(1.-ease(frm,94,104))
    twist=ease(frm,75,93)
    # Planar two-link construction. Tool centre holds true as the keyed jaw turns.
    horizontal=1665.-320.
    height=1668.-218.*drop-(780.+HEIGHT)
    a=1125.;b=hypot(1142.5,200.);d=hypot(horizontal,height)
    upper=atan2(height,horizontal)+acos((a*a+d*d-b*b)/(2*a*d))
    theta2=90.-degrees(upper)
    pitch=degrees(atan2(200.,1142.5)-atan2(height-a*sin(upper),horizontal-a*cos(upper)))
    targets=(-20.,theta2,pitch-theta2,0.,90.-pitch,-12.+42.*twist)
    q=[v+(t-v)*approach for v,t in zip(BIND,targets)]
    return q,158.-80.*grip
def sample(frm):return fk(*motion(frm))

