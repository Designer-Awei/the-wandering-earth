"""A single world label. The main character and the B4 passenger both use this projection.
Project the real anchor through the current camera. Measure from the traveller,
so looking round or switching to a chase camera cannot change a distance.
"""
from sector import *
INDEX=read(B/'Art/Flight/Field.json')
TEXTURE=GAME+'/T_PS_Field'
TAGS=('Hall','Cross','Bed','Truck','Port','DoorB4','OutboundSeat','Airbridge','Gate','SealPoint',
      'StationGun','Contact','HomeDoor','ReturnCar','Pilot','BurnPoint','SkyMap','Target','LinkNode','Reactor',
      'Dock','Head','Engine','In','Aisle','ReturnDoor','Parking','GateUp','Path','ToSign','Watch','Drone',
      'InboundSeat','Overlook','SideEntry','IceRoad','BayRoad','Fork','UpperRamp','Yard','FirstPanel',
      'SecondPanel','CrossWind','PitStop','BlackIce','CanalExit','MergePoint','LockExit','Opponent','Rack','Lifting','Approach','PowerBay')
def compass(pt,origin,eye,frame,w,h,ratio,tag,solo=None,combat=False,record=False,driving=None,label_height=None):
    def px(t):return mul(ratio,float(t))
    def shift(x,t):return plus(x,mul(ratio,float(t) if isinstance(t,(float,int))else t))
    def ink(name,x,y,f=1.,dye=None,turn=0.,uv=None):
        table=INDEX[name];a,b=table['wh']
        return user('DrawTexture',ref(TEXTURE),shift(x,-a*.5*f),shift(y,-b*.5*f),px(a*f),px(b*f),
                    *(uv or table['uv']),dye or color(1.,1.,1.,1.),q('BLEND_Translucent'),1.,False,turn,m('MakeVector2D',.5,.5))
    def number(n):
        # Both pieces of text form one centred line. Use the measured width
        # for each title and each digit count. Only the active row is drawn.
        u,v,du,dv=INDEX['Digit0']['uv'];step=INDEX['Digit1']['uv'][0]-u
        cells=[]
        for i in range(n):
            digit=m('Percent_IntInt',m('FTrunc',div('pinM',10.**(n-i-1))),10)
            off=plus(u,mul(step,m('Conv_IntToDouble',digit)))
            cells.append(ink('Digit0',shift('pinNum',i*10.+5.),'pinLine',.766,'pinInk',uv=(off,v,du,dv)))
        cells.append(ink('Unit',shift('pinNum',10.*n+8.),shift('pinLine',1.4),.95,'pinInk'))
        return cells
    def title(n):return ink(n,'pinText','pinLine',1.)
    def span(n):return INDEX[n]['typewidth']
    if isinstance(solo,tuple):name_width=choose(tag,span(solo[0]),span(solo[1]))
    elif solo:name_width=span(solo)
    else:
        # Most CJK labels have the same advance, group them in the graph.
        widths={}
        for i,n in enumerate(TAGS):
            widths.setdefault(span(n),[]).append(i)
        name_width=span('Opponent')
        for n,ids in widths.items():
            if n!=span('Opponent'):
                name_width=choose(ist(tag,ids) if len(ids)>1 else eq(tag,ids[0]),n,name_width)
    cx=mul(w,.5);cy=mul(h,.5)
    # World markers yield the lower band to subtitles. At the rear choose a turn
    # direction instead of mirroring the point into the visible hemisphere.
    # CabPos is the chassis datum. The camera can be 8.85 m ahead of it.
    # Project below the fixed bay sign while counting down to the parking
    # plate, so a driver who is still approaching never gets a rear arrow.
    layout=[bind('pinGoal',pt),bind('pinFrom',origin)]
    if driving is not None:
        # 08B is occupied on the return. Put 08A at the aisle-side approach
        # on the actual boarding spline, clear of the passenger in front.
        # The distance below still counts down to the usable BoardCabin point.
        from berth_rows import RETURN
        _, aisle_x, aisle_y, _ = RETURN[3]
        to_seat=vector(aisle_x,aisle_y,117.)
        layout.extend([
            bind('(gxPin gyPin gzPin)',m('BreakVector','pinGoal')),
            bind('(sxPin syPin szPin)',m('BreakVector','pinFrom')),
            bind('pinWorld',m('SelectVector',plus('pinGoal',vector(
                 choose(either(eq(tag,26),eq(tag,52)),1790.,choose(eq(tag,37),1500.,0.)),0.,0.)),
                 m('SelectVector',to_seat,'pinGoal',eq(tag,32)),
                 both(driving,ge('gxPin',minus('sxPin',472.))))),
            bind('meterPoint',m('SelectVector',vector('gxPin','gyPin','szPin'),'pinGoal',driving))])
    else:
        anchor='pinGoal' if label_height is None else plus('pinGoal',vector(0.,0.,label_height))
        layout.extend([bind('pinWorld',anchor),bind('meterPoint','pinGoal')])
    layout.extend([
        bind('pinV',normalize(minus('pinWorld',eye))),
        bind('pinDot',dot(forward(frame),'pinV')),
        bind('pinSide',dot(right(frame),'pinV')),bind('pinUp',dot(up(frame),'pinV')),
        bind('pinRear',peak(0.,mul(-1.,'pinDot'))),
        bind('pinAngle',m('DegAtan2',mul(-1.,'pinUp'),plus('pinSide',mul('pinRear',choose(ge('pinSide',0.),.66,-.66))))),
        bind('pinCos',m('DegCos','pinAngle')),bind('pinSin',m('DegSin','pinAngle')),
        bind('pinLen',least(div(minus(cx,px(104.)),peak(ab('pinCos'),.001)),
                            div(minus(cy,px(126.)),peak(ab('pinSin'),.001)))),
        bind('(pinU pinW pinZ)',m('BreakVector',user('Project','pinWorld',True))),
        bind('pinScene',both(gt('pinDot',.008),gt('pinZ',0.),ge('pinU',0.),le('pinU',w),ge('pinW',0.),le('pinW',h))),
        bind('pinX',clamp(choose('pinScene','pinU',plus(cx,mul('pinCos','pinLen'))),px(99.),minus(w,px(99.)))),
        bind('pinMid',choose('pinScene','pinW',plus(cy,mul('pinSin','pinLen')))),
        # Smoothly move a central contact above the impact arc and reticle.
        # Keep all non-combat anchors, including the airbridge, exactly on their mark.
        bind('pinLead',choose(both(combat,'pinScene'),mul(
            clamp(div(minus(px(176.),ab(minus('pinX',cx))),px(78.))),
            clamp(div(minus(shift(cy,241.),'pinMid'),px(133.)))),0.)),
        bind('pinLift',mul('pinLead','pinLead',minus(3.,mul(2.,'pinLead')))),
        bind('pinY',clamp(mix('pinMid',least('pinMid',shift(cy,-165.)),'pinLift'),px(87.),minus(h,px(158.)))),
        bind('pinDist',vsize(minus('meterPoint','pinFrom'))),
        bind('pinM',clamp(plus(mul('pinDist',.01),.5),0.,999.)),
        bind('pinTint',color(choose(combat,1.,.8),choose(combat,.55,.91),choose(combat,.113,.89),1.)),
        bind('pinInk',color(choose(combat,1.,.72),choose(combat,.735,.856),choose(combat,.285,.88),1.)),
        bind('pinLine',shift('pinY',-22.)),
        bind('pinCaption',name_width),
        bind('pinMeasure',choose(ge('pinM',100.),44.,choose(ge('pinM',10.),34.,24.))),
        bind('pinText',shift('pinX',mul(-.5,plus('pinMeasure',8.)))),
        bind('pinNum',shift('pinX',mul(.5,minus(plus('pinCaption',8.),'pinMeasure')))),
        bind('pinSpan',mul(ratio,plus('pinCaption','pinMeasure',49.)))])
    if record:layout.extend([put('GlassPinned',True),put('GlassDist','pinDist'),put('GlassVisible','pinScene'),
        put('GlassScreenX','pinX'),put('GlassScreenY','pinY'),put('GlassHeading','pinAngle')])
    layout.extend([
        user('DrawTexture',ref(TEXTURE),minus('pinX',mul('pinSpan',.5)),shift('pinLine',-16.),
              'pinSpan',px(32.),*INDEX['Silk']['uv'],color(1.,1.,1.,1.),q('BLEND_Translucent'),1.,False,0.),
        iff('pinScene',ink('Pin','pinX','pinY',.995,'pinTint'),ink('Edge','pinX','pinY',.99,'pinTint','pinAngle'))])
    if isinstance(solo,tuple):layout.append(iff(tag,title(solo[0]),title(solo[1])))
    elif solo:layout.append(title(solo))
    else:layout.extend(iff(eq(tag,i),title(n))for i,n in enumerate(TAGS))
    layout.append(iff(ge('pinM',100.),number(3),iff(ge('pinM',10.),number(2),number(1))))
    return layout
