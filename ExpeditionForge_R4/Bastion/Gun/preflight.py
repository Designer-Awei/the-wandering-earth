"""Read-only checks against the authored geometry, run without UE or a renderer.
The optional --main checks the last official host.py logs as well.
"""
from palette import *
import math,re
def geometry():
    m=read(OUT/'Manifest.json');fbx=read(LOG/'FBXReadback.json')
    assembly=read(LOG/'Assembly.json')
    assert set(m)==set(ref.MESHES)==set(fbx)
    assert assembly['assembly_sha256']==sha(OUT/'Bastion.blend')
    assert len(assembly['parts'])==len(ref.PARTS)==15 and len(m)==10
    assert assembly['animation']['max_analytic_error_mm']<.001 and assembly['animation']['hand_grip_offset_error_mm']==0.
    report=read(LOG/'Suspension.json')
    assert not report['grip_glove_pairs'] and len(report['press'])>=21
    assert not any(q['handle_case_pairs'] or q['glove_case_pairs']for q in report['press'])
    assert report['minimum_sampled_gap_mm']>.50
    assert len(assembly['images'])==17
    assert all(i['file'].startswith('//') and ':'not in i['file'] for i in assembly['images'])
    for key,source in m.items():
        own=fbx[key]
        assert own['sha256']==source['sha256']==sha(OUT/source['file']),key
        assert own['uv']==source['uv'] and own['slots']==source['slots']
        assert own['vertices']==source['vertices'] and own['triangles']==source['triangles']
        assert own['bounds_mm']<.001 and min(own['min_basis_lengths'])>.9999
        if key=='BGGloves':continue
        bake=read(LOG/'SurfaceBake.json')[key]
        assert bake['raw']==sha(TMP/(key+'.npz')) and bake['bake']==sha(TMP/('AO_'+key+'.npz'))
    for n,r in read(LOG/'Paint.json').items():assert r['sha256']==sha(OUT/n)
    for n,item in read(LOG/'TravelMatrix.json').items():
        if n=='incidents':assert not item
    assert not read(LOG/'GloveBasis.json')['short_bitangents']
    assert all(v['intersecting_triangle_pairs']==0 and .0<v['closest_vertex_to_surface_mm']<1. for v in assembly['contacts'].values())
    return m
def verify(check,m):
    r=read(check)
    assert r['status']=='ok' and r['data']['check_only'] and len(r['data']['models'])==len(m)
    for k,p in r['data']['models'].items():
        assert p['source_sha256']==m[k]['sha256']
        assert p['render_triangles']==m[k]['triangles']
        assert sorted(p['slots'])==sorted(m[k]['slots'])
        assert p['bounds_mm']<.001
def camera():
    access=read(LOG/'AccessGate.json')
    regular=sum(v['accepted_paths']['with_reverse']['accepted']for v in access['waves'])
    assert not any(v['accepted_paths']['with_reverse']['intersections']for v in access['waves'])
    selected=[case for w in access['waves']for case in w['exit_variants'].values()if case['quick_exit_s']==.35]
    assert not any(case['with_reverse_hits']for case in selected)
    early=sum(c['with_reverse_admitted']for c in selected)
    margin=[r for w in read(LOG/'SightMargin.json')['waves']for r in w]
    assert not any(r['hits'] for r in margin)
    return dict(regular=regular,early=early,margin=sum(r['traces']for r in margin))
def docs():
    s=(D/'README.zh.md').read_text('utf8')
    for link in re.findall(r'\]\(([^)]+)\)',s):
        assert (D/link).exists(),link
    for f in D.glob('*.py'):compile(f.read_text('utf-8-sig'),f.name,'exec')
if __name__=='__main__':
    m=geometry();tested=camera();docs()
    check=LOG/'UE5_9_V3_check.json'
    if check.is_file():verify(check,m)
    else:print('Source check only. Latest V3 host.py evidence is still pending.')
    if '--main'in sys.argv:
        verify(B/'Checks/bastionart-check.json',m)
        for job in ('BGCockpit_BGHandles','check'):
            log=(B/'Logs'/('bastionart-'+job+'.log')).read_text('utf-8-sig',errors='ignore')
            assert 'Success - 0 error(s), 0 warning(s)' in log
        print('Main host.py checks matched')
    print('PASS',len(m),'meshes',len(ref.PARTS),'components',tested)
