"""Replace the camera exposure only. Keep the uncompressed soundtrack and the other rolls untouched."""
import shutil, wave
import finish as f
import review60 as q
from roller import *
from crane import FIRST,LAST
OLD=f.OUT
DST=ROOT/'Delivery/Glide'
QC=ROOT/'Review/GlideQC'
CAM=directory('Crane60','liftOff')
MASTER='Afterlight_Glide.mp4'
EXCERPT='Glide_04.6-11.0.mp4'
source_order=f.picturepaths
def inputs(sketch=False):
    assert not sketch
    meta=q.read(CAM/'meta.json')
    assert meta['src']==dict(source('liftOff'),**{'crane.py':fingerprint(ROOT/'crane.py')})
    assert (meta['width'],meta['quality'],meta['fps'])==(3840,2,60)
    order=list(source_order())
    assert len(order)==FRAMECOUNT
    for j in range(FIRST,LAST):
        path=framefile(CAM,j)
        assert path.is_file(),path
        order[j]=path
    return order
def setup():
    QC.mkdir(exist_ok=True,parents=True)
    DST.mkdir(exist_ok=True,parents=True)
    for key in ('Mix.json',f.WAV.name,f.SRT.name,'S_PS_VoiceSafety.wav'):
        if not (DST/key).exists():shutil.copy2(OLD/key,DST/key)
        assert fingerprint(DST/key)==fingerprint(OLD/key)
    f.OUT=q.OUT=DST
    q.Q=QC
    f.WAV=q.WAV=DST/'S_PS_Afterlight.wav'
    f.SRT=DST/'Afterlight_Blue.srt'
    f.MASTER=MASTER
    q.FILES=(f.REVIEW,f.GAME,MASTER)
    f.picturepaths=inputs
def excerpt():
    cv2.setNumThreads(1)
    lo=276;hi=660
    paths=inputs()[lo:hi]
    target=DST/EXCERPT
    tmp=target.with_suffix('.tmp.mp4')
    cmd=f.ff()+['-filter_threads','2','-f','rawvideo','-pix_fmt','bgr24','-s:v','1920x810','-r','60','-i','-',
         '-ss',str(lo/60),'-t',str((hi-lo)/60),'-i',str(f.WAV),'-map','0:v:0','-map','1:a:0',
         '-vf','scale=out_color_matrix=bt709:out_range=limited,format=yuv420p,setsar=1',
         '-c:v','libx264','-level:v','4.2','-crf','14.1','-maxrate','31500k','-bufsize','53000k',
         '-threads','8','-preset','medium','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
         '-color_range','tv','-video_track_timescale','60000','-c:a','aac','-b:a','320k','-ar','48000',
         '-af','afade=t=in:d=0.065,afade=t=out:st=6.30:d=0.10','-movflags','+faststart',str(tmp)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    def convert(x):
        a=f.readpic((3840,x))
        return cv2.resize(a,(1920,810),interpolation=cv2.INTER_AREA)
    try:
        with ThreadPoolExecutor(max_workers=5)as pool:
            for i in range(0,len(paths),14):
                for pic in pool.map(convert,paths[i:i+14]):p.stdin.write(memoryview(pic))
    finally:
        p.stdin.close()
        assert p.wait(timeout=90)==0
    spec=q.probe(tmp,'-show_streams')['streams']
    assert int(spec[0]['nb_frames'])==hi-lo and abs(float(spec[1]['duration'])-(hi-lo)/60)<.001
    raw=q.ff(tmp,'-map','0:v:0','-vf','scale=160:68:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-')
    x=np.frombuffer(raw,np.uint8).reshape(-1,68,160)
    assert len(x)==hi-lo and np.min(np.abs(np.diff(x.astype('i2'),axis=0)).mean(axis=(1,2)))>.4
    os.replace(tmp,target)
    print('Checked excerpt',target,len(x),round(target.stat().st_size/1e6,3),'MB',flush=True)
def check():
    q.run()
    for ext in ('.jpg','.srt'):
        shutil.copy2(DST/('Afterlight_Blue'+ext),DST/(Path(MASTER).stem+ext))
    from smoothness import audit
    audit('Glide/'+MASTER)
    audit('Glide/'+f.GAME)
    q.make_sheet(DST/MASTER,[5.62,6.,6.33,6.7,6.91,7.05,7.17,7.29,7.4,7.54,7.68,7.83,8.,8.33,8.65,9.,9.4,9.87],QC/'Crane.jpg',3,512,[7.05,7.4,7.83,8.33])
    d=q.read(DST/'Negative.json')['levels']
    out={k:q.read(ROOT/('Review/Crane/'+k+'.json'))['summary']for k in ('Blue_Afterlight_Blue','Glide_Afterlight_Glide','Glide_PS_Afterlight')}
    for k in ['speed97','accel85','accel97','mad']:
        assert out['Glide_Afterlight_Glide'][k]['peak']<out['Blue_Afterlight_Blue'][k]['peak']*.85
    assert min(r[3]for r in d[FIRST-30:LAST+30])>.6
    assert all(x[1]>4. for x in d[FIRST-30:LAST+30])
    for j in (FIRST,LAST):
        shape=np.array(d[j-5:j+6])[:,3]
        assert .71<shape[5]/np.median(shape)<1.30
    out['negative']={'first':FIRST,'last_exclusive':LAST,'joins':[d[j-5:j+6]for j in(FIRST,LAST)],'camera':q.digest(ROOT/'crane.py')}
    q.write(DST/'Crane.json',out)
    print('Crane approved',flush=True)
if __name__=='__main__':
    setup()
    for action in sys.argv[1:]:
        if action=='excerpt':excerpt()
        elif action=='encode':f.encode()
        elif action=='verify':check()
        else:raise ValueError(action)
