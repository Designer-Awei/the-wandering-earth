"""Coordinates. SH and UE LFT neutral seat +X is wearer left. Work in right-handed metres, forward -Y."""
from pathlib import Path
import numpy as np, sys,os,math,json,hashlib,functools
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent;assert Q.name=='B4'and Q.parent.name=='RigLab'
R=Q.parent/'R4';B=Q.parents[1];A=B/'Art';W=B.parent
GEO=Q/'Geometry';SRC=Q/'Actions';MOD=Q/'Modules';REP=Q/'Reports';IMG=Q/'Evidence'
sys.path[:0]=[str(Q),str(R),str(A),str(W/'CharacterLab/Iteration/V2/Rig')]
def read(f):return json.loads(f.read_text('utf-8-sig'))
def sha(f):
    with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
def save(f,obj,pretty=1):
    f=f.resolve()
    assert f.is_relative_to(Q)and not f.is_relative_to(Q/'Probe')
    f.parent.mkdir(exist_ok=True,parents=True)
    tmp=f.with_name(f.name+'.tmp')
    tmp.write_text(json.dumps(obj,allow_nan=False,ensure_ascii=False,indent=pretty,separators=(',',':')if not pretty else None)+'\n','utf8')
    os.replace(tmp,f)
SWAP=np.array([1.,-1.,1.]);D=np.diag(SWAP)
def ueR(p,y,r):
    p,y,r=np.radians([p,y,r]);a,b,c=np.sin([p,y,r]);A,B,C=np.cos([p,y,r])
    return np.array([[A*B,c*a*B-C*b,-(C*a*B+c*b)],[A*b,c*a*b+C*B,B*c-C*a*b],[a,-c*A,C*A]])
def ueTR(a):
    t=np.eye(4);t[:3,3]=np.array(a[:3])*SWAP*.01
    t[:3,:3]=D@ueR(*a[3:6])@D
    if len(a)>=9:t[:3,:3]*=a[6:9]
    return t
def apply(m,v):return np.asarray(v)@m[:3,:3].T+m[:3,3]
def coord(a,seat):
    return np.linalg.inv(ueTR(seat))@ueTR(a)
def chair(a,seat):
    return apply(np.linalg.inv(ueTR(seat)),np.array(a[:3])*SWAP*.01)
TAGS={q['label']:q for q in read(GEO/'RawLevel.json')if q['tags'] and q['tags'][0]=='LFT-01'}
BASE=TAGS['Seat_07A']['tf']
NAMES_SOURCE='FlightSuit ArmL ArmR GloveL GloveR InertiaReel TapeL TapeR LatchL LatchR Confirmed'.split()
SOURCES=dict(Gimbal='Seat_07A',SeatTag='SeatTag_07A',LiftBar='Bar_07A',Helmet07A='Helmet07A',PressureCoat='PressureCoat',Pedestal='Floor_07A',**{'Suit'+k:k for k in NAMES_SOURCE})
PARTS={k:TAGS[n]['tags'][1] for k,n in SOURCES.items()}
DEFAULT={k:TAGS[n]['tf'] for k,n in SOURCES.items()}
@functools.cache
def part(n):
    k=PARTS[n]
    ref=read(GEO/'FBX.json')[k]
    with np.load(GEO/'Parts'/(k+'.npz'))as data:v,t,mi,slots=[data[s]for s in ('v','t','mi','slots')]
    a=np.array([v.min(0),v.max(0)])*SWAP
    a.sort(0)
    assert abs(a-np.array(ref['box'])).max()<.003 and len(t)==ref['triangles'],(k,a,ref['box'])
    return v.astype('f')*.01,t,mi,slots
def location(n,row=None,closed=False):
    row=row or DEFAULT
    if n=='SeatTag':return np.eye(4)
    a=row.get(n,DEFAULT[n])
    if closed and n=='LiftBar':
        a=list(DEFAULT[n]);a[5]=0.;return coord(a,BASE)
    return coord(a,row.get('Gimbal',BASE))
def mesh(n,row=None,closed=False):
    v,t,mi,slots=part(n)
    return apply(location(n,row,closed),v),t,mi,slots
def summary(names):
    for name in names:
        v,t,mi,slots=mesh(name,closed=True);v*=100*SWAP
        print(name)
        for i,k in enumerate(slots):
            o=v[t[mi==i].reshape(-1)]
            print(k[3:],np.r_[o.min(0),o.max(0)].round(1),len(o)//3)
if __name__=='__main__':
    summary(sys.argv[1:]or SOURCES)

