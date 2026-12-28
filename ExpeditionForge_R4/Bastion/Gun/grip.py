"""Pose the team's own pressurised SH sleeves in their original anatomical rest basis."""
from palette import *
if 'bpy' not in sys.modules:deps()
sys.path.insert(0,str(B/'RigLab/R4'))
import source as src
import numpy as np
m=src.m
def posed(tilt=8.,reach=.25,arm=.06,wrist=2.5,forward=0.,dip=0.):
    p=m.Pose(*m.SAMPLES)
    p.core(m.vr([0.,0.,.539]),m.rad(tilt),pitch=m.rad(6.))
    # Position the operator's head at the game eye point and lean the
    # shoulders forward. The source armature is in right-handed metres.
    center=np.array(ref.EYE)-m.BASIS@m.vr(p.info['eye'])*100.+[forward,0.,dip]
    for (side,h),at in zip(m.SIDE.items(),ref.GRIPS):
        target=m.BASIS.T@(np.array(at)-center)*.01
        g=m.RZ(m.rad(wrist*h))@m.grip_frame(side)
        p.hold(side,target,g,m.barq.copy(),pole=[h*.614,.06,-1.],reaching=reach,raise_arm=arm)
    p.finish()
    return p,center
if __name__=='__main__':
    for k in [0.,2.,5.,8.,10.,14.]:
        p,a=posed(forward=k)
        print('shoulder shift cm',k,'residual', round(p.err['hand_l']*1000,3),'wrist',round(p.info['wrist_bend_l'],3))
        print(' joints',[list(np.round(a+m.BASIS@p.pos[n]*100.,1).tolist()) for n in ['upperarm_l','lowerarm_l','hand_l']])
