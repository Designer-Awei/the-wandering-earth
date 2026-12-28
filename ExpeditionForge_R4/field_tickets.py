"""Printed shipping papers. Texture UVs on the fasteners are in Art/freight_locks.py."""
from field_patina import *
from PIL import ImageFilter
from functools import lru_cache
@lru_cache(None)
def font(k,size):
    return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc'if k=='zh' else 'consolab.ttf' if k=='type'else 'bahnschrift.ttf'),size)
def labels():
    canvas=Image.new('RGB',(2048,1024),(45,47,45))
    ink=(34,34,31);fade=(70,70,69);brown=(143,47,25);light=(226,217,184)
    def code(x,y,w,h):
        i=0
        while i<w-8:
            width=int(rng.choice([1,2,2,2,3,5,7]));d.rectangle((x+i,y,x+i+width-1,y+h-int(rng.integers(0,3))),fill=ink)
            i+=width+int(rng.choice([2,3,3,5]))
    def t(x,y,w,size,col=ink,k='din'):d.text((x,y),w,fill=col,font=font(k,size),anchor='lt')
    def bar(x,y,x2,y2,col=ink):d.rectangle((x,y,x2,y2),fill=col)
    for j,(lot,label,wt,route) in enumerate([('SF  601','换热器组件','0970','E 09'),('R3  022','冷却泵总成','1245','D 12'),('CA  156','循环滤芯','0520','C 04'),('TE  170','应急电源','1830','B 05')]):
        p=Image.new('RGB',(512,512),[(198,191,167),(176,169,144),(183,183,173),(195,184,159)][j]);d=ImageDraw.Draw(p)
        t(20,19,'行星发动机联合运输',23,k='zh');t(320,20,'UEG    /   07',21,k='type')
        bar(20,55,492,63);t(20,85,lot,70);t(354,91,route,43,brown)
        t(21,160,label,31,k='zh');t(328,164,wt+' KG',28,k='type')
        bar(20,212,492,214);bar(20,296,492,298);bar(268,213,270,297)
        t(20,225,'TRANSFER  -  LOAD',17,fade,'type');t(20,253,'H47 / 0541 - '+str(j+3),29)
        t(288,225,'INSPECTED',17,fade,'type');t(288,253,'D12.07',29)
        code(21,316,335,91)
        t(24,420,'E0704'+str(42058+j)+'  '+wt,25,k='type')
        t(21,471,'RETURN TO INTERCHANGE AFTER USE',18,fade,'type')
        stamp=Image.new('RGBA',(144,144));s=ImageDraw.Draw(stamp)
        s.ellipse((5,5,137,137),outline=brown,width=4)
        s.ellipse((13,13,129,129),outline=brown,width=1)
        s.text((72,65),'已验',brown,font('zh',40),anchor='mm')
        s.text((72,98),'SEALED',brown,font('type',18),anchor='mm')
        a=stamp.rotate(19-j*11,Image.Resampling.BICUBIC);p.paste(a,(360,319),a)
        canvas.paste(p,(512*j,0))
    for j,kind in enumerate(['禁止堆压','吊装点','封签','起吊前解锁']):
        p=Image.new('RGB',(512,256),[(193,122,34),(51,62,63),(201,190,163),(167,77,23)][j]);d=ImageDraw.Draw(p)
        fg=light if j in (1,3)else ink
        bar(14,15,498,20,fg)
        t(19,46,kind,68,fg,'zh')
        t(20,130,['NO TOP LOAD','LIFT POINT','SEAL No. 3547','RELEASE'][j],34,fg)
        bar(20,183,493,187,fg);t(19,207,'UEG  /  MATERIAL HANDLING   07-D',21,fg,'type')
        if j==1:
            for x in (310,410):
                bar(x,67,x+14,154,fg)
                d.polygon(((x-34,78),(x+7,37),(x+48,78)),fill=fg)
        if j==2:code(225,44,250,68)
        canvas.paste(p,(512*j,512))
        p=Image.new('RGB',(512,256),[(65,70,69),(53,59,59),(149,121,71),(85,88,88)][j]);d=ImageDraw.Draw(p)
        t(21,23,'07  D / '+['A','B','C','D'][j],107,light)
        bar(22,129,488,132,light)
        t(24,158,'FREIGHT   '+['0061','2173','0217','8216'][j],40,light,'type')
        t(23,212,'ZERO-G LOCK     REV B   09',19,light,'type')
        canvas.paste(p,(512*j,768))
    A=np.array(canvas).astype('f')
    d=noise(A.shape[:2],51,121);v=noise(A.shape[:2],48,18)
    A*=np.clip(.954+d*.024+v*.045+rng.normal(0,.043,d.shape),.62,1.17)[...,None]
    for i in range(2250):
        x,y=rng.integers((2048,1024))
        cv2.line(A,(int(x),int(y)),(int(x+rng.normal()*4),int(y+rng.normal()*4)),(117,103,85),int(rng.choice([1,1,1,1,2])))
    Image.fromarray(A.clip(0,255).astype('uint8')).save(F/'T_FD_Docket.png')
if __name__=='__main__':labels()
