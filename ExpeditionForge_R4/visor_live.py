"""HUD plates for both expeditions and the four scene visits, on one UI atlas."""
from visor import *
SEA='#79E7F0';SOFT='#BBD2DE';EMBER='#F89264';DANGER='#FF715E';BORDER='#345363'
OP='#7EE9DF'
def panel(k,w,h,f=211):return Card(k,w,h).panel(f,14,(4,13,23))
def titlecards():
    for key,num,name,micro,tint0 in [('base','02','基地转运','FREIGHT  LINE',AMBER),('flight','03','舱外接驳','ORBITAL  ARRAY',SEA)]:
        a=panel(key,365,107)
        a.box(0,0,3.6,105,tint0)
        a.txt(18.,21.,'POLAR  SHIFT      /      '+micro,14.,'din',tint0)
        a.txt(346.,22.,num,23.,'din',WHT,'rm')
        a.txt(18.,54.,name,21.5,'cn',WHT)
        a.line((118,39),(118,68),BORDER,1.15)
        a.box(18.,88.,322.,4.,'#273846')
    for k,title in [('prep','启动时钟运输台'),('follow','护送至转接站'),('link','恢复中断的线路'),('haul','护送至升降井'),('handover','交接时钟模块'),('cell1','01   接通近端中继'),('cell2','02   恢复背阴中继'),('cell3','03   同步向阳中继')]:
        a=Card(k,219,39);a.txt(2.,19.5,title,18.,'cn',ICE)
    a=panel('selectMap',604,45,205)
    a.txt(17.,22.,'F8    返回开场                  F9    进入基站                  F7    自由练习',14.5,'cn',ICE)
    a=panel('stats',222,41,168)
    a.txt(13.,21.,'击退',15.,'cn',MIST);a.txt(118.,21.,'用时',15.,'cn',MIST)
    a.txt(211.,21.,'s',15.,'mono',ICE,'rm');a.box(98,9,1.,22,BORDER)
    a=panel('health',272,109,206)
    a.box(0.,0.,3.,109.,BLU)
    a.txt(17.,21.,'SH  /  07',14.,'mono',WHT)
    a.line((17,38),(251,38),BORDER,1.)
    for j,t in enumerate(['生命','体力']):
        y=57+j*30.;a.txt(17.,y,t,15.,'cn',SOFT);a.box(62.,y-3.5,138.,7.,'#263947')
    a=panel('reviewKeys',272,42,185)
    for stag,letter,name in [(13,'F1','按键'),(105,'V','视角'),(190,'P','定格')]:
        a.key(stag,21.,30.,letter);a.txt(stag+36.,21.,name,15.,'cn',ICE)
    for key,label in [('up','推进'),('burst','加力'),('stillFly','悬停'),('coast','惯行'),('brake','制动'),('upright','回正'),('stuck','疲劳')]:
        a=Card(key,88,24)
        a.txt(85,12,label,15.,'cn',AMBER if key in ('brake','upright','stuck')else SEA,'rm')
    a=Card('vitalUnit',70,24);a.txt(0,12,'m/s',14,'mono',MIST)
    a=Card('periodPoint',8,20);a.txt(2,12,'.',17,'din',WHT)
    a=Card('flyPoint',84,65)
    a.poly([(42,0),(58,16),(42,32),(26,16)],'#04171C')
    a.poly([(42,2),(56,16),(42,30),(28,16)],SEA)
    a.poly([(42,7),(51,16),(42,25),(33,16)],'#07313A')
    a.line((42,12),(42,20),WHT,1.7);a.line((38,16),(46,16),WHT,1.7)
    a.box(13,36,58,27,(3,17,24,199))
    a.txt(63.,49.,'m',16.,'din',SEA,'rm')
    for k,pts in [('r',[(5,1),(15,11),(5,21)]),('l',[(16,1),(6,11),(16,21)]),('u',[(1,15),(11,5),(21,15)]),('d',[(1,5),(11,15),(21,5)])]:
        a=Card('arrow'+k,22,22)
        for i in [0,1]:a.line(pts[i],pts[i+1],DARK,7.)
        for i in [0,1]:a.line(pts[i],pts[i+1],AMBER,3.7)
def tips():
    for key,button,txt,shade in [
        ('start','E','启动运输台，随车抵达升降井',WHT),('keep','', '靠近运输台护送，离开过远会停运',WHT),
        ('wait','', '运输台等待护送，请返回蓝色标记',AMBER),('block','', '请让出前方轨道，移到货台侧面',AMBER),
        ('fix','E','按住恢复线路',WHT),('move','', '保持护送距离，抵达升降井',ICE),
        ('final','E','按住交接，准备入轨',WHT),('approach','', '靠近蓝色标记后操作',WHT),
        ('edge','F','接近作业区边界，请减速转向',AMBER),
        ('dive','', '空格上升   Ctrl 下降   F 制动   B 回正',ICE),
        ('fast','F','减速至 1.64 m/s 以内',AMBER),('connect','E','保持低速，按住同步',SEA),
        ('working','E','保持连接',SEA),('clear','', '同步完成，前往下一座中继',SEA),
        ('groundok','', '交接成功，轨道中继等待校时',SEA)]:
        a=panel('say'+key,410,46,203)
        if button:a.key(15.,23.,35.,button)
        a.txt((225. if button else 205.),22.5,txt,16.7,'cn',shade,'mm')
        a.box(0,0,2.6,46,AMBER if shade==AMBER else BLU)
    a=panel('vacKeys',350,38,185)
    a.txt(174,19,'F  制动     Z / X  滚转     B  回正     E  同步',15.,'cn',SOFT,'mm')
    a=panel('hitAlert',166,38,188)
    a.box(0.,0.,3.,38.,DANGER);a.txt(83.,18.8,'防护层受损',16.,'cn',DANGER,'mm')
def results():
    for k,brow,name,flavor,btn,accent in [
        ('down','SIGNAL  LOST','维生信号中断','当前段落可立即重新开始。','重新尝试',DANGER),
        ('sent','TRANSFER  COMPLETE','时钟已送达','天梯已接收时钟。前往轨道，重新同步三座中继。','出舱作业',SEA),
        ('home','LINK  ESTABLISHED','轨道同步完成','地面已收到时序。行星发动机进入重启准备。','返回练习场',SEA)]:
        a=panel(k,560,314,237)
        a.box(0.,0.,560.,3.,accent)
        a.txt(27,31.,brow,17.,'din',accent)
        a.txt(27,79.,name,33.,'cn',WHT)
        a.txt(28,124.,flavor,17.,'text',SOFT)
        a.line((28,152),(532,152),BORDER,1.)
        for i,label in enumerate(['用时  /  s','命中次数','敌方失能','剩余生命']):a.txt(28+i*130.,174.,label,15.,'cn',MIST)
        a.line((28,239),(532,239),BORDER,1.)
        a.key(28,274,66,'ENTER');a.txt(108,274,btn,17.,'cn',accent)
        a.txt(525.,274,'F7  自由练习',14.,'cn',SOFT,'rm')
def handbook():
    a=panel('keys',634,652,246)
    a.box(0,0,634,3.6,BLU)
    a.txt(26,35,'远征    /    操作手册',24.,'cn',WHT)
    a.txt(606,36,'任务已暂停     /     F1  或  H  收起',16.,'cn',BLU,'rm')
    a.line((27,62),(605,62),BORDER,1.4)
    rows=[
        ('W A S D   ·   Shift','移动   /   冲刺或持续加力'),
        ('鼠标左键   /   右键','发出脉冲   /   按住瞄准'),
        ('1   /   2     Q   ·   滚轮','主副装备选择   /   切换'),
        ('R   ·   E','换芯   /   操作任务设备'),
        ('地面    空格   ·   Ctrl   /   C','跳跃   /   按住下蹲或切换蹲姿'),
        ('地面    X','切换肩侧'),
        ('舱外    空格   /   Ctrl','向身体上方或下方推进'),
        ('舱外    F   ·   Shift','按住制动   /   按住加力'),
        ('舱外    Z   /   X   ·   B','向左或向右滚转   /   恢复水平'),
        ('V   ·   Alt 或中键   ·   滚轮','切换视角   /   第三人称环看及缩放'),
        ('P   ·   T   ·   F3','定格   /   慢放   /   显示骨骼'),
        ('F2   ·   F9','隐藏界面   /   截图'),
        ('+  -   ·   0','灵敏度   /   恢复默认'),
        ('F7','进入自由练习'),
        ('F8   /   F9','返回开场   /   进入基站'),
        ('Home   ·   Enter   ·   Esc','重置本段   /   结算后继续   /   退出')]
    for i,(k,t)in enumerate(rows):
        y=80.+31.3*i
        shade=AMBER if 4<=i<=5 else SEA if 6<=i<=8 or i in (13,14) else ICE
        if i in [4,6,9,13]:a.line((26.,y-15.5),(605.,y-15.5),BORDER,1.)
        a.txt(27.,y,k,16.,'cn',shade);a.txt(279.,y,t,16.,'text',WHT)
    a.line((27.,569.),(605.,569.),BORDER,1.)
    a.txt(26.,594.,'红灯蓄能时可以移动、利用掩体，或命中对方打断蓄能。',15.5,'text',MIST)
    a.txt(26.,624.,'舱外的空心小圆标记漂移方向。按住 F 刹停，靠近中继按住 E。',15.5,'text',MIST)
SCENES=(('ICE','冰原'),('LFT','天梯'),('ORB','空间站'),('COR','行星发动机'))
HAZE='#ABC4D1'
PANE=(6,18,27)
def plate(key,w,h,alpha=201):
    a=Card(key,w,h).panel(alpha,9,PANE)
    a.line((0,0),(w-1,0),(142,211,232,126),1.)
    return a
def badge(a,k):
    """Local station marks, deliberately drawn with the same line weight."""
    def path(*points,c=SEA,w=1.7):
        for x,y in zip(points,points[1:]):
            a.line((x[0]+15,x[1]+11),(y[0]+15,y[1]+11),c,w)
    def circle(bounds,c=SEA):
        x,y,X,Y=bounds
        a.draw.ellipse(((15+x)*S,(11+y)*S,(15+X)*S,(11+Y)*S),outline=c,width=3)
    if k=='ICE':
        path((0,28),(11,10),(16,17),(23,5),(37,28),(0,28))
        path((12,24),(16,17),(20,20),(24,15),(30,18),c=WHT)
        path((3,33),(29,33),c=HAZE,w=1.)
    elif k=='LFT':
        path((1,31),(8,28),(15,27),(22,27),(30,28),(37,31),c=WHT)
        path((19,1),(19,8));path((19,20),(19,26))
        path((13,26),(16,19),(22,19),(25,26))
        path((13,17),(13,11),(19,8),(25,11),(25,17),(13,17))
        path((5,10),(5,21),(9,17),c=HAZE,w=1.)
        path((33,21),(33,10),(29,14),c=HAZE,w=1.)
    elif k=='ORB':
        circle((7,6,31,30));circle((15,14,23,22),WHT)
        path((1,25),(8,22),(11,27),(4,30),(1,25),c=WHT)
        path((27,9),(34,6),(37,11),(30,14),(27,9),c=WHT)
        path((10,24),(16,20),c=WHT);path((22,16),(28,12),c=WHT)
    else:
        path((3,31),(11,21),(14,12),(24,12),(27,21),(35,31),(3,31))
        path((8,23),(30,23),c=WHT);path((13,17),(25,17),c=WHT)
        path((19,1),(19,9));path((14,3),(16,9));path((24,3),(22,9))
        path((14,31),(17,26),(21,26),(24,31),c=HAZE,w=1.)
def scene_labels():
    for j,(code,name) in enumerate(SCENES):
        a=plate('siteName'+code,322,58)
        a.box(0,0,2,58,SEA)
        badge(a,code)
        a.txt(67,19.5,name,20.5,'cn',WHT)
        a.txt(68,43,code,14,'mono',SEA)
        a.line((103,42),(161,42),BORDER)
        a.box(181,12,1,34,BORDER)
        a.txt(197,24,'观察点',15,'cn',SOFT)
        b=Card('siteIndex'+str(j),114,44)
        b.txt(61,19,'%02d'%(j+1),22,'din',WHT)
        b.txt(87,19,'/04',14,'mono',HAZE)
        for i in range(4):b.box(i*28,36,24,2.6,SEA if i==j else '#405969')
        c=plate('siteMaps'+code,412,46)
        for i,((_,caption),x) in enumerate(zip(SCENES,(16,101,185,285))):
            chosen=j==i
            c.draw.rounded_rectangle((x*S,11*S,(x+24)*S,35*S),radius=3*S,fill=SEA if chosen else (27,49,62,235),
                                    outline=SEA if chosen else '#557480',width=2)
            c.txt(x+12,23.5,i+3,16,'mono',PANE if chosen else ICE,'mm')
            c.txt(x+32,23,caption,16,'cn',WHT if chosen else SOFT)
            if chosen:c.box(x,43,24,2.5,SEA)
    a=plate('siteShortcuts',640,42,190)
    for x,w,key,caption in [(15,42,'Tab','下个观察点'),(157,28,'V','视角'),(243,28,'P','定格'),
                          (329,31,'F4','原机位'),(431,31,'F1','按键'),(520,31,'F2','隐藏界面')]:
        a.key(x,21,w,key);a.txt(x+w+8,21,caption,15.5,'cn',ICE)
def scene_status():
    for k,text,ink in [('Ground','步行',WHT),('Drift','失重',SEA)]:
        a=plate('site'+k,232,62)
        a.box(0,0,2,62,ink)
        a.txt(17,18,text,17,'cn',ink)
        if k=='Ground':
            a.line((61,23),(83,23),HAZE,1.5)
            a.line((66,12),(72,18),HAZE,1.6);a.line((72,18),(78,12),HAZE,1.6)
        else:
            a.draw.ellipse((65*S,11*S,78*S,24*S),outline=ink,width=3)
            a.line((60,21),(83,14),ink,1.5)
        a.box(101,12,1,38,BORDER)
        a.box(149.5,39,3,3,WHT);a.txt(184,34,'m/s',15.5,'mono',SOFT)
    for k,label in [('First','第一人称'),('Third','第三人称')]:
        a=Card('site'+k,80,22);a.txt(0,11,label,15,'text',SOFT)
    for k,label,hue in [('LUX','光脉冲',SEA),('ION','离子波',AMBER)]:
        a=plate('site'+k,232,62)
        a.txt(16,25,k,21,'din',hue)
        a.txt(62,24,label,15,'cn',ICE)
        a.line((172,34),(178,16),HAZE,1.4)
        a.box(17,46,198,3,'#385262')
    for k,txt in [('Paused','P   定格中    /    再按继续'),('Slow','T   慢放    0.32 ×'),('Bones','F3   骨骼显示')]:
        w={'Paused':214,'Slow':157,'Bones':124}[k]
        a=plate('site'+k,w,34,214)
        a.txt(w/2,17,txt,15,'cn',AMBER if k!='Bones' else SOFT,'mm')
def scene_handbook():
    a=Card('siteHelp',772,618).panel(247,18,(5,15,24))
    a.box(0,0,772,2,SEA)
    a.txt(29,38,'场景漫游',26,'cn',WHT)
    a.line((151,24),(151,51),BORDER)
    a.txt(170,39,'F4  原机位     Tab  下一帧     Q  上一帧',16,'cn',SOFT)
    a.txt(741,39,'F1  或  H    收起',16,'cn',SEA,'rm')
    a.line((30,72),(741,72),BORDER)
    a.txt(31.,102.,'F4    进入固定机位或回到漫游视角',16.,'cn',ICE)
    a.box(30,131,711,45,(18,41,53,234))
    for x,k,v in [(42,'Tab','下个观察点'),(260,'Home','回到当前观察点'),(536,'F2','隐藏或恢复界面')]:
        bw=54 if k=='Home' else 41
        a.key(x,153,bw,k);a.txt(x+bw+11,153,v,16,'cn',ICE)
    def group(x,y,label,items):
        a.txt(x,y,label,17,'cn',SEA)
        a.line((x+84,y),(x+330,y),BORDER)
        for i,(key,desc) in enumerate(items):
            cy=y+33+29*i
            a.txt(x,cy,key,15.5,'cn',ICE)
            a.txt(x+132,cy,desc,15.5,'text',WHT)
    group(31,207,'地面移动',[
        ('WASD  /  Shift','移动  /  按住冲刺'),
        ('空格','跳跃'),
        ('Ctrl    /    C','按住下蹲  /  切换蹲姿'),
        ('X','第三人称切换肩侧')])
    group(410,207,'失重移动',[
        ('WASD  /  Shift','推进  /  按住加力'),
        ('空格    /    Ctrl','上升  /  下降'),
        ('Z    /    X','向左  /  向右滚转'),
        ('F    /    B','按住制动  /  恢复水平')])
    group(31,369,'视角控制',[
        ('V','切换第一、第三人称'),
        ('左 Alt 或中键','按住环视，滚轮缩放'),
        ('P    /    T','角色定格  /  慢放'),
        ('F3    /    F9','显示骨骼  /  截图'),
        ('+  −    /    0','调整灵敏度  /  复原')])
    group(410,369,'装备操作',[
        ('鼠标左键','发出脉冲'),
        ('鼠标右键','按住瞄准'),
        ('1    /    2','光脉冲  /  离子波'),
        ('Q 或滚轮','切换装备'),
        ('R','更换能量芯')])
    a.line((30,550),(741,550),BORDER)
    for x,k,text in [(31,'F7','自由练习'),(565,'Esc','收起或退出试玩')]:
        a.key(x,582,40,k);a.txt(x+50,582,text,15.5,'cn',SOFT)
def lenses():
    import sys
    sys.path.insert(0,str(B/'UE'))
    from env_views import ORDER
    for k,rows in ORDER.items():
        for i,(name,cap) in enumerate(rows):
            a=plate('lens'+k+str(i),316,50,206)
            a.box(0,0,3,50,SEA)
            a.txt(18,25,k+'    '+str(i+1).zfill(2)+'  /  08',16,'din',SEA)
            a.line((126,12),(126,38),BORDER)
            a.txt(143,25,cap,19,'cn',WHT)
    a=plate('lensShortcuts',434,42,190)
    for x,w,k,msg in [(14,29,'Q','上一景'),(108,41,'Tab','下一景'),(215,32,'F2','隐藏界面'),(335,32,'F4','返回')]:
        a.key(x,21,w,k);a.txt(x+w+8,21,msg,15,'cn',ICE)
def shelf():
    size=4096;tex=Image.new('RGBA',(size,size));rows=[];entries={}
    for k,im in sorted(parts.items(),key=lambda i:(-i[1].height,-i[1].width)):
        row=next((r for r in rows if r[1]+im.width+8<size and r[2]>=im.height),None)
        if not row:
            y=8+sum(r[2]+8 for r in rows);row=[y,8,im.height];rows.append(row)
        x=row[1];y=row[0];row[1]+=im.width+8
        assert y+im.height+8<=size,(k,rows)
        tex.paste(im,(x,y))
        entries[k]=dict(uv=[x/size,y/size,im.width/size,im.height/size],wh=[im.width/S,im.height/S])
    tex.save(D/'T_PS_Expedition.png');write(D/'field.json',entries)
    print(len(entries),'HUD entries',rows)
if __name__=='__main__':
    titlecards();tips();results();handbook()
    scene_labels();scene_status();scene_handbook();lenses();shelf()

