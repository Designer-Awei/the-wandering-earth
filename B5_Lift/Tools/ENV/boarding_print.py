"""Original bilingual screenprint and prompt atlas generated for LFT-01 / 06."""
from graphics import S,Image,ImageDraw,label,np
IVORY='#e3dfcc'
BLACK='#161d21'
RED='#b4442c'
ORANGE='#e69538'
BLUE='#284753'
def face():
    sheet=Image.new('RGB',(4096,2048),BLACK)
    rng=np.random.default_rng(7207)
    rows=[
        ('B4','上行乘员舱','ORBITAL TRANSFER',BLACK,IVORY),
        ('07 A','靠窗','WINDOW',ORANGE,BLACK),
        ('07 B','过道','AISLE',IVORY,BLACK),
        ('08 A','靠窗','WINDOW',IVORY,BLACK),
        ('08 B','过道','AISLE',IVORY,BLACK),
        ('06 A','靠窗','WINDOW',IVORY,BLACK),
        ('06 B','过道','AISLE',IVORY,BLACK),
        ('05 A','靠窗','WINDOW',IVORY,BLACK),
        ('05 B','过道','AISLE',IVORY,BLACK),
        ('B4','舱门净空','STAND CLEAR',RED,IVORY),
        ('01','脚部固定','HEEL SUPPORT',BLACK,IVORY),
        ('02','压杆锁止','LOCK RESTRAINT',IVORY,BLACK),
        ('03','拉紧安全带','PULL TO TIGHTEN',ORANGE,BLACK),
        ('04','舱压正常','CABIN SEALED',BLUE,IVORY),
        ('A','个人装备','PERSONAL KIT',BLACK,IVORY),
        ('H4','生命保障','LIFE SUPPORT',BLACK,IVORY),
        ('07','入  座','TAKE YOUR SEAT',BLACK,IVORY),
        ('B4','上行站台','LAUNCH PLATFORM',BLACK,IVORY),
        ('B','乘员通道','BOARDING ACCESS',BLUE,IVORY),
        ('07 A','乘员座椅','ASSIGNED SEAT',ORANGE,BLACK),
        ('A','紧急释放','RELEASE',RED,IVORY),
        ('O2','应急供氧','OXYGEN',IVORY,BLUE),
        ('L','左肩带','LEFT',BLACK,IVORY),
        ('R','右肩带','RIGHT',BLACK,IVORY),
        ('R7','预紧器','PRETENSIONER',BLACK,IVORY),
        ('12','个人物资','FLIGHT BAG',IVORY,BLACK),
        ('05','舷窗遮光','SUN SHADE',BLUE,IVORY),
        ('07','低轨转运','ORBITAL FERRY',BLACK,IVORY),
        ('B4','交会对接','RENDEZVOUS',RED,IVORY),
        ('07','舱位确认','DEPARTURE',BLUE,IVORY),
        ('07A','通行标识','CREW PASS',IVORY,BLACK),
        ('B4','小心脚下','MIND THE GAP',ORANGE,BLACK)]
    for i,(num,cn,en,bg,fg) in enumerate(rows):
        im=Image.new('RGB',(1024,256),bg);d=ImageDraw.Draw(im)
        put=lambda xy,s,h,k='main',a='lt',c=fg:label(d,xy,s,h,c,k,a)
        d.rectangle((10,10,1013,245),outline=fg,width=3)
        d.rectangle((23,22,36,232),fg)
        put((224,131),num,147 if len(num)>2 else 185,'bold','mm')
        d.line((422,31,422,224),fg,4)
        put((455,43),cn,81,'cn')
        put((457,170),en,38,'bold')
        for j in range(11):
            x=869+j*11
            d.rectangle((x,43,x+int(rng.integers(2,9)),104 if j%3 else 112),fg)
        d.line((858,128,991,128),fg,3)
        put((991,138),f'S  |  {i+101:03}',19,'mono','rt')
        sheet.paste(im,(1024*(i%4),256*(i//4)))
    d=ImageDraw.Draw(sheet,'RGBA')
    for j in range(16932):
        x,y=rng.integers(0,4096),rng.integers(0,2048)
        d.line((x,y,x+int(rng.integers(-8,28)),y+int(rng.integers(-4,4))),(134,139,134,int(rng.integers(0,75))),int(rng.integers(1,4)))
    sheet.save(S/'T_LFT_Boarding_Panel.png')

def prompts():
    # Transparent one-row hints sized in the HUD from viewport height, independent
    # of FOV. The bar is drawn separately and follows live tension, never time.
    atlas=Image.new('RGBA',(1024,4096),(0,0,0,0))
    rows=[
        ('W A S D','前往靠窗座位   07 A'),
        ('E','坐入  07 A  号座椅'),
        ('SPACE','按住收紧安全带  /  鼠标左键'),
        ('','已锁止    ·    正在封舱'),
        ('V','向左转头，或按键看向舷窗'),
        ('','接驳完成   ·   正在平衡舱压'),
        ('','松开按键，准备系带'),
        ('','按住重返站台'),
        ('W','进入乘员舱'),
        ('C','切换视角    1-3  舱外    V  回座'),
        ('E','解除约束   ·   离座'),
        ('W A S D','失重移动    F  抓稳'),
        ('R','已到达气闸   ·   按住重玩'),('',''),('',''),('','')]
    from ride_spec import LOOK_GAINS,DEFAULT_LOOK
    rows += [('',f'鼠标灵敏度') for _ in LOOK_GAINS]
    for i,(key,cn) in enumerate(rows):
        if not cn:continue
        d=ImageDraw.Draw(atlas)
        v=i*128
        amber='#ffc069' if i not in (3,5) else '#9de5c8'
        k=0 if not key else 76 if len(key)==1 else 189
        from graphics import font
        size=48
        w=round(font(size,'cn').getlength(cn))+k+(35 if k else 0)+104
        if i==8:w=891
        if i>=16:w=982
        x=(1024-w)//2
        d.rounded_rectangle((x,v+10,1024-x,v+118),radius=11,fill=(5,12,16,185),outline=(161,177,187,58),width=2)
        d.line((x+1,v+35,x+1,v+93),amber,5)
        x+=49
        if k:
            d.rounded_rectangle((x,v+31,x+k,v+96),radius=9,fill=(23,29,32,242),outline=amber,width=3)
            label(d,(x+k*.5,v+65),key,38 if len(key)>1 else 44,amber,'bold','mm')
            x+=k+35
        label(d,(x,v+63),cn,size,'#f4f2e8','cn','lm')
        if i==8:
            # Draw the physical keys. Some CJK fonts do not include U+2212.
            x+=292
            d.line((x-39,v+36,x-39,v+92),(142,158,169,184),2)
            for j in range(2):
                left=x+j*86
                d.rounded_rectangle((left,v+31,left+73,v+96),9,fill=(23,29,32,242),outline=amber,width=3)
                for dy in ((0,) if j==0 else (-7,7)):
                    d.line((left+23,v+64+dy,left+50,v+64+dy),amber,5)
            label(d,(x+188,v+63),'鼠标灵敏度',size,'#f4f2e8','cn','lm')
        if i>=16:
            level=i-16
            value=round(100*LOOK_GAINS[level]/LOOK_GAINS[DEFAULT_LOOK])
            for j in range(len(LOOK_GAINS)):
                left=x+264+30*j
                top=v+78-(j+2)*5
                d.rounded_rectangle((left,top,left+22,v+83),3,fill=amber if j<=level else (104,125,137,225))
            label(d,(x+557,v+65),str(value)+'%',45,amber,'bold','mm')
            label(d,(x+773,v+64),'退格键复位',41,'#e4e6e2','cn','mm')
    atlas.save(S/'T_LFT_Seat_HUD.png')
if __name__=='__main__':face();prompts()

def surfaces():
    # Sampled textile twill + leather grain + macro dirt mask. The packed fields
    # are periodic, downfiltered by the material sampler. Each texel is 0.16 mm.
    import cv2
    rng=np.random.default_rng(7953)
    n=2048
    def nfield(a,b=None):
        u=np.arange(n,dtype='f')/n
        return cv2.remap(rng.standard_normal((b or a,a),dtype='f'),*np.meshgrid(u*a,u*(b or a)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    u=(x*184.+.067*nfield(8,38))*(np.pi*2.)
    v=(y*206.+.054*nfield(41,11))*(np.pi*2.)
    h=(np.cos(.5*u+.5*v)*.5+.5)
    thread=np.cos(u)*h+np.cos(v)*(1.-h)
    fibres=.024*nfield(720,11)+.027*nfield(8,671)+.022*nfield(1024)
    twill=np.clip(.529+.246*thread+.044*np.cos(u*2-v)+fibres,.01,.99)
    # Soft valleys between irregular leather cells with no metal scratches.
    a=nfield(117)+.324*nfield(261)+.16*nfield(497)
    grain=.56-.29*np.exp(-np.abs(a)*3.71)-.069*abs(a)+.047*nfield(361)+fibres*.4
    stain=.5+.061*nfield(6)+.052*nfield(17)+.034*nfield(69)+.025*nfield(129)+.012*nfield(330)
    def field(name,values):
        Image.fromarray(np.clip(np.stack(values,2)*255.,0.,255.).astype('uint8')).save(S/(name+'.png'))
    field('T_LFT_Stitch_Mask',(twill,grain,stain))
    # Gradients for tactile normals in the two different fabrics.
    def grad(z,dim,f):return .5+f*(np.roll(z,1,dim)-np.roll(z,-1,dim))
    field('T_LFT_Warp_Mask',(grad(twill,1,.89),grad(twill,0,.89),grad(grain,1,1.7)))
    field('T_LFT_Weft_Mask',(grad(grain,0,1.7),grad(stain,1,3.6),grad(stain,0,3.6)))
if __name__=='__main__':surfaces()
