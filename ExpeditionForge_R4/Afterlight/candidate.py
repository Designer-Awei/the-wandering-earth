"""Snapshot only the verified game inputs. Protect ongoing user changes and keep bad versions out of the build."""
from integrate import *
import wave,array,hashlib
from stage import saves
from install import check_closed
from datetime import datetime,timezone
CAND='BatteryFilm02'
DEL=C/'Delivery/B4'
CODES='storyfilm story storycore storymix storyhud ps_afterlight ps_player ps_hud'.split()
VID='Content/Movies/'+VFILE
def qualify():
    checks=read(EB/'Checks/reelcheck-film.json')
    assert checks['status']=='ok' and checks['data']['wave']==54.
    src=read(DEL/'Delivery.json')
    assert digest(LE/VID)==src[VFILE]['hash']!=digest(C/'Review/Offline'/VFILE)
    assert digest(EB/'Afterlight/Delivery/B4'/AUDIO)==src[AUDIO]['hash']==read(DEL/'Mix.json')['program']
    wav=EB/'Checks/UEFilm.wav'
    assert digest(wav)==checks['data']['sha256']
    peak0=0;frames=0
    with wave.open(str(DEL/AUDIO))as a,wave.open(str(wav))as b:
        assert a.getparams()==b.getparams()and a.getnframes()==54*48000
        while x:=a.readframes(8192):
            y=b.readframes(8192)
            assert len(x)==len(y)
            peak0=max(peak0,max(abs(i-j)for i,j in zip(array.array('h',x),array.array('h',y))))
            frames+=len(x)//4
    assert peak0<=1 and frames==2592000
    assert b'MP_PS_Afterlight'in(LE/UE_PATHS[2]).read_bytes()
    return dict(sound=digest(wav),raw=digest(DEL/AUDIO),max_abs_int16=peak0,stereo_frames=frames,movie=digest(LE/VID),
        player=checks['data'],master=src['Afterlight_B4.mp4']['hash'])
def keys_for_files(extra=()):
    return {f'{LIVE.name}/{v}'for v in [*UE_PATHS,*GRAPHS,VID,*extra]}
def delta(a,b):return sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))
def script_src():return {f'{B.name}/UE/{k}.py'for k in CODES}
def data_src():return {f'{B.name}/Data/Logic/{act}.{k}.txt'for act in ACTORS for k in ('graph','source')}
def write(p,x):p.write_text(json.dumps(x,indent=1,ensure_ascii=False),encoding='utf8')
def copy_verified(x,y):
    assert y.resolve()==y and x.resolve()==x
    y.parent.mkdir(exist_ok=True,parents=True)
    shutil.copy2(x,y)
    assert digest(y)==digest(x)
def create(tag,negative=False):
    check_closed()
    before=saves()
    receipt=qualify()
    root=key(tag)
    assert not root.exists()
    old=original()
    assert signature(LIVE)==old['inputs']
    assert all(digest(B.parent/k)==v for k,v in old['scripts'].items())
    art=signature(LE)
    assert set(delta(old['inputs'],art))==keys_for_files(),delta(old['inputs'],art)
    if negative:art.pop(LIVE.name+'/'+VID)
    revision(tag,LIVE)
    info=read(root/'freeze.json')
    assert info['inputs']==old['inputs'] and info['scripts']==old['scripts']
    for k in delta(info['inputs'],art):copy_verified(LAB/k,root/k)
    info['inputs']=art
    for k in script_src(): 
        copy_verified(LAB/k,root/k); info['scripts'][k]=digest(root/k)
    info['sidecars']={}
    for k in data_src():
        copy_verified(LAB/k,root/k);info['sidecars'][k]=digest(root/k)
    info['afterlight']={'base':BASED_ON,'label':tag,'missing_movie_test':negative,
             'proof':receipt,'stamp':datetime.now(timezone.utc).isoformat()}
    assert set(delta(old['scripts'],info['scripts']))==script_src()
    assert signature(root/LIVE.name)==art and before==saves()
    assert all(digest(root/k)==v for k,v in info['scripts'].items())
    write(root/'freeze.json',info)
    print(tag,len(art),'inputs',len(info['scripts']),'scripts +',len(info['sidecars']),'sidecars verified.')
if __name__=='__main__':create(sys.argv[1]if len(sys.argv)>1 else CAND,'no-reel'in sys.argv)
