"""Visor optics, original vector symbology and photovoltaic cell grid."""
from graphics import *
def visor():
    w,h=3840,2160
    glass=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(glass)
    mint='#baf3fff3';ice='#8edef4dd';low='#83cee693';thin='#a9e9ff69';chalk='#e1f9fff0';warm='#ffb867f3'; dim='#a3e1e544'
    # Curvature follows the polycarbonate liner. Middle 60% stays clear for photography.
    def rline(x,y,X,Y,c,t=3):d.line((x,y,X,Y),fill=c,width=t)
    def poly(ps,c,t=3):d.line(ps,fill=c,width=t,joint='curve')
    def helix(cx,cy,r,start,end,c,t=3):d.arc((cx-r,cy-r,cx+r,cy+r),start,end,c,t)
    def txt(x,y,body,size=24,c=ice,kind='mono',anchor='lt'):label(d,(x,y),body,size,c,kind,anchor)
    def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    # Top optical bar. Avoid ultra-small type in the capture area.
    for sign in (-1,1):
        for a0,a1 in ((.25,.40),(.43,.73),(.765,.99)):
            poly([(w/2+sign*1440*x,167+x*x*142) for x in np.linspace(a0,a1,44)],thin,3)
        for j in range(25):
            u=.027*j+.303
            x=1920+sign*u*1440;y=167+142*u*u
            rline(x,y,x-sign*(4 if j%4 else 8),y+(14 if j%4 else 31),low,2 if j%4 else 3)
        # Subtle lens reflections, discontinuous and paired.
        for k in range(3):
            poly([(1920+sign*(1680-k*11+147*np.cos(t)),1020+815*np.sin(t)) for t in np.linspace(-.892,-.18,70)],['#96dee443','#a9ecf722','#78dfff1b'][k],4 if k==0 else 2)
    txt(1920,125,'O R B I T A L     /     0 7',23,mint,'main','mt')
    rline(1710,179,1886,179,low,3);rline(1954,179,2130,179,low,3)
    d.polygon([(1906,171),(1934,171),(1920,188)],fill=warm)
    # Composition brackets and inertial reticle.
    for sx in (-1,1):
        for sy in (-1,1):
            x=1920+sx*858;y=1056+sy*462
            poly([(x-sx*116,y),(x,y),(x,y-sy*49)],mint,4)
            poly([(x-sx*115,y+sy*12),(x+sx*12,y+sy*12),(x+sx*12,y-sy*48)],thin,2)
            d.rectangle((x-sx*15-4,y-sy*14-4,x-sx*15+4,y-sy*14+4),fill=warm if sy>0 else ice)
    for a in (8,98,188,278):helix(1920,1056,39,a+8,a+60,ice,3)
    dot(1920,1056,4,mint)
    rline(1840,1056,1871,1056,low,3);rline(1969,1056,2000,1056,low,3)
    # Left speed ladder, right attitude rail. Lines taper toward the centre.
    for side in (-1,1):
        x=1920+side*1400
        for i in range(-9,10):
            y=1080+i*45
            c=ice if i==0 else low if i%3==0 else thin
            dx=(i**2)*.72
            xx=x-side*dx
            rline(xx,y,xx-side*(43 if i%3==0 else 22),y,c,3)
            if i%3==0:txt(xx+side*42,y,str(abs(i*5)),20,mint if not i else low,'mono','mm')
        d.polygon([(x-53*side,1080),(x-79*side,1062),(x-79*side,1098)],fill=warm)
    # Lower attitude reference, pressure and exposure blocks.
    for r,c,t in [(3420,dim,3),(3436,thin,2),(3501,thin,2)]:
        helix(1920,-1467,r,65,115,c,t)
    for j in range(-35,36):
        phi=j*.0096
        x,y=math.sin(phi),math.cos(phi)
        a,b=3447,(3494 if j%5==0 else 3463)
        rline(1920+x*a,-1467+y*a,1920+x*b,-1467+y*b,low if j%5 else mint,3)
    for side in (-1,1):
        cx,cy=1920+side*1260,1637
        for n,r in enumerate((157,166,185,209)):
            helix(cx,cy,r,184,356,low if n%2 else ice,(2,5,3,2)[n])
        for a in range(182,359,4):
            t=np.deg2rad(a);x,y=math.cos(t),math.sin(t)
            rline(cx+x*175,cy+y*175,cx+x*181,cy+y*181,ice,3)
        helix(cx,cy,194,188,272 if side==1 else 329,warm if side==1 else mint,8)
        txt(cx,cy-97,'O2   /   SUIT' if side<0 else 'DELTA V',23,ice,'mono','mt')
        txt(cx,cy-48,'96' if side<0 else '0.0',82,chalk,'main','mt')
        txt(cx,cy+51,'PERCENT' if side<0 else 'M / S',22,ice,'mono','mt')
        rline(cx-176,cy+88,cx+176,cy+88,low,2)
    txt(1920,1720,'双 星 取 景',33,chalk,'cn','mt')
    txt(1920,1781,'D U A L    /    E X P O S U R E',24,mint,'mono','mt')
    for i in range(28):
        x=1629+i*21
        d.rounded_rectangle((x,1843,x+14,1854),2,fill=warm if i>=26 else ice)
    txt(1920,1889,'0.8   S',22,mint,'mono','mt')
    for side in (-1,1):
        x=1920+side*765;y=1765
        txt(x,y,'AIRLOCK    03' if side<0 else 'FRAME    01 / 09',29,chalk,'mono','mm')
        txt(x,y+49,'SEAL    /    NOMINAL' if side<0 else 'MANUAL    /    FOCUS',23,ice,'mono','mm')
    glass.resize((2048,1152),Image.Resampling.LANCZOS).save(S/'T_ORB_HUD.png')
def cells():
    d=Image.new('RGB',(1024,1024),'#988067')
    q=ImageDraw.Draw(d)
    for i in range(8):
        for j in range(4):
            x=i*128; y=j*256
            q.rounded_rectangle((x+3,y+4,x+124,y+252),11,fill=['#1d2744','#362e44','#1f3247','#353550'][(i*53+j*37)%4])
            for b in range(13):
                xx=x+10+b*9
                q.line((xx,y+8,xx,y+249),fill='#626680',width=1)
            for yy in (y+53,y+209):q.line((x+9,yy,x+119,yy),fill='#c39b64',width=2)
    d.save(S/'T_ORB_Cells.png')
if __name__=='__main__':visor();cells()
