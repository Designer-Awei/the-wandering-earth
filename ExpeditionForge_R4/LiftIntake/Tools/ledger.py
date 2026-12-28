"""Local asset bill of materials. Read-only over both projects and over the pre-lift rollback tree."""
from revert import *
import csv,json,collections,datetime
E=W/'PolarShift_R4'
A=H/'Audit'
def read(p):return loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def select(folders):
    out={}
    for base in folders:
        for f in (base.rglob('*')if base.is_dir()else[base]):
            if not f.is_file()or '__pycache__'in f.parts:continue
            need(f.resolve().is_relative_to(W),f)
            out[f.relative_to(W).as_posix()]=sha(f)
    return out
def checkbefore(src,d):
    return [path for path,h in d.items() if not (src/path).is_file() or sha(src/path)!=h]
def compose(label):
    old=parts()
    verify(old)
    source=read(A/'Zipped.json')
    proj=H/'Baseline/B4_SpaceElevator'
    archive=W/'场景/B4_SpaceElevator_UE5.9.zip'
    original=W/'场景/TWE_Scenes_20261216.zip'
    doc=W/'场景/B4_Integration_Prompt.txt'
    raw=sha(archive)
    team=sha(original)
    need(raw==source['sha256'],'Source B4 archive differs')
    need(sha(doc)==source['request'],'Prompt differs')
    need(team=='b4dda1ecc89e70b8ea928b38ade2eff51b6e5c52627e97214bf25d592a592e9e','Original scene archive differs')
    dif=checkbefore(proj,source['files'])
    need(not dif,dif)
    locations=[E/z for z in ('PolarShift.uproject','README.md','Play_UE59.cmd','Config','Content','Credits','Docs')]
    locations.extend(B/z for z in ('UE','guide_charts.py','transit_ui.py','host.py','Art/Visor','cabin_cards.py','LiftIntake/Tools','RigLab/B4/Actions','Art/Sound/S_PS_VoiceLockNear.wav','RigLab/B4/Passenger.zh.md','Ground/B4/Proof/Runbook.zh.md','SoundLab/B4/Crossing.md'))
    locations.extend((B/'RigLab/B4').glob('*.py'))
    locations.extend((B/'Ground/B4').glob('*.py'))
    locations.append(B/'Ground/B4/Proof/recheck04.py')
    locations.extend((B/'Ground/B4/Proof').glob('B4Final*.zh.md'))
    locations.extend((B/'SoundLab/B4').glob('*.md'))
    locations.extend(B/z for z in ('Art/Lift','RigLab/B4/PassengerEvidence.zh.md','RigLab/B4/Reports/PassengerEvidence.json','RigLab/B4/Reports/Final04.md'))
    if (B/'RigLab/B4/LinkReady').is_file():locations.append(B/'RigLab/B4/LinkReady')
    now=select(locations)
    need(not [q for q in old if q.startswith('PolarShift_R4/')and q not in now],'Existing project files missing')
    source_prefix='PolarShift_R4/Content/TWE/'
    originalteam=[q for q in old if q.startswith(source_prefix)]
    changedteam=[q for q in originalteam if now[q]!=old[q]]
    need(not changedteam,changedteam)
    import skin_setup
    skin_setup.install(E,False)
    for protected in ('Config/DefaultInput.ini','PolarShift.uproject'):
        need(old['PolarShift_R4/'+protected]==now['PolarShift_R4/'+protected],protected)
    groups=collections.defaultdict(collections.Counter)
    table=[]
    for path in sorted(set(now)|set(old)):
        flag='UNCHANGED' if now.get(path)==old.get(path)else'ADDED'if path not in old else'REMOVED'if path not in now else'MODIFIED'
        g=path.split('/')
        if g[0]=='PolarShift_R4':
            if g[1]=='Content':
                if g[2]=='Polar':group='B4 新专用目录' if g[3]=='B4'else'主线 / '+g[3]
                else:group='原场景组 / '+g[2]
            elif g[1]=='Config':group='配置'
            elif g[1].endswith('.uproject'):group='主工程'
            else:group='启动与说明'
        else:group='本地工具 / '+g[1]if len(g)>2 else '本地工具 / 总控'
        groups[group][flag]+=1
        table.append((group,flag,path,old.get(path),now.get(path),(W/path).stat().st_size if path in now else None))
    suffix=label+'.csv'
    for mode in ('All','Changes'):
        with (A/(mode+'_'+suffix)).open('w',encoding='utf-8-sig',newline='') as dst:
            out=csv.writer(dst)
            out.writerow(('范围','状态','相对工作目录路径','接入前 SHA-256','现有 SHA-256','现有字节数'))
            out.writerows(t for t in table if mode=='All'or t[1]!='UNCHANGED')
    summary=collections.Counter(v[1]for v in table if v[2].startswith('PolarShift_R4/'))
    record=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='PolarShift_R4 及附带的本地 UE/乘员制作脚本。用户存档、DDC、测试副本、缓存不入清单。',preB4=len(old),
        auditFiles={'Team':team,'B4':raw,'Request':source['request']},originalFiles=len(source['files']),previousTWE=len(originalteam),sharedUntouched=True,
        project=dict(summary),summary=groups,hashes=now)
    write(A/(label+'.json'),record)
    print('Source and project audits complete.',len(originalteam),len(old),len(now),dict(summary))
    print('Changes',[(k,{m:n for m,n in z.items()if m!='UNCHANGED'})for k,z in groups.items() if set(z)-{'UNCHANGED'}])
if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('label',choices=['After_B4','Review_B4'],default='Review_B4',nargs='?')
    compose(opt.parse_args().label)

