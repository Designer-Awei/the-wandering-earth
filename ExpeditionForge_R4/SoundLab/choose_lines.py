"""Audited pickup sessions. Qwen synthetic outputs carry varying pre-roll and release times."""
from cast import D,matrix
import json
analysis=json.loads((D/'Notes/ASR.json').read_text('utf8'))
s={}
def select(k,source,**kwargs):
    s[k]=dict(source=source,**kwargs)
def selectops():
    select('Sun','VD/D11',start=0,end=3.87,exclude=[[1.533,1.715]],lead=.062,tail=.127)
    select('Home','VD/D11',start=4.245,end=8.745,exclude=[[5.16,5.357],[6.964,7.107]],tail=.124)
    select('Radio','VD/D01',start=0,lead=.099,tail=.172)
    for k,m in matrix.items():
        if m['role']!='OPS' or k in s:continue
        take='Ops/'+k
        a=analysis.get('Takes/'+take+'.wav')
        if not a:continue
        cap=m['max_seconds']
        opening=k in ('Attack','Burn','BaseAlert','WaveOne','Homeway')
        pre=.164 if opening else .114
        st=max(a['start']-pre,0)
        tail=.133 if k not in ('Follow','Lift') else .108
        n=a['seconds']-st
        pace=min(1,max(.946,(n+.003)/(cap-tail-.02)))if n>2. else 1.
        select(k,take,start=round(st,4),tail=tail,pace=round(pace,4))
    s['Burn'].update(start=.452,exclude=[[1.35,2.155],[3.207,3.398]],pace=1.006)
    select('Unload','02/UnloadA',start=.027,pitch=.989,exclude=[[.811,.915],[1.649,1.811]],tail=.128)
    s['Carry'].update(start=.624,pace=.908)
    s['Attack'].update(start=.388,pace=.954)
    select('WaveOne','Ops3/WaveOneC',start=.572,tail=.155,text='小心，舱外来了一队！')
    select('HeavyOpen','Ops2/HeavyOpenA',start=.272,tail=.139,text='护盾破了！快！打反应堆！')
    select('ClearRescue','Ops2/ClearRescueA',start=.081,tail=.144,text='航道通了。看灯，去把人接回来。')
def alert():
    select('Attack','Ops/Attack',start=.466,pace=1.,tail=.158,
        first_lift=[1.067,1.063],shading=[[0,1.33],[.317,2.71],[.755,1.92],[1.,0.],[1.78,.24],[2.4,.0]],
        breath_layer=['02/AttackB',.22,.57,.906,.929,-18.7])
def selectcrew():
    select('Distress','02/DistressE',start=.018,lead=.074,exclude=[[.551,.682],[1.178,1.306],[2.644,2.78]],pitch=.984,tail=.104)
    select('Bridge','01/BridgeA',start=.006,lead=.03,tail=.128,text='桥……桥断了！我在对面的维护舱！')
    select('Door','05/DoorB',start=.012,tail=.176,exclude=[[1.19,1.562]],pitch=.986)
    select('Ready','05/ReadyA',start=.008,tail=.176)
    select('Arc','05/ArcB',start=.008,tail=.176)
    select('Inside','05/InsideA',start=.008,tail=.176,exclude=[[1.204,1.322]])
    select('Crew','04/CrewC',text='看见你了！我……我在这儿！',start=.014,pitch=.989,tail=.128)
    select('Linked','04/LinkedD',text='拉住了。走！',start=.008,pitch=1.018,tail=.126)
    select('Passenger','03/PassengerD',start=.002,pitch=1.012,tail=.159)
def build():
    selectops()
    selectcrew()
    import sys
    if 'flat'not in sys.argv:alert()
    for name in ('LockedPA','LockedAttack'):
        path=D/'Notes'/(name+'.json')
        if path.exists():s.update(json.loads(path.read_text('utf8')))
    (D/'Notes/Selection.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':build()
