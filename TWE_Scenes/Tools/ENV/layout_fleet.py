"""Re-use ICE-01 wheel components on the opposite service road."""
from ue_levels import *
def service(s):
    # The left apron is physically separated from the driveable lane.
    stage={}
    code='ICE-01'
    for item in s.data[code]['instances']:
        if item.get('zone')!='Fleet':continue
        name=item['label']
        key=item['key']
        parent=stage.get(item['parent'])
        t=dict(p=item['p'],q=item['q']) if parent else dict(p=(109.311,6.711,0.),yaw=180.)
        actor=s.part(code,key,**t,label=name,folder='31_Quarry/N37',move=True,parent=parent)
        stage[name]=actor
    root=stage['ServiceDeck']
    for side in (-1.,1.):
        d=str(int(side))
        s.lamp('N37_Fog_'+d,(17.146,2.175*side,4.977),(1.,.648,.302),1077,38.,(42.,2.708*side,.142),24,.17,False,root,1.771)
        s.lamp('N37_Approach_'+d,(17.091,2.208*side,4.967),(1.,.607,.274),52.,4.46,soft=.141,parent=root,scatter=6.2)
        for j,x in enumerate((7.68,-1.216,-10.181)):
            s.lamp('N37_Sill_'+d+'_'+str(j),(x,3.397*side,3.021),(1.,.566,.217),18.1,5.1,(x-1.464,3.302*side,0.),56,.127,False,root,.25)
    # Four-panel work lamps. Keep the shadow budget for the cross-light.
    for j,(x,y,facing) in enumerate(((87.181,1.189,1.),(117.07,-.136,-1.))):
        bulb=(x+.96*facing,y+.396,9.809)
        s.lamp(f'MastKey_{j}',bulb,(1.,.69,.416),5311.,42.,(x+12.413*facing,3.78,2.331),49,.613,True,scatter=2.014)
        s.lamp(f'MastDiff_{j}',(x,y,9.027),(.696,.819,1.),2729.,27.,(x+4.*facing,-3.279,1.63),61.,.768,False,scatter=1.724)
        s.lamp(f'MastGlow_{j}',(x-.814*facing,y,10.18),(1.,.657,.349),362.,7.93,soft=.369,scatter=6.73)
    s.camera('ServiceLane',(92.61,-.587,1.241),(119.17,-.051,2.88),68)
    s.camera('Staging',(90.163,-6.381,4.72),(110.141,4.648,4.481),88)
    s.camera('Dump',(83.231,-11.703,3.428),(106.314,6.394,6.443),61)
    s.camera('Bell',(130.757,-.947,1.379),(90.957,-.361,2.342),65)
    s.camera('Apron',(77.416,-9.218,2.141),(100.353,6.704,4.081),54)
    s.camera('Unload',(101.983,-11.243,2.163),(108.671,6.713,5.447),93)
    s.camera('Tandem',(84.934,-1.217,1.126),(96.682,4.617,3.784),71)
    s.camera('Jacks',(100.31,-3.894,1.852),(105.42,3.538,3.895),63)
    s.camera('Turnout',(83.944,16.362,9.779),(107.562,-.739,4.342),74)
    s.camera('Couloir',(80.154,.564,1.418),(99.683,.316,2.915),64)
    s.camera('Parks',(75.683,-10.461,1.349),(100.37,.691,3.466),48)
    s.camera('ConvoyRear',(137.719,-11.861,4.139),(113.738,5.275,4.174),54)
def raise_bed(pose,angle):
    import quarry
    pose.move('Hopper',angles=(angle,.0,.0))
    for d,key in ((-1,'R'),(1,'L')):
        a,b,pitch,span=quarry.joint(d,angle)
        pose.move('Sleeve_'+key,pt=a,angles=(degrees(pitch),0.,0.))
        pose.move('Piston_'+key,pt=b,angles=(degrees(pitch)-180.,0.,0.))
