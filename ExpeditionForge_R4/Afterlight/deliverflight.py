"""Check the proposed build before changing the team's editable game or releasing the standalone copy."""
from flight import *
from gamebuild import job
import glasscheck,argparse
TARGET=W/'PolarShift_Play_R4'
REVIEW=C/'Review/Expedition-R4'
RUNS='AShip BBypass BAccess BAccessB ASeatTurn BHelm AHatch ASightline ARead ALoss ABoard AMap APhoto AResume ASeatMap APortal APortalSmall ASeatSharp AHatchWide ARelay BTrimBook BDryshield BDrycore'.split()
SIZES={'APortalSmall':(1280,720),'ASeatSharp':(2560,1440),'AHatchWide':(2560,1080)}
WALKS=['Transfer','Drift','SiteICE','SiteLFT','SiteORB','SiteCOR','Ascent']
LEVELS={'':'Road','Base_':'Breach','Orbit_':'Orbit','Ending_':'Core'}
def validate_build(tag,pack):
    root=job(pack)
    result=read(root/'result.json')
    assert result['source']==tag and result['freeze']==digest(key(tag)/'freeze.json')
    assert result['content_match']and not result['failures']and result['rc']==0
    assert result['log']==digest(root/'uat.log')
    if read(key(tag)/'freeze.json').get('wayfinding',{}).get('campaign_only'):
        maps=['/Game/Polar/Maps/L_'+x for x in ('Road','Breach','Orbit','Descent','Return','Core','Station07')]
        maps.insert(2,'/Game/Polar/B4/Maps/Levels/L_LFT')
        assert result['maps']==maps
    else:assert len(result['maps'])==14
    files={}
    for rel,h in result['files'].items():
        assert rel.startswith('Windows/') and '/Saved/' not in rel and '..' not in Path(rel).parts
        f=root/'Output'/rel
        assert f.resolve()==f and f.is_relative_to(root) and digest(f)==h,f
        files[rel[8:]]=h
    assert 'PolarShift.exe'in files and 'Engine/Binaries/Win64/UnrealGame.exe'in files
    assert files['PolarShift/'+VID]==digest(CUT/VFILE)
    return files
def launchers(out):
    for name,map0 in LEVELS.items():
        opt='-PSQuality 'if name else ''
        if name=='Ending_':opt+='-PSAfterlight '
        src='''@echo off
setlocal
pushd "%~dp0"
if not exist "%~dp0PolarShift.exe" (
 echo Please keep this launcher with PolarShift.exe.
 pause
 exit /b 1
)
start "Polar Shift" "%~dp0PolarShift.exe" /Game/Polar/Maps/L_'''+map0+' '+opt+'''-fullscreen -nosplash -d3d12 -NoAnalytics -NoLiveCoding -ini:Engine:[SystemSettings]:r.FullScreenMode=1,r.SecondaryScreenPercentage.GameViewport=67,r.ScreenPercentage=75,t.MaxFPS=60 -ExecCmds="t.MaxFPS 60"
popd
endlocal
'''
        dst=out/('Play_'+name+'Fullscreen.cmd')
        dst.write_bytes(src.replace('\n','\r\n').encode('ascii'))
def temp(pack):
    assert re.fullmatch('R4[A-Za-z0-9]+',pack)
    return W/('PolarShift_Play_R4.Check_'+pack)
def stage(tag,pack):
    publish.check_closed()
    here=temp(pack)
    assert not here.exists()and here.resolve()==here and here.parent==W
    assert not TARGET.exists() and TARGET.resolve()==TARGET
    files=validate_build(tag,pack)
    here.mkdir()
    for name,h in files.items():
        dest=here/name
        assert dest.resolve()==dest and dest.is_relative_to(here)and not dest.exists()
        copy_verified(job(pack)/'Output/Windows'/name,dest)
        assert digest(dest)==h
    for p in (LIVE/'Credits').rglob('*'):
        if p.is_file():
            assert p.resolve()==p and p.is_relative_to(LIVE)
            copy_verified(p,here/p.relative_to(LIVE))
    launchers(here)
    copy_verified(C/'Flight-README.md',here/'README.md')
    q={f.relative_to(here).as_posix():digest(f)for f in here.rglob('*')if f.is_file()}
    write(here/'R4.json',dict(revision=tag,pack=pack,built=publish.stamp(),files=q))
    print(here,len(files),'packaged files',len(q),'with docs and shortcuts')
def staged(tag,pack,root):
    assert root in [temp(pack),TARGET] and root.resolve()==root
    info=read(root/'R4.json')
    assert info['revision']==tag and info['pack']==pack
    for n,h in info['files'].items():
        p=root/n
        assert p.resolve()==p and p.is_relative_to(root)and digest(p)==h,p
    files=validate_build(tag,pack)
    assert all(info['files'][k]==v for k,v in files.items())
    return digest(root/'R4.json')
def inspection(tag,pack):
    tests={}
    for s in RUNS:
        data=glasscheck.report(tag,s)
        assert data['checks']and not data['failed'],(s,data['failed'])
        tests[s]={k:data[k]for k in ['checks','trace','shots','frames']}
        if s in SIZES:
            import struct
            frames=list(glasscheck.images(glasscheck.G/tag/s).glob('*.png'))
            assert len(frames)==data['shots']
            for f in frames:
                with f.open('rb')as fp:
                    header=fp.read(24)
                assert header[12:16]==b'IHDR' and struct.unpack('>II',header[16:24])==SIZES[s],f
            tests[s]['dimensions']=SIZES[s]
        if s=='AResume':
            x=read(glasscheck.G/tag/s/'compatibility.json')
            assert x['source']=='BatteryFlight03/ABefore'and x['slot']=='PolarShiftR4_Verification.sav'
    scenes={}
    for scene in WALKS:
        d=C/'Playtests'/('NewScope'+scene)
        q=read(d/'launch.json')
        checks=read(d/'audit.json')['checks']
        assert q['revision']==tag and checks['clean']and checks['isolated']and checks['images']==len(q['shots'])
        assert q['log']==digest(d/'player.log')
        if scene.startswith('Site'):
            assert [x['FrameIndex']for x in read(d/'states.json')if x['ShowCameras']]==list(range(8))
        scenes[scene]=q['log']
    audit=read(REVIEW/'evidence.json')
    assert audit['revision']==tag and audit['run']=='AShip'and audit['baseline']=='BatteryFlight03'
    assert audit['clips']>=4 and audit['pairs']>75 and len(audit['worlds'])==14
    for sample in audit['samples']:
        for name in ['after','before']:
            if name in sample:
                s=sample[name]
                assert digest(REVIEW/s['preview'])==s['jpg']and digest(B/s['source'])==s['sha']
    clips={}
    for n in ['Shield','Exposed','Turn','Locate']:
        r=read(REVIEW/(n+'.json'))
        assert r['hash']==digest(REVIEW/(n+'.mp4'))and r['actual']==r['count']and r['fps']==30
        assert tests[r['run']]['trace']==r['trace']
        clips[n]=r['hash']
    clock=read(C/'Playtests/GlideClock/pacing.json')
    assert clock['revision']==tag and clock['pack']==pack and clock['timing']['frames']>0
    film=[publish.check_film('GlideCook',tag),publish.check_film('GlidePause',tag,'skip')]
    assert all(x['pack']==pack for x in film)
    return dict(cases=tests,scenes=scenes,clips=clips,film=film,clock=clock['timing'],manifest=digest(REVIEW/'evidence.json'),
            page=digest(REVIEW/'index.html'),distribution=staged(tag,pack,temp(pack)),cook=digest(job(pack)/'result.json'))
def commit(tag,pack,apply=False):
    assert tag.startswith('BatteryFlight')and not TARGET.exists()
    meta=read(key(tag)/'freeze.json')['flight']
    assert meta['base']==BASE_TAG and meta['media']['verified']
    assert meta['media']['movie']==digest(CUT/VFILE)
    pr=inspection(tag,pack)
    proposal=publish.receipt(tag,BASE_TAG,pr,{},old_sidecars=meta['prior'],expected_inputs=set(meta['assets']),expected_scripts=set(meta['source']))
    import flightdocs
    extras=flightdocs.prepare(tag,proposal)
    print(tag,'changes',len(proposal['final']),'checks',sum(len(v['checks'])for v in pr['cases'].values()))
    if apply:
        publish.deploy(proposal,extras)
        release(tag,pack)
def release(tag,pack):
    manifest=read(publish.CASE/tag/'Published.json')
    verify=publish.verify(tag)
    assert verify['slots_match']
    tmp=temp(pack)
    assert manifest['proof']['distribution']==staged(tag,pack,tmp)
    assert not TARGET.exists() and TARGET.resolve()==TARGET and TARGET.parent==tmp.parent==W
    tmp.rename(TARGET)
    assert manifest['proof']['distribution']==staged(tag,pack,TARGET)
    print('Released',TARGET,verify)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Integrity checks require Python assertions')
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['stage','check','commit','verify','release'])
    p.add_argument('revision');p.add_argument('pack')
    a=p.parse_args();t=a.revision;pack=a.pack
    if a.action=='stage':stage(t,pack)
    if a.action in ('check','commit'):commit(t,pack,a.action=='commit')
    if a.action=='release':release(t,pack)
    if a.action=='verify':print(publish.verify(t),staged(t,pack,TARGET))
