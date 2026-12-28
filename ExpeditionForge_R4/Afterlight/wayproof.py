"""Validate cooked exports and rendered navigation runs against their own input traces."""
from waybuild import *
import re,struct
import glasscheck as qa
G=qa.G
REVIEW=C/'Review/Route-R4'
BASE_RUNS='AControls ASightline ASeatTurn ABearing ASeatMap AResume BBypass'.split()
EXTRA='APortal AReplay AChart BChart AControlsSmall ASeatSharp AHatchWide AWatchUHD AMap ARead ALoss APhoto BAccess BAccessB BHelm'.split()
RES={'AWatchUHD':[3840,2160],'AControlsSmall':[1280,720],'ASeatSharp':[2560,1440],'AHatchWide':[2560,1080]}
CAMPAIGN=['Road','Breach','LFT','Orbit','Descent','Return','Core']
def releases(tag,pack):
    meta=read(key(tag)/'freeze.json')['wayfinding']
    assert meta['base']==PREV and meta['campaign_only']
    manifest=read(job(pack)/'result.json')
    assert manifest['source']==tag and manifest['rc']==0 and not manifest['failures']
    # UE's serialized name table stores the following leaf name adjacently.
    binary=job(pack)/'PolarShift_R4/Saved/Cooked/Windows/PolarShift/AssetRegistry.bin'
    data=binary.read_bytes()
    paths=set(x[0].decode() for x in re.findall(rb'(/Game/Polar/(?:B4/Maps/Levels|Maps)/(L_\w+))\2',data))
    allowed=set('/Game/Polar/Maps/L_'+s if s!='LFT' else '/Game/Polar/B4/Maps/Levels/L_LFT' for s in CAMPAIGN+['Station07'])
    assert paths==allowed==set(manifest['maps']),(paths,allowed)
    assert all(('L_'+q).encode()not in data for q in ['SiteICE','SiteLFT','SiteORB','SiteCOR','Transfer','Drift'])
    setup=(key(tag)/LIVE.name/'Config/DefaultGame.ini').read_text('utf8')
    assert set(re.findall(r'\+MapsToCook=\(FilePath="([^"]+)"\)',setup))==allowed
    pilot=(key(tag)/B.name/'Data/Logic/BP_PS_Pilot.source.txt').read_text('utf8')
    bindings=set(re.findall('KeyName'+chr(96)+' "([^"]+)"',pilot))
    assert {'F7','F8','F9','Tab','F1'}<=bindings
    assert not {'Three','Four','Five','Six','F5','F6'} & bindings
    return dict(cook=digest(job(pack)/'result.json'),registry=digest(binary),maps=sorted(paths),pilothotkeys=sorted(bindings))
def case(tag,pack,name):
    folder=G/tag/name
    log=read(folder/'launch.json')
    assert log['revision']==tag and log['package']==pack and log['test']==name
    assert log['graphics']=='D3D12' and log['mode']=='cooked' and log['hz']==30
    assert log['size']==RES.get(name,[1920,1080]),(name,log['size'])
    outcome=qa.report(tag,name)
    assert outcome['checks'] and not outcome['failed'],(name,outcome['failed'])
    screens=sorted(qa.images(folder).glob('*.png'))
    expect_n=outcome['shots']+int(name=='APhoto')
    assert len(screens)==expect_n and expect_n>0
    for img in screens:
        with img.open('rb')as fp:header=fp.read(24)
        assert header[12:16]==b'IHDR' and list(struct.unpack('>II',header[16:24]))==log['size']
    result={k:outcome[k]for k in ('checks','trace','shots','frames','controls')}
    result.update(size=log['size'],header=digest(folder/'launch.json'),run=digest(folder/'result.json'))
    if name=='AResume':
        source=read(folder/'compatibility.json')
        assert source['hash']==digest(G/source['source']/'User/Saved/SaveGames'/source['slot'])
        result.update(compatibility=source)
    return result
def waypoints(tag):
    selectors={
      'Road':{651:37,888:37,950:35,1351:42,1742:44,2092:46,2490:1,3468:26,3521:-1,3727:0},
      'Breach':{136:-1,300:48,1259:5,1265:-1},
      'Orbit':{100:20,176:20,216:9,265:-1,375:47,403:47,508:10,2180:11,2567:12,
               2935:9,3054:-1,3105:7,3210:13},
      'Descent':{18:32,79:32,481:-1,993:7,1047:7},
      'Return':{21:2,183:24,513:34,719:34},
      'Core':{28:15,218:15,499:-1,901:33}}
    folder,_,ctrl,states,takes=qa.inspect(tag,'AShip')
    assert ctrl['source_hash']==read(G/PREV/'AShip'/'control.json')['source_hash']
    def at(w,i):return takes['Trace_'+w+'_'+str(i).zfill(4)]
    for w,steps in selectors.items():
        for i,n in steps.items():
            r=at(w,i)
            assert r['GlassSignal']==n and bool(r['GlassPinned'])==(n>=0),(w,i,n,r.get('GlassSignal'))
    assert at('Road',888)['GlassVisible'] and at('Road',3468)['GlassVisible']
    assert at('Orbit',403)['GlassVisible'] and at('Orbit',403)['GlassTarget'][0]>180.
    assert at('Descent',79)['GlassDist']<175. and at('Descent',79)['CanSync']
    assert abs(at('Descent',1047)['GlassScreenY']-at('Descent',1047)['GlassKeyY'])>80.
    assert at('Descent',1047)['choice']=='ToHome'
    if tag!='BatteryRoute03':
        # The lit aisle in this matched 1080p take runs between the occupant
        # at left and the empty seat on the right. Keep every edge clear.
        for frame in (65,76,78,79):
            x=at('Descent',frame)['GlassScreenX']
            assert 532.<x<812.,(frame,x)
        assert at('Descent',79)['choice']=='ReturnSeat'
    checked=0
    for k,q in takes.items():
        if not q.get('GlassPinned'):continue
        assert 90<=q['GlassScreenX']<=1830 and 70<=q['GlassScreenY']<=980,(k,q.get('GlassSignal'))
        if not q.get('GlassKeyY'):continue
        checked+=1
        assert abs(q['GlassScreenX']-960.)>140. or abs(q['GlassScreenY']-q['GlassKeyY'])>80.,(k,q['choice'])
    assert checked>13
    return dict(markers=selectors,actions=checked)
def proof(tag,pack):
    p=releases(tag,pack)
    p['navigation']=waypoints(tag)
    p['cases']={name:case(tag,pack,name) for name in ['AShip']+BASE_RUNS+EXTRA}
    testfolder=G/tag/'AShip'
    a=read(testfolder/'audit.json')
    assert list(a['order'])==CAMPAIGN and a['summary']==dict(passed=25,failed=0,untested=0)
    assert a['trace_sha256']==p['cases']['AShip']['trace']
    state=read(testfolder/'Alignment.json')
    p.update(summary=a['summary'],alignment=digest(testfolder/'Alignment.json'),edges=sum(v['scheduled_edges'] for v in state['sections']))
    ev=read(REVIEW/'evidence.json')
    assert ev['revision']==tag and ev['baseline']==PREV and ev['summary']==a['summary']
    assert set(ev['worlds'])==set(CAMPAIGN) and ev['pairs']>=20 and ev['clips']>=1
    assert ev['trace']==a['trace_sha256'] and ev['controls']==a['controls_sha256']
    for sample in ev['samples']:
        for k in ('before','after'):
            if k not in sample:continue
            f=sample[k]
            assert digest(REVIEW/f['preview'])==f['jpg'] and digest(B/f['source'])==f['sha']
    film=read(REVIEW/'Airbridge.json')
    assert film['build']==tag and film['run']=='AReplay' and film['fps']==30
    assert film['actual']==film['count']>=690 and film['hash']==digest(REVIEW/'Airbridge.mp4')
    assert film['trace']==p['cases']['AReplay']['trace']
    seen=C/'Review/Evidence'/tag/'WorldLabels.json'
    labels=read(seen)
    movie=labels['movie']
    assert movie['hash']==film['hash']and movie['count']==film['count']==700
    assert movie['visible']+len(movie['map'])==700
    assert movie['map']==[i for i,c,x,y in labels['AReplay']if c<.6]
    for name in ['ABearing','AWatchUHD']:
        assert min(x['match'] for x in labels[name] if x['goal']=='Airbridge')>.62
    for n in [66,129,2503,2583]:
        sample=next(x for x in labels['AShip'] if x['id']=='Trace_LFT_%04d'%n)
        assert sample['match']>.60
    scene_labels=labels['AShip']
    shifts=[s for s in scene_labels if s['match']<.60]
    transitions={'Stop','Dispatch','Check','Mount','Return','ReturnSeat','Core','Burn'}
    for s in shifts:
        assert s.get('after_action') in transitions, s
        assert s['next_signal']==-1 or (s['next_signal']==9 and s['next_actual'][0]>.6),s
    assert all(x['match']>.60 for name in ['AControls','ASightline'] for x in labels[name])
    p['pixels']=dict(audit=digest(seen),label_frames=movie['visible'],map_frames=len(movie['map']),
                     world_samples=len(scene_labels),action_changes=len(shifts))
    metric=seen.parent/'RenderedMeters.json'
    metres=read(metric)
    assert metres['movie']==film['hash'] and [int(q[0]) for q in metres['counts']]==[6,5,4,3,2]
    assert sum(q[1] for q in metres['counts'])==movie['visible']==len(metres['readings'])
    assert [r[0]for r in metres['readings']]==[i for i,c,x,y in labels['AReplay'] if c>=.6]
    p['pixels'].update(meters=digest(metric),meter_sequence=metres['counts'])
    p.update(manifest=digest(REVIEW/'evidence.json'),page=digest(REVIEW/'index.html'),movie=film['hash'],shots=ev['observations'],pairs=ev['pairs'])
    return p
if __name__=='__main__':
    tag,pack=sys.argv[1:3]
    if len(sys.argv)==3:print(releases(tag,pack)['maps'])
    else:
        for name in sys.argv[3:]:
            t=case(tag,pack,name)
            print(name,t['shots'],len(t['checks']),'OK')
