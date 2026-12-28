"""SEV-02 painted stencils. Original vector marks, independent of the cockpit atlas."""
from graphics import S, F
from PIL import Image,ImageDraw,ImageFont
import random
def paint():
    atlas=Image.new('RGBA',(2048,2048),(0,0,0,0))
    # 1024x512 independent UV islands. A transparent gutter keeps mip edges clean.
    ink=(18,28,32,255)
    sand=(206,130,34,255)
    chalk=(202,204,191,255)
    for i in range(8):
        tile=Image.new('RGBA',(1024,512),(0,0,0,0))
        d=ImageDraw.Draw(tile)
        def typeface(s,box,c=ink,face='arialbd.ttf'):
            f=ImageFont.truetype(str(F/face),365)
            x,y,r,b=f.getbbox(s)
            shape=Image.new('L',(r-x,b-y))
            ImageDraw.Draw(shape).text((-x,-y),s,fill=255,font=f)
            tile.paste(c,box,shape.resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS))
        if i==0:typeface('02',(45,21,979,490))
        if i==1:
            typeface('U E G',(39,50,985,462))
        if i==2:
            typeface('SEV-02',(38,35,986,319),face='bahnschrift.ttf')
            d.rectangle((34,339,989,354),ink)
            typeface('JRB  /  ASCENT DIV. 09A',(46,381,978,468),face='consolab.ttf')
        if i==3:
            # Winged elevator insignia: three guide strands above a cradle.
            for s in (-1,1):
                for j in range(4):
                    x=156-j*24
                    r=486-j*82
                    z=151+j*61
                    d.polygon([(512+s*t,h) for t,h in [(x,z),(r,z),(r-53,z+43),(x,z+43)]],ink)
            d.ellipse((331,36,693,398),ink)
            d.ellipse((342,47,682,387),outline=(216,219,206,255),width=7)
            for s in (-1,1):
                d.line([(512+s*x,y) for x,y in [(35,154),(35,237),(56,271),(118,320)]],chalk,width=9,joint='curve')
                d.line([(512+s*x,y) for x,y in [(5,90),(5,258),(22,280),(85,335)]],chalk,width=8,joint='curve')
            d.arc((442,281,582,385),185,355,fill=chalk,width=8)
            d.line((434,341,590,341),chalk,width=8)
            typeface('UNITED EARTH GOVERNMENT',(256,424,768,465),face='consolab.ttf')
        if i==4:
            typeface('SEV',(46,121,301,219),face='bahnschrift.ttf')
            typeface('02',(342,38,974,475))
            d.line((44,261,308,261),ink,width=11)
        if i==5:
            typeface('0 2',(45,28,979,480),chalk)
        if i==6:
            typeface('STAND  CLEAR',(40,170,984,346),sand,face='consolab.ttf')
            for j in range(11):
                x=39+83*j
                d.polygon([(x,114),(x+46,50),(x+92,50),(x+46,114)],sand)
                d.polygon([(x,457),(x+46,393),(x+92,393),(x+46,457)],sand)
        if i==7:
            typeface('HOIST   //   02',(41,40,976,201),face='consolab.ttf')
            typeface('CRYO   PROPELLANT',(43,252,973,351),face='consolab.ttf')
            for j in range(7):
                x=41+129*j
                d.rectangle((x,391,x+114,449),sand if j<3 else ink)
        rng=random.Random(471+i)
        for _ in range(1511):
            x=rng.randint(0,1023);y=rng.randint(0,511)
            d.line([x,y,x+rng.gauss(0,2),y+rng.gauss(0,.67)],(0,0,0,0),width=rng.choice([1,1,2,3]))
        atlas.paste(tile,(i%2*1024,i//2*512))
    atlas.save(S/'T_LFT_SEV_Stencil.png')
if __name__=='__main__':paint()
