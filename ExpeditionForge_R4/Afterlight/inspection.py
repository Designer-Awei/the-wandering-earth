"""Build a local, full-frame A/B review from original UE stills, never redrawn mockups."""
from glasscheck import *
from PIL import Image, ImageOps, ImageDraw, ImageFont
import cv2,numpy as np
import argparse
cv2.setNumThreads(2)
OLD='BatteryFlight03'
LEFT='ABefore'
OUT=C/'Review/Expedition-R4'
STA='SiteICE SiteLFT SiteORB SiteCOR'.split()
def pair_metrics(a,b):
    # Translation at the centre of common scenery via mutually consistent
    # image features. Do not warp either source. Snow and text are outliers.
    orb=cv2.ORB_create(nfeatures=1100,edgeThreshold=12,fastThreshold=17)
    def points(im):
        gray=np.asarray(im.resize((960,540),Image.Resampling.BILINEAR).convert('L'))
        kp,d=orb.detectAndCompute(gray,None)
        return kp,d
    k0,d0=points(a);k1,d1=points(b)
    if d0 is None or d1 is None:return {}
    mm=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(d0,d1)
    matches=[x for x in mm if x.distance<52]
    if len(matches)<12:return {'matches':len(matches)}
    v0=np.asarray([k0[x.queryIdx].pt for x in matches],dtype=np.float32)
    v1=np.asarray([k1[x.trainIdx].pt for x in matches],dtype=np.float32)
    delta=np.linalg.norm(v0-v1,axis=1)
    return dict(matches=len(matches),median_px=round(float(2*np.median(delta)),2),fraction_within_4px=round(float(np.mean(delta<2.01)),3))
def jfi(path):
    return str(path.relative_to(OUT).as_posix())
class Review:
    def __init__(self,options):
        self.opt=options
        self.groups=[];self.samples=[];self.v=options.rev;self.rev=options.rev
        self.cache={};self.locations=set();self.matched=0;self.clips=0
        self.d=OUT/'stills'
        self.d.mkdir(parents=True,exist_ok=True)
        self.heard=[]
        prev=read(OUT/'evidence.json') if (OUT/'evidence.json').is_file() else {}
        self.history={x['id']:x for x in prev.get('samples',[])}
    def group(self,name):
        self.current=[]
        self.groups.append(dict(name=name,frames=self.current))
    def take(self,v,r):
        if (v,r)not in self.cache:
            self.cache[(v,r)]=inspect(v,r)
        return self.cache[(v,r)]
    def pair(self,k,title,caption,x,y,world,frame,label):
        entry={'id':k,'world':world,'frame':frame,'title':title}
        materials={}
        if x:materials['before']=x
        materials['after']=y
        loaded={};prev=self.history.get(k,{})
        sample=dict(title=title,caption=caption,label=label)
        for side,path in materials.items():
            assert path.is_file(),path
            dep=self.d/(k+('_a.jpg'if side=='before'else'_b.jpg'))
            sample[side]=jfi(dep);h=digest(path)
            origin=path.relative_to(B).as_posix()
            entry[side]=dict(sha=h,source=origin,preview=sample[side])
            if dep.exists() and prev.get(side,{}).get('sha')==h and prev[side].get('jpg')==digest(dep):
                entry[side]['jpg']=prev[side]['jpg'];continue
            with Image.open(path)as z:
                assert z.size==(1920,1080),(z.size,path)
                im=z.convert('RGB')
                loaded[side]=im
                im.save(dep,'JPEG',quality=95,subsampling=0,optimize=True)
                entry[side]['jpg']=digest(dep)
        if x:
            self.matched+=1
            if loaded:
                for side,path in materials.items():
                    if side not in loaded:
                        with Image.open(path)as im:loaded[side]=im.convert('RGB')
                entry['features']=pair_metrics(loaded['before'],loaded['after'])
            else:entry['features']=prev.get('features',{})
            # The star chart labels and compass move. Keep the full-frame metrics
            # for review and verify the unobstructed globe separately, at native size.
            if k.startswith('BHelm') and frame in (675,701,749,779,799):
                bounds=(812,385,1480,633)
                panels=[]
                for file in (x,y):
                    with Image.open(file)as im:
                        panels.append(np.asarray(im.crop(bounds).convert('L'),np.float32))
                agreement=float(np.corrcoef(panels[0].ravel(),panels[1].ravel())[0,1])
                shift,confidence=cv2.phaseCorrelate(*panels)
                entry['globe_check']=dict(area_px=bounds,correlation=agreement,offset_px=shift,confidence=float(confidence))
                assert agreement>.99 and math.hypot(*shift)<2.,(k,entry['globe_check'])
            elif entry['features'].get('median_px',0)>5.:
                print('review',k,entry['features'])
        self.locations.add(world)
        self.samples.append(entry)
        self.current.append(sample)
    def story(self,w,items):
        old,_,a,_,a0=self.take(OLD,LEFT)
        new,_,b,_,b0=self.take(self.v,self.opt.run)
        assert a['source_hash']==b['source_hash'] and a['hz']==b['hz']==30
        for i,title,desc in items:
            name=i if isinstance(i,str) else 'Trace_'+w+'_'+str(i).zfill(4)
            assert name in b0,name
            after=b0[name];n=after['at']
            x=None
            if name in a0:
                before=a0[name]
                assert before['map']==after['map']==w and before['at']==n
                for prop in ('Checkpoint','RideStage','FlightTime','LensIndex','Harness','TruckX','TruckY'):
                    if prop in before and prop in after:assert before[prop]==after[prop],(w,n,prop)
                if 'RelativeLocation'in before and 'RelativeLocation'in after:
                    assert math.dist(before['RelativeLocation'],after['RelativeLocation'])<1.8,(w,n)
                x=images(old)/(name+'.png')
            self.pair(w+str(n),title,desc,x,images(new)/(name+'.png'),w,n,'L_'+w+'   /   F '+str(n).zfill(4))
    def mode(self,level,items):
        old='SiteOld'if level in [*STA,'Ascent']else 'OldScope'
        a=C/'Playtests'/(old+level);b=C/'Playtests'/(self.opt.scope+level)
        ma=read(a/'launch.json');mb=read(b/'launch.json')
        assert ma['revision']==OLD and mb['revision']==self.v
        assert ma['shots']==mb['shots']and ma['fps']==mb['fps']
        assert read(a/'states.json')==read(b/'states.json'),level
        for i,title,desc in items:
            f='C%05d.png'%i
            self.pair(level+str(i),title,desc,a/'Frames'/f,b/'Frames'/f,level,i,'L_'+level+'   /   F '+str(i).zfill(4))
    def extra(self,run,title,desc,i,oldrun=None,source=OLD):
        f,res,c,_,shots=self.take(self.v,run)
        label=next(key for key,d in shots.items()if d['at']==i)
        world=shots[label]['map'];left=None
        if oldrun:
            g,_,a,_,p=self.take(source,oldrun)
            assert a['command_hash']==c['command_hash'] and a['offset']==c['offset']
            assert p[label]['at']==i and p[label]['map']==world
            assert read(g/'inputs.json')['decks']==read(f/'inputs.json')['decks']
            if run=='BHelm' and i in (675,701,749,779,799):
                for prop in ('Checkpoint','OpTime','CourseActual','CourseAim','CourseRate','CourseSelect','CourseStable'):
                    assert shots[label][prop]==p[label][prop],(run,prop,i)
            if source!=OLD:
                assert a['type']==c['type'] and c['type'] in ('Sightline','Portal','Access','AccessB')
                for prop in ('Checkpoint','NearHatch','ObjectiveRange','InnerClear','OuterClear','DriftSpeed'):
                    assert shots[label][prop]==p[label][prop],(run,prop,i)
            left=images(g)/(label+'.png')
        self.pair(run+str(i),title,desc,left,images(f)/(label+'.png'),world,i,'L_'+world+'   /   F '+str(i).zfill(4))
    def clip(self,name,title,desc):
        vid=OUT/(name+'.mp4')
        assert vid.is_file()
        m=read(OUT/(name+'.json'))
        assert m['hash']==digest(vid) and m['actual']==m['count'] and m['fps']==30
        best={'Turn':'ASightline176','Locate':'AMap266','Shield':None,'Exposed':None}
        if name in ('Shield','Exposed'):
            image=next(t for t in self.samples if t['title']==('护盾仍在'if name=='Shield'else '护盾已破')+' · 空仓')
        else:image=next(t for t in self.samples if t['id']==best[name])
        self.current.append(dict(clip=jfi(vid),poster=image['after']['preview'],title=title,caption=desc,label='30 fps   /   %.1f s'%(m['count']/30.)))
        self.clips+=1
    def main(self):
        self.group('雪原运输')
        self.story('Road',[
          (651,'驾驶室','车速读数跟着左侧仪表走。驾驶广播的字幕留在雨刮器下方。'),
          (715,'行车广播','字幕随原声分句，挡风玻璃中间留给道路和引导灯。'),
          (1351,'第三人称','道路明确，当前无需制动或判断净空。车外镜头留出完整的车辆轮廓。'),
          (2490,'汇入主路','回到驾驶室后，从左侧表盘读取实际车速。'),
          ('A01_BayEntrance','进入基站','正在通过门框，驾驶室仪表不可见，视野内临时补显车速。'),
          (3468,'驶进泊位','刹车、下车分开判断，停车之前不能收到下车指令。'),
          (3521,'停车完成','停稳且确认在泊位后，才提示下车。'),(3889,'步行入场','离开驾驶座后，车辆读数随驾驶视角撤下。'),(3938,'进入基站','进入前厅后再提示进门。')])
        self.group('基站货场')
        self.story('Breach',[
          (136,'进入货场','保留剧情镜头和对白，环境的灯带指向门。'),
          (300,'区分敌我','用轮廓和不同形状辅助辨认，主视线留给当前威胁。'),
          (386,'举起瞄具','近眼窗的数字随装备位置移动，瞄准时不再读右下角。'),
          (398,'受击','受击方向随来袭方向出现。状态和字幕分开，命中反馈围绕准星。'),
          (550,'移动','抬手、切换或收起装备时，不留悬空的读数。'),
          (991,'交接','交战结束让出画面，跟随引导员前往电梯入口。'),
          (1259,'确认登舱','抵达有效范围才给出登舱交互。'),
          (1301,'放行','确认以后撤去按键，保留通联字幕。'),
          (1429,'前往 B4','过渡镜头给出下一步的座位信息，不显示战斗状态。')])
        self.group('电梯升空')
        self.story('LFT',[
          ('A03_Platform07A','登舱','沿用现有站台和路标。只提示实际乘坐的 07A 座位。'),
          (126,'辨认座位','先看座位背后的编号和窗外的发射场。'),(129,'入座','进入乘坐范围后，交互标记贴在 07A 座椅上。'),(131,'就位','入座动作开始后，按键立即撤下。'),
          (184,'坐下','手臂与扶手完成交接，动作过程中不抢先提示系带。'),
          (216,'安全带','可拉动时才显示空格。中断后允许再次操作。'),
          (307,'锁紧','按住后观察安全带和手部，按钮不与装置动作争抢画面。'),
          (423,'回望舷窗','仅在需要看向舷窗时显示这一步。'),
          (813,'穿云','升空途中没有角落里的章节名或常驻键位。'),
          (1561,'升空','保留原有相机、飞行顺序和观察时间。'),
          (2304,'等待靠站','舱门即将到位时仍不能提前解带。'),
          (2346,'解带离座','舱门到位后再提示离座。'),
          (2503,'接驳廊','离座动作结束后将注意力交回 07 号接驳通道。')])
        self.group('轨道气闸')
        self.story('Orbit',[
          (100,'内闸','沿通道接近舱门，查看门环上方的联锁状态。'),
          (174,'请求放行','只有抵达内闸并可交互时才显示按键。'),(188,'放行确认','门扇开始移动，操作指令撤下。'),
          (199,'内闸开启','确认后按键消失，开度信号随实际舱门变化。'),
          (265,'进入气闸','进入压力变化阶段时，仪表跟随门框。'),
          (337,'外闸开启','放行条件满足后撤掉压力表，留出舱门开口。'),
          (375,'出舱','准星和近眼显示恢复，过期的舱内信息不再出现。'),
          (425,'寻找炮座','炮座是可选设备。接近时显示 07 号设施的位置。'),
          (551,'接近设备','进入可接管距离之前，不会看到接管键。'),(555,'接管提示','可以使用设备时才显示接管键。')])
        self.group('炮座与目标')
        self.story('Orbit',[
          (622,'接管','左侧铭牌显示 07 和余弹，右侧为状态。中间三组触点反映蓄能过程。'),
          (690,'蓄能','瞄圈外侧显示当前有效目标的距离。'),
          (725,'回程','读数在实际消耗时更新，复位时只有机械回程，没有离座指令。'),
          (765,'复位','右侧字窗的联锁动作跟随实际复位行程。'),
          (993,'变焦','当台面移出视野，读数才移到瞄圈旁。'),
          (1067,'爆闪','使用深浅双边保证亮场中仍能定位准星。'),
          (1477,'末波','一次只给一个有效目标方向。'),
          (1542,'护盾节点','未完全断开前不会把反应堆标成可用目标。'),
          (1645,'护盾解除','从实际护盾状态切换到反应堆，字幕保留通联原话。'),
          (1750,'最后一发','状态窗强调末发。亮度和文字同时变化。'),
          (1761,'空仓提示','可以离座时给出唯一操作。仍然有效的目标留在原位。'),(1824,'交接','目标已解决时撤下追踪指示。')])
        self.group('轨道救援')
        self.story('Orbit',[
          (2017,'清场','恢复舱外自由移动，撤下炮位信息。'),
          (2314,'接回值守员','只有靠近并满足接应条件时才显示接入键。'),
          (2368,'接应完成','接应提示随状态改变撤下，不再要求重复确认。'),
          (2755,'返回外闸','沿原路返回。跟随者与舱门的实际状态决定接下来的操作。'),
          (2906,'请求入舱','回程识别外闸，保留当前的单一交互。'),
          (3054,'等待增压','观察门旁压力和舱门状态，不展示下一段按键。'),
          (3210,'回到站内','通过气闸后撤下压力读数。'),
          (3339,'返程入口','尚未进入交互距离，保留门上的标识。'),(3342,'进入返程舱','靠近后只给当前交接操作。'),(3343,'返程确认','确认后撤掉进入提示。')])
        self.group('返程与点火')
        self.story('Descent',[
          (65,'返程座位','先看到接回的值守员与空座。'),(79,'返程入座','返程显示实际座位编号 08A。'),
          (121,'自动扣紧','自动动作交给装置，字幕保持可读。'),
          (481,'下行途中','观景时没有常驻指令。'),
          (977,'到站','门开到安全范围才能离座。'),
          (983,'离座','装置允许离座后提示解带。'),(1046,'离开梯舱','出舱前显示下一处可用的交互。'),(1049,'进入通道','确认后撤下提示。')])
        self.story('Return',[(112,'检修货道','进站后不再显示返程舱的状态。'),(742,'进入控制室','抵达通行点再提示进入。'),(743,'已受理','切换前先撤下操作提示。')])
        self.story('Core',[(184,'走向控制台','主视线交给机械启动装置。'),(218,'接近装置','还未靠近控制面板时，留出视野。'),(221,'点火','在操作范围内才显示启动提示。'),(223,'确认','动作开始时只看实际操作。'),(499,'发动机启动','点火镜头和对白中没有操作说明。'),(811,'眺望','恢复行走后，允许在观景台自由停留。'),(901,'观测平台','入口的现场铭牌标明方位。'),(902,'前往尾声','到达观景区后可以主动进入片尾。')])

    def branches(self):
        def case(r,n,t,c,left=False):
            self.extra(r,t,c,n,'BRef'+r[1:] if left else None)
        self.group('定位与交互')
        case('AMap',266,'主动定位','按住 Tab 才展开地图。松开后短暂标出当前方向。')
        case('AMap',311,'收起地图','同一段按键输入中松开 Tab，马上回到完整的活动视野。')
        case('AMap',403,'查阅手册','需要查看键位时主动打开手册。操作画面上不常驻这一整页信息。')
        case('AMap',540,'冻结画面','冻结期间撤下进度与操作提示。')
        case('BBypass',519,'旁路一','在检修通道靠近第一处端子。',True)
        case('BBypass',531,'接通反馈','按下交互键后，不再要求接通同一端子。',True)
        case('BBypass',894,'旁路二','第二处端子可用。受击方向和生命读数留在提示之外。',True)
        case('BBypass',924,'放行','第二处接通后，操作提示撤下。',True)
        case('AHatch',99,'预计制动','快速接近关闭的内闸。危险优先，显示制动键和按当前漂移速度估算的距离。')
        case('AHatch',132,'速度降低','危险过去后才显示当前可用的舱门操作。')
        case('AHatch',450,'切换视角','切换镜头后按实际交互范围重新判断。')
        self.group('转身与精简显示')
        for n,label,desc in [(176,'抵达气闸','面向闸门，能申请放行。'),(186,'快速转身','转身途中，中央的交互键立即撤下。'),
                             (205,'背向闸门','角色留在原地。走廊另一头的门不会收到身后那扇门的操作提示。'),
                             (311,'重新对准','转回同一扇门，仍在有效距离内，申请键重新出现。')]:
            self.extra('ASightline',label,'与修正视线判定前的版本对照。'+desc,n,'ASightline','BatteryFlight08')
        self.extra('APortal','精简显示 · 通话','与修正前的精简模式对照。F2 收起普通提示后，通联字幕不受影响。',138,'APortal','BatteryFlight08')
        case('ARead',305,'精简显示 · 瞄点','保留瞄点和必要状态，不显示普通操作提示。')
        case('ARead',333,'恢复常规显示','再次按 F2，读数回到装备字窗。')
        case('ARead',398,'精简显示 · 手册','仍然可以主动查阅场景操作。')
        self.group('交互范围')
        for tag,ix,iy,iz in [('BAccess',565,621,675),('BAccessB',922,977,1015)]:
            unit='第一处端子' if tag=='BAccess'else '第二处端子'
            self.extra(tag,unit+' · 靠近','与调整面板判定前的版本对照。开关面板显示当前可以执行的操作。',ix,tag,'BatteryFlight09')
            case(tag,iy,unit+' · 转开','仍在交互距离内，转身看向对面墙壁后不留提示。')
            case(tag,iz,unit+' · 转回','回到原来的方向，开关旁的交互字窗重新亮起。')
        case('ASeatTurn',129,'座位在视野内','07A 座位进入视野并且可以使用。')
        case('ASeatTurn',165,'背向座位','背对座位后，入口方向没有入座提示。')
        case('ASeatTurn',247,'转回座位','看回座位后重新出现入座提示。')
        case('ASeatTurn',267,'开始入座','按下交互键后由落座动画接手。')
        self.group('航向与返航')
        for i,t,c in [(675,'选择航段','航线切换由实际选择的航段决定。'),(701,'修正方向','用同一块刻度显示目标区间和当前指针。'),(749,'等待回稳','进入目标区后，还要等待惯性衰减。'),(779,'锁定航向','稳定条件达到后才出现确认键。'),(799,'校准完成','结果已记入当前测试存档。'),(822,'退出星图','退出后恢复控制台和对话。')]:
            case('BHelm',i,t,c,True)
        case('APhoto',2350,'救援合流','接入救援后仍可停留观景。')
        case('APhoto',2401,'取消取景','提前松开拍摄键，本次取景取消。')
        case('APhoto',2421,'取景','进入取景时撤掉与拍摄无关的提示。')
        case('APhoto',2499,'回看','按住回看键显示游戏保存的救援影像。')
        self.group('失败与重试')
        case('ALoss',390,'受击方向','方向标记和生命读数分开。枪身字窗依然可见。')
        case('ALoss',810,'生命值过低','读数变色，同时出现短词。仍能看清瞄点和装备余量。')
        case('ALoss',1051,'等待重试','退出操作状态，收起路线与装备读数。只显示本次结果和重试操作。')
        case('ALoss',1202,'开始重试','按下 Enter 后，重试按键撤下。')
        case('ALoss',1225,'重新进入基地','原有开场镜头和对白恢复，上一轮的提示不再出现。')
        self.group('读档与操作手册')
        case('AResume',80,'查看路线图','在运输途中按住 Tab，显示车辆位置、朝向和可用路线。')
        case('AResume',92,'当前位置','松开时短暂标出下一处路线方向。')
        case('AResume',102,'起步','按下 F10 之前还有驾驶提示。')
        case('AResume',104,'接收读档请求','载入开始时，上一段的路线和驾驶仪表先消失。')
        case('AResume',45,'读档完成','用改版前的验证存档回到发动机检修廊，驾驶提示没有随角色跨过来。')
        case('ABoard',73,'上行手册','出发站使用 B4 的上行操作手册。')
        case('ABoard',105,'回到站台','手册收起后，视野交还给梯舱入口。')
        case('ASeatMap',24,'返程座位图','四排并座。登舱触发点在过道里，乘坐的是 08A。')
        case('ASeatMap',71,'返程手册','返程自动扣带。此处说明返程舱实际可用的操作。')
        case('APortal',84,'气闸手册','站内只说明气闸和通行。')
        case('ARelay',623,'舱外定位','地图使用现场设备的位置。动态目标随当前状态显示。')
        case('ARelay',676,'设备手册','在设备上暂停时显示对应字窗信息。')
        case('BTrimBook',707,'调度台手册','调度时说明选择、调整和回稳。')
        self.group('末发交接')
        for name,t in [('BDryshield','护盾仍在'),('BDrycore','护盾已破')]:
            spec=read(C/'Playtests/OrbitalKeys'/(name[1:].lower()+'.json'))['data']
            f=spec['activations'][-1]['fired'];e=spec['dry'];end=spec['dismounted']
            goal='反应堆' if name=='BDrycore' else '护盾节点'
            for n,l,c in [(f-91,'复位','有余弹时看右边字窗的机构回程。'),(f-2,'末发','最后一发仍在设备中，尚无离座指令。'),(e+31,'空仓','现在只提示可以执行的离座动作。'),(e+69,'离座','离座动画开始后撤掉交互提示。'),(end+30,'接手','视野回到角色后继续追踪'+goal+'。')]:
                if name=='BDrycore' and l=='空仓':c='空仓且允许离座时，只有离座提示。调度会等到角色恢复控制。'
                if name=='BDrycore' and l=='接手':c='角色恢复控制，调度字幕和反应堆标记同时可见。'
                self.extra(name,t+' · '+l,c,n,'BRef'+name[1:])
        if self.opt.clips:
            self.group('连续操作')
            self.clip('Turn','转身检验','静音实录。制动后留在闸门前，转身看向接驳廊，随后转回。只有面对闸门时才给出交互键。')
            self.clip('Locate','定位与查阅','静音实录。货场里请求路线，松开后回到第一人称。在同一位置打开手册，再收起。')
            self.clip('Shield','护盾仍在','静音实录。最后一次复位、空仓、离座，目标继续指向有效节点。')
            self.clip('Exposed','护盾已破','静音实录。三个节点依次断开后，目标切换到反应堆，离座时保留同一方向。')
    def sites(self):
        self.group('转运与漂移')
        for key,label in [('Transfer','转运'),('Drift','漂移')]:
            for i,t,t2 in [(39,'初始','正常画面回到作业空间。'),(67,'查阅','主动打开这段作业的操作说明。'),(107,'定位','请求方位时只标记当前作业位置。'),(188,'移动','根据当前速度、距离和交互可用性显示提示。')]:
                self.mode(key,[(i,label+' · '+t,t2)])
        self.mode('Ascent',[(122,'旧升舱地图','保留在编辑工程中的独立场景。正式主线仍使用 B4。')])
        self.group('四处观景点')
        for key,title in zip(STA,['冰原','太空电梯','空间站','发动机']):
            self.mode(key,[(39,title+' · 漫游','自由查看场地时没有常驻摄影和切换说明。'),
                           (67,title+' · 操作说明','按 F1 查阅操作，再按一次返回观景。'),
                           (109,title+' · 固定机位','进入固定镜头后让出整个画面。'),
                           (256,title+' · 末机位','在八个镜头间轮换，观察画面边缘是否遗留控件。'),
                           (285,title+' · 退出机位','返回漫游视角，固定镜头的提示没有带回来。')])
    def write(self,primary=False):
        a=read(G/self.v/self.opt.run/'audit.json')
        test=a['summary']
        assert test['failed']==test['untested']==0
        method='本页对照以本轮 UI 调整前的工程为基准，故事流程按同一套键鼠输入重放。主线七段流程检查通过 '+str(test['passed'])+' 项。'
        if not primary:method+='转身、精简模式与端子操作另含修正前一版的对照，图下有标注。额外检查检修端子、舱门制动、末发离座、拍照、调度台和存档恢复。星图对照另行核对地球轮廓和调度数值，避免刻度和字幕干扰机位检查。四处观景点各轮换了八个固定机位。'
        groups=[x for x in self.groups if x['frames']]
        data=dict(groups=groups,total=f'{self.matched} 组对照  ·  {len(self.samples)} 个时刻',facts=method)
        full=dict(revision=self.v,baseline=OLD,run=self.opt.run,worlds=sorted(self.locations),pairs=self.matched,
            observations=len(self.samples),clips=self.clips,summary=test,trace=a['trace_sha256'],controls=a['controls_sha256'],samples=self.samples)
        (OUT/'evidence.json').write_text(json.dumps(full,ensure_ascii=False,indent=1),encoding='utf8')
        p=(C/'review.ui.html').read_text('utf8')
        assert p.count('__REPORT__')==1
        (OUT/'index.html').write_text(p.replace('__REPORT__',json.dumps(data,ensure_ascii=False)),encoding='utf8')
        print(OUT,len(groups),len(self.samples),'comparisons',self.matched,'maps',len(self.locations),'clips',self.clips,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('rev');a.add_argument('run')
    a.add_argument('--scope',default='NewScope')
    a.add_argument('--primary',action='store_true')
    a.add_argument('--clips',action='store_true')
    args=a.parse_args()
    r=Review(args);r.main()
    if not args.primary:r.branches();r.sites()
    r.write(args.primary)
