"""Generate the original texture atlases for TWE equipment. Run in desktop Python."""
from pathlib import Path
import sys, os, math
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
S=Path(__file__).resolve().parents[2]/'Resources'/'Textures'/'ENV'
S.mkdir(parents=True,exist_ok=True)
F=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
def font(sz,kind='bold'):
    return ImageFont.truetype(str(F/{'bold':'arialbd.ttf','cn':'simhei.ttf','main':'bahnschrift.ttf','mono':'consolab.ttf'}[kind]),int(sz))
def label(d,pt,s,h,fill,kind='main',anchor='lt'):
    d.text(pt,s,font=font(h,kind),fill=fill,anchor=anchor)
def tile(n,seed=26):
    # Periodic fractal wear: broad staining, cross-grain machining and scratches.
    rng=np.random.default_rng(seed)
    def noise(k,y=None):
        a=rng.normal(0,1,(y or k,k)).astype(np.float32)
        x=np.arange(n,dtype=np.float32)*k/n;v=np.arange(n,dtype=np.float32)*(y or k)/n
        return cv2.remap(a,*np.meshgrid(x,v),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    b=sum(noise(k)*amp for k,amp in [(4,.19),(10,.19),(27,.15),(75,.15),(182,.12),(491,.12),(n,.11)])
    ae=np.zeros((n,n),np.uint8)
    for i in range(1050):
        x,y=rng.integers(n,size=2)
        l=int(rng.exponential(n*.024))
        th=rng.normal(-.04,.25) if i%3 else rng.uniform(0,6)
        for a in (x-n,x,x+n):
            for z in (y-n,y,y+n):
                cv2.line(ae,(a,z),(int(a+l*math.cos(th)),int(z+l*math.sin(th))),int(rng.uniform(50,180)),1,cv2.LINE_AA)
    value=np.clip(.82+.19*b+.042*noise(15,680)-np.maximum(0,b-.34)**2*.61-ae/900,.21,.998)
    rough=np.clip(.52+.38*b+.09*noise(670)+ae/1000,.03,.96)
    patina=np.clip(.2+1.36*(b-.18)+.08*noise(4,350)+ae/520,.0,1)
    Image.fromarray((np.stack([value,rough,patina],2)*255).astype('uint8')).save(S/'T_SH_Wear.png')
    z=.015*noise(128)+.01*noise(480)+.021*noise(28)+ae/980
    x,y=[np.roll(z,-1,i)-np.roll(z,1,i) for i in (1,0)]
    v=np.stack([-x*2.,y*2.,np.ones_like(z)],2)
    v/=np.linalg.norm(v,axis=2,keepdims=True)
    Image.fromarray(np.uint8((v*.5+.5)*255)).save(S/'T_SH_Grain.png')

def paint():
    items=[
        ('47','极昼运输','POLAR FREIGHT'),('H  47','重载平台','HEAVY CARRIER'),('M6','六轴联动','ALL WHEEL STEER'),('04','检修口','SERVICE BAY'),
        ('17','通行闸','CHECKPOINT'),('18','通行闸','CHECKPOINT'),('06','升降舱','ASCENT'),('L3','归位槽','CRADLE'),
        ('C4','制动总成','BRAKE CONTROL'),('08','检修桥','CATWALK'),('R2','转子','ROTOR SECTOR'),('13','换热井','EXCHANGER'),
        ('E3','气闸','AIRLOCK'),('A1','对接','DOCKING'),('T2','系绳','TETHER'),('09','轨道站','ORBITAL LAB'),
        ('CAUTION','高压危险','DANGER  /  380 V'),('LOCK','暂停通行','LANE CLOSED'),('PULL','应急手柄','MANUAL RELEASE'),('N 37','北线运输','NORTH TRANSIT'),
        ('+  7','冷却液','COOLANT'),('B-4','维护单元','ACCESS'),('03','辅助电源','POWER'),('N6','巡检机','INSPECTION'),
        ('UP','上行','ASCENT'),('EVA','出舱','EXTRAVEHICULAR'),('N 12','液压回路','HYDRAULICS'),('T-5','管线接口','MANIFOLD'),
        ('01','高压阀','INTAKE'),('12','控制室','STATION'),('B2','扭矩','TORQUE'),('X9','供能组','POWER UNIT')]
    for material in ('Paint','Stencil','Lamp'):
        sheet=Image.new('RGBA',(2048,2048),(0,0,0,0))
        for i,(serial,cn,en) in enumerate(items):
            bg=['#182633','#bd421e','#cfd4cf','#d89428'][i%4]
            fg='#f2f4ef' if i%4<2 else '#172230'
            if material!='Paint': bg=(0,0,0,0);fg='#f3f3ea' if material=='Stencil' else '#9ceeff'
            c=Image.new('RGBA',(512,256),bg)
            d=ImageDraw.Draw(c)
            if material=='Paint':
                d.rectangle((10,10,501,245),outline=fg,width=2)
                for x in (21,490):
                    for y in (18,237): d.ellipse((x-3,y-3,x+3,y+3),fill=fg)
            if len(serial)>4:
                label(d,(30,40),serial,94,fg,'bold')
            else:
                label(d,(27,30),serial,156 if len(serial)<3 else 126,fg,'bold')
                for j in range(8):
                    x=362+j*15
                    d.polygon([(x,32),(x+9,32),(x-10,72),(x-19,72)],fill=fg)
                label(d,(483,87),f'{i+1:02d} / A',29,fg,'mono','rt')
            d.line((31,169,482,169),fg,3)
            label(d,(27,187),cn,40,fg,'cn')
            label(d,(483,194),en,26,fg,'mono','rt')
            sheet.paste(c,(i%4*512,i//4*256))
        (sheet.convert('RGB') if material=='Paint' else sheet).save(S/f'T_SH_{material}.png')
def panel():
    atlas=Image.new('RGB',(2048,2048))
    for i,ttl in enumerate(['牵引系统','制动压力','路线引导','电机温度','载荷状态','舱外气压','制动配平','驱动阵列']):
        b=Image.new('RGB',(1024,512),'#050d14');d=ImageDraw.Draw(b)
        C='#9bc6d7';A='#ffa539';W='#e1f6fd';K='#183240'
        d.rectangle((6,7,1016,504),outline='#2e4e60',width=3)
        for x in range(30,997,35): d.line((x,94,x,447),'#0f1c27')
        for y in range(99,455,30): d.line((29,y,994,y),'#10202b')
        d.rectangle((30,32,44,67),fill=A)
        label(d,(62,30),ttl,38,W,'cn');label(d,(255,38),['TRACTION','BRAKE PRESSURE','GUIDANCE','HEAT','ACCELERATION','AIRLOCK','TRIM','DRIVE'][i],28,C,'mono')
        label(d,(985,32),f'SYS  /  0{i+1}      16:08:47',27,W,'mono','rt')
        d.line((30,83,990,83),C,2)
        label(d,(38,467),'TWE    /   47 - 02           LOCAL BUS    +     ONLINE',21,C,'mono')
        label(d,(990,468),'01  02  03    ▸',21,A,'mono','rt')
        d.line((30,447,990,447),K,3)
        if i in (0,1,4,5):
            for j in range(71):
                a=(.8+j/50)*math.pi
                x,y=math.cos(a),math.sin(a)
                ink=A if j>55 else C if j%5 else W
                r=145 if j%5==0 else 159
                d.line((266+x*r,282+y*r,266+x*174,282+y*174),ink,4)
                if j<32: d.line((266+x*177,282+y*177,266+x*182,282+y*182),A,9)
            label(d,(266,222),['08','4.1','','','0.9','01'][i],99,W,'main','mt')
            label(d,(266,340),['KM/H','MPA','','','G','KPA'][i],26,A,'mono','mt')
            for j,name in enumerate(('MAIN','AUX','HEAT','DIFF','BUS','LOAD')):
                y=128+j*50
                label(d,(513,y),name,23,C,'mono')
                for k in range(25):
                    x=609+k*12
                    d.rectangle((x,y,x+8,y+16),fill=(C if j!=3 else A) if k<((j*7+2*i)%19+5) else K)
                label(d,(985,y),str((j*27+63)%99)+'.0',23,W,'mono','rt')
        elif i==2:
            for j in range(8):
                q=j*j*3+12
                d.line((501-q*1.8,161+q,501+q*1.8,161+q),C,2)
            for j in (-1,1):
                d.line((501+j*90,155,501+j*380,423),W,5)
                d.line((501+j*80,155,501+j*310,423),A,3)
            d.line((501,399,501,297,622,204,622,135),A,9)
            label(d,(80,142),'017',60,A)
            label(d,(77,222),'GATE  /  R',25,C,'mono')
            label(d,(944,148),'146 m',45,W,'main','rt')
        else:
            for j in range(37):
                x=76+j*24
                d.rectangle((x,291,x+13,360),fill=(W if j<26 else A if j<33 else K))
                if j%4==0: d.line((x,368,x,379),C,2)
            d.line((805,302,805,382),W,4)
            label(d,(71,120),['','','','042','','','0.017','04.86'][i],114,W)
            label(d,(939,190),'OUTPUT   /   86.5 %',28,A,'mono','rt')
            label(d,(70,401),'0                 25                50                 75                100',20,C,'mono')
        atlas.paste(b,(i%2*1024,i//2*512))
    atlas.save(S/'T_SH_Panel.png')
if __name__=='__main__':
    tile(1024);paint();panel()
