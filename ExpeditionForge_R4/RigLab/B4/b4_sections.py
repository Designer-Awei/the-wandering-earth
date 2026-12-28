"""Orthographic CAD inspection, points projected directly from actual LOD0. Axes shown in UE local centimetres."""
from b4_numeric import *
def densify(v,t,spacing=.009,maxpts=12e6):
    # Split each triangle along the longest chord until the longest edge reaches the requested pitch.
    stack=[v[t]];done=[];area=0
    while stack:
        tri=stack.pop();ln=np.linalg.norm(tri[:,[1,2,0]]-tri,axis=2)
        j=ln.argmax(1);big=ln.max(1)>spacing
        if np.any(~big):
            done.append(tri[~big].mean(1));area+=len(done[-1]);assert area<maxpts,area
        if np.any(big):
            work=tri[big];seq=j[big];j=np.arange(len(seq))
            a=work[j,seq];b=work[j,(seq+1)%3];c=work[j,(seq+2)%3];d=(a+b)*.5
            stack.extend((np.stack((a,d,c),1),np.stack((d,b,c),1)))
    return np.concatenate([v,*done])
COLORS={'Gimbal':'#938e80','LiftBar':'#df754c','SeatTag':'#804f31','SuitTapeL':'#f5d75b','SuitTapeR':'#f5d75b','SuitInertiaReel':'#6c99c4','SuitLatchL':'#f7b6ff','SuitLatchR':'#f7b6ff','SuitConfirmed':'#4cd783','SuitFlightSuit':'#617b93','PressureCoat':'#617b93','Helmet07A':'#617b93'}
HARD='Gimbal SeatTag SuitInertiaReel SuitTapeL SuitTapeR SuitLatchL SuitLatchR SuitConfirmed LiftBar'.split()
def points(names,row=None,spacing=.006):
    for n in names:
        v,t=mesh(n,row,closed=row is None)[:2]
        yield n,COLORS.get(n,'#cfccb7'),densify(v.astype('f'),t,spacing)
def rgba(c):return np.array([int(c[i:i+2],16)for i in (1,3,5)],'u1')
def sections(arrays,plane,levels,coords,path,scale=6.,thick=1.7,cols=3):
    a,b,c={'yz':(1,2,0),'xz':(0,2,1),'xy':(0,1,2)}[plane]
    x0,y0,x1,y1=coords;w=int((x1-x0)*scale)+3;h=int((y1-y0)*scale)+3
    white=(182,197,213);bg=(8,13,21)
    out=Image.new('RGB',(cols*w,h*((len(levels)+cols-1)//cols)),bg)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for j,level in enumerate(levels):
        l=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(l)
        for z in range(10*int(x0/10),int(x1),10):
            i=round((z-x0)*scale)
            d.line((i,0,i,h),fill=(58,74,90)if z==0 else(28,36,42))
            if z%20==0:d.text((i+2,h-19),str(z),font=font,fill=white)
        for z in range(10*int(y0/10),int(y1),10):
            i=round((y1-z)*scale)
            d.line((0,i,w,i),fill=(58,74,90)if z==0 else(28,36,42))
            if z%20==0:d.text((2,i+1),str(z),font=font,fill=white)
        buf=np.array(l)
        for name,col,pts in arrays:
            mask=abs(pts[:,c]*(100*SWAP[c])-level)<thick
            p=pts[mask]*(100*SWAP)
            x=np.rint((p[:,a]-x0)*scale).astype(int);y=np.rint((y1-p[:,b])*scale).astype(int)
            valid=(x>=0)&(x<w-2)&(y>=0)&(y<h-2)
            x=x[valid];y=y[valid];color=rgba(col)
            buf[y,x]=color;buf[y+1,x]=color;buf[y,x+1]=color;buf[y+1,x+1]=color
        l=Image.fromarray(buf);d=ImageDraw.Draw(l)
        d.text((3,3),'XYZ'[c]+' = '+str(level),font=font,fill=(240,250,255))
        d.rectangle((0,0,w-1,h-1),outline=(97,100,111))
        out.paste(l,((j%cols)*w,(j//cols)*h))
    assert path.resolve().is_relative_to(IMG)
    out.save(path)
if __name__=='__main__':
    r=read(GEO/'base30.json')[340]
    v=list(points(HARD,r,.007))
    sections(v,'yz',[0,13,20,25,29,34],[-38,-14,65,120],IMG/'Stationary_YZ.png',4,1.1)
    sections(v,'xy',[15,22,26,31,36,44,54,64,70],[-46,-33,46,54],IMG/'Stationary_XY.png',5,1.3)

