"""Campaign marks, baked at twice the 1600x900 optical reference. All glyphs are
rendered locally, no font engine, widget tick or text layout in the game loop.
Run with the project's art interpreter. Visual order in engraved.json remains the
original pointer ABI. Film titles and recorded speech are separate from this sheet.
"""
from pathlib import Path
from functools import lru_cache
import math,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
P=Path(__file__).resolve().parent/'Art/Flight'
S=6
PAPER='#f5f4eb'; BRASS='#ffcd73'; GLOW='#fffaf2'; COLD='#b6dbe3'
INK='#202224';RED='#ff845c'
sprites={};params={}
def pt(*c):return tuple(round(v*S) for v in c)
@lru_cache(240)
def font(size,kind='c'):
    face={'c':'msyhbd.ttc','normal':'msyh.ttc','mono':'bahnschrift.ttf','wide':'bahnschrift.ttf','reg':'bahnschrift.ttf','n':'bahnschrift.ttf'}[kind]
    f=ImageFont.truetype('C:/Windows/Fonts/'+face,round(S*size))
    if face.startswith('bahn'):f.set_variation_by_axes({'mono':[565,90],'wide':[639,100],'reg':[474,96],'n':[607,79]}[kind])
    return f
def width(t,sz=16,k='c'):return font(sz,k).getlength(t)/S
class Plate:
    def __init__(self,key,w,h):
        self.w=int(math.ceil(w));self.h=int(math.ceil(h));self.x=self.w*.5;self.y=self.h*.5
        assert key not in sprites,key
        self.key=key
        self.im=Image.new('RGBA',pt(self.w,self.h));self.d=ImageDraw.Draw(self.im)
        sprites[key]=self
    def rect(self,x,y,w,h,col,r=0):
        self.d.rounded_rectangle(pt(x,y,x+w,y+h),S*r,fill=col)
    def line(self,xy,col=PAPER,t=1):
        self.d.line(pt(*xy),col,round(S*t),joint='curve')
    def text(self,x,y,t,z=16,col=PAPER,k='c',edge=0):
        f=font(z,k)
        l,top,r,bot=f.getbbox(t)
        self.d.text((x*S-.5*(l+r),y*S-.5*(top+bot)),t,font=f,fill=col,
            stroke_width=round(S*edge),stroke_fill=(6,9,11,211))
    def disk(self,x,y,r,col,b=0):
        self.d.ellipse(pt(x-r,y-r,x+r,y+r),fill=col if not b else None,outline=col,width=round(S*b))
    def poly(self,pts,col):self.d.polygon(pt(*pts),col)
    def shade(self,opacity=.8,blur=1.35,down=1.1,stroke=0):
        a=self.im.getchannel('A')
        if stroke:a=a.filter(ImageFilter.MaxFilter(2*round(S*stroke)+1))
        a=a.filter(ImageFilter.GaussianBlur(blur*S)).point(lambda v:round(v*opacity))
        shadow=Image.new('RGBA',self.im.size,(3,5,7,0));shadow.putalpha(ImageChops.offset(a,0,round(S*down)))
        self.im=Image.alpha_composite(shadow,self.im);self.d=ImageDraw.Draw(self.im)
    def fade(self,m=0.77,flank=24.,h=0.,lo=0.,tone=(8,10,11)):
        # Vary opacity, never bake lettering into a flat UI card.
        a=Image.new('L',(self.w*S,1))
        def f(i):
            j=min(i,self.w*S-i)/S
            return math.sin(math.pi*.5*min(j/flank,1))**2
        a.putdata([round(255*m*f(i)) for i in range(self.w*S)])
        blur=Image.new('RGBA',self.im.size,(*tone,0))
        z=Image.new('L',self.im.size);ht=round((h or self.h)*S)
        z.paste(a.resize((self.w*S,ht)),(0,round((self.y+lo)*S-ht/2)))
        blur.putalpha(z)
        self.im=Image.alpha_composite(blur,self.im);self.d=ImageDraw.Draw(self.im)
def action(n,key,s,hold=False):
    wide=key in ('Enter','Tab','空格','Esc')
    kw={'Enter':48,'Tab':36,'空格':45,'Esc':36}.get(key,25)
    h=24 if wide else 25
    gap=11.;sz=16.2
    if n=='TabGuide':sz=14.2
    textw=width(s,sz)
    a=Plate(n,math.ceil(textw)+kw+gap+58,44)
    x=29;y=a.y
    a.rect(x-.7,y-h/2-.44,kw+1.4,h+1.91,(10,11,13,192),2)
    a.rect(x,y-h/2,kw,h+1,'#999890',1.5)
    a.rect(x,y-h/2,kw,h-1.36,PAPER,1.5)
    a.text(x+kw*.5,y-1,key,13.9 if key=='空格' else 15.2 if wide else 18.8,INK,'c' if key=='空格' else 'wide')
    a.text(x+kw+gap+textw/2,y,s,sz,PAPER,'c',.32)
    a.shade(.83,1.15,.95)
    a.fade(.65 if n!='TabGuide' else .54,30,33)
    params[n]={'key':key,'verb':s,'dx':x+kw/2-a.x,'width':kw,'hold':hold}
def prompt():
    base={'Exit':'下车','Climb':'返回驾驶室','Access':'接通旁路','Dispatch':'确认登舱',
        'ReturnSeat':'入座 08A','Seat':'入座 07A','Release':'解带离座','Rider':'进入返程舱',
        'Check':'请求放行','ToOrbit':'进入轨道站','ToHome':'返回基站','Return':'请求入舱',
        'Pair':'连接救援索','Mount':'接管炮座','Dismount':'离座','Core':'进入控制室',
        'Burn':'点火','Sky':'校准航线','Home':'返回车库','Epilogue':'观看结局','Activate':'接入',
        'EnterBay':'进入基站','SelectArc':'选定航段','ConfirmTrim':'锁定航向','PortParked':'下车交付电源',
        'PortResetGrip':'松开后再试','PortUnlockGate':'进入基站货道'}
    for n,t in base.items():action(n,'E',t)
    for k,n,t in (
        ('W','Ready','起步'),('空格','Stop','刹车'),('V','Look','看向舷窗'),('F','Brake','制动'),('R','Change','换弹'),
        ('A','FinePort','向左微调'),('D','FineStar','向右微调'),('Enter','DeckReturn','返回观景台'),
        ('Enter','TryAgain','从检查点重试'),('Enter','ContinueWork','继续'),('S','PortReverse','倒回泊位'),
        ('W','PortAdvance','向前对准吊机'),('Tab','TabGuide','按住查看地图与指引'),
        ('空格','Tie','按住系紧安全带'),('K','Photo','按住取景'),('E','Hold','按住修复'),
        ('E','PortRelease','按住解锁货架'),('E','PortGrip','按住解锁货架')):
        action(n,k,t,t.startswith('按住'))
    for arrow,s in (('TurnA','A'),('TurnD','D')):
        a=Plate(arrow,55,38);dx=1 if s=='D' else -1
        x=a.x-8*dx;a.rect(x-11,7,22,23,PAPER,1.2);a.text(x,18,s,16,INK,'wide')
        a.line((x+18*dx,13,x+24*dx,18,x+18*dx,23),PAPER,1.7);a.shade()
    for i in range(49):
        a=Plate('Hold'+str(i),42,42)
        path=pt(2.6,2.6,39.4,39.4)
        a.d.arc(path,0,360,(0,3,5,210),round(2.94*S))
        if i:a.d.arc(path,-90,-90+360*i/48,BRASS,round(2.45*S))
        a.shade(.68,.61,.32)
def locators():
    # Duplicated state names on the truck's key sheet have a Port prefix.
    labels=dict(Dock='内闸',Gate='外闸',SealPoint='气闸中心',In='舱内',Engine='发动机控制台',
        Pilot='主控室',Contact='救援信标',ReturnCar='返程舱',DoorB4='登舱口',Port='检修端子',
        Waiting='正在等你',Airbridge='接驳通道',Hall='基站',Cross='入口',Bed='泊位',
        Reactor='反应堆',Head='炮座',Drone='拦截编队',Target='目标',Watch='值守员',
        Parking='停车区',Truck='运载车',Medical='受损',ToSign='前往路标',Aisle='沿检修通道前进',
        ReturnDoor='车库',BurnPoint='点火操作台',SkyMap='航线台',GateUp='进入气闸',
        BrakeDist='制动',StationGun='07 轨道炮座',HomeDoor='返回外闸',LinkNode='护盾节点',Path='主路',
        OutboundSeat='07A 座位',InboundSeat='08A 座位',Overlook='观景台',SideEntry='检修门',
        IceRoad='冰面风口',BayRoad='旧运料渠',Fork='分岔口',UpperRamp='上行口',Yard='货场',
        FirstPanel='检修端子 01',SecondPanel='检修端子 02',CrossWind='横风路段',PitStop='检修湾',
        BlackIce='暗冰路段',CanalExit='运料渠出口',MergePoint='汇合点',LockExit='舱外通道',
        Opponent='拦截者',Rack='电源箱锁扣',Lifting='应急电源',Approach='基站货道',PowerBay='07 卸货位')
    for key,t in labels.items():
        z=15.5;w=width(t,z)
        p=Plate(key,w+12,30)
        p.text(p.x,p.y-.2,t,z,PAPER,'c',.63)
        p.shade(.92,1.45,1.,.4)
        params[key]={'label':t,'typewidth':round(w,2)}
    for a in range(10):
        p=Plate('Digit'+str(a),20,29)
        p.text(p.x,p.y,str(a),24.8,GLOW,'mono',.56);p.shade(.85,1.4,.84,.26)
    for n,t,z in [('Unit','m',15.),('UnitBrake','m',14.),('KMH','km/h',14.4)]:
        a=Plate(n,width(t,z,'reg')+11,24);a.text(a.x,a.y,t,z,PAPER,'reg',.47);a.shade(.85)
    a=Plate('Silk',210,32);a.fade(.54,28.,24.)
    a=Plate('Pin',32,32)
    a.poly((6.5,10.5,25.5,10.5,16,23.25),'#181614')
    a.poly((8,11.2,24,11.2,16,21.8),'white')
    a.poly((12.9,13.4,19.1,13.4,16,17.8),'#211e1a')
    a.shade(.98,1.51,1.,.46)
    a=Plate('Edge',32,32)
    for shift,col in [(0,'#ffffff'),(-6.4,'#c8c7c1')]:
        a.line((12+shift,7.5,21+shift,16,12+shift,24.5),'#151713',5.25)
        a.line((12+shift,7.5,21+shift,16,12+shift,24.5),col,2.45)
    a.shade(.98,1.33,1.1)
    for marker in ['Enemy','Friend','Danger']:
        a=Plate(marker,31,29)
        if marker=='Friend':
            a.poly((9,8,22,8,22,16,15.5,21,9,16),'white')
            a.rect(12,11,7,3,'#121917')
        else:
            a.line((8,10,15.5,16,23,10),'white',2.58)
            if marker=='Danger':a.line((8,16,15.5,22,23,16),'white',2.58)
        a.shade(.94,1.12,.4,.9)
def states():
    idle=dict(Seal='闭锁',ReturnBolt='待机',Handover='交接',Free='放行',Open='开启中',Pairing='救援已接通',
        UnitOk='就绪',Reverse='倒车',CrabOn='蟹行',ReadySeat='07A',Boost='蓄能',Vent='泄压',Refill='增压',
        Joining='等待同行人员',Tug='正在连接',Align='稳定中',Sweep='复位中',TrimDone='航向已锁定')
    caution=dict(Charge='体力不足',Frost='路面结冰',RightSide='右侧净空不足',LeftSide='左侧净空不足',
        Warning='偏离道路',PortAlignL='向左修正',PortAlignR='向右修正',PortStraighten='回正车身')
    for k,t in {**idle,**caution}.items():
        warn=k in caution;w=width(t,15.6)
        a=Plate(k,w+53,34);x=19;y=a.y
        if warn:
            a.line((x-7,y+6,x,y-6.8,x+7,y+6,x-7,y+6),BRASS,1.6)
            a.line((x,y-2.3,x,y+1.3),BRASS,1.43);a.disk(x,y+3.48,.92,BRASS)
        else:
            col=BRASS if k in ('Seal','ReturnBolt','Vent','Refill','Boost','Align','Joining') else '#94d4bc'
            a.rect(x-2.4,y-5,4.8,10,col,1)
        a.text(31+w*.5,y,t,15.6,BRASS if warn else PAPER)
        a.shade(.82,.95,.75);a.fade(.76,14,26)

def sights():
    # Each segment has a 1px umbra and translucent penumbra for the snow and the unlit aisle.
    a=Plate('Hair',16,8)
    a.rect(3.29,2.29,9.42,3.42,(2,3,4,206),.47)
    a.rect(4.19,3.23,7.62,1.54,GLOW,.31)
    a.shade(.7,.49,.32)
    a=Plate('Bead',9,9);a.disk(4.5,4.5,2.34,(0,0,0,215));a.disk(4.5,4.5,1.29,GLOW)
    a.shade(.6,.54,.21)
    a=Plate('Touch',34,34)
    for x in (-1,1):
        for y in (-1,1):
            a.line((17+5*x,17+5*y,17+10.2*x,17+10.2*y),'white',1.47)
    a.shade(.94,.75,.44,.6)
    a=Plate('Crack',48,48)
    for x in (-1,1):
        for y in (-1,1):
            a.line((24+12*x,24+5*y,24+16*x,24+9*y),'white',1.52)
    a.shade(.94,.68,.47,.55)
    a=Plate('Fall',44,44)
    for x in (-1,1):
        for y in (-1,1):
            a.line((22+5.6*x,22+5.6*y,22+12*x,22+12*y),'white',2.05)
        a.line((22+12*x,22,22+16.5*x,22),'white',1.58)
    a.shade(.94,.74,.64,.61)
    a=Plate('Bearing',248,248)
    # Compact tapered crescent, screen bearing is provided by the existing pawn.
    for i in range(-38,39):
        f=(1-(i/39)**2)**2
        a.d.arc(pt(16,16,232,232),i-90,i-88.95,(255,255,255,int(250*f)),max(1,int(S*(.5+5*f))))
    a.poly((120,12,128,12,124,18),'white');a.shade(.86,.79,.59,.24)
    a=Plate('Sight',76,76)
    a.disk(38,38,1.46,PAPER)
    for s in (1,-1):
        a.line((38+s*7,38,38+s*24,38),PAPER,1.1)
        for i in (14,21):a.line((38+s*i,38,38+s*i,40.7),PAPER,1.)
    a.line((38,47,38,63),PAPER,1.25);a.line((35,55,41,55),PAPER,1.05)
    a.shade(1.,.72,.48,.54)
    a=Plate('Brackets',83,83)
    for s in (-1,1):
        for j in (-1,1):
            a.line((41.5+s*20,41.5+j*30,41.5+s*30,41.5+j*30,41.5+s*30,41.5+j*20),'white',1.25)
    a.shade(.9,.88,.45,.57)
    a=Plate('Shroud',344,80)
    for j in range(a.h*S):
        t=j/(a.h*S);v=(math.sin(math.pi*t)**.66)*.613
        a.d.line((0,j,a.w*S,j),fill=(6,7,8,round(v*255)))
    m=Image.new('L',(a.w*S,1))
    m.putdata([round(255*math.sin(math.pi*i/(a.w*S))**.63)for i in range(a.w*S)])
    a.im.putalpha(ImageChops.multiply(a.im.getchannel('A'),m.resize(a.im.size)))
    # Tabular figures are sampled separately; single-digit amounts use only one wheel.
    for i in range(10):
        a=Plate('Figure'+str(i),26,42)
        a.text(a.x,a.y,str(i),36.8,'white','n',.32);a.shade(.92,1.42,1.,.36)
    for k in ('LUX','ION'):
        a=Plate('Model'+k,62,27)
        a.text(34,13.5,k,16.65,PAPER,'wide',.4)
        a.shade(.82,1.04,.82)
    for k,t in [('Switching','切换中'),('Replacing','换弹中'),('DangerLife','重伤')]:
        a=Plate(k,66,27);a.text(a.x,a.y,t,14,BRASS if k!='DangerLife' else RED,'c',.4)
        a.shade(.78)
    a=Plate('CrossMed',24,24)
    a.rect(5,10,14,4,'white');a.rect(10,5,4,14,'white');a.shade(.93,.9,.7,.52)
    a=Plate('ChargeDivider',13,30)
    a.line((8.8,4.5,4.2,25.5),'#d9d8cf',1.16)
    a.shade(.94,.81,.65,.55)
def registers():
    # The station mount retains its paired mechanical indicators.
    for i in range(7):
        t=Plate('Counter'+str(i),138,56)
        t.rect(2,2,134,52,'#151619',2);t.rect(5,5,128,46,'#313438',1)
        t.rect(6,6,126,44,'#0d1011',1)
        if i<6:
            s='空仓' if not i else '末发' if i==1 else '余弹'
            c=RED if not i else BRASS if i==1 else PAPER
            t.text(38,27,s,18,c);t.rect(71,14,1.,28,'#565853')
            t.text(101,28,str(i),40,c,'n')
    for i in range(6):
        t=Plate('Count'+str(i),88,39);t.fade(.75,8,31)
        c=RED if not i else BRASS if i==1 else PAPER
        t.text(30,19,'空仓' if not i else '余弹',15.5,c)
        t.text(65,19,str(i),23,c,'mono')
    a=Plate('Carriage',108,32)
    a.rect(4,10,49,12,'#53565a',1);a.rect(5,11,47,10,'#090b0c',1)
    a.text(79,16,'复位',15.8,BRASS)
    a=Plate('Catch',11,12);a.rect(.6,1,9.7,10,'#d4c6a2');a.line((2,2,9,2),PAPER,1.3)
    for k in ('RoadDial','Baro'):
        a=Plate(k,144,124);x,y=a.x,a.y-10
        a.disk(x,y,61,'#141619');a.disk(x,y,60,'#464644');a.disk(x,y,59,'#0d1012');a.disk(x,y,56.7,'#181c1c')
        a.rect(26,91.7,92,16,'#181c1c',2)
        bar=k=='Baro';count=50 if bar else 40
        for j in range(count+1):
            ang=math.radians(142+256*j/count);c=math.cos(ang);s=math.sin(ang)
            hi=j%5==0;r=47.8 if hi else 51.2
            a.line((x+r*c,y+r*s,x+55.1*c,y+55.1*s),BRASS if j>=count-5 and not bar else PAPER,1.44 if hi else .62)
            if j%10==0:a.text(x+39*c,y+39*s,str(j*2),10.5,PAPER,'mono')
        a.rect(48,35,48,25,'#060809',1)
        a.text(x,y+18,'kPa' if bar else 'km/h',12.6,'#bebeb1','mono')
        a.shade(.79,1.34,1.)
def pack():
    prompt();locators();states();sights();registers()
    units=2
    groups=[['Hold'+str(i)for i in range(49)]]
    groups.extend([[k+str(i)for i in range(n)] for k,n in [('Counter',7),('Digit',10),('Figure',10),('Count',6)]])
    used=set(sum(groups,[]))
    rows=groups+[[k]for k in sprites if k not in used]
    output={};sheet=Image.new('RGBA',(2048,2048))
    gap=2
    def dims(k):
        a=sprites[k];q=1 if k in ('Bearing','Silk','Shroud') else units
        return a.w*q,a.h*q
    def bounds(line):
        x,y=dims(line[0]);cols=13 if line[0]=='Hold0' else len(line)
        return (x+gap*2)*cols,(y+gap*2)*math.ceil(len(line)/cols),cols
    # One high precision UI texture. Keep vertically adjacent cells together for scrubbing.
    skyline=[0]*2048
    for line in sorted(rows,key=lambda l: -max(bounds(l)[:2])):
        w,h,cols=bounds(line)
        y,x=min((max(skyline[i:i+w]),i)for i in range(len(skyline)+1-w)if i==0 or skyline[i-1]!=skyline[i])
        assert y+h<=2048 and x+w<=2048,(line[0],x,y,w,h)
        skyline[x:x+w]=[y+h]*w
        for j,key in enumerate(line):
            a=sprites[key];w0,h0=dims(key)
            x0=x+gap+j%cols*(w0+2*gap);y0=y+gap+j//cols*(h0+2*gap)
            sheet.paste(a.im.resize((w0,h0),Image.Resampling.LANCZOS),(x0,y0))
            output[key]=dict(wh=[a.w,a.h],uv=[n/2048 for n in (x0,y0,w0,h0)],**params.get(key,{}))
    for i in range(49):
        base=output['Hold0']['uv']
        assert output['Hold'+str(i)]['uv'][:2]==[base[0]+88*(i%13)/2048,base[1]+88*(i//13)/2048]
    P.mkdir(exist_ok=True,parents=True)
    (P/'Field.json').write_text(json.dumps(output,ensure_ascii=False,indent=1),encoding='utf8')
    sheet.save(P/'T_PS_Field.png')
    print(len(output),'sprites, used',max(skyline),'px')
if __name__=='__main__':pack()
