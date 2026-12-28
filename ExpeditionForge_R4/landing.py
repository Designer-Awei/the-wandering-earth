"""Build the local mission caption sheet with the project's visor typography."""
from visor import *
import math,json
def caption(k,speaker,words):
    pt=23.;c=18.
    width=lambda s,size:round(font(size,'cn').getlength(s)/S)
    margin=24;left=margin+width(speaker,c);tail=left+26
    w=tail+width(words,pt)+margin-9
    a=Card('VO'+k,w,48)
    nw=22*S;fall=[round(202*(1.-math.cos(math.pi*x/nw))*.5)for x in range(nw)]
    strip=Image.new('RGBA',(w*S,1))
    strip.putdata([(3,10,17,alpha)for alpha in fall+[202]*(w*S-nw*2)+fall[::-1]])
    a.im.paste(strip.resize(a.im.size))
    a.txt(margin,23.,speaker,c,'cn','#98E5DC')
    a.box(left+12.,15.,1.,18.,(162,196,202,212))
    a.txt(tail,22.6,words,pt,'cn','#FFFDF9')
def locator(k,s,pt=19,tone='#C4FAFF'):
    w=math.ceil(font(pt,'cn').getlength(s)/S)+18
    card=Card(k,w,pt+14)
    card.draw.text((w*S/2,(pt+13)*S/2),s,font=font(pt,'cn'),anchor='mm',fill=tone,stroke_width=2*S,stroke_fill=(2,9,15,242))
def action(k,s,key=None,c='#BBF4F3'):
    w=math.ceil(font(19,'cn').getlength(s)/S)+28+(42 if key else 0)
    card=Card(k,w,39)
    card.draw.rounded_rectangle((0,0,w*S-1,39*S-1),radius=5*S,fill=(5,13,19,216))
    if key:
        card.key(10,19.5,33,key)
    card.txt(w/2+(21 if key else 0),18.9,s,19.,'cn',c,'mm')
def atlas():
    caption('FrontReady','基站调度','前面来了一队，快找掩体！')
    caption('HaulIn','基站调度','最后一班电梯断电了，把应急电源送到零七号泊位！')
    caption('HaulDone','基站调度','供电恢复！基站遇袭，快进货道！')
    locator('PowerLine','电源就位！',24,'#F3F7FA')
    locator('Rack','电源箱锁扣')
    locator('Lifting','应急电源')
    locator('Approach','基站货道')
    locator('PowerBay','07 卸货位')
    action('Parked','下车交付电源','E')
    action('Release','按住解锁货架','E')
    action('Grip','正在解锁','E')
    action('ResetGrip','松开后重新按住','E')
    action('Reverse','倒回泊位','S')
    action('AlignL','向左修正',None,'#FFCF89')
    action('AlignR','向右修正',None,'#FFCF89')
    action('Straighten','回正车身',None,'#FFCF89')
    action('Advance','向前对准吊机','W')
    action('UnlockGate','进入基站货道','E')
    p=B/'Art/Flight'
    p.mkdir(exist_ok=True,parents=True)
    index={}
    tw=2048;th=1<<(sum(i.height+8 for i in parts.values())+7).bit_length()
    atlas=Image.new('RGBA',(tw,th))
    y=4
    for k,im in parts.items():
        w,h=im.size
        assert w+8<=tw
        index[k]=dict(wh=[w/S,h/S],uv=[4./tw,y/th,w/tw,h/th])
        atlas.paste(im,(4,y));y+=h+8
    (p/'Landing.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),'utf8')
    atlas.save(p/'T_PS_Landing.png')
    print(index)
if __name__=='__main__':atlas()
