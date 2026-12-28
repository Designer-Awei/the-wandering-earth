"""Freeze the 60 fps media revision after the UE sound import & round-trip. Never recook from live."""
from candidate import *
import importlib.util
spec=importlib.util.spec_from_file_location('studio_publish',C/'publish.py')
publish=importlib.util.module_from_spec(spec)
spec.loader.exec_module(publish)
TAG='BatteryVector01'
PARENT='BatteryFilm02'
OUT=C/'Delivery/Blue'
ASSET={LIVE.name+'/'+p for p in [VID,UE_PATHS[3]]}
SCRIPT={B.name+'/UE/ps_afterlight.py'}
def stage_media(soundonly=False):
    check_closed()
    for filename in (AUDIO,'Mix.json') if soundonly else (AUDIO,'Mix.json',VFILE):
        dst=LE/VID if filename==VFILE else EB/'Afterlight/Delivery/Blue'/filename
        src=OUT/filename
        if not dst.exists()or digest(dst)!=digest(src):copy_verified(src,dst)
    if soundonly:execute('resound:final','reelcheck:film')
def attest():
    src=read(OUT/'Delivery.json')
    checks=read(EB/'Checks/reelcheck-film.json')
    assert checks['status']=='ok' and checks['data']['wave']==54.
    assert digest(LE/VID)==src[VFILE]['hash']==digest(OUT/VFILE)
    assert digest(EB/'Afterlight/Delivery/Blue'/AUDIO)==src[AUDIO]['hash']==read(OUT/'Mix.json')['program']
    for name in (VFILE,'Afterlight_Blue.mp4','Afterlight_60.mp4'):
        d=src[name];assert d['picture']['frames_read']==3240 and not d['clock']['gaps'] and d['hash']==digest(OUT/name)
    wav=EB/'Checks/UEFilm.wav'
    assert digest(wav)==checks['data']['sha256']
    peak0=frames=0
    with wave.open(str(OUT/AUDIO))as a,wave.open(str(wav))as b:
        assert a.getparams()==b.getparams()and a.getnframes()==54*48000
        while x:=a.readframes(8192):
            y=b.readframes(8192);assert len(x)==len(y)
            peak0=max(peak0,max(abs(i-j)for i,j in zip(array.array('h',x),array.array('h',y))))
            frames+=len(x)//4
    assert peak0<=1 and frames==2592000
    return dict(sound=digest(wav),raw=digest(OUT/AUDIO),max_abs_int16=peak0,stereo_frames=frames,movie=digest(LE/VID),
        player=checks['data'],master=src['Afterlight_Blue.mp4']['hash'],fps=60)
def make():
    stage_media()
    proof=attest()
    before=saves()
    old=read(key(PARENT)/'freeze.json')
    art=signature(LE)
    assert set(delta(old['inputs'],art))==ASSET,delta(old['inputs'],art)
    root=key(TAG)
    assert signature(LIVE)==old['inputs']
    assert all(digest(B.parent/k)==v for k,v in old['scripts'].items())
    if not root.exists():revision(TAG,LIVE)
    else:assert 'resume' in sys.argv and 'afterlight' not in read(root/'freeze.json')
    info=read(root/'freeze.json')
    assert info['inputs']==old['inputs'] and info['scripts']==old['scripts']
    for k in ASSET|SCRIPT:copy_verified(LAB/k,root/k)
    info['inputs']=art
    for k in SCRIPT:info['scripts'][k]=digest(root/k)
    info['sidecars']={}
    info['afterlight']={'base':PARENT,'label':TAG,'missing_movie_test':False,'proof':proof,'stamp':publish.stamp()}
    assert set(delta(old['scripts'],info['scripts']))==SCRIPT
    assert signature(root/LIVE.name)==art and before==saves()
    assert all(digest(root/k)==v for k,v in info['scripts'].items())
    write(root/'freeze.json',info)
    print(TAG,len(art),'inputs;',len(info['scripts']),'scripts; max PCM diff',proof['max_abs_int16'])
def deliver(labels):
    cases=[publish.check_film(label.split(':')[0],TAG,*label.split(':')[1:])for label in labels]
    assert len(cases)>=3 and any(r['pack']for r in cases)and any(not r['pack']for r in cases)
    assert any(label.endswith(':skip')for label in labels)
    r=publish.receipt(TAG,PARENT,dict(tests=cases,film=attest()),{},expected_inputs=ASSET,expected_scripts=SCRIPT)
    publish.deploy(r,{})
if __name__=='__main__':
    if sys.argv[1]=='audio':stage_media(True)
    elif sys.argv[1]=='publish':deliver(sys.argv[2:])
    elif sys.argv[1]=='snapshot':make()
    else:raise ValueError(sys.argv)
