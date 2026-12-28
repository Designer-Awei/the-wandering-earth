"""Open the installed R4 files with a dedicated QA directory and verify independent HUD states."""
from playtest import TESTS,launch
from waybuild import *
import re
def check_links():
    for name,scene in [('', 'Road'),('Base_', 'Breach'),('Orbit_', 'Orbit'),('Ending_', 'Core')]:
        f=TARGET/('Play_'+name+'Fullscreen.cmd')
        command=next(row for row in f.read_text().splitlines() if row.startswith('start '))
        assert ('/Game/Polar/Maps/L_'+scene+' ')in command and '-fullscreen'in command and '-d3d12'in command
        assert ('-PSQuality'in command)==bool(name)
        assert ('-PSAfterlight'in command)==(scene=='Core')
def verify_launch(rev,pack,level,alias,live=False):
    stem=alias+level
    orbital=level=='Orbit'
    state=['AfterlightAge','TestVisit','Chapter','Checkpoint','InCut','InBriefing','FreezePose']
    shots=[46,100,146,174,205,232] if orbital else ([130,264,315] if level=='Breach' else [136,651,811])
    controls={}
    def cue(n,cmd):controls.setdefault(n,[]).append(cmd)
    def keypress(n,key,duration):
        cue(n,'Input.+key '+key+' 1')
        cue(n+duration,'Input.-key '+key)
    if orbital:
        keypress(80,'F1',4)
        keypress(124,'F1',4)
        keypress(163,'Tab',22)
        keypress(207,'W',29)
    for n in shots:
        for s in state:cue(n,'getall BP_PS_Pilot_C '+s)
        for s in ['GlassPinned','GlassSignal','GlassDist','GlassKeyY']:cue(n,'getall BP_PS_Visor_C '+s)
        cue(n,'Shot filename=C%05d.png -nosuffix'%n)
    timeline=','.join(str(n)+':'+cmd for n in sorted(controls) for cmd in controls[n])
    settings=dict(live=True) if live else dict(pack=pack,target=str(TARGET))
    q=launch(stem,'scenes',rev,hz=30,muted=True,study=(level,(shots[-1]+16,timeline,shots)),**settings)
    assert q['clean'] and q['isolated'] and q['images']==len(shots)
    log=(TESTS/stem/'player.log').read_text('utf8',errors='replace')
    assert 'L_'+level+'.L_'+level+':PersistentLevel.BP_PS_Pilot_C_' in log
    data=read(TESTS/stem/'states.json')
    assert len(data)==len(shots)
    def extract(field):
        return [v.strip() for v in re.findall(r'BP_PS_Visor_C_\d+\.'+field+r' = ([^\r\n]+)',log)]
    visible=extract('GlassPinned')
    signal=extract('GlassSignal')
    dist=extract('GlassDist')
    print(stem,signal,visible,dist,flush=True)
    if orbital:
        assert [s['InBriefing'] for s in data]==[False,True,False,False,False,False]
        assert visible==['True','False','True','False','True','True']
        assert signal==['20','-1','20','-1','20','20']
        assert float(dist[4])>float(dist[-1])
    elif level=='Road':assert signal==['-1','37','37']
    elif level=='Breach':assert signal[0]=='-1' and signal[-1] in ('48','39')
    return dict(test=stem,signals=signal,visible=visible,distances=dist,log=digest(TESTS/stem/'player.log'),shots=shots,checks=q)
if __name__=='__main__':
    rev,pack,initial=sys.argv[1:]
    check_links()
    snap=snapshots()
    assert snap==read(publish.CASE/rev/'Published.json')['userSlots']
    result=[]
    for level,live in [('Orbit',False),('Orbit',True),('Breach',False),('Road',False)]:
        result.append(verify_launch(rev,pack,level,initial+('Editor' if live else 'Play'),live))
        assert snapshots()==snap
    write(publish.CASE/rev/'InstalledChecks.json',result)
    print('All R4 entry and map checks passed, save hashes unchanged.',flush=True)
