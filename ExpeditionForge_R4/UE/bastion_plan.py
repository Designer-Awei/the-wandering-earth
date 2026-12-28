"""Station battery and escort screen. World units in cm; timings in seconds."""
import gun_schema as kit
BS='/Game/Polar/Logic/BP_PS_Bastion'
FRIGATE='/Game/Polar/Logic/BP_PS_Vanguard'
SQUAD='/Game/Polar/Logic/BP_PS_EVASquad'
OUTRIDER='/Game/Polar/Logic/BP_PS_Interchange'
MOUNT=(1370.,1044.,667.)
PIVOT=tuple(a+b for a,b in zip(MOUNT,kit.PIVOT))
HOLD=tuple(a+b for a,b in zip(MOUNT,kit.APPROACH))
LADDER=(852.,590.,730.)
RECOVERY=(813.,344.,746.)
REACH=427.
CHARGE=1.65
CYCLE=2.84
LIMIT=5
CONVOY_RADIUS=4320.  # cm, shared by the blast solver and in-sight escort count
SLOPE=1.36
CAPTURES=((16200.,-3820.,2020.),(17600.,5320.,3920.))
CONTACTS=((9470.,-1800.,1350.),(11274.,3552.,2380.))
def relay(p):
    from sector import vars0,FLAG,REAL,VEC,INT,ROT,BL,u
    tag='R4   Bastion'
    actor=BL.get_object_reference_type(u.Actor)
    vars0(p,'BastionCrewed BastionPermit BastionTrigger BastionHeld BastionFreeBand BastionRunning BastionCharging BastionAirborne BastionTracked BastionBurst BastionNoLock BastionLast BastionAvailable',tag,FLAG,False)
    vars0(p,'BastionPhase BastionElapsed BastionReload BastionCharge BastionZip BastionShock BastionCycling BastionPitch BastionYaw BastionFlash BastionHitAge BastionPressure BastionServo BastionDistance BastionNoLockAge BastionTracking',tag)
    vars0(p,'BastionCount BastionSpent BastionClass BastionStrikes BastionScore BastionTotal BastionDrones BastionTroops BastionPayload BastionDry BastionComms BastionNear BastionSystems BastionFrigates BastionDestroy',tag,INT,0)
    vars0(p,'BastionEye BastionMark BastionCross BastionOrigin BastionPoint BastionNormal',tag,VEC,None)
    vars0(p,'BastionView',tag,ROT,None)
    vars0(p,'BatteryUnit Vanguard',tag,actor,None)
    vars0(p,'VanguardOpen VanguardWreck',tag,FLAG,False)
    vars0(p,'VanguardSpot VanguardHotspot',tag,VEC,None)
    vars0(p,'VanguardWave VanguardSunk VanguardSalvos',tag,INT,0)
    vars0(p,'VanguardAge VanguardHP',tag)
    return p
