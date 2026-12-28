"""Vector typography and registration marks for a working instrument panel. No stock graphics."""
from graphics import *
def plates():
    # Two separate atlases. UV cells are identical across screen sizes and DPI.
    ink='#c7dbda'
    sky='#9abdbc'
    amber='#ffba57'
    deep='#111e23'
    grey='#648080'
    p=Image.new('RGB',(2048,1024),'#040c13')
    d=ImageDraw.Draw(p)
    L=lambda x,y,t,size,c=ink,f='main',an='lt':label(d,(x,y),t,size,c,f,an)
    d.rectangle((6,6,2041,1017),outline='#45646e',width=5)
    d.rectangle((16,16,2030,146),'#19313c')
    L(66,43,'C4',78,ink,'bold')
    d.line((234,34,234,128),grey,5)
    L(281,46,'制动配平',75,ink,'cn')
    L(642,65,'SPIN  TRIM',53,sky)
    L(1954,65,'S  /  07',53,sky,'mono','rt')
    L(77,218,'累计',67,ink,'cn')
    L(1109,218,'预计',67,amber,'cn')
    L(280,229,'NOW',48,sky)
    L(1320,229,'AFTER RELEASE',48,amber)
    d.line((1024,204,1024,614),'#27434c',4)
    d.line((140,669,1907,669),grey,4)
    d.line((140,894,1907,894),grey,4)
    for k in range(25):
        x=int(140+1767*k/24)
        d.line((x,668,x,649 if k%4 else 623),grey,4)
        d.line((x,894,x,908 if k%4 else 921),grey,4)
        if k%4==0:L(x,933,str(5*k),49,'#8ad5cc' if k==20 else sky,'mono','mt')
    x1=int(140+1767*19/24)
    x2=int(140+1767*21/24)
    d.rectangle((x1,678,x2,885),fill='#25423c',outline='#639d80',width=6)
    for k in range(25):
        x=int(140+1767*k/24)
        d.line((x,685,x,881),'#2a4249' if k!=20 else '#73ad98',3)
    p.save(S/'T_COR_Trim_Panel.png')
    digits=Image.new('RGB',(1280,256),'black')
    d=ImageDraw.Draw(digits)
    for k in range(10):
        L(64+128*k,127,str(k),208,'white','mono','mm')
    digits.save(S/'T_COR_Numeric_Panel.png')
    info=Image.new('RGB',(2048,1024),'black')
    d=ImageDraw.Draw(info)
    L(124,43,'地表观测',53,'#e2e0d0','cn')
    L(391,49,'WEST   /   031',44,'#d2c8af','mono')
    L(1975,45,'时间压缩',52,'#fde8bc','cn','rt')
    L(73,934,'LIVE     /     07',45,'#dddbcc','mono')
    L(1972,926,'HORIZON    TRK',47,'#bfc8c3','mono','rt')
    for x in (70,1978):
        for y in (142,876):
            d.line((x,y,x+(39 if x==70 else -39),y),ink,4)
            d.line((x,y,x,y+(39 if y==142 else -39)),ink,4)
    d.line((1270,540,1270,570),ink,3)
    d.line((1255,555,1286,555),ink,3)
    info.save(S/'T_COR_Telemetry_Panel.png')
    legend=Image.new('RGB',(2048,1024),'#303535')
    signs=[('确认','ARM'),('卸载','PURGE'),('监测','MON'),('通道','CH'),('复位','RESET'),('联锁','LCK'),('停止','STOP'),('备用','AUX'),
           ('释放','FREE'),('制动','BRAKE'),('照明','LUX'),('增益','GAIN'),('校准','ZERO'),('行程','LOAD'),('手动','MAN'),('回传','FEED')]
    d=ImageDraw.Draw(legend)
    for j,(cn,en) in enumerate(signs):
        x=(j%4)*512;y=(j//4)*256
        col='#b9bbae';bg='#273434'
        if j in (0,6,9):bg='#8a3426';col='#d6ccab'
        if j in (7,8,11,13):bg='#a37239';col='#1e2124'
        d.rectangle((x,y,x+511,y+255),bg)
        d.rectangle((x+11,y+11,x+501,y+245),outline=col,width=4)
        L(x+256,y+38,cn,104,col,'cn','mt')
        L(x+256,y+161,en,54,col,'bold','mt')
    legend.save(S/'T_COR_Labels.png')
if __name__=='__main__':plates()
