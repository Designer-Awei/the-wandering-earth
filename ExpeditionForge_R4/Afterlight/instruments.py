"""Construct the diegetic visor shapes, caption strip and two distinct IFF silhouettes."""
from cabin import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import math
OUT=QB/'Art/Flight'
W=2048
def font(n,bold=590,face='NotoSansSC-VF.ttf'):
    x=ImageFont.truetype('C:/Windows/Fonts/'+face,n)
    if bold:x.set_variation_by_axes([bold])
    return x
def smooth(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def tint(a):
    x=Image.new('RGBA',(a.shape[1],a.shape[0]),(255,255,255,0))
    x.putalpha(Image.fromarray(np.clip(a*255.+.5,0,255).astype('uint8')))
    return x
def coords(w,h):
    y,x=np.mgrid[0:h,0:w]
    return (x+.5)*2./w-1.,(y+.5)*2./h-1.
def edges():
    x,y=coords(1216,684)
    q=np.power(np.abs(x)**4.4+np.abs(y)**4.4,1/4.4)
    r=np.sqrt(.68*x*x+.48*y*y)
    a=smooth((q-.547)*1.95)**2*.652+smooth((r-.519)*1.5)*.365
    a+=.2*np.exp(-(1.-abs(x))*18.)+.19*np.exp(-(1.-abs(y))*17.)
    return tint(a)
def arc():
    x,y=coords(768,768)
    r=np.hypot(x,y)
    phi=np.abs(np.arctan2(x,-y))*180./np.pi
    swept=(1.-smooth((phi-1.67)/28.7))
    crown=np.exp(-((r-.701)/(.028*swept+.0004))**4)*swept
    rim=np.exp(-((r-.737)/.0067)**2)*(1.-smooth((phi-19.7)/14.34))
    mist=np.exp(-((r-.734)/.124)**2)*swept*.38
    slice0=np.clip((.683-r)*42.,0.,1.)*smooth((r-.605-phi*.015)*100.)*smooth((4.-phi)*6.)
    return tint(np.maximum(crown,rim*.799)+mist+slice0)
def tag(ally,focus=False):
    ratio=5
    fg='#62f4f7' if ally else '#ff6242'
    bg='#03151e' if ally else '#25070a'
    label=Image.new('RGBA',(96*ratio,96*ratio),(0,0,0,0))
    pen=ImageDraw.Draw(label)
    def poly(points,c,w):
        pen.line([(x*ratio,y*ratio)for x,y in points],c,width=round(w*ratio),joint='curve')
    for side in (-1.,1.):
        def X(f):return 48+side*f
        if focus:
            pts=[(X(29),29),(X(36),34),(X(36),62),(X(29),67)]
            poly(pts,'#050e18',4.7)
            poly(pts,'#fff3bf',2.38)
            poly([(X(29),48),(X(35),48)],fg,2.4)
            continue
        if ally:
            pts=[(X(17),33),(X(29),33),(X(33),37),(X(33),59),(X(29),63),(X(18),63)]
            poly(pts,bg,6.5);poly(pts,fg,3.8)
        else:
            pts=[(X(14),31),(X(29),31),(X(34),36),(X(34),52),(X(23),63)]
            poly(pts,bg,6.689);poly(pts,fg,3.9)
            poly([(X(33),41),(X(33),46)],'#fff6d2',2.013)
    if not focus:
        glow=label.filter(ImageFilter.GaussianBlur(18))
        label=Image.alpha_composite(glow,label)
    return label
def ribbon(prefix,title,accent='#8ae3f2'):
    w=round(1536);h=154
    f=font(54,530)
    small=font(41,680)
    x0=35
    x1=x0+round(small.getlength(prefix))+38
    width=x1+round(f.getlength(title))+45
    a=Image.new('RGBA',(width,h),(0,0,0,0))
    pad=ImageDraw.Draw(a)
    # Match the existing comms caption fade. No edge accent or extra
    # backplate on top of the instrument readout.
    for k in range(width):
        opacity=round(210*min(1.,k/29.,(width-1-k)/29.))
        pad.line((k,20,k,h-20),fill=(1,7,14,opacity))
    pad.text((x0,h*.5-3),prefix,font=small,anchor='lm',fill=accent)
    pad.line((x1-19,51,x1-19,h-51),fill=(182,218,227,141),width=2)
    pad.text((x1,h*.5-4),title,font=f,anchor='lm',fill=(248,252,255,255))
    if width>w:a=a.resize((w,round(h*w/width)),Image.Resampling.LANCZOS)
    return a
def main():
    page=Image.new('RGBA',(W,W),(255,255,255,0))
    data={}
    boxes=[]
    def add(name,x,y,obj,w=None,h=None):
        a,b=obj.size
        if w is None:w=round(a*.439)
        if h is None:h=round(w*b/a)
        assert x+a+4<W and y+b+4<W,(name,x+a,y+b)
        assert all(x+a+4<i or i+k+4<x or y+b+4<j or j+l+4<y for i,j,k,l in boxes),name
        boxes.append((x,y,a,b))
        data[name]={'uv':[x/W,y/W,a/W,b/W],'wh':[w,h]}
        page.paste(obj,(x,y))
    add('ImpactHalo',10,10,edges(),1600,900)
    add('Angle',1257,7,arc(),264,264)
    add('Red',10,712,tag(False),58,58)
    add('Blue',530,712,tag(True),54,54)
    add('Focus',1050,807,tag(False,True),66,66)
    cues=read(QB/'SoundLab/Cockpit/Safety.json')['subtitles']
    for i,(_,_,text)in enumerate(cues):add('Road'+str(i),13,1297+160*i,ribbon('交通委',text))
    add('Lift',13,1781,ribbon('基站', 'B4 通道已开放，请到 07A 座就位。','#fbb669'))
    doc=OUT/'Response.json'
    doc.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    page.save(OUT/'T_PS_Response.png',optimize=True)
    print([k for k in data])
if __name__=='__main__':main()
