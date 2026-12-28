"""Frame-independent checks on native UE playback, also usable on a saved PIE trace."""
import math
import json
from lift_path import DURATION, height, inspector, washer, downline, ascent, optical, crossing, retract
def ue_cm(p):return [p[0]*100.,-p[1]*100.,p[2]*100.]
def check(play,complete=True,allow_navigation=False):
    a=play['samples']
    errors={}
    def track(name,value):
        errors[name]=max(errors.get(name,0.),abs(value))
    def expect(test,note):
        if not test:raise AssertionError('LFT: '+note)
    log=play['trace']
    expect(log['rewinds']==0,'play time rewound')
    expect(log['upward_jumps']==0,'ground jumped upwards')
    expect(len(a)>1 and play['frames']>8,'too few game samples')
    for sample in a:
        f=sample['fields'];p=sample['positions']
        t=min(DURATION,sample['timeline'])
        track('seconds',t-min(DURATION,sample['time']))
        track('height',f['Height']-height(t))
        track('floor_cm',math.dist(p['Floor'],[0.,0.,0.]))
        track('stationary_cam_cm',math.dist(sample['camera'],play['camera']))
        track('stationary_view_deg',math.dist(sample['rot'],play['rot']))
        track('flight',1.-f['Flight'])
        track('descent_m',p['District'][2]*.01+ascent(t))
        track('altitude_m',p['District'][2]*.01+f['Travel'])
        track('n6_cm',math.dist(p['N6'],ue_cm(inspector(t)[0])))
        track('washer_cm',math.dist(p['Washer'],ue_cm(washer(t)[0])))
        if 'HighClamps' in p:
            track('mid_m',p['HighClamps'][2]*.01+optical(t))
            for k,fn in (('CounterCar',downline),('Link_SpinKeel',crossing)):
                x,y,z=fn(t)
                track('backdrop_m',.01*math.dist(p[k],ue_cm((x,y,z-optical(t)))))
            for sign,k in ((1,'FeedHead_L'),(-1,'FeedHead_R')):
                lateral=sign*(-p[k][1]*.01)
                track('release_cm',100.*(lateral-(1.606 if sign>0 else 2.036)-retract(t,sign)))
            # The nearest rail groups should always be 60 m apart. A group
            # recycles only out of view. Measure actual UE transforms.
            rows=sorted(p['Mag_1_'+str(i)][2]*.01 for i in (-5,0,5))
            for lo,hi in zip(rows,rows[1:]):track('rail_pitch_m',hi-lo-60.)
            track('rail_axis_m',max(abs(k+3.4) for k in rows))
            track('rail_phase_m',math.remainder(min(rows,key=abs)+3.4+optical(t),60.))
    limits=dict(seconds=.13,height=.00036,floor_cm=.01,flight=.005,descent_m=.54,altitude_m=.76,
                n6_cm=.321,washer_cm=.236,mid_m=.133,backdrop_m=.21,release_cm=.151,
                rail_pitch_m=.124,rail_axis_m=94.,rail_phase_m=.17)
    if not allow_navigation:limits.update(stationary_cam_cm=.015,stationary_view_deg=.015)
    result={k:round(v,6) for k,v in errors.items()}
    play['max_error']=result
    for k,limit in limits.items():
        if k in errors:expect(errors[k]<limit,f'{k} was {errors[k]:.6f} (limit {limit})')
    if complete:
        expect(log['end'][1]>=DURATION-.02,'sequence did not reach the hold')
        expect(a[-1]['fields']['Height']>.9998,'planet stopped partway')
        expect(a[-1]['fields']['Fault']<.01 and a[-1]['intensity']['Hazard_-1']<.021,'fault light remained on')
        expect(a[-1]['fields']['Collar']<.001,'cradle unexpectedly closed')
        expect(not a[-1]['running'],'unexpected restart')
        expect(max(i['fields']['ThroughCloud'] for i in a)>.999,'cloud not crossed')
        expect(max(i['fields']['Fault'] for i in a)>.993,'alarm never active')
        expect(max(i['intensity']['Hazard_-1'] for i in a)>28.,'physical warning lamp stayed off')
        expect(max(i['fields']['Released'] for i in a)>.999,'brakes never released')
        if 'HighClamps' in a[0]['positions']:
            expect(min(abs(i['positions']['CounterCar'][2]) for i in a)<3200.,'no passing traffic')
    return result
if __name__=='__main__':
    import sys
    print(check(json.load(open(sys.argv[1],encoding='utf8'))['LFT']))
