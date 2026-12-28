"""Bastion · 07 — original station prop. All positions are local Unreal cm.
All geometry uses identity transforms at rest, other than the offsets below.
UE X forward, Y starboard, Z up. Ordered mesh entries are parent-before-child.
"""
HW='/Game/Polar/Hardware/'
ZERO=(0.,0.,0.)
YAW=(0.,0.,56.)                  # in Foot space
PITCH=(0.,0.,274.)               # in Yaw space
PIVOT=(0.,0.,330.)               # in Foot at rest
EYE=(-185.,0.,224.)              # from Pitch, level (+X) at rest
FOV=90.
SEAT=(-194.,0.,139.)             # cushion upper surface
STEPS=((-138.,-19.,95.),(-138.,19.,95.))
GRIPS=((-129.,-31.,199.),(-129.,31.,199.))
GRIP_AXIS=(0.,0.,1.)
GRIP_RADIUS=1.94
BOARD=(-414.,-251.,148.)         # relative to Yaw. Docking handhold and amber steps
APPROACH=(-414.,-251.,204.)      # relative to Foot with Yaw=0
BOARD_RADIUS=320.
PITCH_LIMIT=24.
YAW_LIMIT=55.
CHARGE=HW+'Finish/M_BG_Charge'    # BG_Charge · FluxTint / Power
MUZZLE=(1220.,0.,0.)             # relative to Slide
FLASH=(1236.,0.,0.)              # relative to Slide
RECOIL=112.                      # Slide.RelativeLocation=(-112*u,0,0)
HANDLE_TRAVEL=1.72               # Handles and both gloves, along the local -X isolators
HANDLE_RISE=.085
HANDLE_RELEASE=.550
CELLS=tuple((-326.,y,16.)for y in(-112.,0.,112.))
CELL_TRAVEL=(-58.,0.,0.)         # Safe optional unseating displacement
READY=tuple((-103.5,y,193.)for y in(-11.,0.,11.))
NEEDLES=tuple((-108.355924,y,207.237588) for y in (-58.4,58.4))
NEEDLE_PITCH=-19.5
NEEDLE_RANGE=(-130.,130.)
# Needle mesh zero is +Z, centred at the spindle. Each frame use relative
# (Pitch=NEEDLE_PITCH,Yaw=0,Roll=angle), positive clockwise for a seated player.
# The first orange scale division is at +70 degrees.
PARTS=(('Foot',None,'BGFoot',ZERO),('Yaw','Foot','BGYaw',YAW),
    ('Pitch','Yaw','BGPitch',PITCH),('Slide','Pitch','BGSlide',ZERO),
    ('Cockpit','Pitch','BGCockpit',ZERO),('Handles','Cockpit','BGHandles',ZERO),
    ('Gloves','Handles','BGGloves',ZERO),
    *((f'Cell{i}','Pitch','BGCell',p)for i,p in enumerate(CELLS,1)),
    *((f'Ready{i}','Pitch','BGReady',p)for i,p in enumerate(READY,1)),
    *((name,'Cockpit','BGNeedle',p) for name,p in zip(('Flux','Therm'),NEEDLES)))
MESHES={key:HW+'SM_PS_'+key for name,parent,key,location in PARTS}
