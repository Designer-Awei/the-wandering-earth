"""Wall frame and GPU costs during the three bursts of a native UE controller pass.
Summarises standard B4 measurements. Original benchmark files are never edited.
"""
from pathlib import Path
import sys,re
base=Path(__file__).resolve().parents[1]/'Ground/B4'
sys.path.insert(0,str(base))
from desktop_report import profiles,sample
from play_native import read_rows,save,read,digest
def collect(token='APassage6'):
    p=base/'Game/BatteryDeck6'/token
    r=read(p/'result.json')
    assert not r['exc']and not r['missed'] and r['starts'].get('Orbit') and r['hz']==30
    launch=read(p/'launch.json')
    metadata=read(base/'Records'/r['guide']/'meta.json')
    assert metadata['trace_sha256']==r['artifacts']
    gun=read(p/'battery.json')
    assert all(gun['passed'].values())
    actual=read_rows(p/'trace.jsonl.gz')
    details={}
    stats=profiles(p,actual,r['shots'],r['hz'],launch['graphics'],r['observed'],details)
    post=read(p/'FrameTimes.json')
    assert stats['csv_sha256']==post['csv_sha256'] and stats['per_level']==post['per_level']
    anchor=r['starts']['Orbit']+r['offsets']['Orbit']
    windows=metadata['maps'][3]['station_battery']['activations']
    def field(a,b):
        selected=[i for i,x in enumerate(details['frames'])if anchor+a<=x<anchor+b and details['labels'][i]=='Orbit'and i not in details['removed']]
        assert selected
        return dict(start=a,stop=b,count=len(selected),stats={k:sample([details['ms'][i][k]for i in selected])for k in ['FrameTime','GPUTime']})
    hits=[field(x['fired']-21,x['arrived']+66)for x in windows]
    approach=field(60,windows[0]['fired']-21)
    volley=field(windows[0]['fired']-21,windows[-1]['arrived']+66)
    depart=field(windows[-1]['arrived']+66,r['starts']['Descent']-anchor-6)
    text=(p/'game.log').read_text('utf-8-sig',errors='replace').splitlines()
    alerts=[line[:245]for line in text if 'LogRenderer: Warning: [VSM]'in line]
    gc=set(int(m[1]) for line in text if (m:=re.search('CSVEvent "GC" \\[Frame ([0-9]+)\\]',line)))
    slow=[]
    for i,v in enumerate(details['ms']):
        if i in details['removed'] or details['labels'][i]!='Orbit' or v['FrameTime']<=33.334:continue
        f=details['frames'][i]
        state=next((y for y in reversed(actual[:i+1])if 'OnBastion'in y),{})
        slow.append(dict(frame=f,age=round((f-anchor)/r['hz'],4),gc=f in gc,previous_gc=(f-1)in gc,ms=v,
            seat=state.get('OnBastion'),fleet_over=state.get('FleetOver'),wave=state.get('RaidWave')))
    report=dict(origin=r['guide'],native=token,graphics=launch['graphics'],size=launch['size'],
       frameLog=digest(p/'FrameTimes.json'),csv=stats['csv_sha256'],detail=stats['interpretation'],excluded=stats['exclusions'],
       approach=approach,battery=volley,shots=hits,recovery=depart,over33=slow,visual_warnings=alerts)
    save(p/'FrameCost.json',report)
    for key,metrics in zip(['approach','battery',1,2,3,'depart'],[approach,volley,*hits,depart]):
        print(key,metrics['count'],{k:[v['median'],v['p95'],v['over33']]for k,v in metrics['stats'].items()})
    print(len(alerts),'VSM warnings')
if __name__=='__main__':collect(*sys.argv[1:])
