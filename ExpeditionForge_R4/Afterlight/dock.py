"""Station 07, orbital dry dock. Bolted race rings, windows, arc shielding and signal lanterns."""
from cast import *
from PIL import Image, ImageFont, ImageDraw
def garnish(pal):
    k=Kit(pal)
    rng=np.random.default_rng(472611);ran=rng.random
    def collar(radius,y,width,depth,metal):
        k.cyl((0,y,0),radius,depth,metal,rx(pi*.5),seg=256,inner=1.-width/radius)
    for y,r,w,h,m in [
        (-62.94,70.7,.34,.76,'Bone'),(-62.55,63.51,.21,1.,'ColdSteel'),(-62.8,29.,.45,1.22,'Steel'),
        (-62.81,33.,.23,1.15,'Steel'),(-65.1,56.5,.25,.71,'Brass'),(-65.2,57.,.11,.32,'ColdSteel'),
        (-3.02,61.5,.17,.67,'Bone'),(-3.05,62.3,.47,.62,'ColdSteel'),(-3.04,71.9,.31,.86,'Steel'),
        (-.8,76.,.51,1.23,'ColdSteel'),(-63.1,15.6,.63,5.13,'ColdSteel'),(-65.96,15.6,.12,.34,'Steel')]:
        collar(r,y,w,h,m)
    for j in range(24):
        M=ry((j+.5)*tau/24)
        def box(x,y,z,w,h,d,color):k.box(M@v(x,y,z),(w,h,d),color,M)
        for z in (32.3,55.3,66.5,70.3):
            y=-63.26 if z<66. else -3.07
            x0=0.
            box(x0,y,z,z*.157,.7,1.62,'Steel')
            box(x0,y-.36,z,z*.144,.1,.74,'Black')
            for i in range(-4,5):
                shade='Amber' if (j+int(z))%4==0 else 'Silk'
                if ran()>.28:box(x0+i*z*.0151,y-.44,z,z*.009,.08,.35,shade)
        for i in range(5):
            x=(i-2)*1.51
            d=.67+.41*ran()
            box(x,-63.14,59.,1.32,d,3.26,'Bone' if ran()<.38 else 'ColdSteel')
            box(x,-63.32-d*.5,59.9,.88,.17,.12,'Black')
            box(x,-63.31-d*.5,58.,1.2,.16,.08,'Brass')
        for i in (-1,1):
            a=M@v(i*.84,-65.3,55.9)
            c=M@v(i*5.3,-63.3,61.3)
            k.beam(a,c,.25,'Steel')
            box(i*6.5,-63.84,65.8,.59,2.4,.43,'ColdSteel')
            box(i*6.5,-65.1,65.8,.32,.4,.25,'Sodium' if j%6==0 else 'Silk')
        if j%3==0:
            box(0.,-.48,76.63,.55,.56,3.89,'Black')
            box(0.,-.48,78.7,.55,.67,.45,'Warning')
            box(0.,-63.88,70.71,1.85,.15,.63,'WhiteLamp')
            box(0.,-4.42,69.11,1.93,.18,.34,'WhiteLamp')
        box(0,-67.2,14.77,1.77,3.11,.92,'ColdSteel')
        box(0,-68.98,14.76,1.14,.74,.46,'Amber' if j%4==0 else 'Silk')
        for i in range(4):
            r=39.4+3.5*i
            box(0.,-63.48,r,.14,.37,3.12,'Steel')
            box(.27,-63.48,r,.16,.37,3.13,'Brass' if i==0 else 'ColdSteel')
    return k.get()
def titles():
    # The transparency of each line is a separate channel at 4x delivery size.
    file=CACHE/'Title_v4.png'
    if file.exists():return file
    w,h=4096,916
    title=Image.new('L',(w,h));subtitle=Image.new('L',(w,h));foil=Image.new('L',(w,h))
    def tracked(dst,string,font,size,tracking,y,weight=0,center=w/2):
        f=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
        if weight:f.set_variation_by_axes([weight])
        draw=ImageDraw.Draw(dst)
        length=sum(f.getlength(a)for a in string)+(len(string)-1)*tracking
        start=center-length*.5
        for a in string:
            i,j,k,l=f.getbbox(a)
            draw.text((round(start),int(y-(j+l)/2)),a,font=f,fill=255)
            start+=f.getlength(a)+tracking
    tracked(title,'流浪地球','NotoSerifSC-VF.ttf',418,91,320,665,1403.)
    tracked(title,'远征','NotoSerifSC-VF.ttf',418,91,320,665,3268.)
    tracked(subtitle,'P O L A R   S H I F T      /      E X P E D I T I O N','bahnschrift.ttf',102,15,739)
    d=ImageDraw.Draw(foil)
    d.polygon([(2568,266),(2588,321),(2568,376),(2548,321)],fill=246)
    d.line((2568,197,2568,438),fill=181,width=3)
    d.line((508,739,583,739),fill=215,width=4)
    d.line((3513,739,3588,739),fill=215,width=4)
    Image.merge('RGB',(title,subtitle,foil)).save(file)
    return file
