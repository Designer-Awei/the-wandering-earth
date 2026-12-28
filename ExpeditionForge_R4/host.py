"""Isolated, re-runnable generation, tests and packaging of PolarShift."""
from pathlib import Path
import csv,subprocess,os,json,sys,time,shutil,hashlib,re
B=Path(__file__).resolve().parent
W=B.parent
E=W/'PolarShift_R4'
LAB=W/'CharacterLab/Iteration/V2'
UE=Path(os.environ.get('POLAR_UE_ENGINE', 'C:/Program Files/Epic Games/UE_5.9/Engine'))
CMD=UE/'Binaries/Win64/UnrealEditor-Cmd.exe'
BL=Path(os.environ.get('POLAR_BLENDER', 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'))
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def write(f,data):
    f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def asset(r):
    return E/'Content'/(r.split('/Game/')[1]+'.uasset')
def seed():
    assert E.is_dir()and(E/'Config').is_dir()
    doc=read(LAB/'Engine/SuitLab.uproject')
    doc.update(Description='Polar Shift | Station 07 - interactive movement lab',Category='Games')
    doc['Plugins']=[x for x in doc['Plugins']if x['Name']not in ('GeometryScripting','AndroidFileServer')]
    write(E/'PolarShift.uproject',doc)
    files=read(LAB/'Delivery/SuitLab_UE59_Plus.json')['items']
    keep={}
    for n,h in files.items():
        if not n.startswith('Engine/Content/TWE/'):continue
        if ('/Characters/SH/'in n and ('/Animations/'not in n or n.endswith('/AN_FPS_Idle.uasset')) or
          '/Robots/Relay/'in n and '/Controls/'not in n or
          '/Robots/Arm/'in n or '/Robots/Drone/'in n or '/Accessories/Display/'in n):
            p=LAB/n;to=E/n[7:]
            assert h==digest(p)
            if not to.exists():
                to.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,to)
            assert digest(to)==h,to
            keep[n[7:]]=h
    write(B/'Data/seed.json',keep)
    print('Base art',len(keep),sum((E/p).stat().st_size for p in keep)//1000000,'MB')
def checkseed():
    for file,h in read(B/'Data/seed.json').items():
        assert digest(E/file)==h,file
def run(k,flags=()):
    parts=k.split(':')
    cmd=parts[0];arg=parts[1]if len(parts)>1 else''
    tag='-'.join(parts)
    assert re.fullmatch('[a-zA-Z0-9_-]+',tag)
    src=B/'UE';script=src/('pie.py'if '--pie'in flags else 'entry.py')
    for f in src.glob('*.py'):compile(f.read_text(encoding='utf8'),str(f),'exec')
    log=B/'Logs'/(tag+'.log');dst=B/'Checks'/(tag+'.json')
    proj=E/'PolarShift.uproject'
    if '--apogee'in flags:proj=B/'Apogee/Stage/PolarShift_R4/PolarShift.uproject'
    if '--stationmix'in flags:proj=B/'StationMix/Stage/PolarShift_R4/PolarShift.uproject'
    if '--bsverify'in flags:proj=B/'Bastion/Tests/PolarShift_R4/PolarShift.uproject'
    if '--bastion'in flags:proj=B/'Bastion/Stage/PolarShift_R4/PolarShift.uproject'
    if '--simguard'in flags:proj=B/'LiftIntake/Build/Sim/PolarShift.uproject'
    if '--copy'in flags:proj=B/'QA/Extract/PolarShift/PolarShift.uproject'
    if '--film'in flags:proj=B/'QA/Studio/PolarShift/PolarShift.uproject'
    if '--tempo'in flags:proj=B/'QA/Tempo/PolarShift/PolarShift.uproject'
    assert proj.is_file() and script.is_file()
    args=[CMD,proj,'-NoSound','-PSQuality','-NoLiveCoding','-nosplash','-unattended','-NoP4','-NoAnalytics','-NoAssetRegistryCache','-NoCrashDialog','-NoLoadingScreen','-NoAutoSave','-NoVSync','-NoSourceControl','-culture=en','-language=en','-locale=en','-abslog='+str(log),'-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False']
    if '--pie'in flags:
        hz=30 if '--30'in flags else 120 if '--120'in flags else 60
        args+=['-ExecutePythonScript='+script.as_posix(),'-RenderOffscreen','-UseFixedTimeStep','-FPS='+str(hz),'-resx=960','-resy=540','-noslatesound']
    else:
        args+=['-run=pythonscript','-script='+script.as_posix()]
        hz=60
    if '--mix'in flags:
        assert '--pie'in flags
        args.remove('-NoSound')
        args+=['-DeterministicAudio','-AudioMixer','-ini:Engine:[Audio]:UseAudioThread=False']
    if '--full'in flags:
        assert '--pie'in flags and '--gpu'in flags
        args=[q for q in args if not str(q).lower().startswith(('-resx=','-resy='))]
        args+=['-ResX=1920','-ResY=1080','-ForceRes','-NoHighDPI']
    if '--gpu'in flags:
        args+=['-d3d12','-AllowCommandletRendering','-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=10,[DevOptions.Shaders]:NumUnusedShaderCompilingThreadsDuringGame=10,[DevOptions.Shaders]:PercentageUnusedShaderCompilingThreads=92']
    else:args+=['-NullRHI']
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH='',POLAR_ACTION=cmd,POLAR_ARG=arg,POLAR_TAG=tag,POLAR_PROJECT=str(proj),POLAR_HZ=str(hz),POLAR_MAP=next(('L_'+v for v in ('Road','Breach','Ascent','Orbit','Descent','Return','Core')if '--story'+v.lower()in flags),None)or next(('L_Site'+v for v in ('ICE','LFT','ORB','COR') if '--'+v.lower() in flags),None)or ('L_Drift' if '--orbit'in flags else 'L_Transfer'if '--cargo'in flags else 'L_Station07'),POLAR_GPU=str(int('--gpu'in flags)))
    env['R4_SOUND_MIX']='1'if '--mix'in flags else '0'
    env['R4_FULL_FRAME']='1'if '--full'in flags else '0'
    env['R4_VIDEO']='1'if '--take'in flags else '0'
    info=subprocess.STARTUPINFO();info.dwFlags|=subprocess.STARTF_USESHOWWINDOW;info.wShowWindow=subprocess.SW_HIDE
    t=time.time()
    p=subprocess.Popen([str(x)for x in args],cwd=src,env=env,creationflags=subprocess.CREATE_NO_WINDOW,startupinfo=info,stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
    print('UE 5.9',tag,'PID',p.pid,flush=True)
    try:rc=p.wait(timeout=1520 if '--gpu' in flags or cmd=='facets' or '--apogee' in flags else 480)
    except subprocess.TimeoutExpired:
        p.terminate();p.wait(timeout=25);raise
    lines=log.read_text(encoding='utf8',errors='replace').splitlines()
    issues=[r for r in lines if any(t in r for t in (' Error:','Warning: [AssetLog]','LogScript: Warning:','Failed to compile Material','Fatal error:','LogK2Compiler: Warning:'))]
    for r in [r for r in lines if any(t in r for t in ('POLAR ','Success -','Failure -'))][-12:]:print(r[36:430])
    for r in issues[:9]:print(r[33:520])
    result=read(dst)if dst.exists() and dst.stat().st_mtime>=t-1 else {}
    if result.get('status')!='ok':print(result.get('exc','Missing result')[-2050:])
    print('time',round(time.time()-t,2),'result',rc,'issues',len(issues))
    if rc!=0 or result.get('status')!='ok':sys.exit(1)
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k.startswith('--'):continue
        if k=='seed':seed()
        elif k=='originals':checkseed()
        else:run(k,sys.argv)
