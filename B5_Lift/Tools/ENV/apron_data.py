"""Earthworks, shade footprints, service lanes and plough tracks.
Rasterises the alignment data in metres into an independent three-channel
gameplay material field. No image inputs. +Y map axis is Blender +Y.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import cv2
from pass_layout import HALLS,SILOS,SHEDS,CRANES
from coast_path import pave
N=3072
M=1792.
U=N/M
def point(p):return np.rint(((p[0]-192)*U+N*.5,(p[1]+48)*U+N*.5)).astype('int32')
def line(dst,pts,value=255,w=2.,close=False):
    cv2.polylines(dst,[np.stack([point(p) for p in pts])],close,value,max(1,round(w*U)),cv2.LINE_AA)
def box(dst,x,y,w,h,rotation,v):
    a=np.asarray([[np.cos(rotation),np.sin(rotation)],[-np.sin(rotation),np.cos(rotation)]])
    b=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[w*.5,h*.5]
    cv2.fillConvexPoly(dst,np.stack([point((x,y)+p) for p in b@a]),v,cv2.LINE_AA)
def disc(dst,x,y,r,v):
    cv2.circle(dst,point((x,y)),int(r*U),v,-1,cv2.LINE_AA)
def blurred(a,r):return cv2.GaussianBlur(a,(0,0),U*r)
def field():
    lanes=np.zeros((N,N),'uint8')
    shadow=lanes.copy()
    gravel=lanes.copy()
    ao=lanes.copy()
    # Heater pad, surge galleries and switching lots. Reflect the occupied
    # area, not the shade of a box floating above it.
    for j,(x,y,a,k) in enumerate(HALLS):
        w,d,h,_=SHEDS[k]
        box(gravel,x,y,w+26.,d+31.,a,156+j%4*22)
        box(ao,x,y,w+3.2,d+3.2,a,236)
        box(shadow,x-h*.99,y+h*.052,w+h*1.96,d-3.2,a,146)
        for s in (-1,1):
            for sign in (-1,1):
                box(lanes,x+sign*(w/2+8.),y+d*s*.22,17.,11.,a,141)
    for j,(x,y) in enumerate(SILOS):
        for k in range(3+(j%2)):
            x0=x+36.*(k%2);y0=y+36.*(k//2)
            disc(gravel,x0,y0,23.,211)
            disc(ao,x0,y0,18.,241)
            line(shadow,[(x0,y0),(x0-82.,y0+4.1)],158,27.)
    for x,y,angle,s in CRANES:
        disc(gravel,x,y,12.*s,213)
        box(ao,x,y,6.*s,7.*s,np.radians(angle),241)
        line(shadow,[(x,y),(x-67.*s,y+3.37*s)],164,4.1*s)
    for x,y,r in [(0.,0.,51.),(204.6,32.4,53.),(480.,173.,144.)]:
        disc(gravel,x,y,r,190);disc(ao,x,y,r*.78,227)
    line(shadow,[(-244.,11.),(0.,0.)],185,38.)
    line(shadow,[(248.,184.),(480.,173.)],167,117.)
    for r in (122,129,133):
        cv2.circle(lanes,point((480.,173.)),int(r*U),184 if r==129 else 227,round(U*3.8),cv2.LINE_AA)
    # Road bed is modelled above the valley floor. The cast shadows remain
    # on the valley when the boom passes overhead.
    route=np.array([pave(i) for i in range(0,1026,4)])
    v=[(x-max(z+56.,0.)*2.31,y+max(z+56.,0.)*.118) for x,y,z in route]
    line(shadow,v,167,14.41)
    line(gravel,route,119,24.)
    for p in route[::11]:disc(ao,*p[:2],6.4,187)
    line(shadow,[(-45.,-464.),(-45.,468.)],171,21.)
    line(gravel,[(65.,-461.),(65.,461.)],141,29.)
    for j in range(-10,11):disc(ao,65.,44.*j,5.,211)
    network=[
        [(-487,-109),(-429,-120),(-376,-130),(-294,-134),(-273,-102),(-113,-109),(-20,-123),(14,-120),(102,-65),(157,-52),(242,-36),(316,-14),(533,-86),(726,-83),(903,-191)],
        [(-484,54),(-439,62),(-323,72),(-235,98),(-31,100),(45,102),(105,96),(236,95),(345,96),(377,113),(391,134)],
        [(-221,-356),(-130,-323),(-61,-298),(48,-281),(155,-281),(283,-267),(378,-196),(437,-148),(600,-191),(755,-298),(998,-413)],
        [(67,-504),(15,-423),(14,-263),(14,-103),(11,-51),(-37,-12),(14,65),(10,136),(6,296),(17,376),(61,448)],
        [(124,-447),(208,-376),(355,-362),(398,-323),(436,-147),(435,-101),(425,-59),(419,-22),(421,34),(397,73)],
        [(349,156),(362,247),(411,308),(562,311),(614,247),(611,182),(586,103),(576,46),(591,-79),(563,-168),(518,-318)],
        [(-129,321),(-167,219),(-176,96),(-137,-9),(-133,-97),(-169,-166),(-218,-291)],
        [(-440,1),(-310,37),(-241,61),(-197,72),(-57,80),(12,52),(53,21),(125,18),(197,-19),(313,-98),(374,-167)],
        [(247,366),(271,236),(300,176),(290,125),(280,44),(277,-21),(306,-94),(327,-177),(389,-233)],
        [(751,-298),(794,-233),(801,-165),(818,-79),(871,-57),(934,-113),(976,-239),(1010,-316)],
        [(-102,-251),(-55,-196),(37,-181),(137,-161),(256,-167),(374,-167),(477,-158)],
        [(78,-325),(80,-275),(75,-129),(113,-85),(174,-74),(247,-23),(298,59),(492,78)],
    ]
    rng=np.random.default_rng(3483)
    for j,pts in enumerate(network):
        w=11.82 if j<5 else 6.82
        line(gravel,pts,173,w*1.71)
        line(lanes,pts,148,w+1.83)
        line(lanes,pts,226,w)
        # Parallel wheel marks are offset along each segment's true normal.
        for p,q in zip(pts,pts[1:]):
            vec=np.array(q)-p;length=np.linalg.norm(vec)
            normal=np.array([-vec[1],vec[0]])/length
            for off in ((-4.33,-1.51,1.58,4.24) if w>9. else (-1.66,1.62)):
                delta=normal*off
                line(lanes,[p+delta,q+delta],252,1.146)
            if w<9.:continue
            for t in np.arange(0,length-6.,11.31):
                line(lanes,[p+vec*(t/length),p+vec*((t+4.47)/length)],133,.48)
    for j in range(141):
        x,y=rng.uniform((-417,-316),(807,291))
        if 335<x<604 and 44<y:continue
        a=rng.choice([.0,.0,.0,-.029,.197,.091])
        box(gravel,x,y,13.+rng.random()*37.,9.+rng.random()*21.,a,int(67+rng.random()*107))
    out=Path(__file__).resolve().parents[2]/'Resources'/'Textures'/'ENV'/'T_LFT_Roads_Mask.png'
    tube=cv2.addWeighted(blurred(ao,4.41),.864,blurred(ao,14.41),.429,0.)
    dark=cv2.addWeighted(blurred(shadow,2.17),.853,tube,.773,0.)
    combined=np.stack((lanes,dark,blurred(gravel,1.719)),axis=-1)
    # 2048 / 1792 m. Pin two source texels at both ends of the yard.
    Image.fromarray(cv2.resize(combined,(2048,2048),interpolation=cv2.INTER_AREA)).save(out)
    print('TWE_APRON',out.name)
if __name__=='__main__':field()
