"""Screen overlay uses the real joint centers of the currently viewed skinned mesh."""
from ps_hud import *
def skeleton():
    out=[];always=[];body=[]
    def group(k,chains,base,grip=False):
        cmds=[];joints={}
        for chain in chains:
            for name in chain:
                if name in joints:continue
                x,y,z=[i+str(len(joints)) for i in ('x','y','z')]
                v='j'+str(len(joints))
                cmds.extend([bind(v,user('Project',call('SceneComponent.GetSocketLocation',me('SelectedSkin'),q(name)),True)),bind('('+x+' '+y+' '+z+')',m('BreakVector',v))])
                joints[name]=(x,y,z)
        for chain in chains:
            for a,b in zip(chain,chain[1:]):
                x,y,z=joints[a];u,v,w=joints[b]
                # Project() zeros the depth of every joint behind the camera.
                cmds.append(iff(both(gt(z,.0),gt(w,.0)),[
                    user('DrawLine',x,y,u,v,BG,sc(4. if grip else 5.1)),
                    user('DrawLine',x,y,u,v,base,sc(1.64 if grip else 2.34))]))
        for name,(x,y,z)in joints.items():
            w=4.91 if grip else 6.51
            cmds.append(iff(gt(z,0.),[
                user('DrawRect',BG,minus(x,sc(w*.5+.71)),minus(y,sc(w*.5+.71)),sc(w+1.42),sc(w+1.42)),
                user('DrawRect',White,minus(x,sc(w*.5)),minus(y,sc(w*.5)),sc(w),sc(w))]))
        out.append(fn(k,*cmds))
        return user(k)
    body.append(group('Trunk',[['pelvis','spine_01','spine_02','spine_03','neck_01','head']],Mint))
    for s,col in [('l',Blue),('r',Amber)]:
        body.append(group('Leg_'+s,[['pelvis','thigh_'+s,'calf_'+s,'foot_'+s,'ball_'+s]],col))
        body.append(group('Arm_'+s,[['spine_03','clavicle_'+s,'upperarm_'+s,'lowerarm_'+s,'hand_'+s]],col))
        fingers=[['hand_'+s]+['%s_%02d_%s'%(digit,i,s) for i in (1,2,3)]for digit in ['thumb','index','middle','ring','pinky']]
        always.append(group('Fingers_'+s,fingers,col,True))
    out.append(pilotfn('Joints',iff(pilot('ThirdPerson'),[put('SelectedSkin',call('Character.Mesh','pilot')),*body],put('SelectedSkin',pilot('Sleeves'))),*always))
    return out

