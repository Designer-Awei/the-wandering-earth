"""Polish and route short local D01 takes without modifying SoundLab."""
from carrier import *
from booth import clean
from link_session import BASE
def mic(x,k):
    a=clean(k,x,'OPS')
    a=eq(band(a,146,7900),(322,1.),(768,-1.26),(1680,.82),(3420,-1.43))
    u=sat(level(band(a,278,4210,order=3),-5.6),1.62)
    y=.59*unit(a,'short')+.33*unit(u,'short')+.08*unit(x,'short')
    b=Bus((len(y)+N(.113))/SR)
    b.add(y,0,-4.)
    b.add(room(y,'shell',41,.6),.0012,-21.2)
    b.add(room(y,'cab',99,.48),.0032,-29.5)
    b.add(hit(2026,0,.046,1.19,462,5620),.002,-27.9)
    b.add(hit(2026,3,.057,1.25,550,5710),b.d-.08,-31.8)
    return b.shape(.001,.041,89,9390)

def load_take(k,src,start,end,lead,ratio=1.,tail=.052):
    md=load_json(RAW/(src+'.json'));p=RAW/(src+'.wav')
    assert md['source_sha256']==BASE and md['sha256']==hexsum(p)
    x,s=sf.read(str(p))
    if s==48000 and md.get('model_rate')==24000:
        x=x[::2];s=24000
        assert len(x)==md['decoder_frames'] and md['decoder_float_sha256']==hashlib.sha256(x.astype('<f4').tobytes()).hexdigest()
    assert s==24000 and x.ndim==1
    x=x[round(s*start):round(s*end)]
    x=rateconvert(x,s*ratio)
    x=fade(x,.004,.013)
    return np.pad(x,(N(lead),N(tail)))
def print_line(key,take_id,lo,hi,lead,text,note,at,ratio=1.):
    sp=load_take(key,take_id,lo,hi,lead,ratio)
    y=mic(sp,key)
    return emit(key,y,'基站调度  '+text,'radio',.484,at,-14.07,-2.79,priority=3,
       note=note,voice_scale=1.,anchor='radio_open',offset=0.,speaker='基站调度',role='OPS',
       text=text,take=take_id,voice='VD/D01.wav',spoken_range=[lo,hi],rate=ratio)

if __name__=='__main__':
    print_line('RadioPost','CallA',.386,2.193,.015,'四十七号，快上炮位！',
       '已接管或火线已清则过期。与 Heavy、HeavyOpen、ClearRescue 互斥。',
       '战斗中第一次可接管炮位且没有更优先的指令时一次。')
    print_line('RadioReady','ArmedA',.104,1.656,.018,'重炮就绪，只有三发！',
       '仅限实际剩三发。已离开炮位、发射或已有护盾警示时跳过。',
       '首次接管后 +0.46 秒且通道空闲。')
    print_line('RadioCount','CountA',.162,1.238,.014,'只剩最后一发了！',
       '可选。下一发开始蓄能、离开炮位、目标已失能或救援指令触发则立即作废。',
       '第二发后 +1.08 秒，仍在炮位且确实只剩一发。')

