"""Generate 2x2 static dial faces. Digit and pointer values live in a UE material."""
from graphics import *
W='#d3e8ea';K='#060f15';A='#ffa85a';D='#1c353f';C='#86adba'
def build():
    merged=Image.new('RGB',(2048,1024))
    labels=[('牵引速度','SPEED'),('制动回路','BRAKE SUPPLY'),('末轴过闸','REAR AXLE'),('轮组转向','STEERING')]
    for i,(title,en) in enumerate(labels):
        base=Image.new('RGB',(1024,512),K)
        d=ImageDraw.Draw(base)
        def L(x,y,msg,size,tint=W,style='mono',anchor='lt'):
            label(d,(x,y),msg,size,tint,style,anchor)
        def box(x,y,w,h,ink):
            d.rectangle((x,y,x+w,y+h),fill=ink)
        d.rectangle((6,7,1016,504),outline='#2e4e60',width=3)
        for x in range(30,997,35):d.line((x,94,x,447),'#0f1c27')
        for y in range(99,455,30):d.line((29,y,994,y),'#10202b')
        box(34,28,14,38,A)
        L(64,29,title,39,W,'cn')
        L(255,37,en,29,C)
        L(982,31,f'H47   /   M6   +   0{i+1}',29,W,'mono','rt')
        box(30,82,958,2,C)
        box(30,448,958,2,D)
        L(39,466,'POLAR   47  //  02       LOCAL  BUS     +     ONLINE',21,C)
        L(988,464,'PWR    24 V',21,A,'mono','rt')
        if i<2:
            for j in range(73):
                a=(.81+1.38*j/72)*math.pi
                x,y=math.cos(a),math.sin(a)
                ink=A if j>=59 else C if j%6 else W
                r=153 if j%6==0 else 171
                d.line((258+x*r,282+y*r,258+x*183,282+y*183),ink,4)
            L(258,353,'km/h' if i==0 else 'MPa',32,A,'main','mt')
            L(565,116,'各轴偏角' if i==0 else '储气压力',29,W,'cn')
            L(942,121,'± 20 DEG' if i==0 else '0 - 6 MPa',24,C,'mono','rt')
            for k in range(6):
                y=181+k*43
                L(543,y,f'{k+1:02}',26,C)
                for j in range(29):
                    x=602+j*12
                    box(x,y+1,7,15,D if j!=14 else C)
            if i==0:
                for x,txt in [(608,'L'),(929,'R')]:L(x,427,txt,18,C)
        if i==2:
            L(60,137,'17',77,A,'bold')
            L(62,232,'RIGHT',28,W)
            L(64,351,'通行闸',37,W,'cn')
            L(687,129,'距末轴过线',33,W,'cn')
            L(940,284,'m',39,A)
            for t in (0.,.084,.181,.317,.51,.744,1.):
                y=146+t*267
                d.line((417-164*t,y,554+114*t,y),D,4)
            for b in (-1.,1.):
                d.line((484+b*67,142,468+b*196,422),C,5)
            d.line((419,403,419,317,524,217,524,131),A,12)
            d.polygon([(498,148),(553,148),(524,111)],fill=A)
            L(682,364,'TAIL  /  06',27,C)
        if i==3:
            for j in range(6):
                x=244+110*j
                box(x-35,141,71,265,'#10202b')
                box(x-33,144,67,259,K)
                box(x-1,189,2,172,D)
                L(x,119,str(6-j),22,W,'mono','mt')
                L(x,419,'+',25,C,'mono','mm')
            L(61,188,'L',39,C)
            L(61,342,'R',39,C)
            L(923,281,'前',36,A,'cn','mm')
            d.polygon([(888,223),(950,223),(950,211),(986,230),(950,249),(950,237),(888,237)],fill=W)
        merged.paste(base,(1024*(i%2),512*(i//2)))
    merged.save(S/'T_ICE_Instruments_Panel.png')
if __name__=='__main__':build()
