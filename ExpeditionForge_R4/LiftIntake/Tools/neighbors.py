"""Compare live UE world exports for neighboring playable maps.
No edits or writes outside of proof reports.
"""
from run_lift import *
def verify(s0,s1):
    a=read(PROOF/(s0+'.json'));b=read(PROOF/(s1+'.json'))
    assert a['level']==b['level'] and a['status']==b['status']=='ok' and a['project']==b['project']
    r=dict(original=s0,current=s1,world=a['level'],oldCount=len(a['actors']),newCount=len(b['actors']))
    r['equal']={k:b[k]==a[k] for k in ('classes','game','env')}
    r['equal']['originalLamps']=all(v==b['lamps'].get(k)for k,v in a['lamps'].items())
    r['newLamps']=newlights={k:v for k,v in b['lamps'].items() if k not in a['lamps']}
    r.update(lamps=len(b['lamps']),env=len(b['env']),dangling=b['missing'],redirects=b['redirect'])
    r['created']=created={k:v['label']for k,v in b['actors'].items()if k not in a['actors']}
    r['changed']=changed={k:v['label']for k,v in a['actors'].items()if k not in b['actors']or v!=b['actors'][k]}
    r['retired']=prev=[k for k,v in a['actors'].items()if v['label']in {'PS07_Lift07_OrbitalCabin','PS07_Tether_A','PS07_Tether_Guys','PS07_Ribbon','PS07_LiftHull','PS07_Clamp'}]
    r['meshes']=len(b['actual'])
    r['changedComponents']=comps={k:sorted(j for j,t in v.items()if b['actual'].get(k,{}).get(j)!=t) for k,v in a['actual'].items()if k not in b['actual']or v!=b['actual'][k]}
    r['newLayers']=len([k for k in b['actual']if k not in a['actual']])
    r['noRemovals']=set(a['actors'])<=set(b['actors'])and set(a['actual'])<=set(b['actual'])
    r['noBrokenLinks']=not r['dangling']and not r['redirects']
    base=all(r['equal'].values())and r['noRemovals']and r['noBrokenLinks']
    if a['level'].endswith('/L_Orbit'):
        added=[b['actors'][k]for k in created]
        arrivals=[v for v in b['actors'].values()if 'PS_B4_MOORING'in v['tags']]
        dock=read(B/'Checks/b4dock.json')['data']
        audit=read(PROOF/'CollisionLayer.json')
        lightnames={k.split('/')[0]for k in newlights}
        assert lightnames==set(audit['fill']) and set(prev)==set(audit['retired'])
        assert {b['actors'][k]['label'] for k in lightnames}=={'PS07_Moor_Crown0','PS07_Moor_Crown1'}
        r['dock']=dict(handles=len(arrivals),geometry=dock['spawned'],collision=len(audit['collision']),localLamps=len(audit['fill']),materials=dock['slots'])
        r['verifiedBerth']=audit['status']=='ok'and set(created)==set(audit['geometry'])|set(audit['collision'])|set(audit['fill'])
        base=base and r['verifiedBerth']
        r['originalsPreserved']=set(changed)<=set(prev) and all(k.split('/')[0]in prev for k in comps)
        r['unique']=sum(t['class'].endswith('.PlayerStart')for t in b['actors'].values())==1 and not any('ENV_Ascent'in t['tags']for t in b['actors'].values())
        r['ok']=base and len(added)==len(arrivals)==dock['handles']and all('PS_B4_MOORING'in v['tags']for v in added)and len(prev)==dock['archived']and r['originalsPreserved']and r['unique']
    else:r['ok']=base and not(created or changed or comps or r['newLayers']or newlights)
    print(a['level'],r['ok'],len(created),len(changed),len(comps),r['equal'])
    return r
if __name__=='__main__':
    results=[verify(k,l)for k,l in [('HallLayer','AdjacentHall'),('Moorings','AdjacentOrbit'),('ReturnLayer','AdjacentReturn')]]
    write(PROOF/'Neighbors.json',dict(levels=results,passed=all(b['ok']for b in results)))
    assert all(b['ok']for b in results)

