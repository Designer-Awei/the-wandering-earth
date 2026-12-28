"""Local evidence inventory and low-volume QA summary for 07A. No writes outside Reports/."""
from b4_numeric import *
E=W/'PolarShift_R4';P=B/'LiftIntake/Proof'
def receipt(p):
    assert p.is_file()and p.resolve().is_relative_to(W.resolve())
    return {'file':p.relative_to(W).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def portfolio():
    path1=B/'Checks/liftsuit-all.json';path2=B/'Checks/liftsuit-audit.json'
    first=read(path1);second=read(path2)
    assert first['status']==second['status']=='ok'
    enter,audit=first['data'],second['data']
    assert all(enter[k]==audit[k]for k in ('referencePose','model'))
    extras=[]
    active=read(Q/'Corrections/Applied.json')
    for candidate in sorted((B/'Checks').glob('liftsuit-*.json'),key=lambda f:f.stat().st_mtime):
        if candidate in (path1,path2):continue
        updated=read(candidate)
        if updated.get('status')!='ok':continue
        d=updated.get('data',{})
        if not all(d.get(k)==audit[k]for k in ('referencePose','model')):continue
        if 'lens'in d and d['lens']['sha']==active['Actions/FBX/SK_PS_Arctic07A_Lens.fbx']['staged']:
            enter['lens']=d['lens'];extras.append(receipt(candidate))
        if 'Board'in d.get('motion',{}) and d['motion']['Board']['sha']==active['Actions/FBX/AN_SH07A_Board.fbx']['staged']:
            enter['motion']['Board']=d['motion']['Board'];extras.append(receipt(candidate))
    assert enter['motion']['Board']['sha']==audit['clips']['Board']['source_sha']
    assert sha(E/'Content/TWE/Characters/SH/SKEL_SH_01_Cabin.uasset')==audit['referencePose']
    assert sha(E/'Content/Polar/Character/SK_PS_Arctic.uasset')==audit['model']
    expected={Path(enter[k]['asset']).name:enter[k]['sha']for k in ('suit','lens','yoke')}
    timing=read(SRC/'Timing.json')
    for k,m in audit['clips'].items():
        assert m['tracks']==70 and m['digits']==30 and m['frames']==timing[k]['steps']+1
        assert m['source_sha']==timing[k]['sha256']
        expected[timing[k]['asset']]=m['source_sha']
    source=[receipt(p)for p in sorted((SRC/'FBX').glob('*.fbx'))]
    assert len(source)==len(expected)==9
    assert all(expected[Path(p['file']).stem]==p['sha256'] for p in source)
    cooked=[receipt(p)for p in sorted((E/'Content/Polar/B4/Characters/SH07A').rglob('*.uasset'))]
    assert len(cooked)==19
    scripts=[receipt(Q/('b4_'+k+'.py'))for k in ('passenger','graph','assets','motion','bake','costume','apron','foam','measure')]
    return dict(engine=second['version'],project='PolarShift_R4/PolarShift.uproject',skeleton=audit['skeleton'],clips=audit['clips'],
        bodies=audit['bodies'],assays=[receipt(path1),*extras,receipt(path2)],source=source,editor_packages=cooked,logic=scripts)
def picture(p):
    with Image.open(p)as im:
        w,h=im.size;im.load()
        assert min(im.convert('RGB').getextrema()[0])<max(im.convert('RGB').getextrema()[0])
    return {**receipt(p),'size':[w,h]}
def sample(tag):
    name=tag.removeprefix('Team_');pref=REP/(tag+'.json')
    base=read(pref)['data'];sat=base['SH07']
    logs=[receipt(GEO/(tag+'.json')),receipt(pref)]
    def take(k):
        p=REP/(tag+'-'+k+'.json')
        logs.append(receipt(p));return read(p)
    parent=P/(name+'.json');result=read(parent);logs.append(receipt(parent))
    assert result['geometryCapture'][0]==tag and result['geometryCapture'][1]==base['frames']
    stats=take('frameaudit');poses=take('observe');inside=take('rim-0.0-0.0');touch=take('touch')
    anchors=take('anchors');offsets=take('offsets')
    assert 'replay_override'not in touch and touch['mode']=='seat_stages_1_to_6'
    tri={}
    for k in ('front','yoke','boots'):
        x=take(k+'-tri')
        tri[k]={'poses':len(x['frames']),'faces':x['faces'],'against':x['targets'],'pairs':len(x['overlap'])}
    tri['hands']={'poses':touch['frames'],'faces':touch['faces'],'against':touch['colliders'],'pairs':len(touch['contact'])}
    if (REP/(tag+'-cuffs.json')).is_file():
        cuff=take('cuffs');tri['cuff']={'poses':cuff['ticks'],'faces':cuff['faces'],'against':['SuitLatchL','SuitLatchR','SuitConfirmed'],'pairs':len(cuff['hits'])}
    grip={}
    for s in (2,6):
        for h in ('L','R'):
            samples=[min(p[-1].values())for p in touch['pads_mm']if p[1]==s and p[2].endswith(h)]
            if samples:grip[str(s)+h]={'n':len(samples),'mm_min_med_max':np.round(np.percentile(samples,[0,50,100]),4).tolist()}
    peaks={k:max(d[k][-1]for d in poses['poses'].values())for k in ('joints_mm','joints_deg','digits_mm','digits_deg')}
    lens={k:inside[k]for k in ('count','near_cm','aspect','step')}
    lens['projections']=len(inside['results'])
    return dict(sample=tag,rate=base['sample_hz'],source_options=result['options'],rendered=result['gpu'],acceptance=result['passed'],
        calibration={k:anchors[k]for k in ('seat_root_count','peak_root_displacement_mm','peak_root_rotation_matrix_element','peak_fastening_clock_error_s')},transitions=offsets['phase_boundary_peak_mm'],
        count=base['frames'],actors=sat['passengers'],neighbour=sat['neighbour'],rig=sat['components'],markers=stats,quality=poses['quality'],peak=peaks,
        fingers={k:x['motion']for k,x in poses['digits'].items()},validation=tri,minimum_sampled_pad_to_tongue_gap=grip,near_plane=lens,source=logs)
def main(tags):
    record=portfolio();record['captures']=[sample(k)for k in tags]
    folder=P/'Views'/next(row['sample'].removeprefix('Team_')for row in record['captures']if row['rendered'])
    names=['04_Seat','05_Lap','06_Half','07_Recoil','08_Coupling','09_Latched','10_Companion','12_V29_36','15_Lift','16_Release','17_Stand','18_Drift']
    record['views']=[picture(p)for p in [*[folder/(k+'.png')for k in names],*sorted(folder.glob('17b*.png'))] if p.is_file()]
    record['edits']=[receipt(Q/'Corrections'/s)for s in ('Applied.json','Sleeve/Readback.json','Boot/Readback.json')]
    assert len(record['views'])>=9
    record['method']=['Measured tick transforms matched against source-space linear skin and morph weights.',
        'No synthetic tongue rotation or fallbacks. Each triangle test uses sampled LOD 0, not pixel deformation.',
        'Hand contact uses every recorded stage 1 through 6 tick. Shoe, helmet and armor poses are sampled during risk windows.',
        'Grip is minimum vertex-to-triangle gap across fingers in mm per active tongue. Not a force measurement.',
        'The 16:9 projection test covers recorded cut-line vertices. It does not certify other screen ratios or undisplayed states.']
    save(REP/'PassengerEvidence.json',record)
    print(len(record['source']),len(record['editor_packages']),len(record['views']),len(record['captures']))
if __name__=='__main__':main(sys.argv[1:] or ['Team_Final30','Team_Final60'])
