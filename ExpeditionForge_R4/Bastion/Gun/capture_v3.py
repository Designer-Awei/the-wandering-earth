"""Copy the two main host.py report fragments for offline engineering review.
The caller reads these files only after the real UE validation run has finished.
"""
from palette import *
import shutil
def main():
    manifest=read(OUT/'Manifest.json')
    evidence={'revision':'V3','assembly':len(ref.PARTS),'meshes':len(manifest),'tests':{}}
    assert len(manifest)==10 and len(ref.PARTS)==15
    for key in ('BGCockpit_BGHandles','check'):
        tag='bastionart-'+key
        data=read(B/'Checks'/(tag+'.json'));body=data['data']
        assert data['status']=='ok' and body['assembly']==15
        names=sorted(manifest if key=='check' else key.split('_'))
        assert sorted(body['models'])==names
        for k,row in body['models'].items():
            assert row['source_sha256']==manifest[k]['sha256']
            assert sorted(row['slots'])==sorted(manifest[k]['slots'])
            assert row['render_triangles']==row['source_triangles']==manifest[k]['triangles']
            assert row['bounds_mm']<.001
        text=(B/'Logs'/(tag+'.log')).read_text('utf8',errors='replace')
        line=next(s for s in text.splitlines() if 'Success - 0 error(s), 0 warning(s)'in s)
        assert 'nearly zero'not in text
        evidence['tests'][key]={'summary':line,'version':data['version'],'names':names,
            'bound_error_mm':max(row['bounds_mm']for row in body['models'].values())}
        save(LOG/('UE5_9_V3_'+key+'.json'),data)
    evidence['counts']={k:sum(manifest[z]['triangles'] for _,_,z,_ in ref.PARTS if z!=skip)
          for k,skip in [('all',None),('without_gloves','BGGloves')]}
    for k,m in read(LOG/'Paint.json').items():
        assert sha(OUT/k)==m['sha256']
    evidence['materials']=read(D/'Preserved/V2.1/Reports/Verification.json')['materials']
    print(evidence['tests'])
    save(LOG/'Verification.json',evidence)
if __name__=='__main__':main()
