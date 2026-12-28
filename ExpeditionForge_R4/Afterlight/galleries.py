"""Additional direct-load scenes with the same controller inputs and camera timing on both builds."""
from playtest import *
SITE=['SiteICE','SiteLFT','SiteORB','SiteCOR']
LEVELS=['Station07','Transfer','Drift',*SITE]
def survey(name):
    a=defaultdict(list)
    def tap(f,k,n=4):
        assert k in ('F4','G','Tab','F2') or k in standalone.PERMITTED
        a[f].append('Input.+key '+k+' 1')
        a[f+n].append('Input.-key '+k)
    def readout(n,keys):
        for k in keys.split():a[n].append('getall BP_PS_Pilot_C '+k)
    tap(54,'F1');tap(78,'F1')
    frames=[39,67,87]
    if name in SITE:
        # Gallery actions use raw just-pressed events, unlike the pilot's
        # latched controls. Inject a single frame per event.
        tap(90,'F4',1)
        for j in range(8):
            if j:tap(96+21*j,'Tab',1)
            frames.append(109+21*j)
        tap(268,'F4',1);frames+=[285]
        tap(291,'Tab',1);tap(314,'V');frames+=[309,343]
        tap(349,'F2');frames+=[360]
        tap(366,'F2');frames+=[381]
    elif name=='Station07':
        tap(92,'G');tap(122,'RightMouseButton',39);tap(173,'Two');tap(202,'V');tap(249,'V')
        frames+=[103,136,167,191,236,281]
    elif name=='Ascent':
        tap(96,'Tab',15);tap(134,'W',40);tap(179,'E')
        frames+=[103,122,172,205]
    else:
        tap(94,'Tab',24);tap(128,'W',85);tap(186,'E',72)
        tap(223,'F',20)
        frames+=[107,147,188,229,267]
    for i in frames:
        readout(i,'AfterlightAge InStory InField InGallery ShowCameras FrameIndex SitePoint HintsHidden CleanView InTrial InSpace CanSync ThirdPerson Checkpoint')
        a[i].append('Shot filename=C%05d.png -nosuffix'%i)
    return frames[-1]+7,','.join(f'{k}:{cmd}'for k in sorted(a) for cmd in a[k]),frames
def run(o):
    maps=o.maps.split(',') if o.maps else LEVELS
    for name in maps:
        assert name in LEVELS+['Ascent']
        tag=o.label+name
        if (TESTS/tag/'audit.json').exists():
            old=read(TESTS/tag/'launch.json')
            assert old['revision']==o.rev and old['pack']==o.pack and old['size']==o.size
            checks=read(TESTS/tag/'audit.json')['checks']
        fields=survey(name)
        if not (TESTS/tag/'audit.json').exists():
            checks=launch(tag,'scenes',o.rev,pack=o.pack,live=False,hz=30,size=o.size,muted=True,study=(name,fields))
        assert checks['clean']and checks['isolated']and checks['images']==len(fields[2]),(tag,checks)
        data=read(TESTS/tag/'states.json')
        assert len(data)==len(fields[2])
        if name in SITE:
            assert [r['FrameIndex']for r in data if r['ShowCameras']]==list(range(8)),name
        if name=='Station07':assert any(r['InTrial']for r in data)
        if name in ('Drift','Transfer'):assert data[0]['InField']
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('label');p.add_argument('rev')
    p.add_argument('--pack');p.add_argument('--maps');p.add_argument('--size',default='1920x1080')
    run(p.parse_args())
