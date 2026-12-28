"""Build a vector-derived in-game HUD font/sprite atlas. Uses OS fonts only at authoring time."""
from host import *
from PIL import Image,ImageDraw,ImageFont
D=B/'Art/Visor';D.mkdir(exist_ok=True,parents=True)
S=2;parts={};fontdir=Path(os.environ['WINDIR'])/'Fonts'
FONTS={'cn':'msyhbd.ttc','text':'msyh.ttc','din':'bahnschrift.ttf','mono':'consolab.ttf'}
from functools import lru_cache
@lru_cache(400)
def font(n,f):return ImageFont.truetype(str(fontdir/FONTS[f]),round(n*S))
WHT='#ECF6FA';BLU='#72E5F8';MIST='#AABFCC';AMBER='#FFB05E';ICE='#D6E4EA';DARK='#10202C'
class Card:
    def __init__(self,n,w,h):
        self.w=w;self.h=h;self.im=Image.new('RGBA',(w*S,h*S));self.draw=ImageDraw.Draw(self.im)
        assert n not in parts
        parts[n]=self.im
    def line(self,a,b,k,w=1.):self.draw.line([(round(x*S),round(y*S)) for x,y in (a,b)],fill=k,width=max(1,round(w*S)))
    def box(self,x,y,w,h,col):self.draw.rectangle((round(x*S),round(y*S),round((x+w)*S)-1,round((y+h)*S)-1),fill=col)
    def txt(self,x,y,text,size,f='cn',c=WHT,mode='lm',fixed=0):
        face=font(size,f)
        if fixed:
            px=x
            for t in str(text):
                self.draw.text((round(px*S),round(y*S)),t,font=face,anchor='mm',fill=c)
                px+=fixed
        else:self.draw.text((round(x*S),round(y*S)),str(text),anchor=mode,fill=c,font=face)
    def poly(self,points,c):self.draw.polygon([(round(x*S),round(y*S)) for x,y in points],fill=c)
    def panel(self,a=185,cut=12,c=(5,13,22)):
        self.poly([(0,0),(self.w,0),(self.w,self.h-cut),(self.w-cut,self.h),(0,self.h)],c+(a,))
        return self
    def key(self,x,y,w,txt):
        self.draw.rounded_rectangle(((x*S,(y-12)*S),((x+w)*S,(y+12)*S)),radius=3*S,fill=(38,63,78,238),outline=(133,161,177,151),width=2)
        self.txt(x+w/2,y+.55,txt,15,'mono',WHT,'mm')
def digits():
    a=Card('digits',370,52)
    for i in range(10):a.txt(18.5+37.*i,27.,str(i),47.,'din','#FFFFFF','mm')
def title():
    a=Card('logo',260,67).panel(172)
    a.box(0,0,3.,67.,BLU)
    for j in range(3):
        x=18+j*10
        a.poly([(x,44),(x+13,21),(x+21,21),(x+8,44)],BLU if j!=1 else WHT)
    a.txt(75,22.,'POLAR   SHIFT',21.5,'din')
    a.line((72.,36.),(238.,36.),(154,206,222,103))
    for k,text in [('Free','自由训练'),('Trial','限时挑战')]:
        b=Card(k,174,22)
        b.txt(0.,11.,'07    / ',15,'mono',BLU);b.txt(68,10.45,text,14,'cn',ICE)
    a=Card('score',268,67).panel(174)
    a.txt(21,21,'命中',15.,'cn',BLU);a.txt(21,46,'HITS',13.,'mono',MIST)
    a.txt(147,33,'/',23.,'mono',MIST,'mm');a.box(252.,13.,2.,39.,BLU)
    a=Card('clock',164,50).panel(211)
    a.txt(14.,25.,'剩余',15.,'cn',MIST);a.txt(130,26,'秒',14.,'cn',AMBER)
    a=Card('slow',158,38).panel(216)
    a.txt(14.,19.,'慢放',16.,'cn',AMBER);a.txt(65.,20.,'0.32 x',17.,'mono',WHT)
    a=Card('skeleton',188,38).panel(213)
    a.txt(13.,19.,'F3',16.,'mono',AMBER);a.txt(52.,19.,'骨骼观察',16.)
    a=Card('frozen',306,40).panel(221)
    a.box(0.,0.,4.,40.,AMBER)
    a.txt(14.,20.,'P   定格',16.,'cn',AMBER);a.txt(93.,20.,'V  切换视角    滚轮  缩放',15.,'cn',WHT)
    a=Card('end',480,118).panel(224)
    a.box(0.,0.,480.,3.,BLU)
    a.txt(24.,25.,'测试完成',17.);a.txt(452.,25.,'STATION  07    /    REPORT',14.,'mono',BLU,'rm')
    a.line((24.,45.),(453.,45.),(183,203,223,116))
    for j,txt in enumerate(['命中','最长连击','个人最佳']):a.txt(24.+j*150.,66.,txt,14.,'cn',MIST)
def instruments():
    for k,name,idcode,cc,second in [('lux','LUX','07',BLU,'光脉冲'),('ion','ION','12',AMBER,'离子波')]:
        a=Card(k,282,92).panel(187)
        a.box(0,0,4,92,cc)
        a.txt(19.,25.,name,24.,'din',cc);a.txt(91.,23.,idcode,17.,'mono',MIST)
        a.txt(20.,51.,second+'   /   '+('01' if k=='lux' else'02'),14.,'cn',ICE)
        a.line((210.,48.),(220.,25.),MIST,1.2)
        a.box(20.,72.,239.,5.,(66,88,102,195))
    for k,name in [('reload','换芯中'),('change','切换中'),('aim','瞄准'),('pulse','发射'),('ready','就绪')]:
        a=Card(k,91,33).panel(195,7)
        a.txt(45.,16.,name,15.,'cn',AMBER if k in ('reload','change')else WHT,'mm')
    a=Card('pilot',242,74).panel(181);a.box(0.,0.,3.,74.,WHT)
    a.line((18.,38.),(221.,38.),(196,221,232,102))
    a.txt(127.,54.,'m/s',13.5,'mono',MIST)
    a.box(104.,57.,2.1,2.1,WHT)
    a.txt(220.,55.,'SH-01',14.,'mono',BLU,'rm')
    for view,s in [('fp','第一人称'),('tp','第三人称')]:
        a=Card(view,110,28);a.txt(0.,14.,s,15.5,'cn',ICE)
    for k,s in [('still','静止'),('walk','行走'),('run','冲刺'),('jump','腾空'),('crouch','蹲姿'),('land','落地')]:
        a=Card(k,72,26);a.txt(0.,13.,s,15.,'cn',BLU)
    for k,s in [('arm','默认'),('flip','左肩'),('right','右肩'),('turn','环视')]:
        a=Card(k,77,26);a.txt(76.,13.,s,14.,'cn',MIST,'rm')
    a=Card('starter',431,43).panel(179)
    for x,t,y in [(14.,'F1','操作'),(111.,'V','视角'),(202.,'G','挑战'),(295.,'HOME','复位')]:
        w=54. if t=='HOME'else 33. if t=='F1'else 29.
        a.key(x,21.5,w,t);a.txt(x+w+9,21.5,y,15,'cn',ICE)
def controls():
    a=Card('help',500,599).panel(237,24,(5,14,23))
    a.box(0.,0.,500.,3.,BLU)
    a.txt(25,39,'操作与动作检查',24.)
    a.txt(475,40,'F1  或  H    收起',15.,'cn',BLU,'rm')
    a.line((25.,70.),(475.,70.),(181,209,221,137))
    pairs=[('W A S D','移动'),('Shift   /   Space','冲刺  /  跳跃'),('Ctrl   /   C','按住下蹲  /  切换蹲姿'),('鼠标左键   /   右键','发射脉冲  /  按住瞄准'),('R','更换能量芯'),('Q    滚轮    1 / 2','切换装备'),('V   /   X','切换视角  /  切换肩侧'),('Alt  +  鼠标 / 滚轮','第三人称环视  /  缩放'),('P  /  F9','角色定格  /  保存截图'),('T   /   F3','慢放  /  显示骨骼'),('F2','隐藏或恢复界面'),('G   /   Home','限时挑战  /  回到起点'),('+   -   /   0','鼠标灵敏度  /  复原')]
    pairs += [('F8   /   F9','回到开场  /  进入基站')]
    for i,(k,txt)in enumerate(pairs):
        y=87.5+i*29.8
        if i in (3,6,11,13):a.line((25.,y-15.),(475.,y-15.),(159,192,208,75))
        a.txt(26.,y,k,16.,'cn',BLU if i in (0,3,6,11,13,14)else WHT)
        a.txt(200.,y,txt,15.5,'text',ICE)
    a.line((25.,525.),(475.,525.),(181,209,221,139))
    a.txt(26.,549.,'左侧跨越障碍，右侧蹲走穿过低架。',15.,'text',MIST)
    a.txt(26.,577.,'自由训练支持定格和慢放。Esc 退出试玩。',15.,'text',MIST)
def pack():
    # Shelf allocator with explicit gutters. UV bounds are pixel exact.
    w=2048;h=2048
    sheet=Image.new('RGBA',(w,h));rows=[];entries={}
    for k,im in sorted(parts.items(),key=lambda i:(-i[1].height,-i[1].width)):
        row=next((r for r in rows if r[1]+im.width+8<w and r[2]>=im.height),None)
        if not row:
            y=8+sum(r[2]+8 for r in rows)
            row=[y,8,im.height];rows.append(row)
            assert row[0]+im.height+8<=h,(k,rows)
        x=row[1];y=row[0];row[1]+=im.width+8;sheet.paste(im,(x,y))
        entries[k]=dict(uv=[x/w,y/h,im.width/w,im.height/h],wh=[im.width/S,im.height/S])
    sheet.save(D/'T_PS_Console.png')
    write(D/'layout.json',entries)
    print(len(entries),'glyph groups',rows)
if __name__=='__main__':
    digits();title();instruments();controls();pack()

