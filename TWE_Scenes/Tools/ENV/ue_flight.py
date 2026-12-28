"""LFT environment playback. Native tracks only. No camera, pawn or input binding."""
from ue_levels import *
import lift_path as flight
from motion import drift
from math import exp
from bisect import bisect_left
HOME=ASSETS+'/LFT'
SEQ='LS_LFT_Ascent'
BUS='MPC_LFT_Altitude'
DURATION=flight.DURATION
FPS=flight.FPS
END=round(DURATION*FPS)
LINEAR=u.MovieSceneKeyInterpolation.LINEAR
PARAMS={k:float(v) for k,v in flight.signal(0.).items()}
PARAMS['Flight']=0.
MPC=None

def collection():
    global MPC
    if MPC is not None:return MPC
    m=make(BUS,MAT,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew)
    values=list(m.get_editor_property('scalar_parameters'))
    have={str(v.get_editor_property('parameter_name')) for v in values}
    for k,v in PARAMS.items():
        if k in have:continue
        entry=u.CollectionScalarParameter()
        entry.set_editor_properties(dict(parameter_name=k, default_value=float(v)))
        values.append(entry)
    if len(have)!=len(values):
        m.set_editor_property('scalar_parameters',values)
        save(m)
    MPC=m
    return m
def param(s,key,loc=None):
    if key not in PARAMS:raise KeyError(key)
    return s.node('CollectionParameter',loc,collection=collection(),parameter_name=key)
def connected(s,key,base,xy=(-2224,1488)):
    drive=param(s,key,(xy[0]-395,xy[1]))
    auto=param(s,'Flight',(xy[0]-395,xy[1]+173))
    return s.calc('return lerp(Hand,Track,clamp(Running,0.,1.));',
                  dict(Hand=base,Track=drive,Running=auto),1,xy,'LFT environment '+key)
def small(samples,tolerance):
    # Piecewise linear reduction with a bound in the units of this channel.
    if len(samples)<=2:return samples
    keep={0,len(samples)-1}
    pairs=[(0,len(samples)-1)]
    while pairs:
        a,b=pairs.pop()
        if b<=a+1:continue
        x0,y0=samples[a]
        x1,y1=samples[b]
        k=(y1-y0)/(x1-x0)
        err,i=max((abs(y-y0-(x-x0)*k),j) for j,(x,y) in enumerate(samples[a+1:b],a+1))
        if err>tolerance:
            keep.add(i)
            pairs.extend(((a,i),(i,b)))
    return [samples[i] for i in sorted(keep)]
def frames(step=4):
    return list(range(0,END,step))+[END]

class Transit:
    def __init__(self):
        self.s=make(SEQ,HOME,u.LevelSequence,u.LevelSequenceFactoryNew)
        self.s.modify()
        for t in list(self.s.get_tracks()):self.s.remove_track(t)
        for b in reversed(list(self.s.get_bindings())):
            if b.is_valid():b.remove()
        self.s.set_display_rate(u.FrameRate(FPS,1))
        self.s.set_playback_start(0)
        self.s.set_playback_end(END+1)
        self.s.set_view_range_start(0.)
        self.s.set_view_range_end(DURATION)
        self.s.set_work_range_start(-.1)
        self.s.set_work_range_end(DURATION+.1)
        self.actors={a.get_actor_label():a for a in A.get_all_level_actors()}
        self.tracks=0
        self.keys=0
    def section(self,track):
        self.tracks+=1
        s=track.add_section()
        s.set_range(0,END+1)
        s.set_completion_mode(u.MovieSceneCompletionMode.KEEP_STATE)
        return s
    def keys_for(self,channel,pairs,err):
        for f,value in small(pairs,err):
            channel.add_key(u.FrameNumber(int(f)),float(value),interpolation=LINEAR)
            self.keys+=1
    def weather(self):
        track=self.s.add_track(u.MovieSceneMaterialParameterCollectionTrack)
        track.set_editor_property('mpc',collection())
        section=self.section(track)
        ticks=self.s.get_tick_resolution()
        k=ticks.numerator/(ticks.denominator*FPS)
        samples=[(f,flight.signal(f/FPS)) for f in frames(3)]
        for name in PARAMS:
            data=[(f,fields[name]) for f,fields in samples]
            eps={'Height':.000047,'Travel':.029,'Glide':.024,'Climb':.074,'Seconds':.0003}.get(name,.0021)
            for f,y in small(data,eps):
                section.add_scalar_parameter_key(name,u.FrameNumber(round(f*k)),float(y),LINEAR)
                self.keys+=1
        if len(section.get_parameter_names())!=len(PARAMS):
            raise RuntimeError('Incomplete material parameter track')
    def bind(self,obj):
        b=self.s.add_possessable(obj)
        if not b.is_valid():raise RuntimeError('Unbound '+obj.get_name())
        return b
    def movement(self,key,fn,step=4,prec=.033,recycle=False):
        a=self.actors[key]
        if a.root_component.mobility!=u.ComponentMobility.MOVABLE:
            raise RuntimeError('Static actor '+key)
        binding=self.bind(a)
        tr=binding.add_track(u.MovieScene3DTransformTrack)
        sec=self.section(tr)
        ch=sec.get_all_channels()
        if len(ch)<9:raise RuntimeError('Unexpected channel count '+key+' '+str(len(ch)))
        p=a.root_component.get_editor_property('relative_location')
        r=a.root_component.get_editor_property('relative_rotation')
        size=a.root_component.get_editor_property('relative_scale3d')
        loc=(p.x*.01,-p.y*.01,p.z*.01)
        ang=(r.pitch,r.yaw,r.roll)
        data=[]
        for f in frames(step):
            pt,angles=fn(f/FPS,loc,ang)
            x,y,z=pt
            pitch,yaw,roll=angles
            data.append((f,(x*100.,-y*100.,z*100.,roll,pitch,yaw,size.x,size.y,size.z)))
        for j,channel in enumerate(list(ch)[:9]):
            points=[(i,v[j]) for i,v in data]
            if recycle and j==2:
                # Never slide a resetting group through the field of view.
                cut={a for (a,p),(b,q) in zip(points,points[1:]) if q-p>9000.}
                for f,y in small(points,prec):
                    mode=u.MovieSceneKeyInterpolation.CONSTANT if f in cut else LINEAR
                    channel.add_key(u.FrameNumber(f),float(y),interpolation=mode)
                    self.keys+=1
            else:self.keys_for(channel,points,prec if j<3 else .003)
    def light(self,key,fn,step=5):
        a=self.actors[key]
        comp=a.get_component_by_class(u.LightComponent)
        binding=self.bind(comp)
        tr=binding.add_track(u.MovieSceneFloatTrack)
        tr.set_property_name_and_path('Intensity','Intensity')
        sec=self.section(tr)
        self.keys_for(sec.get_all_channels()[0],[(f,fn(f/FPS)) for f in frames(step)],.0083)
    def finish(self):
        save(self.s)
        a=spawn(u.LevelSequenceActor,'LFT_Environment','00_Handoff/Transit',ZERO,ROTS(),('LFT-02','LFT-03','LFT-08','ENV_Ascent'))
        settings=a.get_editor_property('playback_settings')
        settings.set_editor_properties(dict(auto_play=True,disable_camera_cuts=True,disable_movement_input=False,
                                           disable_look_at_input=False,hide_hud=False,hide_player=False,
                                           play_rate=1.,pause_at_end=True,random_start_time=False))
        a.set_editor_property('playback_settings',settings)
        a.set_sequence(self.s)
        u.log('TWE_TRANSIT '+str((self.tracks,self.keys,len(self.s.get_bindings()),self.s.get_display_rate())))
        return a

def connect():
    seq=Transit()
    seq.weather()
    seq.movement('District',lambda t,p,r:((p[0],p[1],p[2]-flight.ascent(t)),r),4,3.1)
    for j in (-5,0,5):
        seq.movement(f'Mag_1_{j}',lambda t,p,r:((p[0],p[1],p[2]+flight.guide_shift(t,j)),r),1,1.743,True)
    seq.movement('HighClamps',lambda t,p,r:((p[0],p[1],p[2]-flight.optical(t)),r),4,.981)
    seq.movement('CounterCar',lambda t,p,r:(flight.downline(t),r),4,.777)
    seq.movement('Hauler',lambda t,p,r:((p[0],p[1],flight.convoy(t)),r),5,1.03)
    seq.light('PlanetFill',lambda t:.184+2.018*flight.signal(t)['Stage'])
    seq.light('Sunset',lambda t:6.831*(1.-.641*flight.signal(t)['ThroughCloud'])+3.08*flight.signal(t)['Stage'])
    seq.light('CloudGlow',lambda t:1.46-1.217*flight.signal(t)['Stage'])
    seq.movement('Link_SpinKeel',lambda t,p,r:(flight.crossing(t),r),18)
    for key,rate in (('Habitat',2.164),('Collector',-.712)):
        seq.movement('Link_Spin_'+key,lambda t,p,r:(p,(r[0],r[1]+t*rate,r[2])),20)
    def flyer(t,p,r):
        v=drift(flight.height(t))
        return (p[0]+v*.325,p[1]-.107*v,p[2]+v),r
    seq.movement('Surveyor',flyer,4,2.11)
    for sign in (-1,1):
        side='L' if sign>0 else 'R'
        seq.movement('FeedHead_'+side,lambda t,p,r:((p[0],p[1]+sign*flight.retract(t,sign),p[2]),r),1)
        seq.light('Watch_'+side,lambda t:(53.+105.*(.5+.5*sin(t*8.571))**4)*(1.-flight.segment(t,2.36,2.991)),2)
        for k in (0,1):
            def release(t,p,r):
                amt=flight.segment(t,1.36+.127*k,2.361+.117*k)
                return (p[0],p[1]-.591*sign*amt,p[2]),r
            seq.movement(f'Lock_{sign}_{k}',release,2)
        seq.movement('Shoe_'+str(sign),lambda t,p,r:((p[0],p[1]+.144*sign*(1.-flight.signal(t)['Collar']),p[2]),r),2)
        seq.light('Hazard_'+str(sign),lambda t:flight.signal(t)['Fault']*(12.+25.*(.5+.5*sin(t*6.21+.7*sign))**4),2)
    seq.movement('Washer',lambda t,p,r:flight.washer(t),3)
    seq.movement('N6',lambda t,p,r:flight.inspector(t)[:2],3)
    seq.movement('Plug',lambda t,p,r:(p,(0.,0.,flight.inspector(t)[2])),3)
    seq.movement('Sensor',lambda t,p,r:(p,(4.197*flight.signal(t)['Float']*cos(t*1.561),
                                             sin(1.757*t)*11.6*flight.signal(t)['Float'],0.)),3)
    seq.light('LockIndicator',lambda t:15.3*flight.signal(t)['Fault'],3)
    seq.light('Threshold',lambda t:111.-57.*flight.signal(t)['Stage']+86.*flight.signal(t)['ThroughCloud'])
    seq.light('Key_LFT',lambda t:(4.719+1.461*flight.signal(t)['Stage'])*(1.-.718*flight.signal(t)['ThroughCloud']))
    def solar(t,p,r):
        h=flight.height(t)
        e=flight.segment(h,.074,.598)
        return p,(-6.62+e*(-1.84+h*8.6),-177.13+e*17.,0.)
    seq.movement('Key_LFT',solar,6)
    result=seq.finish()
    if not u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level():
        raise RuntimeError('Could not retain LFT environment controller')
    return result
