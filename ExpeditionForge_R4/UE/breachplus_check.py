"""Offline physical clearance checks for the three extra freight crew.
Run python -B UE/breachplus_check.py --map to also read the saved UE roster.
Add --pie after running host.py front:keys detour:keys --storybreach --pie --30.
The convex hull bounds all movements
between home, advance, side and brace, including changes of mind midway.
"""
from pathlib import Path
import argparse
import json
from math import dist,hypot
import rg_layout as plan

def turn(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def hull(points):
    def half(seq):
        chain=[]
        for p in seq:
            while len(chain)>1 and turn(chain[-2],chain[-1],p)<=0:chain.pop()
            chain.append(p)
        return chain[:-1]
    return half(sorted(points))+half(sorted(points,reverse=True))

def point_gap(a,b,p):
    dx,dy=b[0]-a[0],b[1]-a[1]
    if not (dx or dy):return dist(a,p)
    ratio=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
    return hypot(a[0]+ratio*dx-p[0],a[1]+ratio*dy-p[1])

def segments(poly,closed=True):
    return list(zip(poly,poly[1:]+(poly[:1] if closed else poly[:0])))

def segment_gap(a,b,c,d):
    if turn(a,b,c)*turn(a,b,d)<0 and turn(c,d,a)*turn(c,d,b)<0:return 0.
    return min(point_gap(a,b,c),point_gap(a,b,d),point_gap(c,d,a),point_gap(c,d,b))

def gap(poly,other,closed=True):
    e,f=segments(poly),segments(other,closed)
    if any(all(turn(a,b,p)>=0 for a,b in e) for p in other):return 0.
    if closed and any(all(turn(a,b,p)>=0 for a,b in f) for p in poly):return 0.
    return min(segment_gap(*side,*edge) for side in e for edge in f)

def clearances():
    bodies={i:hull([g.home,g.push,g.flank,g.hide]) for i,g in enumerate(plan.ENEMIES,1)}
    props={k:plan.polygon(x,y,w,d,r) for k,x,y,w,d,h,r in plan.solids()}
    for i in (8,9,10):
        area=bodies[i]
        yield i,dict(
            hull=min((gap(area,o),k) for k,o in props.items()),
            crew=min((gap(area,b),j) for j,b in bodies.items() if i!=j),
            guide=min(gap(area,path,False) for path in (plan.DOG_MAIN,plan.DOG_SIDE)),
            main=gap(area,plan.MAIN_PATH,False),
            side=gap(area,plan.SIDE_PATH,False),
            wall=gap(area,plan.outline()+plan.outline()[:1],False))

CHECKS=Path(__file__).resolve().parents[1]/'Checks'

def geometry():
    assert plan.WAVE_ENDS==(5,8,10)
    assert len(plan.PHASE_OFFSETS)==len(plan.ENEMIES)
    assert plan.ENEMIES[3].team==2
    assert plan.ENEMIES[4].team==2
    # Distances in cm. Ground Warden radius 34 and Pilot radius 38.
    # rg_tactics additionally reserves 133 cm around the escort.
    for i,c in clearances():
        assert c['hull'][0]>34 and c['crew'][0]>68 and c['wall']>34,(i,c)
        assert c['guide']>=133 and min(c['main'],c['side'])>72,(i,c)
        print('slot %d: prop %.1f, crew %.1f, guide %.1f, main %.1f, detour %.1f cm' %
              (i,c['hull'][0],c['crew'][0],c['guide'],c['main'],c['side']))

def report(tag):
    path=CHECKS/(tag+'.json')
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    assert data['status']=='ok',(tag,data['status'],data.get('exc'))
    return data['data']

def validate_map():
    data=report('breach-reinforce')
    assert data['map']=='/Game/Polar/Maps/L_Breach'
    roster=data['ground']['roster']
    assert len(roster)==len(plan.ENEMIES)
    for i,(record,unit) in enumerate(zip(roster,plan.ENEMIES),1):
        assert record['slot']==i and record['team']==unit.team,record
        assert dist(record['location'][:2],unit.home)<.75,record
        assert abs(record['first_look']-unit.delay)<.001,record
    print('Map reload: %d unique slots, opening team %s' % (len(roster),
          [x['slot'] for x in roster if x['team']==1]))

def validate_graphs():
    # Read graphs exported back out of the compiled Blueprints. A generator
    # can write the new source and still fail before saving its result.
    hud='hud-bscode' if (CHECKS/'hud-bscode.json').is_file() else 'hud'
    for blueprint,task,minimum in [('Pilot','player',3),('Visor',hud,2)]:
        report(task)
        graph=CHECKS.parent/'Data'/'Logic'/('BP_PS_'+blueprint+'.graph.txt')
        text=graph.read_text(encoding='utf8')
        refs=[text.count('BP_PS_Relay.DockGuard%d`'%i) for i in range(1,len(plan.ENEMIES)+1)]
        assert min(refs)>=minimum and len(set(refs))==1,(blueprint,refs)
        if blueprint=='Pilot':
            for phase in plan.WAVE_ENDS:
                assert '(>= (`self.OfflineCount`) %d)'%phase in text,phase
            assert '(`self.OfflineCount`)) 10.0)' in text
        print(blueprint+': %d references per ground slot in UE readback'%refs[0])

def validate_pie(tag,side):
    d=report(tag)
    assert d['test']==('detour' if side else 'front') and d['arg']=='keys'
    assert Path(d['project']).resolve()==CHECKS.parents[1]/'PolarShift_R4',d['project']
    checks=d['assertions']
    required={'native_controls','squad_order','squad_counts','squad_bindings','spawns',
              'machine_links','guard_fire','arrived','resolution','safe'}
    assert required<=set(checks) and all(v is True for v in checks.values()),(tag,checks)
    assert d['squad_counts']==[5,3,2] and d['actors']==len(plan.ENEMIES)
    assert d['reach'] and d['gate'] and d['step']==3 and not d['lost'] and d['life']>0
    assert d['side']==side and d['losses']==(0 if side else len(plan.ENEMIES))
    assert bool(d['clear'])!=side and (not side or d['total']==0)
    active=[i for i,g in enumerate(plan.ENEMIES,1) if g.team==1 and d['seen'][i-1]>0]
    if not side:assert len(active)==5,('First team never fully appeared',active)
    print('%s: %d resolved, %d opening contacts seen, %.1f life, %.1fs, gate ready' %
          (tag,d['losses'],len(active),d['life'],d['seconds']))
    print('Radio transitions:',[(event['seconds'],event['code']) for event in d['voice_events']])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map',action='store_true')
    parser.add_argument('--graphs',action='store_true')
    parser.add_argument('--pie',action='store_true')
    args=parser.parse_args()
    geometry()
    if args.map or args.pie:validate_map()
    if args.graphs:validate_graphs()
    if args.pie:
        validate_pie('front-keys',False)
        validate_pie('detour-keys',True)

if __name__=='__main__':main()
