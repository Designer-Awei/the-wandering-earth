"""Station-printed enamel, edge chemistry, optical markings and PBR swatch lookup."""
from palette import *
pin(2);deps()
import numpy as np
from scipy.ndimage import gaussian_filter,zoom
import stand_bake as sb
from PIL import Image,ImageDraw,ImageFont
from random import Random
import math
sb.D=TMP
def lut():
    save(TMP/'Swatches.json',{k:dict(base=c,roughness=r,metallic=m,glow=g)for k,(c,r,m,g)in P.items()})
    sb.charts()
    for tag in ('BC','ORM','E'):(TMP/('T_ZT07_Mount_'+tag+'.png')).replace(OUT/('T_BG_Palette_'+tag+'.png'))
def erosion():
    # Height and wear come from separate fields. Directional abrasions break
    # up the wide rolled plates without drawing panel lines over moving seals.
    N=2048
    rng=np.random.default_rng(702194);rd=Random(71477)
    def noise(n,k=1):
        source=rng.standard_normal((n//k,n),dtype='f')
        return zoom(source,(N/source.shape[0],N/source.shape[1]),order=1,mode='grid-wrap',grid_mode=True)
    def sat(x):return np.clip(x,0.,1.)
    cloud=.58*noise(8)+.42*noise(23)+.29*noise(61)+.22*noise(103)
    scale=.35*noise(128)+.36*noise(256)+.4*noise(512)+.21*noise(1024)
    grain=rng.standard_normal((N,N),dtype='f')
    lamina=.68*noise(1024,256)+.42*noise(512,48)
    # Paired hairline grooves and polished edges. Each line has a different
    # lifetime and direction. Randomised repeats wrap perfectly in both axes.
    scars=Image.new('L',(N,N));d=ImageDraw.Draw(scars)
    for _ in range(3280):
        x=rd.uniform(0,N);y=rd.uniform(0,N);a=rd.choice([rd.gauss(0,.154),rd.random()*math.pi,rd.gauss(math.pi/2,.14)])
        l=max(1.,min(135.,rd.expovariate(1./19.)));y1=y+l*math.sin(a);x1=x+l*math.cos(a)
        width=1 if l<40. or rd.random()<.8 else 2
        t=rd.randrange(40,178)if l<50. else rd.randrange(30,112)
        for i in [-N,0,N]:
            for j in [-N,0,N]:
                if max(x,x1)+i<-2 or min(x,x1)+i>N+2 or max(y,y1)+j<-2 or min(y,y1)+j>N+2:continue
                d.line((x+i,y+j,x1+i,y1+j),t,width)
    scratch=gaussian_filter(np.asarray(scars,dtype='f')/255.,.372,mode='wrap')
    scale0=gaussian_filter(scale,.82,mode='wrap')
    chip=sat((.43*cloud+.77*scale0+.172*grain-.886)*2.33)
    bleach=sat(.804+.054*cloud+.058*scale+.031*grain+.017*lamina+.518*scratch+.161*chip)
    rough=sat(.544+.103*cloud+.092*scale+.032*grain+.059*lamina-.423*scratch-.288*chip)
    exposed=sat(.386+.237*cloud+.398*scale+.112*grain+1.08*scratch+.92*chip)
    fields=np.stack((bleach,rough,exposed),-1)
    h=.096*gaussian_filter(grain,.525,mode='wrap')+.034*lamina+.16*scale0-.438*chip-.579*scratch
    x=(np.roll(h,1,1)-np.roll(h,-1,1))*.646;y=(np.roll(h,1,0)-np.roll(h,-1,0))*.646
    normal=np.stack((x,y,np.ones_like(x)),-1)
    normal*=.5/np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1.e-5);normal+=.5
    for name,arr in [('Surface',fields),('Grain',normal)]:
        im=Image.fromarray(np.rint(sat(arr)*255).astype('uint8'))
        im.save(OUT/('T_BG_'+name+'.png'),compress_level=4)
        print(name,[float(a) for a in arr.mean(axis=(0,1))],flush=True)
def placards():
    labels={
        'bastion':('07','轨 道 防 卫','B A S T I O N   /   A 3','white'),
        'power':('03','储 能 组','ACCUMULATOR   07','ochre'),
        'lift':('06','吊装支点','UPPER  SADDLE','black'),
        'trunnion':('Y2','俯 仰 轴','ELEVATION    /   07','black'),
        'heat':('△','高 热 区','THERMAL   /   KEEP OFF','ochre'),
        'rail':('R7','移 动 区','TRAVEL  LIMIT','black'),
        'safety':('P','稳 压','CAGE PRESSURE','black'),
        'sleeve':('7','油 压','STATION   07','white'),
        'rotor':('Y','定 向','SLEW AXIS','black'),
        'bracket':('L','转 向','07  /   0237','white'),
        'warning':('!','退 后','CARRIAGE','ochre'),
        'cells':('E','电 容 匣','ENERGY   /   07','black'),
        'pilot':('','','B A S T I O N','screen'),
        'frame':('B4','停 靠 口','EVA CLAMP','white'),
        'gimbal':('P','轴 锁','CAGE','screen'),
        'aft':('07','防 卫 席','OPERATOR   /   EVA','black'),
        'aim':('AO','视 场','VECTOR','black'),
        'controller':('','','THERM','screen'),
        'readout':('','','07  ⋮  EVA','screen'),
        'induct':('','','FLUX','screen'),
        'danger':('!','高 热','DO  NOT  GRIP','ochre'),
        'port':('L','扶 手','CLAMP  /  7','black'),
        'channel':('','','PWR   /   HV','screen'),
        'bay':('0','检 修','SERVICE   BAY','white'),
        'yard':('19','总 装','B4   /   SERVICE','black'),
        'cassette':('E','储 能 匣','BUFFER   /   A3','white'),
        'cycle':('R','复 位','TRAVEL   /    7','ochre'),
        'steps':('07','操 炮 席','EVA   /   ACCESS','ochre'),
        'ring':('S','挂 点','TETHER','white'),
        'lock':('T','温 控','THERMAL','black'),
        'stripe':('','','','stripe'),
        'insulate':('V','隔 离','STAND CLEAR','ochre')}
    style={'white':('#d6d8d0','#1b262e','#b74621'),'black':('#232d34','#f5f3e4','#f4a94a'),
           'ochre':('#edae43','#2b2722','#2e2725'),'screen':('#0d191d','#c1e4db','#80cdce'),'stripe':('#dea23c','#292625','#a7733e')}
    tile=Image.new('RGB',(2048,2048));rd=Random(4791)
    def run(im,s,x,y,w,h,c,font='bahnschrift.ttf',align='center'):
        d=ImageDraw.Draw(im)
        ft='C:/Windows/Fonts/'+font
        f=ImageFont.truetype(ft,h)
        l,t,r,b=d.textbbox((0,0),s,font=f)
        if r-l>w:f=ImageFont.truetype(ft,max(7,int(h*w/(r-l))));l,t,r,b=d.textbbox((0,0),s,font=f)
        d.text((round(x-((l+r)/2 if align=='center'else l)),round(y-(t+b)/2)),s,font=f,fill=c)
    for j,k in enumerate(TAGS):
        n,h,en,kind=labels[k];bg,ink,accent=style[kind];im=Image.new('RGB',(512,256),bg);d=ImageDraw.Draw(im)
        if kind=='screen':
            d.rounded_rectangle((13,13,497,241),radius=12,outline='#4e7676',width=5)
            run(im,en,253,126,443,155,ink,'consolab.ttf')
            for h1 in (-1,1):
                d.rounded_rectangle((42,127+h1*85,468,132+h1*85),radius=1,fill=accent)
        elif kind=='stripe':
            for i in range(-2,9):
                x=i*106
                d.polygon([(x,-2),(x+63,-2),(x-42,258),(x-105,258)],fill=ink)
        else:
            d.rounded_rectangle((14,14,497,241),radius=9,outline=ink,width=4)
            d.rectangle((18,19,35,237),fill=accent)
            d.line((199,29,199,222),fill=ink,width=4)
            run(im,n,115,117,142,136,ink,'Dengb.ttf' if not n.isascii()else'bahnschrift.ttf')
            run(im,h,345,87,265,73,ink,'msyhbd.ttc')
            run(im,en,345,158,259,41,ink,'bahnschrift.ttf')
            for q in range(4):d.rectangle((53+q*29,195,70+q*29,206),fill=ink)
            for q in range(32):d.rectangle((221+q*8,197,221+q*8+rd.randint(1,6),216),fill=ink)
        # Screen-print voids near a label's edge expose the underlying laminate.
        if kind!='screen':
            for _ in range(rd.randrange(130,245)):
                x=rd.randint(17,495);y=rd.randint(18,237);rr=rd.expovariate(1./1.33)
                d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=bg)
        tile.paste(im,(j%4*512,j//4*256))
    tile.save(OUT/'T_BG_Marks.png')
if __name__=='__main__':
    lut();placards();erosion()
    save(LOG/'Paint.json',{p.name:dict(sha256=sha(p),size=list(Image.open(p).size))for p in sorted(OUT.glob('T_BG_*.png'))})
