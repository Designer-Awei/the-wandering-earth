"""Three local continuations of the 07 recoil beat. Solve the soles and glove
constraints against the retarget rest mesh, including the heel of the pack.
Metres, Y aft. Neither the collision capsule nor the story clocks are animated.
"""
from motion import *
DATA=dict(np.load(P/'QA/A_rest.npz'))
SETTINGS={
 # lateral shift, hip setback, seated height, spine, helmet, arms, boot projects
 1: ((-.038,.414,.145),(-68.,14.,-5.,-44.,21.),(-.64,.195,.035),(.452,.323,.046),
     (42.,-41.,36.),(-14.,14.,-31.),((.191,-.368,-46.,20.),(-.268,-.142,-19.,-51.)), -19.),
 2: ((.181,.367,.149),(11.,-25.,-61.,31.,-38.),(-.295,-.22,.157),(.552,.022,.036),
     (29.,-6.,34.),(8.,23.,-62.),((.369,-.122,-23.,47.),(-.171,-.352,-31.,-15.)), 25.),
 3: ((-.113,.424,.139),(36.,31.,17.,66.,34.),(-.504,-.199,-.011),(.261,-.412,.266),
     (8.,11.,18.),(-44.,5.,-28.),((.201,-.285,-31.,34.),(-.33,-.114,-11.,-35.)), 12.)}
def settle_target(mode,t,boots,hip,tilt,yaw,sway,neck,view,move,left,tool,lf):
    hp,torso,down,rest,held,palm,feet,_=SETTINGS[mode]
    q=ease(t,.216,.648)
    j=ease(t,.193,.535)
    fall=ease(t,.412 if mode==1 else .289,.774 if mode==1 else .698)
    pitch,swing0,lateral,flex,twist=torso
    shift=vr(hp)-vr([.076,.451,.133])
    hip+=shift*q
    # Tend towards the new area of support before the centre of gravity drops.
    for s,(a,b,c,d) in zip(('l','r'),feet):
        f=boots[s];p=f[0]
        s0=ease(t,.219,.656 if s=='r' else .748)
        p[0]=blend(p[0],a,s0);p[1]=blend(p[1],b,s0)
        f[1]=blend(f[1],c,s0);f[2]=blend(f[2],d,s0)
    if mode==1:
        # A short rebound at the shoulders. The knees relax on different beats.
        settle=bump(t,.723,.788,.873)*3.18
        pitch-=settle;flex+=7.4*bump(t,.765,.835,.929)
        sway-=5.8*bump(t,.292,.521,.652)
    elif mode==2:
        lateral-=2.5*bump(t,.594,.716,.838);flex+=5.1*bump(t,.655,.791,.884)
    else:
        pitch+=7.*bump(t,.592,.705,.871);twist-=13.*bump(t,.484,.675,.873)
    # The hands keep a little independent follow-through.
    move=blend(move+shift*q,hip+vr(down),ease(t,.334,.78))
    left=blend(left+shift*q,hip+vr(rest),ease(t,.305,.746 if mode!=3 else .825))
    return (hip,blend(tilt,pitch,fall),blend(yaw,swing0,j),blend(sway,lateral,fall),
        blend(neck,flex,fall),blend(view,twist,fall),move,left,
        blend(tool,vr(held),fall),blend(lf,vr(palm),fall))
def support(p,mode,hip,f,tilt,yaw,sway):
    if mode==3:return
    # Lower spine and pelvis pick up the turn and preserve the length of the back.
    q=ease(f,.38,.724)
    a=-78 if mode==1 else -31
    p.set('pelvis',amount(p.orient['pelvis'],RZ(rad(yaw*.5))@RX(rad(a))@RY(rad(sway*.49)),q),hip)
    for n,d in zip(('spine_01','spine_02','spine_03'),(1.,.62,0.)):
        r=RZ(rad(yaw*(1.-.37*d)))@RX(rad(tilt-(7.*d if mode==1 else 8.*d)))@RY(rad(sway*(1.-.1*d)))
        p.set(n,amount(p.orient[n],r,q))
def plant_ground(p,t,mode):
    # Keep IK and the held prop in the same frame after yaw. The take-up turn is
    # centred on the planted heel; use pelvis for the secondary roll only.
    q=ease(t,.138,.651)
    origin=vr([.06 if mode==2 else -.09,.062,0.])
    heading=RZ(rad(SETTINGS[mode][-1]*q))
    for b in p.pos:
        if b not in ('root','rig_base'):
            p.pos[b]=origin+heading@(p.pos[b]-origin)
            p.orient[b]=heading@p.orient[b]
    for k in ('pod','tool'):
        p.info[k]=(origin+heading@(vr(p.info[k])-origin)).tolist()
        p.info[k+'_axis']=(heading@vr(p.info[k+'_axis'])).tolist()
    posed=deform(p,DATA)
    p.info['ground']=round(float(posed[:,2].min())*1000,3)
    p.info['contact']=str(DATA['names'][DATA['weights'][posed[:,2].argmin()].argmax()])
def frames(mode):
    import cutpose
    from cutpose import frame_at
    # All three alternatives begin at the existing sampled pose and end at
    # exactly 50/30 game seconds. The releases finish on three different beats.
    rows=[]
    for i in range(51):
        t=i/50.;phase=[0.,.032,-.023,.016][mode]*math.sin(t*math.pi)
        rows.append(frame_at('D17Fall',50*min(1.,t+phase),mode))
    return rows
if __name__=='__main__':
    for key in SETTINGS:
        poses=frames(key)
        print(key,'limb_error',round(max(abs(v)for p in poses for v in p.err.values())*1000.,3),
            'floor',min(p.info['ground']for p in poses),'end',poses[-1].info['ground'],
            'head',np.round(poses[-1].pos['head'],2),'wrist',
            [round(max(p.info['wrist_bend_'+s] for p in poses),1)for s in ('l','r')])
        print([(i,o.info['ground'],o.info['contact'])for i,o in enumerate(poses)if o.info['ground']<-.5 and i%3==0])
