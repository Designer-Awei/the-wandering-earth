"""Bastion. Pigments are scene-linear and the label atlas is in sRGB."""
from pathlib import Path
import sys,os,json,hashlib
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
B=D.parents[1];W=B.parent
assert D.name=='Gun' and B.name=='ExpeditionForge_R4'
OUT=D/'Assets';TMP=D/'Work';LOG=D/'Reports';IMG=D/'Proof'
for p in [OUT,TMP,LOG,IMG]:p.mkdir(exist_ok=True)
sys.path[:0]=[str(D),str(B/'UE'),str(B/'Art')]
import gun_schema as ref
def deps():
    for d in (W/'CharacterLab/Iteration/Lib',W/'CharacterLab/Iteration/V2/Studio'):
        sys.path.insert(0,str(d))
def pin(n=2):
    if os.name!='nt':return
    import ctypes
    k=ctypes.windll.kernel32
    h=k.GetCurrentProcess()
    a=ctypes.c_size_t();s=ctypes.c_size_t()
    if not k.GetProcessAffinityMask(h,ctypes.byref(a),ctypes.byref(s)):return
    choices=[1<<b for b in range(64) if a.value&(1<<b)]
    mask=sum(choices[-n:])
    if mask:k.SetProcessAffinityMask(h,ctypes.c_size_t(mask))
def read(f):return json.loads(f.read_text('utf-8-sig'))
def save(f,value):
    assert f.resolve().is_relative_to(D)
    f.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
# key -> scene-linear RGB, roughness, fraction of bare metal, glow intensity.
P={
'void':((.005,.007,.009),.826,.063,0),
'shade':((.010,.013,.017),.776,.085,0),
'rubber':((.023,.026,.029),.713,.044,0),
'carbon':((.023,.032,.043),.54,.47,0),
'coal':((.038,.046,.055),.605,.345,0),
'iron':((.085,.097,.11),.484,.79,0),
'navy':((.046,.072,.093),.537,.344,0),
'cast':((.127,.146,.161),.593,.695,0),
'blue':((.127,.177,.204),.543,.21,0),
'slate':((.212,.236,.247),.56,.294,0),
'zinc':((.335,.37,.382),.447,.824,0),
'steel':((.215,.241,.26),.365,.928,0),
'bright':((.51,.534,.544),.279,.947,0),
'titan':((.24,.213,.198),.417,.871,0),
'bronze':((.322,.207,.103),.489,.825,0),
'copper':((.352,.111,.045),.444,.755,0),
'salt':((.567,.56,.497),.493,.124,0),
'lunar':((.418,.435,.421),.536,.156,0),
'ice':((.693,.704,.659),.514,.115,0),
'bone':((.468,.402,.296),.527,.215,0),
'oxide':((.202,.037,.019),.602,.346,0),
'orange':((.661,.127,.027),.479,.162,0),
'honey':((.857,.437,.036),.514,.172,0),
'red':((.503,.038,.023),.515,.185,0),
'teal':((.035,.206,.197),.479,.202,0),
'glass':((.009,.029,.035),.214,.735,0),
'cloth':((.079,.098,.122),.795,.06,0),
'pad':((.052,.064,.058),.734,.04,0),
'led':((.165,.717,.848),.36,.181,2.63),
'marker':((1.,.376,.066),.407,.227,3.15),
'pearl':((.823,.931,.967),.42,.234,3.25),
'ruby':((.855,.055,.032),.34,.213,2.51)}
assert len(P)==32
SLOTS=['BG_Paint','BG_Imprint','BG_Charge','BG_Optic']
TAGS=['bastion','power','lift','trunnion','heat','rail','safety','sleeve','rotor','bracket','warning','cells','pilot','frame','gimbal','aft','aim','controller','readout','induct','danger','port','channel','bay','yard','cassette','cycle','steps','ring','lock','stripe','insulate']
def chart(k):
    i=TAGS.index(k);x=i%4;y=i//4
    return (x/4.+.002,1.-y/8.-.002,.25-.004,.125-.004)
