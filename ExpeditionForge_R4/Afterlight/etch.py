"""Draw native-scale glass lettering, keyed switch caps and numbered instrument faces.
Each sample cell has its own dark seal so light backgrounds cannot erase a decision.
"""
from cabin import *
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from functools import lru_cache
import math,sys
A=QB/'Art/Flight'
ZOOM=4
ICE='#cffaff';WARM='#ffd795';SALMON='#ff9c7c'
FIELD='#06141c';TRIM='#43606a';METAL='#9bb3b7';WHITE='#f4fbfc'
def S(x):return int(round(x*ZOOM))
def pt(x):return tuple(S(i)for i in x)
@lru_cache(None)
def font(n,kind='zh'):
    name=dict(zh='msyhbd.ttc',mono='bahnschrift.ttf',key='segoeuib.ttf',digits='consolab.ttf')[kind]
    return ImageFont.truetype(str(Path('C:/Windows/Fonts')/name),S(n))
def width(s,n=17,k='zh'):return font(n,k).getlength(s)/ZOOM
def label(d,x,y,t,sz=17,c=WHITE,k='zh',stroke=0.,outline='#00080d'):
    face=font(sz,k)
    x0,y0,x1,y1=face.getbbox(t)
    d.text((S(x)-(x0+x1)//2,S(y)-(y0+y1)//2),t,font=face,fill=c,stroke_width=S(stroke),stroke_fill=outline)
def rr(d,x,y,z,h,r,fill,edge=None,w=1.):
    d.rounded_rectangle(pt((x,y,z,h)),S(r),fill,outline=edge,width=S(w))
def line(d,p,c,w=1.):
    d.line([pt(v)for v in p],fill=c,width=S(w),joint='curve')
def disc(d,x,y,r,c,edge=None,w=1.):
    d.ellipse(pt((x-r,y-r,x+r,y+r)),fill=c,outline=edge,width=S(w))
tiles={}
def canvas(n,w,h):
    w,h=map(math.ceil,(w,h));assert n not in tiles
    p=Image.new('RGBA',(S(w),S(h)))
    tiles[n]=p
    return ImageDraw.Draw(p)
def cast(n,opacity=206,blur=2):
    p=tiles[n];blurred=p.split()[-1].filter(ImageFilter.GaussianBlur(S(blur))).point(lambda x:x*opacity/255)
    base=Image.new('RGBA',p.size,(0,4,7));base.putalpha(blurred);base.alpha_composite(p);tiles[n]=base
def keycap(n,key,text):
    kind='key'if key.isascii() else 'zh'
    k=max(27.,width(key,15,kind)+12.)
    tw=width(text,18);w=math.ceil(29+k+tw);h=40
    d=canvas(n,w,h)
    rr(d,6,6,8+k,34,5,'#06141d',FIELD,1.4)
    rr(d,7.6,7.2,6.4+k,31.9,3.8,'#d4f3f6','#eefdfd',1.15)
    label(d,7.+k*.5,19.1,key,15,'#08141a',kind)
    label(d,16.+k+tw*.5,19.6,text,18,WHITE,'zh',2.1)
    cast(n)
def sign(n,text,colour=ICE,lamp='ok',sz=16):
    # Individual backlit status windows. State can be read from the symbol as well as the tint.
    t=width(text,sz);w=math.ceil(41+t);h=36
    d=canvas(n,w,h)
    rr(d,3.5,3.5,w-3.5,h-3.5,4,'#041018','#0b151b',1.6)
    rr(d,4.9,4.9,w-4.9,h-4.9,2.5,'#0c1b21','#40545b',.79)
    x,y=18,18
    if lamp=='ok':
        disc(d,x,y,5.2,'#0c3639',colour,1.52)
        disc(d,x,y,2.,colour)
    elif lamp=='warn':
        line(d,[(x-7,y+5),(x,y-6),(x+7,y+5),(x-7,y+5),(x,y-6)],colour,1.5)
        line(d,[(x,y-2),(x,y+1)],colour,1.4);disc(d,x,y+3,.67,colour)
    elif lamp=='no':
        disc(d,x,y,6.,None,colour,1.65);line(d,[(x-4,y+4),(x+4,y-4)],colour,1.65)
    elif lamp=='pause':
        for i in [-1,1]:line(d,[(x+i*2.35,y-5),(x+i*2.35,y+5)],colour,2.55)
    else:
        line(d,[(x-6,y),(x-3,y),(x-1,y-5),(x+2,y+4),(x+4,y),(x+7,y)],colour,1.69)
    label(d,29+t/2.,17.8,text,sz,colour)
    cast(n,117,1.25)
def legend(n,s,c=ICE,sz=16):
    w=math.ceil(width(s,sz)+16);d=canvas(n,w,sz+16)
    label(d,w*.5,sz*.5+7.6,s,sz,c,'zh',1.9);cast(n)
def display():
    # A row of numeric drum apertures, not UI font calls. Use one sample per value.
    for series,colour in [('LUX',ICE),('ION',WARM)]:
        for i in range((24 if series=='LUX' else 12)+1):
            c=SALMON if i<3 else WARM if i<=5 else colour
            n=series+str(i)
            d=canvas(n,92,26)
            rr(d,.4,.4,91.6,25.6,3,'#080e12','#0a1116',.8)
            rr(d,1.8,1.8,90.2,24.2,2,'#07171b','#4a6369',.82)
            line(d,[(42,4.5),(42,21.5)],'#28414b',1.15)
            label(d,22.,13.4,series,12.6,c,'mono',.2,c)
            label(d,65.5,12.7,'%02d'%i,25.,c,'digits')
            for x in [5.5,86.5]:
                line(d,[(x,10),(x,16)],'#4a6064',1.)
    for n in range(6):
        d=canvas('Count'+str(n),77,30)
        rr(d,1.6,1.7,75.4,28.5,2,'#07141b','#6e858d',.82)
        if n:
            label(d,24.,14.7,'末发' if n==1 else '余弹',14,WARM if n==1 else '#d0edf1')
            line(d,[(43.,6.),(43.,24.)],'#516872',.79)
            label(d,59.,14.6,'%d'%n,23.7,WARM if n==1 else ICE,'digits')
        else:label(d,38.5,14.6,'空仓',16,SALMON)
    for n in range(10):
        d=canvas('Digit'+str(n),17,26)
        label(d,8.5,13.,str(n),27,WHITE,'digits',.8)
    for k,t in [('Unit','m'),('UnitK','kPa'),('UnitBrake','m'),('KMH','km/h')]:
        d=canvas(k,44,23);label(d,22.,12.,t,15.5,ICE,'mono',1.35)
def polar(x,y,r,angle):
    return x+r*math.cos(math.radians(angle)),y+r*math.sin(math.radians(angle))
def dial(n,baro=False):
    d=canvas(n,144,124)
    x,y=72.,72.
    # Round glass set into the real housing. The lower segment disappears
    # behind the physical dash sill at the driver's normal eye height.
    disc(d,x,y,67.,'#030a0d','#22333b',1.27)
    disc(d,x,y,64.9,'#0a1b22','#435963',.89)
    for i in range(61,0,-1):
        k=i/61.
        disc(d,x,y,i,(4+round(4*k),14+round(10*k),19+round(10*k)))
    rr(d,44.,54.,100.,98.,5,'#030e14','#344d55',.73)
    line(d,[(48.,56.),(95.,56.)],'#1d313c',.81)
    for r in (61.5,64.):d.arc(pt((x-r,y-r,x+r,y+r)),140,400,fill='#6a848a',width=S(.85))
    total=20 if baro else 32
    for j in range(total+1):
        a=142+256*j/total
        major=j%4==0
        line(d,[polar(x,y,51. if major else 56.,a),polar(x,y,61.,a)],SALMON if not baro and j>27 else ICE,2 if major else 1.17)
        if j%8==0 and not baro or baro and j%10==0:
            label(d,*polar(x,y,42.,a),str(j*5 if baro else int(j*2.5)),11.9,WHITE,'mono')
    label(d,x,y+15,'kPa'if baro else'km/h',12,ICE,'mono')
    if not baro:
        # Recover the arc where the projected dashboard crosses the bottom rim.
        for j in range(3):
            line(d,[(17+j,109+j),(127-j,109+j)],'#050e12',.67)
        d.rectangle(pt((0.,112.,144.,124.)),fill=(0,0,0,0))
    cast(n,133,1.3)
def machine():
    # Full-size plates over the two apertures of the orbital register.
    # Keep the dark outer seal opaque to the old stencilled lettering.
    for j in range(7):
        n='Counter'+str(j)
        d=canvas(n,138,56)
        rr(d,.12,.12,137.88,55.88,3.2,'#070e15','#334554',.97)
        rr(d,2.7,2.7,135.3,53.3,1.91,'#0a1a25','#7193a2',.76)
        for v in range(5,52):
            k=1.-v/52.
            t=(8+int(7*k),22+int(13*k),32+int(12*k))
            line(d,[(4.1,v),(133.9,v)],t,1.18)
        for v in [7.,48.65]:
            line(d,[(9.,v),(26.,v)],'#87acb6',1.04)
            line(d,[(112.,v),(129.,v)],'#87acb6',1.04)
        if j==6:continue
        tint=ICE if j>1 else WARM if j else SALMON
        label(d,20.5,27.,'07',14.,'#bbd4dd','mono')
        line(d,[(34.,14.),(34.,42.)],'#537283',1.)
        label(d,61.,27.,'空仓' if j==0 else '末发' if j==1 else '余弹',18.,tint,'zh')
        rr(d,85.,7.,126.,49.,2.4,'#061119','#2f4e5a',.79)
        label(d,105.5,27.,str(j),39.,tint,'digits')
    # An escapement in the right register. The moving insert follows the
    # displacement of the existing three contacts on the physical console.
    d=canvas('Carriage',108,36)
    rr(d,3.5,3.5,104.5,32.5,4.,'#041018','#0b151b',1.6)
    rr(d,4.9,4.9,103.1,31.1,2.5,'#0c1b21','#40545b',.79)
    label(d,73.,17.6,'复位中',16,WARM)
    rr(d,10.,9.,43.,27.,1.65,'#01070a','#29434c',.88)
    for s in (-1,1):
        y=18.+s*5.
        line(d,[(13.,y),(39.7,y)],'#516169',1.)
    line(d,[(40.,12.),(40.,24.)],WARM,1.36)
    d=canvas('Catch',11,12)
    rr(d,1.,.6,8.,11.4,.8,WARM)
    line(d,[(7.,3.),(10.,3.),(10.,9.),(7.,9.)],WARM,1.47)
    line(d,[(3.,3.),(3.,9.)],'#9b5c19',1.15)
def course():
    # Signed flight director scale, 2.50 design pixels per correction unit.
    d=canvas('Director',560,66)
    rr(d,1.,1.,559.,65.,10.,'#09131a','#344651',1.6)
    rr(d,5.,5.,555.,61.,7.,'#051018','#557680',.85)
    for x in (15.,545.):
        disc(d,x,33.,4.,'#16252b','#4c636c',.83)
        line(d,[(x-2.25,34.),(x+2.,31.8)],'#03090b',1.25)
    for value in range(-100,101,5):
        p=280.+value*2.5
        tall=value%25==0
        line(d,[(p,35. if tall else 27. if value%10==0 else 24.),(p,19.)],ICE if value==0 else '#b6c9ce' if tall else '#759099',1.95 if tall else 1.)
        if value%50==0:label(d,p,47.,str(value)if value<=0 else '+'+str(value),12.,WHITE,'mono')
    line(d,[(30.,18.),(530.,18.)],'#52747d',1.)
    d=canvas('TargetSlot',46,32)
    rr(d,3.5,3.,42.5,29.,2.,(56,182,174,64))
    for v in (-1,1):
        x=23.+v*19.5
        line(d,[(x-v*6.,4.),(x,4.),(x,28.),(x-v*6.,28.)],ICE,1.94)
    d=canvas('DirectorPin',22,42)
    for k,w in [('#10171d',5.),(WARM,2.72)]:
        line(d,[(11.,9.),(11.,37.)],k,w)
    d.polygon([pt(p)for p in [(2.,2.),(20.,2.),(11.,13.)]],fill=WARM,outline='#241c0d',width=S(.71))
    for j,(name,num) in enumerate([('晨昏线','-41'),('北极圈','+28'),('远月点','+66')],1):
        d=canvas('Flight'+str(j),204,43)
        rr(d,2.,2.,202.,41.,6.,'#061017','#435c68',1.14)
        label(d,25.,21.,str(j).zfill(2),15,ICE,'mono')
        label(d,88.,20.8,name,20,WHITE)
        label(d,165.,21.,num,20.,ICE,'mono')
    for j,letter in enumerate(['A','D']):
        d=canvas('Turn'+letter,61,40)
        label(d,36.-11*j,20.,letter,18,WHITE,'mono',1.8)
        x=11.+j*39;s=1-2*j
        for k,w in [('#051018',5.4),(ICE,2.03)]:
            line(d,[(x+7.*s,13.),(x,20.),(x+7.*s,27.)],k,w)
    for n,t in [('Sweep','等待回稳'),('TrimDone','航向已锁定'),('Align','稳定中')]:
        sign(n,t,ICE if n=='TrimDone'else WARM,'ok' if n=='TrimDone'else'pause')
    for n,k,t in [('FinePort','A','向左微调'),('FineStar','D','向右微调'),('SelectArc','E','选定航段'),('ConfirmTrim','E','锁定航向')]:
        keycap(n,k,t)
    for n,k in [('DeckReturn','返回观景台'),('TryAgain','从起点重试'),('ContinueWork','继续')]:
        keycap(n,'Enter',k)
    for k,t in [('RecordTime','行动时长 / 秒'),('RecordTouch','命中'),('RecordOff','排除目标'),('RecordSuit','生命')]:
        legend(k,t,'#c8dbe0',15)
    for k,t in [('Returned','值守员已接回'),('IcePass','冰面风口'),('IceBay','旧运料渠'),('NoPath','路线未记录'),
                ('NoCrew','乘员未记录'),('ArcLive','发动机已点火')]:legend(k,t,WHITE,18)
    for k,t in [('RescueDone','救援完成'),('Sent','交接完成'),('Complete','远征完成'),('NoSignal','应急回收')]:
        legend(k,t,WARM if k=='NoSignal'else ICE,26)
def graphics():
    d=canvas('Edge',38,38)
    for i in (0,1):
        line(d,[(10,8),(26,19),(10,30)],FIELD if not i else WHITE,7 if not i else 3.2)
    cast('Edge')
    d=canvas('Pin',35,35)
    for j in (0,1):
        for s in (-1,1):
            line(d,[(17.5+s*4.,7.5),(17.5+s*12.,17.5),(17.5+s*4.,27.5)],FIELD if not j else WHITE,5.4 if not j else 2.05)
    disc(d,17.5,17.5,3.68,FIELD);disc(d,17.5,17.5,1.9,WHITE)
    for n in ['Enemy','Friend','Danger']:
        d=canvas(n,32,27)
        for j,c in enumerate([FIELD,WHITE]):
            if n=='Enemy':
                line(d,[(6,8),(16,18),(26,8)],c,7 if j==0 else 3.3)
            elif n=='Danger':
                line(d,[(6,6),(16,14),(26,6)],c,6 if j==0 else 2.5)
                line(d,[(9,15),(16,20),(23,15)],c,6 if j==0 else 2.5)
            else:
                disc(d,16,13,7,None,c,5.45 if j==0 else 2.3)
                disc(d,16,13,1.8,c)
    for name,dia in [('Brackets',72),('Pulse',108),('Sight',44)]:
        d=canvas(name,dia,dia)
        z=dia/2.;r=z-6
        for j in (0,1):
            c=FIELD if j==0 else WHITE
            w=5.1 if j==0 else 2.02
            if name=='Sight':
                for dir in range(4):line(d,[polar(z,z,9,dir*90.),polar(z,z,r,dir*90.)],c,w)
                disc(d,z,z,2.99 if j==0 else 1.6,c)
            else:
                for angle in range(0,360,90):
                    d.arc(pt((z-r,z-r,z+r,z+r)),angle-19,angle+19,c,width=S(w))
    d=canvas('Compass',38,42)
    for a in (0,1):line(d,[(8,26),(19,13),(30,26)],FIELD if a==0 else WHITE,7 if a==0 else 3.)
    d=canvas('PulseMark',42,36)
    line(d,[(4,18),(12,18),(17,7),(23,27),(29,18),(38,18)],FIELD,6)
    line(d,[(4,18),(12,18),(17,7),(23,27),(29,18),(38,18)],WHITE,2.4)
def labels():
    prompts={'Exit':('E','下车'),'Climb':('E','返回驾驶室'),'Access':('E','接通旁路'),'Dispatch':('E','确认登舱'),
        'ReturnSeat':('E','入座 08A'),
        'Seat':('E','入座 07A'),'Tie':('空格','按住系紧安全带'),'Release':('E','解带离座'),'Rider':('E','进入返程舱'),
        'Check':('E','请求放行'),'ToOrbit':('E','进入轨道站'),'ToHome':('E','返回基站'),'ExitCar':('E','离开轿厢'),
        'Return':('E','请求入舱'),'Pair':('E','接入救援链路'),'Mount':('E','接管炮座'),'Dismount':('E','离座'),
        'Change':('R','更换弹匣'),'Brake':('F','制动'),'Stop':('空格','刹车'),'Crab':('Q','切换蟹行'),
        'Ready':('W','起步'),'Core':('E','进入控制室'),'Burn':('E','点火'),'Sky':('E','校准航线'),
        'Home':('E','返回车库'),'Epilogue':('E','观看结局'),'Reset':('Home','重新开始'),
        'Activate':('E','接入'),'Hold':('E','按住修复'),'OpenGuide':('F1','查看手册'),
        'Look':('V','看向舷窗'),'OnFoot':('W','前往舱门'),'Forward':('W','前进'),'LeaveDemo':('Esc','返回'),
        'BeginTrial':('G','开始计时'),'UseDoor':('E','通过舱门'),'Photo':('K','按住取景'),'Unseal':('E','解锁舱门'),
        'EnterBay':('E','进入基站'),'GoUp':('空格','上浮'),'Restart':('Enter','再次出发')}
    for n,(k,t) in prompts.items():keycap(n,k,t)
    sign('Seal','闭锁',WARM,'no')
    sign('ReturnBolt','待机',WARM,'pause')
    sign('Handover','交接',ICE,'ok')
    for n,t in dict(Free='放行',Open='开启中',Fast='已锁紧',Pairing='救援链路接通',Trip='返航',UnitOk='就绪',Go='连通',
        Drive='前进',Reverse='倒车',Neutral='空挡',Wheel='转向',CrabOn='蟹行',ReadyEnd='连接完成',Safe='稳压',ReadySeat='07A',Air='通行',NodeOff='节点离线',
        Boost='蓄能',Saved='已保存',Link='已连接',Vent='泄压',Refill='增压',Exposed='护盾解除',Regen='恢复中',Door='联锁解除',Set='已接入').items():sign(n,t)
    for n,t in dict(Low='末发',NoFire='空仓',Unlock='等待放行',Hot='复位中',Joining='等待同行人员',Reel='对接中',
        FullStop='等待停稳',Urgent='即将碰撞',Dry='弹量低',Charge='体力不足',Frost='低附着',RightSide='右侧净空不足',
        LeftSide='左侧净空不足',Slot='空位',Tug='正在连接',NoLock='等待锁定',Expose='护盾仍在',Pause='暂停',Move='运动模糊',Warning='偏离道路',Sidewind='横风',Tripod='支架展开').items():
        sign(n,t,SALMON if n in ('Urgent','NoFire','Warning','RightSide','LeftSide')else WARM,'pause' if n in ('Hot','Pause','Joining','Unlock','FullStop')else ('no'if n=='NoFire'else'warn'))
    for k,t in dict(Dock='内闸',Gate='外闸',SealPoint='气闸中心',Out='舱外',In='舱内',Dais='07A',Engine='发动机控制台',
        Pilot='主控室',Contact='救援信标',ReturnCar='返程舱',PilotDoor='返回舱',DoorB4='登舱口',LiftBay='B4 候梯区',
        Port='检修端子',Guard='拦截者',Robot='向导',Waiting='正在等你',Airbridge='接驳通道',Trail='推进',Hall='基站',Cross='入口',Bed='泊位',
        ChargeLabel='压差',First='接近外闸',Reactor='反应堆',Node='护盾节点',Head='炮座',Drone='拦截编队',Track='已锁定',
        W1='外闸遭遇接触',W2='第二波抵达',W3='末波入场',Target='目标',Watch='值守员',Shuttle='气闸',LowAir='零压',Sled='行星发动机',
        WaitPair='等待同行人员入闸',GateWay='沿门环通过',FrontDesk='入口',Parking='停车区',Truck='运载车',Medical='受损',Stand='试验区',Timer='剩余时间',
        ToSign='前往路标',Aisle='沿检修通道前进',Test='校验',FirstSeat='07A 座位',ReturnDoor='车库',PhotoDesk='相片',LookOut='舷窗',
        BurnPoint='点火操作台',Wrist='航天服',Brief='可用',SkyMap='航线台',Break='中断',Done='完成',Bypass='旁路',
        GateUp='进入气闸',JoinPoint='会合点',LockRoom='密封舱',Rise='前往上层',Readout='仪表').items():legend(k,t)
    for k,t in dict(MoveToSeat='前往 07A',BrakeDist='制动',LastRound='末发',StationGun='07  轨道炮座',ManualBrake='前方净空不足',
         HomeDoor='返回外闸',NextWave='第二波',LastWave='末波',LinkNode='护盾节点',CoreReady='反应堆已暴露',Leaving='离座中',Docked='靠站',Fragile='低弹',
         Help='跟随向导',LiftOff='升空',Cold='气压',Path='主路',Inspect='停车检查',Homeward='返回接驳通道').items():legend(k,t,WARM)
def save():
    labels();graphics();display();dial('RoadDial');dial('Baro',True);machine();course()
    sheet=Image.new('RGBA',(2048,2048));atlas={}
    x=y=height=5
    unused=set('ExitCar Crab Reset OnFoot Forward LeaveDemo UseDoor Unseal GoUp Restart Fast Trip Go Drive Neutral Wheel ReadyEnd Air NodeOff Saved Exposed Regen Door Set Reel FullStop Urgent Slot Expose Move Tripod Out Dais PilotDoor Guard Trail ChargeLabel First Node Track Shuttle LowAir Sled GateWay FrontDesk Stand Test FirstSeat PhotoDesk LookOut Wrist Brief Break Done Bypass JoinPoint LockRoom Rise Readout MoveToSeat LastRound ManualBrake NextWave LastWave CoreReady Leaving Docked Fragile LiftOff Cold Inspect Homeward'.split())
    for n,p in sorted(tiles.items(),key=lambda item:-item[1].height):
        if n in 'Pulse Compass OpenGuide BeginTrial Safe Link Low NoFire Unlock Hot Dry NoLock Pause Sidewind LiftBay Robot W1 W2 W3 WaitPair Timer Help UnitK'.split():continue
        if n in unused:continue
        w,h=p.width//ZOOM,p.height//ZOOM
        if n in ('LUX0','Digit0','Counter0','Count0'):x=5;y+=height+8;height=0
        if x+2*w>=2043:x=5;y+=height+8;height=0
        assert y+2*h<=2043,n
        cell=p.resize((2*w,2*h),Image.Resampling.LANCZOS)
        sheet.paste(cell,(x,y))
        atlas[n]={'wh':[w,h],'uv':[x/2048.,y/2048.,2*w/2048.,2*h/2048.]}
        x+=w*2+8;height=max(height,h*2)
    # Keep the existing sheet positions and IDs, including the handheld optical window.
    # Route annotations occupy the last two rows. LFT and the story read the same UVs.
    first=len(tiles)
    for k,t in dict(OutboundSeat='07A 座位',InboundSeat='08A 座位',Overlook='观景台',SideEntry='检修门',
            IceRoad='冰面风口',BayRoad='旧运料渠',Fork='分岔口',UpperRamp='上行口',Yard='货场',
            FirstPanel='检修端子 01',SecondPanel='检修端子 02',CrossWind='横风路段',PitStop='检修湾',
            BlackIce='暗冰路段',CanalExit='运料渠出口',MergePoint='汇合点',LockExit='舱外通道').items():legend(k,t)
    legend('Opponent','拦截者',WARM)
    keycap('TabGuide','Tab','按住查看地图与指引')
    height=0;x=5;y=1834
    for n in list(tiles)[first:]:
        p=tiles[n]
        w,h=p.width//ZOOM,p.height//ZOOM
        if x+2*w>=2043:x=5;y+=height+8;height=0
        assert y+2*h<=2043,(n,y,h)
        sheet.paste(p.resize((2*w,2*h),Image.Resampling.LANCZOS),(x,y))
        atlas[n]={'wh':[w,h],'uv':[x/2048.,y/2048.,2*w/2048.,2*h/2048.]}
        x+=w*2+8;height=max(height,h*2)
    for series,number in [('Count',6),('Digit',10),('Counter',7)]:
        row=[atlas[series+str(j)]['uv'] for j in range(number)]
        assert len(set(u[1]for u in row))==1 and len(set(u[0]-v[0] for u,v in zip(row,row[1:])))==1
    for j in range(38):
        u,v=atlas[('LUX'+str(j))if j<25 else('ION'+str(j-25))]['uv'][:2]
        assert [u*2048,v*2048]==[5+(j%10)*192,atlas['LUX0']['uv'][1]*2048+j//10*60]
    A.mkdir(exist_ok=True,parents=True)
    (A/'engraved.json').write_text(json.dumps(atlas,ensure_ascii=False,indent=1),encoding='utf8')
    sheet.save(A/'T_PS_Instrument.png',optimize=True)
    sheet.resize((1100,1100),Image.Resampling.LANCZOS).save(C/'Review/GlassIndex.png')
    print(len(atlas),y+height)
if __name__=='__main__':save()
