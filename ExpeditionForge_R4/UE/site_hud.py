"""Scene-visit HUD. All marks share the existing expedition and console atlases."""
from field_hud import card
from ps_hud import *
from locations import NAMES, POINTS

def visit_label():
    # SiteId is one-based, SitePoint is zero-based. No gameplay state is changed here.
    assert NAMES == ('ICE','LFT','ORB','COR') and all(len(POINTS[k])==4 for k in NAMES)
    return pilotfn('SiteLabel',
        *(iff(eq(pilot('SiteId'),i),[
            card('siteName'+name,39.,31.),card('siteMaps'+name,-451.,31.)])
          for i,name in enumerate(NAMES,1)),
        *(iff(eq(pilot('SitePoint'),j),card('siteIndex'+str(j),236.,36.)) for j in range(4)),
        card('siteShortcuts',mid(-320.),-92.),
        iff(pilot('FreezePose'),card('sitePaused',mid(-107.),34.)),
        iff(pilot('IsSlow'),card('siteSlow',39.,98.)),
        iff(pilot('DrawRig'),card('siteBones',39.,138.)))

def visit_motion():
    # Ground speed is horizontal. Free flight uses all three velocity components.
    return pilotfn('SiteMotion',
        iff(pilot('InSpace'),card('siteDrift',39.,-102.),card('siteGround',39.,-102.)),
        iff(pilot('ThirdPerson'),card('siteThird',56.,-70.),card('siteFirst',56.,-70.)),
        bind('siteSpeed',choose(pilot('InSpace'),pilot('DriftSpeed'),pilot('PlanarSpeed'))),
        iff(ge('siteSpeed',1000.),number(div('siteSpeed',1000.),147.,-86.5,1,.60)),
        *number(div('siteSpeed',100.),163.,-86.5,1,.60),
        *number(div('siteSpeed',10.),191.,-86.5,1,.60))

def velocity_cues():
    # The small circle is the direction of travel relative to the suit, not a second reticle.
    # Avoid a long joining line, and fade it out under focus or during a free look.
    def label(k):return card(k,40.,-131.)
    mode=iff(pilot('Recapture'),label('upright'),iff(pilot('Braking'),label('brake'),
        iff(pilot('Sprinting'),label('burst'),iff(pilot('Coasting'),
            iff(gt(pilot('DriftSpeed'),5.),label('coast'),label('stillFly')),label('up')))))
    def ring(c):
        return [line(plus('cx',sc(5.2*math.cos(j*math.pi/6.))),plus('cy',sc(5.2*math.sin(j*math.pi/6.))),
            plus('cx',sc(5.2*math.cos((j+1)*math.pi/6.))),plus('cy',sc(5.2*math.sin((j+1)*math.pi/6.))),c,1.53)for j in range(12)]
    return pilotfn('VelocityCues',
        box(39.,-134.,232.,29.,color(.004,.013,.021,.79)),mode,
        box(137.,-121.,119.,3.,color(.119,.194,.226,.72)),
        bind('bar',mul(119.,clamp(div(pilot('DriftSpeed'),pilot('BoostCap'))))),
        iff(pilot('Braking'),box(137.,-121.,'bar',3.,Amber),box(137.,-121.,'bar',3.,Blue)),
        *(box(137.+29.75*i,-122.,1.33,5.,BG)for i in range(1,4)),
        bind('sx',pilot('SideRate')),bind('sy',pilot('RiseRate')),
        bind('travel',plus(mul('sx','sx'),mul('sy','sy'))),
        bind('cx',mid(mul(149.,'sx'))),bind('cy',midy(mul(-149.,'sy'))),
        bind('fade',mul(clamp(div(minus('travel',.023),.024)),minus(1.,pilot('Zoom')))),
        iff(both(gt('fade',.028),inv(pilot('OrbitActive'))),ring(m('MakeColor',.201,.859,1.,mul(.78,'fade')))),
        iff(gt(pilot('BumpLevel'),.19),user('Knock')))

def visit_gear():
    # Keep the reticle and original pulse/swap cues. Only the meter gets a narrower frame.
    def note(k):return draw(k,-130.,-142.)
    return pilotfn('SiteGear',
        iff(pilot('IsIon'),card('siteION',-271.,-102.),card('siteLUX',-271.,-102.)),
        *number(fInt('ActiveCharge'),-149.5,-95.5,2,.68),
        *number(fInt('Capacity'),-88.5,-90.,2,.46),
        bind('siteFill',mul(198.,pilot('CellRatio'))),
        iff(pilot('IsIon'),box(-254.,-56.,'siteFill',3.,Amber),box(-254.,-56.,'siteFill',3.,Blue)),
        iff(pilot('Reloading'),note('reload'),iff(pilot('Changing'),note('change'),
            iff(gt(pilot('PulseAge'),.14),iff(pilot('HoldAim'),note('aim')),note('pulse')))),
        iff(either(pilot('Reloading'),pilot('Changing')),[
            box(-254.,-56.,198.,3.,BG),
            box(-254.,-56.,mul(198.,choose(pilot('Reloading'),pilot('ExtractPhase'),pilot('EquipPhase'))),3.,Amber)]))

def cameras():
    return pilotfn('ScreenLens',
        *(iff(eq(pilot('SiteId'),n),
            [iff(eq(pilot('FrameIndex'),j),card('lens'+k+str(j),39.,31.)) for j in range(8)]) for n,k in enumerate(NAMES,1)),
        card('lensShortcuts',mid(-217.),-92.))
def visit_cards():
    return [cameras(),visit_label(),visit_motion(),visit_gear(),velocity_cues(),
        pilotfn('VisitSite',
            iff(pilot('ShowCameras'),user('ScreenLens'),iff(pilot('HintsHidden'),[
                user('DrawRect',color(.002,.006,.011,.36),0.,0.,W,H),
                card('siteHelp',mid(-386.),midy(-309.))],[
                user('SiteLabel'),user('SiteMotion'),user('SiteGear'),iff(pilot('InSpace'),user('VelocityCues')),user('SightMarks')])))]
