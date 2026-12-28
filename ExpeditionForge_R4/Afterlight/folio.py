"""Render the existing centimetre survey and the optional, scene-specific UE handbooks.
The rail car diagram uses the cabin assembler's centres. The reach anchor is in
the aisle, separate from the actual seat and separate from the player marker.
"""
from cabin import *
from flight import copy_verified
import sys
sys.path[:0]=[str(QB),str(B),str(QB/'UE')]
import visor as v,guide_charts as plan, transit_ui as t, cabin_cards as lift,visor_live as field
import berth_rows as car,rv_plan as orbits,bastion_plan as station
from PIL import Image
A=QB/'Art/Flight'
REF=C/'Review/Folio'
S=v.S
class Sheet(v.Card):
    def __init__(self,n,w,h):
        super().__init__(n,w,h);self.name=n
    def panel(self,a=244,cut=0,c=None):
        w,h=self.w,self.h
        super().box(0,0,w,h,(5,13,18,253))
        super().box(1.1,1.1,w-2.2,h-2.2,(9,23,30,249))
        super().box(3,3,w-6,h-6,(6,17,24,246))
        super().line((1.,.8),(w-2.,.8),(137,165,170,176),1.)
        super().line((1.,h-2.),(w-2.,h-2.),(41,57,65,236),1.)
        return self
    def box(self,x,y,w,h,c):
        if x==0 and y==0 and (w<8 or h<=3):return
        super().box(x,y,w,h,c)
    def line(self,a,b,k,w=1.):
        if a[0]==b[0] and (a[0],a[1])in ((765.,19.),(438.,120.),(151.,24.),(481.,100.)):return
        super().line(a,b,k,w)
    def txt(self,x,y,text,*args,**kw):
        if x==742 and y==32 and isinstance(text,str):
            # The schematic has a human-readable location and functional scale.
            # An unrelated old chapter index never appears next to it.
            text=text.split('    ')[-1].strip()
        if text=='舱外的空心小圆标记漂移方向。按住 F 刹停，靠近中继按住 E。':text='靠近中继后按住 E。速度过高时，先按住 F 制动。'
        if isinstance(text,str):text=text.replace('−','-')
        if text=='07 号运输车':text='47 号运输车'
        if text=='基站前厅'and self.name=='Plan6':text='返程入口'
        super().txt(x,y,text,*args,**kw)
def panel(k,w,h,*extra,**kw):
    return Sheet(k,w,h).panel()
def coach(n):
    up=n==3
    p=plan.Plan(n,'太空电梯    /    '+('上行接驳' if up else '返程接驳'),'ASCENT'if up else'DESCENT',(-1040.,547.,-531.,691.),2)
    p.rect(-927.,-135.,-435.,135.)
    for i in range(5):
        x=-887.+94.9*i
        p.stroke([(x,-135.),(x,135.)],plan.TRIM,1.)
    p.poly([(-461.,-135.),(-393.,-343.),(243.,-343.),(378.,-200.),(378.,327.),(235.,546.),
           (-318.,546.),(-460.,135.)],plan.FLOOR,plan.WALL)
    p.stroke([(265.,-275.),(335.,-192.),(335.,294.),(243.,453.)],plan.ICE0,3.)
    p.door(-448.,-115.,115.)
    p.local(-790.,0.,'轨道站' if up else '货运泊位',(0.,-91.),t.AQUA)
    p.local(-448.,0.,'舱门',(-16.,97.),t.SAND)
    p.local(336.,-61.,'舷窗',(61.,0.),plan.ICE0)
    name='07'if up else '08'
    # TargetSpot when boarding, not a remote trigger located in the padding.
    p.route([(-810.,0.),(-448.,0.),(-264.,0.),(-168.,-97.)])
    p.local(-168.,-97.,'登舱处',(-39.,-77.),t.AQUA)
    for row,y in car.ROWS.items():
        for lane,x in car.LANE.items():
            is_target=lane=='A'and row==name
            color=t.AQUA if is_target else plan.BOX
            p.module(x-37.,y-59.,x+37.,y+62.,'#186064'if is_target else color)
            p.stroke([(x-33.,y+46.),(x+34.,y+46.)],t.AQUA if is_target else plan.TRIM,1.5)
            px,py=p.point(x,y)
            p.a.txt(px,py-2.,row+lane,15.5,'mono',t.SNOW if is_target else t.FOG,'mm')
    p.local(car.LANE['A'],car.ROWS[name],'你的座位', (79.,-46. if not up else 42.),t.AQUA)
    p.local(-168.,338.,'过道',(0.,0.),t.FOG,15.)
def perimeter():
    p=plan.Plan(10,'轨道救援    /    舱外','EXTERIOR',(-4580.,19450.,-6520.,5750.),20)
    p.rect(-3634.,-194.,-2710.,194.)
    p.rect(-2752.,-558.,-861.,558.,'#193742')
    p.rect(-866.,-147.,35.,147.,'#243F4F')
    p.door(6.8,-349.,349.)
    p.local(-3196.,.0,'对接廊',(-1.,-59.),t.AQUA)
    p.local(6.,.0,'返回气闸',(-36.,82.),t.SAND)
    x,y,z=orbits.CABLE
    p.stroke([(-1560.,-544.),(-1560.,-2460.),(x,-2460.),(x,y)],plan.TRIM,2.6)
    p.rect(x-492.,y-545.,x+499.,y+553.,'#214359',plan.ALT)
    p.local(x,y,'太空电梯',(-93.,0.),plan.ALT)
    x,y,z=orbits.RESCUE
    p.rect(x-68.,y-544.,x+1097.,y+557.,'#17404C',t.AQUA)
    p.route([orbits.REQUEST[:2],orbits.TETHER[:2],(3600.,770.),(5912.,2280.),orbits.RESCUE[:2]])
    p.local(x,y,'维护台',(70.,-48.),t.AQUA)
    x,y,z=station.MOUNT
    p.module(x-237.,y-310.,x+281.,y+318.,'#574731')
    p.local(x,y,'07  轨道炮座',(78.,69.),t.SAND)
    # Only the controller's visible, active contacts are plotted over this
    # static deck plan. A destroyed node, carrier or old objective is never baked in.
    p.local(4800.,-1133.,'接驳航道',(62.,-17.),t.FOG,16.)
    p.a.txt(785.,122.,'外侧空域',17.,'cn',t.DIM,'mm')
def guides():
    d=REF/'Plans';d.mkdir(exist_ok=True,parents=True)
    plan.panel=panel
    plan.D=d
    plan.lift=coach;plan.perimeter=perimeter
    plan.atlas()
    old=read(B/'Art/Visor/guide.json');fresh=read(d/'guide.json')
    assert set(old)==set(fresh)
    for name,info in fresh.items():
        assert info['uv']==old[name]['uv'] and info['wh']==old[name]['wh']
        if name not in ('Plan3','Plan5'):assert old[name]==info,name
        img=v.parts[name].resize((1016,502),Image.Resampling.LANCZOS)
        img.save(REF/(name+'.png'))
    copy_verified(d/'T_PS_Guide.png',A/'T_PS_Guide.png')
    copy_verified(d/'guide.json',A/'survey.json')

def index_plate():
    a=panel('Manual',966,640)
    a.txt(34.,37.,'操作手册',25.,'cn',t.SNOW)
    a.txt(164.,36.,'远征',16.,'cn',t.FOG)
    a.txt(932.,36.,'任务已暂停',17.,'cn',t.AQUA,'rm')
    a.line((34.,74.),(932.,74.),t.LINE)
    for x in [515]:
        for n in range(9):
            if n%2==0:a.box(x-9,142.+n*43,430,38,(14,33,41,226))
    a.txt(515.,112.,'通用控制',19.,'cn',t.AQUA)
    tips=[
        ('Tab','按住查看地图与指引'),('F1 / H / Esc','合上手册'),('Home','重试当前场景'),
        ('F2 / F3','精简界面或观察骨架'),('P / T','定格或慢放'),('Enter','跳过演出或重新尝试'),
        None,('F8 / F9','重新出发或进入前厅'),('End','退出游戏')]
    for i,pair in enumerate(tips):
        if not pair:continue
        y=161.+i*43.
        a.txt(515.,y,pair[0],17.5,'cn',t.FOG)
        a.txt(658.,y,pair[1],17.5,'cn',t.SNOW)
    a.line((34.,550.),(932.,550.),t.LINE)
    a.txt(35.,592.,'F7    自由练习',16.,'cn',t.FOG)
    a.txt(932.,592.,'R4',16.5,'mono',t.DIM,'rm')
def insert(k,title,rows):
    a=v.Card(k,420,425)
    a.txt(1.,16.,title,19.,'cn',t.AQUA)
    for i,(key,caption) in enumerate(rows):
        assert i<9
        y=65.+i*43.
        assert v.font(17.5,'cn').getlength(caption)/v.S<280.,caption
        a.txt(1.,y,key,17.5,'cn',t.FOG)
        a.txt(139.,y,caption,17.5,'cn',t.SNOW)
def boards():
    v.parts.clear()
    field.Card=Sheet;field.panel=panel;lift.panel=panel
    index_plate();lift.manual();field.handbook();field.scene_handbook()
    insert('Berth','返程梯舱',[
        ('W A S D','沿接驳廊走进梯舱'),('座位','08A 在值守员旁边'),
        ('E','走近后入座'),('安全带','入座后自动扣紧'),('鼠标','观察梯舱和窗外'),
        ('E','到站后等待舱门打开再离座'),('E','在接驳廊尽头返回基站')])
    insert('Console','轨道炮座  07',[
        ('左侧字窗','查看剩余次数'),('右侧字窗','查看就绪和复位状态'),('中央触点','查看三组蓄能进度'),
        ('标记','只跟踪当前有效的目标'),('变焦','台面出画后在准星旁读数'),
        ('E','离座')])
    insert('Dock','空间站气闸',[
        ('W A S D','在对接廊内漂移'),('空格 / Ctrl','上浮或下潜'),('F','按住制动'),
        ('E','在闸口申请通行'),('门框','查看舱门联锁状态'),('压力表','观察减压或增压过程'),
        ('V','切换第一、第三人称'),('退格','回到当前一侧的安全点')])
    insert('Trim','调度台',[
        ('A / D','选择航段'),('E','确认选择'),('A / D','向左或向右微调'),
        ('刻度','将指针对准标出的区间'),('回稳','调整后松开按键等待稳定'),
        ('E','稳定后确认航向'),('退格','退出星图，回到观景台')])
    layout={'Manual':(5,5,1104,732),'manual':(1119,5,920,560),
        'keys':(5,747,760,782),'siteHelp':(778,747,952,762)}
    for j,n in enumerate(['Berth','Console','Dock','Trim']):
        layout[n]=(6+510*j,1538,490,496)
    index={};packed=Image.new('RGBA',(2048,2048))
    for n,(x,y,w,h) in layout.items():
        im=v.parts[n];tw,th=[u/S for u in im.size]
        assert x+w<=2044 and y+h<=2044 and abs(tw/th-w/h)<.01
        tile=im.resize((w,h),Image.Resampling.LANCZOS)
        packed.paste(tile,(x,y))
        tile.save(REF/(('B4' if n=='manual' else '')+n+'.png'))
        index[n]=dict(wh=[tw,th],uv=[x/2048.,y/2048.,w/2048.,h/2048.])
    # Keep distinct Windows filenames in the authoring receipts as well.
    index['Ascent']=index.pop('manual')
    packed.save(A/'T_PS_Folio.png')
    (A/'folio.json').write_text(json.dumps(index,indent=1),encoding='utf8')
    print('Reference pages',list(index))
if __name__=='__main__':
    REF.mkdir(exist_ok=True,parents=True)
    if '--manual' in sys.argv:boards()
    else:guides();boards()
