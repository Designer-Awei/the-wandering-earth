"""Seal a game candidate with the proven cut. QA drives copies, not a personal save.
The receipt records old file hashes for rollback. Publication is a separate step.
"""
from cabin import *
from candidate import VID,delta,copy_verified,write,saves,check_closed
from revision60 import publish
W=B.parent
CUT=C/'Delivery/Glide'
MOVIE='Afterlight_Glide.mp4'
HELPERS={'ps_probecontact','ps_auditdock','ps_clearance','ps_checkaudio','ps_obstacles','ps_traceground','ps_sceneshot','qa_catwalk','ps_decklens','qa_lantern'}
SOURCES=set('b4_rider berth_rows bs_hud cadence field_hud operation pilot ps_afterlight ps_aisle ps_cabinset ps_hull ps_lift ps_player ps_response ps_salvage ps_trip relief_link response_hud rg_front rider_motion rv_marks story storyhud storylift storymix storyorbit suit_cues vacuum'.split())
def roles():
    libs=['B4/Gameplay/LFT/BP_LFT_Traveller','Cinematics/S_PS_Afterlight','Logic/T_PS_Response']
    libs+=['Audio/S_PS_'+x for x in ['DentD','DentV','Reel22','VoiceSafety']]
    libs+=['Hardware/Finish/M_PS_'+x for x in ['ContactEdge','EscortEdge']]
    libs+=['Logic/BP_PS_'+x for x in ['Climber','Pilot','Rescue','Visor']]
    libs+=['Motion/Clips/CV_PS_Aisle_'+x for x in ['Egress','Face','In','Out','Return','SuitIn','SuitOut']]
    libs+=['StationContact/'+x for x in read(QB/'Checks/hull-check.json')['data']['groups']]
    maps=['B4/Maps/Levels/L_LFT','Maps/L_Breach','Maps/L_Descent','Maps/L_Orbit']
    return {LIVE.name+'/Content/Polar/'+s+'.uasset' for s in libs}|{LIVE.name+'/Content/Polar/'+s+'.umap'for s in maps}|{LIVE.name+'/'+VID}
UI_SOURCES=set('ps_glass ps_hud ps_liftpanel glass_kit glass_watch glass_flight glass_orbit glass_director ap_mount qa_bastion'.split())
UI_ASSETS={LIVE.name+'/Content/Polar/'+n+'.uasset' for n in ['Logic/T_PS_Instrument','B4/Gameplay/LFT/BP_LFT_CabinHUD','Logic/BP_PS_Bastion','Logic/T_PS_Guide','Logic/T_PS_Folio']}
def scripts():return {B.name+'/UE/'+s+'.py'for s in SOURCES}
def sidecars():
    for sub in ('Data/Logic','SoundLab/Cockpit','Art/Flight'):
        for p in sorted((QB/sub).glob('*')):
            if not p.is_file():continue
            rel=p.relative_to(SUPPORT).as_posix()
            if p.suffix.lower()in {'.txt','.wav','.png','.json'} and publish.hashed(W/rel)!=digest(p):yield rel
def media(draft):
    out=C/'Delivery/Blue' if draft else CUT
    d=read(out/'Delivery.json')
    for n in (VFILE,'Afterlight_60.mp4','Afterlight_Blue.mp4'if draft else MOVIE):
        assert d[n]['picture']['frames_read']==3240 and d[n]['clock']['gaps']==0 and d[n]['hash']==digest(out/n)
    assert digest(out/AUDIO)==d[AUDIO]['hash']==read(key('BatteryVector01')/'freeze.json')['afterlight']['proof']['raw']
    if not draft:assert read(out/'Crane.json')['negative']['camera']==digest(C/'crane.py')
    target=QE/VID
    if digest(target)!=d[VFILE]['hash']:
        assert not draft and digest(target)==digest(C/'Delivery/Blue'/VFILE)
        copy_verified(out/VFILE,target)
    file=QB/'UE/ps_afterlight.py'
    s=file.read_text('utf8')
    if not draft and 'Delivery/Blue'in s:
        assert s.count('Delivery/Blue')==1
        file.write_text(s.replace('Delivery/Blue','Delivery/Glide'),encoding='utf8')
    assert 'Delivery/'+out.name in file.read_text('utf8')
    return {'verified':not draft,'dir':out.name,'movie':digest(target),'sound':d[AUDIO]['hash'],'check':digest(out/'Delivery.json')}
def snap(tag,draft=False):
    check_closed()
    assert re.fullmatch('BatteryFlight[A-Za-z0-9]+',tag)
    proof=media(draft)
    parent=key(BASE_TAG);before=read(parent/'freeze.json')
    slots=saves()
    root=key(tag)
    assert not(root/'freeze.json').exists()or 'flight'not in read(root/'freeze.json')
    inp=signature(QE)
    change=set(delta(before['inputs'],inp))
    expected=roles()
    if '--glass'in sys.argv:
        SOURCES.update(UI_SOURCES)
        expected.update(UI_ASSETS)
        for n in ['glass-plate','liftpanel-glass','bastion-register','hud-bscode']:
            assert read(QB/('Checks/'+n+'.json'))['status']=='ok'
    assert change==expected,change^expected
    actual={p.relative_to(SUPPORT).as_posix()for p in (QB/'UE').glob('*.py')if p.stem not in HELPERS and digest(p)!=before['scripts'].get(p.relative_to(SUPPORT).as_posix())}
    assert actual==scripts(),actual^scripts()
    for n in ('response-ui','hud-bscode','player-AfterlightB4','salvage-secure','cabinset-check','aisle-main','lift-rows','trip-rows','hull-check'):
        assert read(QB/('Checks/'+n+'.json'))['status']=='ok'
    assert signature(LIVE)==before['inputs'] and all(digest(W/k)==h for k,h in before['scripts'].items())
    if not root.exists():revision(tag,LIVE)
    info=read(root/'freeze.json')
    assert info['inputs']==before['inputs']and info['scripts']==before['scripts']
    extra=set(sidecars())
    prior={k:publish.hashed(W/k)for k in extra}
    for rel in sorted(change|actual|extra):
        assert (root/rel).resolve().is_relative_to(root)
        copy_verified(SUPPORT/rel,root/rel)
    info['inputs']=inp
    info['scripts'].update({p:digest(root/p)for p in actual})
    info['sidecars']={p:digest(root/p)for p in sorted(extra)}
    info['flight']=dict(at=publish.stamp(),media=proof,base=BASE_TAG,prior=prior,assets=sorted(change),source=sorted(actual))
    assert signature(root/LIVE.name)==inp and all(digest(root/k)==h for k,h in info['scripts'].items())
    assert saves()==slots
    write(root/'freeze.json',info)
    print('Sealed',tag,len(inp),'inputs',len(change),'assets',len(actual),'scripts',len(extra),'support files',outname(proof),flush=True)
def outname(proof):
    return 'roll '+proof['dir']
if __name__=='__main__':
    if sys.argv[1]=='make':snap(sys.argv[2],'--draft'in sys.argv)
    else:raise ValueError(sys.argv)
