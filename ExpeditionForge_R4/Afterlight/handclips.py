"""Deliver the actual successive Unreal frames of the two manual hand-offs."""
from glasscheck import *
import shutil, subprocess, argparse
from fractions import Fraction
def proc(args):
    return subprocess.run([str(x)for x in args],check=True,stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW).stdout
def export(rev,run,name,head=None,tail=None,folder='Expedition-R4'):
    source=G/rev/run
    cfg=read(source/'control.json')
    meta=read(source/'result.json')
    key=cfg['guide']
    segment=cfg.get('type') in ('Sightline','Map','Bearing')
    assert cfg['hz']==meta['hz']==30
    assert segment or key in ('dryshield','drycore')
    report0=report(rev,run)
    assert not report0['failed'],report0['failed']
    name0=cfg['type'] if segment else 'Focus'
    map0={'Map':'Breach','Bearing':'Descent'}.get(name0,'Orbit')
    assert not (meta['order_errors'] or meta['missed'] or meta['rc'])
    if segment:
        assert cfg['issued_keys'] and key=='BatteryFlight01/AOrbitCool'
    else: assert digest(C/'Playtests/OrbitalKeys'/(key+'.json'))==cfg['command_hash']
    files=images(source)
    singles={x['local']:x['label'] for x in meta['shots'].values() if x['world']==map0}
    spans=[]
    for _,stations in itertools.groupby(enumerate(sorted(singles)),lambda q:q[1]-q[0]):
        current=[i for _,i in stations]
        spans.append((current[0],current[-1]+1))
    lo,hi=max(spans,key=lambda a:a[1]-a[0])
    i=lo if head is None else head
    b=hi if tail is None else tail
    assert lo<=i<b<=hi and b-i>=180,(lo,hi)
    assert folder in ('Expedition-R4','Route-R4') and name.isalnum()
    dest=C/'Review'/folder
    dest.mkdir(parents=True,exist_ok=True)
    tmp=dest/('check-'+name+'.mp4')
    out=dest/(name+'.mp4')
    rows=[]
    for frame in range(i,b):
        label=name0+'_%04d'%frame
        assert singles[frame]==label
        rows.append(digest(files/(label+'.png')))
    # Individual UHD/HD PNGs are full-range sRGB. Convert once to limited-range
    # bt709 and store the matrix on the stream so that station blacks survive.
    proc([shutil.which('ffmpeg'),'-nostdin','-y','-v','error','-framerate','30','-start_number',i,
          '-i',files/(name0+'_%04d.png'),'-an','-frames:v',b-i,'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
          '-fps_mode','passthrough','-c:v','libx264','-threads','5','-preset','slow','-crf','14','-g','45',
          '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',tmp])
    actual=json.loads(proc([shutil.which('ffprobe'),'-v','error','-show_entries','frame=best_effort_timestamp:stream=width,height,nb_read_frames,avg_frame_rate,time_base',
                    '-show_frames','-count_frames','-of','json',tmp]))
    st=actual['streams'][0]
    stamps=[int(k['best_effort_timestamp'])*Fraction(st['time_base'])for k in actual['frames']]
    assert stamps==[Fraction(x,30)for x in range(b-i)]and int(st['nb_read_frames'])==b-i
    assert Fraction(st['avg_frame_rate'])==30 and st['width']==1920 and st['height']==1080
    out_meta=dict(build=rev,run=run,trace=digest(source/'trace.jsonl.gz'),input=cfg['command_hash'],begin=i,until=b,fps=30,actual=len(stamps),count=b-i,hash=digest(tmp),source=rows)
    tmp.replace(out)
    (dest/(name+'.json')).write_text(json.dumps(out_meta,indent=1),encoding='utf8')
    print(out,st['width'],st['height'],len(stamps),'frames at 30fps, verified',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('rev');parser.add_argument('--from-frame',type=int);parser.add_argument('--until',type=int)
    a=parser.parse_args()
    for d,n in [('BDryshield','Shield'),('BDrycore','Exposed')]:
        export(a.rev,d,n,a.from_frame,a.until)
    if a.from_frame is None and a.until is None:
        for d,n in [('ASightline','Turn'),('AMap','Locate')]:export(a.rev,d,n)
