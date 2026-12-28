"""Unreal Canvas fire-control type, engineering stencils and hand-authored vector marks.
Only a single extra small atlas, packed separately from the regular campaign UI."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transit_ui import *
O=B/'Apogee/Optics'
O.mkdir(exist_ok=True,parents=True)
COLD='#9FECF3'; HOT='#FFB466'; HOSTILE='#FF805D'; CYAN='#76EDDA'; MATTE=(5,13,18,203)
def marker(k,tag,col,w=175):
    a=panel(k,w,32,190,cut=6)
    a.box(0.,0.,2.,32.,col)
    a.txt(w*.5+1.5,15.5,tag,15.,'cn',col,'mm')
def brackets(k,open0,col):
    a=Card(k,112,86)
    for sx in (-1.,1.):
        for sy in (-1.,1.):
            x=56.+sx*(47. if open0 else 30.)
            y=43.+sy*(37. if open0 else 23.)
            for color,wt in [((1,8,17,192),4.),(col,1.74)]:
                a.line((x-sx*13.,y),(x,y),color,wt);a.line((x,y),(x,y-sy*9.),color,wt)
        a.box(56.+sx*(43. if open0 else 26.)-1.,42.,2.,2.,col)
def reticle():
    a=Card('Aim',222,162)
    black=(0,10,14,213)
    # Clear central two degrees for small units. Dashes scale with the screen.
    for sx in (-1.,1.):
        for j in range(7):
            x=111.+sx*(29.+j*11.)
            h=5.4 if j%3==0 else 2.9
            a.line((x,81.-h),(x,81.+h),black,2.01)
            a.line((x,81.-h),(x,81.+h),WHT,.873)
        for u,v in [((111.+sx*8.,81.),(111.+sx*18.,81.)),((111.,81.+sx*8.),(111.,81.+sx*17.))]:
            a.line(u,v,black,3.6);a.line(u,v,WHT,1.42)
        for i in (1,2,3):
            y=81.+sx*(14.+13.*i)
            a.line((107.,y),(115.,y),black,2.6)
            a.line((107.,y),(115.,y),WHT,1.04)
    a.box(109.,79.,4.,4.,black);a.box(110.,80.,2.,2.,WHT)
    for name,kind,col in [('Seat',0,HOT),('Contact',1,HOSTILE),('Blue',2,CYAN),('Red',3,HOSTILE)]:
        w=42 if kind<2 else 22
        a=Card(name,w,w);center=w*.5
        def marks(pts,wt=2.15):
            for x,y in zip(pts,pts[1:]):
                p1,p2=[(center+c[0],center+c[1])for c in (x,y)]
                a.line(p1,p2,black,wt+2.);a.line(p1,p2,col,wt)
        if not kind:
            marks([(-15,0),(0,-15),(15,0),(0,15),(-15,0)])
            a.box(16.,18.,9.,6.,HOT);marks([(0,0),(7,-7)],2.7)
        elif kind==1:
            for s in (-1,1):marks([(0.,-7.),(s*14.,-7.),(0.,6.)])
            a.box(19.5,-.0,3.,5.,HOSTILE)
        elif kind==2:marks([(-6.,1.),(0.,-5.),(6.,1.)])
        else:marks([(-6.,-3.),(0.,3.),(6.,-3.)])
    brackets('LockSmall',False,HOT);brackets('LockWide',True,CYAN)
    h=Card('Hit',98,98)
    for ix in (-1,1):
        for iy in (-1,1):
            h.line((49+ix*19.,49+iy*19.),(49+ix*32.,49+iy*32.),(2,6,16,199),5.3)
            h.line((49+ix*19.,49+iy*19.),(49+ix*32.,49+iy*32.),HOT,2.87)
def plates():
    a=panel('Station',310,85,204,cut=11)
    a.box(0.,0.,3.,85.,HOT);a.txt(17,21,'07   /   站外重炮',19,'cn',WHT)
    a.txt(289,21,'MASS DRIVER',15.,'mono',HOT,'rm')
    a.line((14,41),(295,41),RAIL,.71)
    a=panel('Controls',397,42,194,cut=8)
    for x,w,cap,txt in [(14,45,'LMB','开火'),(136,45,'RMB','变焦'),(269,32,'E','离开炮位')]:
        key(a,x,21.,w,cap);a.txt(x+w+9,20.,txt,16,'cn',WHT)
    a=panel('Supply',264,92,209)
    a.box(0.,0.,3.,92.,HOT);a.txt(16.,20.,'电磁弹',15.,'cn',FOG)
    a.txt(63.,57.,'/ 05',20.,'mono',FOG)
    for j in range(5):
        x=122+j*25
        a.poly([(x,66),(x+6,44),(x+25,44),(x+19,66)],(65,90,107,211))
    a=Card('Slug',26,24)
    a.poly([(0,22),(6,0),(25,0),(19,22)],HOT)
    a.poly([(1,20),(2,16),(20,16),(19,20)],'#C7804A')
    for code,cap in [('Clutch','磁轨锁闭'),('Boost','电容串联'),('Arrest','满载放电')]:
        z=panel(code,142,27,185,cut=5)
        z.txt(11,12,cap,13,'cn',WHT)
        z.txt(132,13,'%',14.,'mono',FOG,'rm')
    a=panel('Range',195,70,194)
    a.txt(176.,18.,'m',16.,'mono',ICE,'rm');a.txt(13.,18.,'目标距离',14.5,'cn',FOG);a.line((11.,34.),(181.,34.),RAIL)
    a=panel('Escort',195,35,202,cut=6)
    a.txt(13.,16.,'爆区内护航机',14.5,'cn',SNOW);a.txt(151.,16.,'架',14.5,'cn',FOG)
    a=panel('Tally',134,35,206,cut=6)
    a.txt(13.,16.,'摧毁',16.,'cn',SNOW)
    a.txt(65.,17.,'×',18.,'cn',HOT)
    a=panel('StationMark',167,32,196,cut=6)
    a.txt(11.,15.,'站外重炮',15.,'cn',HOT)
    a.txt(151.,16.,'m',16.,'mono',MIST,'rm')
    a=panel('Press',271,46,230,cut=7);a.box(0.,0.,3.,46.,HOT);key(a,13.,23.,30.,'E')
    a.txt(54.,21.,'接管重炮',18.,'cn',SNOW);a.txt(181.,21.,'余弹',15.,'cn',FOG)
    marker('StationCall','调度   /   五发装填完毕！',SNOW,233)
    marker('LastCall','调度   /   只剩最后一发了！',SNOW,267)
    marker('Carrier','敌方突击舰',HOSTILE,116)
    marker('FindSeat','橙色标记指向重炮   ·   靠近后按 E',HOT,297)
    marker('NearScreen','瞄准突击舰，趁护航机聚拢开火',SNOW,290)
    marker('Abort','未锁定敌方目标',HOT,176)
    marker('StandBy','等待目标进入射界',FOG,178)
    marker('Over','重炮弹尽   ·   按 E 离座作战',HOT,273)
    marker('Leave','战区已清空   ·   转入救援',CYAN,244)
    marker('NodeHelp','先轰击供能节点，再锁定核心',CYAN,286)
    marker('Reserve','最后一发   ·   拆盾后可直击核心',CYAN,299)
    marker('Down','主舰核心已摧毁',HOT,174)
    marker('Broken','护盾供能已中断',CYAN,166)
    marker('Forge','突击舰解体',HOT,135)
    for k,t in {'Big':'突击舰','Little':'拦截机','Wing':'外围护航机','Cap':'外围战舰','Troop':'敌方士兵','Lance':'护盾节点','Breach':'主舰核心','Blind':'护盾网络','Open':'待锁定','Sweep':'拦截第一波机群','Push':'截击突击编队','Feed':'摧毁护盾节点','Heart':'攻击主舰核心','Hold':'等待敌舰接近','Cleared':'本波拦截完成','Complete':'返回救援航线','Armed':'就绪','Primed':'蓄能','Flight':'弹体飞行','Recover':'炮闩复位','Clear':'空仓','Spent':'连接断开'}.items():
        message(k,t,size=17. if k in ('Sweep','Push','Feed','Heart','Hold','Cleared','Complete')else 15.,col=SNOW)
def run():
    reticle();plates()
    for width,height in [(2048,1024),(2048,2048)]:
        sheet=Image.new('RGBA',(width,height));t={};x=y=6;bottom=0
        for k,im in sorted(parts.items(),key=lambda pair:-pair[1].height):
            w,h=im.size
            if x+w+6>=width:x=6;y=bottom+6
            if y+h+6>=height:break
            sheet.paste(im,(x,y))
            t[k]=dict(wh=(w/S,h/S),uv=(x/width,y/height,w/width,h/height))
            bottom=max(bottom,y+h);x+=w+6
        if len(t)==len(parts):break
    assert len(t)==len(parts)
    sheet.save(O/'T_PS_Battery.png');write(O/'layout.json',t)
    print('Bastion Atlas',sheet.size,len(t),bottom)
if __name__=='__main__':run()
