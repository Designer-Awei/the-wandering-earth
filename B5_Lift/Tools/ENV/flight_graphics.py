"""Engraved flight placards for the compartment, optical deck and service cradle."""
from graphics import Image, ImageDraw, label, np, S
def sheets():
    out=Image.new('RGB',(4096,2048))
    white='#c6c8b9'
    orange='#c37b32'
    dark='#22292d'
    ash='#434949'
    red='#933d31'
    specs=[
        ('N6','巡检机','SERVICE UNIT','07-14 / B',white,dark),
        ('03','横梁握位','HAND HOLD','E-071',orange,dark),
        ('N6','检修槽','INSPECTION BAY','FR  039',dark,white),
        ('01','状态接口','DATA PORT','J 02',ash,white),
        ('02','排风口','EXHAUST','T 21',red,white),
        ('05','镜组','OPTICS','F 4.0',dark,white),
        ('R2','右锁钳','LATCH   R','FR 031',orange,dark),
        ('L2','左锁钳','LATCH   L','FR 032',orange,dark),
        ('B4','观察舱','OBSERVATION','L  07',dark,white),
        ('07','舷窗加热','WINDSHIELD','24 V',ash,white),
        ('01','扶手','HOLD  HERE','HS  04',orange,dark),
        ('09','应急接口','UMBILICAL','U  17',dark,white),
        ('A','舱压调节','CABIN PRESSURE','E  01',white,dark),
        ('L3','锁止机构','LATCH','A / B',dark,white),
        ('08','检修口','SERVICE PANEL','D  52',ash,white),
        ('02','应急照明','BACKUP LAMP','SEC  02',red,white)]
    rng=np.random.default_rng(5910)
    for i,(large,cn,en,code,bg,fg) in enumerate(specs):
        face=Image.new('RGB',(1024,512),bg)
        d=ImageDraw.Draw(face)
        L=lambda x,y,s,h,kind='main',at='lt':label(d,(x,y),s,h,fg,kind,at)
        d.rectangle((19,19,1005,493),outline=fg,width=5)
        d.rectangle((42,44,57,465),fg)
        L(92,85,large,205,'bold')
        L(92,357,cn,75,'cn')
        d.line((83,328,951,328),fg,5)
        for j in range(18):
            x=553+23*j
            w=int(rng.integers(4,18))
            d.rectangle((x,86,x+w,176 if j%5 else 194),fg)
        L(961,232,'E  /  '+code,51,'mono','rt')
        L(951,384,en,39,'bold','rt')
        for j in range(4):
            u=62 if j in (0,2) else 966
            v=50 if j<2 else 459
            d.ellipse((u-6,v-6,u+6,v+6),fg)
        out.paste(face,(1024*(i%4),512*(i//4)))
    # Microscratches are part of the printed ink, at less than 1 mm on the labels.
    d=ImageDraw.Draw(out,'RGBA')
    for i in range(11893):
        x,y=int(rng.integers(0,4096)),int(rng.integers(0,2048))
        q=int(rng.integers(0,55))
        d.line((x,y,x+int(rng.integers(-19,23)),y+int(rng.integers(-6,9))),(161,158,139,q),int(rng.integers(1,3)))
    out.save(S/'T_LFT_Service.png')
def repeater():
    # Original dot-matrix legends. Combining these four strips in one atlas
    # allows the window status unit to change without a widget or a second view.
    masks=Image.new('RGB',(2048,2048),'#000000')
    colors=['#e5ac66','#9cc0cc','#d85d32','#bbd8e4']
    for row,(cn,en) in enumerate((('锁定','LATCHED'),('上行','ASCENT'),('脱锁','LATCH OPEN'),('待接','ON STATION'))):
        y=512*row
        pen=colors[row]
        d=ImageDraw.Draw(masks)
        d.rounded_rectangle((18,16+y,2030,496+y),radius=12,fill='#0e171c',outline='#253036',width=6)
        d.line((516,72+y,516,386+y),'#445054',7)
        d.line((1508,72+y,1508,386+y),'#445054',7)
        def t(x,z,text,h,c=pen,font='mono'):
            label(d,(x,z+y),text,h,c,font)
        t(83,69,'B4',208,pen,'bold')
        t(92,298,'CAR   07',69,'#8c9b9f')
        t(614,69,'TRAVEL',58,'#849ca4')
        t(1294,247,'%',107,'#8eaaae','bold')
        t(1634,69,cn,132,pen,'cn')
        t(1592 if row>1 else 1634,274,en,62,pen)
        d.line((78,432+y,1959,432+y),'#364245',16)
    masks.save(S/'T_LFT_Repeater_Panel.png')
if __name__=='__main__':
    sheets()
    repeater()
