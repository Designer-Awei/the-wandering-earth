"""A short character acting reel that retains individual actions and all 70 editable bones."""
import sys,math
from pathlib import Path
import bpy
from cutpose import *
import assembly
import bake_a as kinematics
def sequence(sc,r,models,a,report):
    sc.timeline_markers.clear()
    rows=[];loc=0.;max_gap=0.;light=[];edits=[]
    def add(name,title,pad=0):
        nonlocal loc,max_gap
        label='D17'+name;items=[frame_at(label,i)for i in range(LEN[label]+1)]
        first=len(rows)+1
        displacement=.52 if name=='PaceL'else -.52 if name=='PaceR'else 0.
        marks=[]
        for i,p in enumerate(items):
            t=i/LEN[label];delta=loc+displacement*ease(t,.074,.922)
            for n in p.pos:p.pos[n]=p.pos[n]+X*delta
            if i==0 and rows:
                gap=max(np.linalg.norm(p.pos[k]-rows[-1].pos[k])for k in p.pos)
                max_gap=max(max_gap,float(gap))
                assert gap<.002,(label,gap)
            if i==0 and rows:continue
            rows.append(p)
            hot=(1.,.057,.013,1.)
            idle=(1.,.189,.032,1.)
            cool=(.27,.857,1.,1.)
            rgb=idle;power=1.64+.54*math.cos(len(rows)*.16)
            if name=='Signal':power=1.8+7.3*ease(t,.12,.949);rgb=hot
            elif name=='Release':power=1.67+7.22*(1.-ease(t,0.,.308));rgb=hot
            elif name in ('CheckR','CheckL','Overload'):
                power=1.65+6.14*bump(t,0.,.085,.427);rgb=cool if t<.33 else idle
            elif name=='Fall':power=2.47*(1.-ease(t,0.,.27));rgb=hot
            light.append((len(rows),rgb,power))
        for j in range(pad):rows.append(items[-1]);light.append((len(rows),rgb,power))
        sc.timeline_markers.new(title,frame=first)
        edits.append(dict(title=title,action=label,first=first,last=len(rows)))
        loc+=displacement
    add('Watch','01  /  环视')
    add('PaceL','02  /  左移')
    add('Signal','03  /  动作预兆')
    add('Release','04  /  回收')
    add('CheckR','05  /  右肩受击',6)
    add('PaceR','06  /  右移')
    add('CheckL','07  /  左肩受击',5)
    add('Overload','08  /  护盾过载',6)
    add('Fall','09  /  失去行动能力',33)
    clip,series=kinematics.animate(r,'ICE',('D17   /   Floor test',rows))
    assembly.set_action(r,clip)
    sc.frame_start=1;sc.frame_end=len(rows);sc.render.fps=30;sc.render.fps_base=1.
    report.update(montage=edits,frames=len(rows),duration=len(rows)/30.,joint_jump_mm=max_gap*1000.)
    assert abs(loc)<.00001
    for m in bpy.data.materials:
        if not m.users or not m.name.startswith('PS_Flux')or not m.use_nodes:continue
        bsdf=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bsdf:continue
        for i,c,y in light:
            for s,u in [('Emission Color',c),('Emission Strength',y),('Base Color',tuple(float(v)*min(1.,.015+y)for v in c[:3])+(1.,))]:
                v=bsdf.inputs[s];v.default_value=u;v.keyframe_insert('default_value',frame=i)
    sc.frame_set(1)
    sc.camera=sc.objects['08  Gait']
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.camera.data.lens=48.;assembly.aimed(sc.camera,(-2.87,-4.82,1.30),(.21,-.014,.93))
    sc['D17_Rig']='SH  /  70 bones  /  30 fingers  /  cm FBX'
    sc['D17_Signal']='Amber: idle   Red: cue   Cyan: impact   Dark: disabled'
    sc['D17_Camera']='08  Gait'
    report['actions_in_library']=len(a)
    report['fingers']=[b.name for b in r.pose.bones if b.name.startswith(('index_','middle_','ring_','pinky_','thumb_'))]
