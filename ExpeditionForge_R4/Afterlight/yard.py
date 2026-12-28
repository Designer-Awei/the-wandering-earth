"""The foot of the tower. Pressure reservoirs, valve houses, tyre chains and line markings."""
from lens import *
from PIL import Image, ImageDraw,ImageFont
def serial():
    path=CACHE/'PS047.png'
    if not path.exists():
        im=Image.new('RGB',(1536,640),'#d5d8d2')
        draw=ImageDraw.Draw(im)
        draw.rectangle((32,28,1504,612),outline='#202327',width=17)
        draw.rectangle((45,44,246,594),fill='#b84a22')
        for i in range(4):
            draw.polygon([(43,140+i*133),(245,59+i*133),(245,111+i*133),(43,197+i*133)],fill='#292d33')
        face='C:/Windows/Fonts/bahnschrift.ttf'
        draw.text((855,335),'E  047',font=ImageFont.truetype(face,467),fill='#101516',anchor='mm',stroke_width=17,stroke_fill='#101516')
        for x,y in [(87,65),(88,565),(1452,65),(1452,565)]:
            draw.ellipse((x-17,y-17,x+17,y+17),fill='#414144',outline='#888689',width=6)
        im.save(path)
    return path
def districts(pal,site):
    kit=Kit(pal);rng=np.random.default_rng(830201)
    R=rng.uniform;pick=rng.choice
    kit.box((1853.,0.,-23.),(4620.,4870.,45.6),'Snow')
    for quadrant in (-1.,1.):
        for i in range(37):
            x=423.+i*38.
            for j in range(23):
                y=(47+j*46+R(-8,8))*quadrant
                if R()<.22:continue
                ang=0. if abs(y)<160. else .05*round(R(-2,2))
                m=rz(ang)
                centre=v(x+R(-6,6),y,0.)
                def cell(x,y,z,w,d,h,mat):kit.box(m@v(x,y,z)+centre,(w,d,h),mat,m)
                height=R(12.,42.)*(.76+.57*abs(y)/1000.)
                w=R(13.,31.);d=R(19.,38.)
                color=pick(['Steel','Black','ColdSteel','Steel','Ice'])
                if R()<.17:
                    kit.cyl(centre+v(0,0,height*.5),w*.56,height+4.,color,seg=12)
                    kit.cyl(centre+v(0,0,height+2.53),w*.581,1.3,'Snow',seg=12)
                    for z in (.18,.66,.93):
                        kit.cyl(centre+v(0,0,height*z),w*.571,2.,'Orange' if z==.93 else 'ColdSteel',seg=12,inner=.89)
                    continue
                cell(0,0,height*.5,w,d,height+1.,color)
                cell(0,0,height,w+1.,d+1.,1.,'Snow')
                cell(0,0,height+1.79,w*.73,d*.31,3.,'Steel')
                if R()<.56:cell(0,0,height+3.4,w*.74,d*.32,.41,'Snow')
                for q in (-.37,0.,.37):
                    cell(-w*.51,q*d,height*.48,.88,.8,height,'Black')
                if R()<.58:
                    cell(-w*.53,0,height*.78,1.,d*.78,1.2,'Amber' if R()<.39 else 'Silk')
                if R()<.125:
                    hh=R(24.,98.)
                    cell(3.,3.,height+hh*.5,3.5,3.5,hh,'Steel')
                    for z in (.57,.8,.96):
                        cell(3.,3.,height+hh*z,3.66,3.66,hh*.062,'Orange')
                    cell(3.,3.,height+hh+1.,1.14,1.14,3.,'Warning')
            for lat in (26.,358.,611.,924.):
                y=quadrant*lat
                kit.box((x,y,12.),(4.,6.,27.),'Steel')
                kit.box((x,y,25.),(7.6,10.,5.),'ColdSteel')
                for s in (-1.,1.):
                    kit.tube((x-19.1,y+s*2.46,30.),(x+19.1,y+s*2.46,30.),2.47,'Steel',10)
                    kit.box((x,y+s*4.83,25.5),(2.,.72,1.),'Sodium')
    # The perimeter snow apron is cut by the mouths of the radial service drives.
    for j in range(93):
        a=pi*2*(j+.5)/93.;m=rz(a);rad=R(1423.,1730.)
        base=site+m@v(rad,0.,12.)
        h=R(51.,134.)
        kit.box(base+v(0,0,.5*h-14.),(244.,117.,h),'Steel',m)
        for q in range(6):
            x=R(-90.,65.);y=R(-45.,45.);w=R(20.,57.);d=R(11.,36.);z=R(9.,89.)
            kit.box(base+m@v(x,y,h+.5*z-16.),(w,d,z),'ColdSteel',m)
            kit.box(base+m@v(x,y,h+z-16.),(w+2.,d+2.,2.7),'Snow',m)
        if j%4==0:kit.box(base+m@v(108.,-46.,h+25.),(1.51,1.51,93.),'Steel',m)
    return kit.get()
def wiring(pal):
    k=Kit(pal);rng=np.random.default_rng(582)
    for y in (-1,1):
        for j in [-.13,.0,.13]:
            k.tube((6.,y*3.07,3.39+j),(10.65,y*2.97,3.39+j),.04,'Steel')
        for j in range(18):
            x=.433*j-1.3
            k.box((x,3.19*y,3.614),(.29,.05,.14),'ColdSteel')
            k.box((x,3.22*y,3.614),(.267,.03,.038),'Orange')
        for x in [-9.88,-7.2,-2.51,.1,2.71]:
            for j in range(6):
                k.box((x,3.27*y,3.12+j*.24),(.56,.142,.067),'Steel')
        # Stowage, cargo lashing, safety cable and flexible aerials.
        for x in [-7.45,-3.,-2.01,2.3]:
            k.box((x,2.56*y,5.3),(.195,.115,2.88),'Black')
            k.box((x,0.,6.78),(.16,5.31,.117),'Black')
            k.box((x,2.63*y,4.86),(.24,.155,.5),'Brass')
            k.box((x,2.72*y,4.86),(.164,.063,.26),'Steel')
        for i in range(2):
            a=v(7.31-i*.27,2.4*y,6.334)
            k.tube(a,a+v(-.14,.13*y,.67+i*.15),.042,'Black',6)
            k.tube(a+v(-.14,.13*y,.67+i*.15),a+v(-.51,.23*y,1.44+i*.29),.016,'ColdSteel',6)
        for i in range(5):
            x=9.83-.22*i
            k.box((x,3.028*y,5.6),(.11,.201,.12),'Steel')
        for x in [10.23,5.87,2.42,-1.2,-4.87,-7.95,-10.45]:
            k.box((x,y*3.21,2.83),(.207,.09,.082),'Amber')
    return k.get()
