"""Bastion sight boundary test. Drive the real seat and one shot with keys only.

bedge:Edge30 stops after exiting the seat. bedge:Rescue30 also completes the EVA
and recovery on foot. Both use the actual moving Outrider, never a test target.
"""
import math
import qa_bastion
import qa_starlane
import bastion_plan as plan
import gun_schema as kit
from qa_bastion import ARG, G, HZ, V, c, cl, get

# FleetClock windows from ps_wing.LongSweep. Select by formation home, not actor
# enumeration order. The first ship climbs out of the +24 degree cradle window.
# Its wingmen and the lower pass are backups if another ship blocks the sight.
PASSES = tuple((a-(plan.CHARGE-.7),b-(plan.CHARGE-.7),p) for a,b,p in (
    (29.94, 30.09, (22133., -3644., 5281.)),
    (31.06, 31.22, (22387., -3362., 5853.)),
    (48.12, 48.29, (17892., -1474., -3716.)),
    (48.98, 49.13, (18146., -1192., -4288.)),
))

def angles(point):
    d = point - V(*plan.PIVOT)
    return (math.degrees(math.atan2(d.y, d.x)),
            math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))))

def sight(point):
    # The optical axis is below the bore and the eye sits above the pivot.
    # Apply the near/far parallax correction in the vertical plane.
    yaw, pitch = angles(point)
    slope = math.radians(plan.SLOPE)
    rise = math.cos(slope)*kit.EYE[2] + math.sin(slope)*kit.EYE[0]
    return yaw, pitch + plan.SLOPE - math.degrees(math.asin(rise/(point - V(*plan.PIVOT)).length()))

class Case(qa_bastion.Case):
    wave_limit = 115.
    journey_limit = 215.

    def prepare(self):
        super().prepare()
        self.outrider = cl(plan.OUTRIDER)

    def enter(self):
        super().enter()
        self.craft = list(G.get_all_actors_of_class(self.r.world, self.outrider))
        self.chosen = self.last_pos = self.pressed = self.offset = self.impact = None
        self.detached = False
        self.rescue = 'rescue' in ARG.lower()
        self.edge = dict(rescue=self.rescue, locks=[], frames=[], attempts=[],
                         max_error_cm=0., worst_excess_cm=-1.e6, beyond=0)
        self.report['edge'] = self.edge
        self.previous_attempt = -1.e6
        assert self.craft

    def line_up(self, n, keys):
        a = lambda k: get(self.node, k)
        v = lambda k: get(self.p, k)
        clock = a('FleetClock')
        assert clock < PASSES[-1][1]+1., ('no Q7 launch', self.edge['locks'][-8:])
        window = next((p for p in PASSES if clock <= p[1]), None)
        if window is None or clock < window[0]-2.75:
            return
        start, _, home = window
        if self.chosen is None or (get(self.chosen, 'Home')-V(*home)).length() > 1.:
            self.chosen = next((o for o in self.craft if not get(o, 'Relief') and
                                not get(o, 'Capital') and (get(o, 'Home')-V(*home)).length() < 1.), None)
            assert self.chosen is not None, ('missing wing', home)
            self.last_pos = None
        pt = self.chosen.get_actor_location()
        # aim() uses a 0.41 proportional gain. Lead the reticle by the resulting
        # tracking lag, allowing half a tick for actor / gun tick order.
        lead = pt if self.last_pos is None else pt + (pt-self.last_pos)*(1./.41-.5)
        self.last_pos = pt
        sy, sp = sight(lead)
        gain = .41 / (v('LookScale')*(.767-.459*v('BastionScope')))
        for key, delta in (('MouseX',sy-v('BastionHeading')), ('MouseY',sp-v('BastionTilt'))):
            if abs(delta) > .002:
                keys[key] = round(max(-39., min(39., delta*gain)), 5)
        if clock < start-.45:
            return
        identity = a('BastionClass') == 7 and get(self.cannon, 'Candidate') == self.chosen
        self.edge['locks'].append([n, round(clock, 4), a('BastionClass'), identity,
                                   *sight(pt), v('BastionYaw'), v('BastionPitch')])
        if clock >= start and identity and a('BastionRunning') and clock-self.previous_attempt > .25:
            self.pressed = self.chosen
            self.previous_attempt = clock
            self.edge['attempts'].append([n, clock, c(pt), c(get(self.chosen,'Home'))])
            keys['LeftMouseButton'] = 1

    def observe(self, n):
        g = lambda k: get(self.cannon, k)
        a = lambda k: get(self.node, k)
        target = g('Tracked')
        assert target == self.pressed and g('TrackClass') == 7, (n, g('TrackClass'), self.edge['locks'][-3:])
        pt = target.get_actor_location()
        step = (pt-self.last_pos).length()
        self.last_pos = pt
        if g('Winding'):
            return
        if self.offset is None:
            self.offset = g('HitOffset')
            self.edge.update(offset=c(self.offset), ship=target.get_name(), home=c(get(target,'Home')))
        assert (g('HitOffset')-self.offset).length() < .01 and g('ShotClass') == 7
        expected = pt + self.offset
        dest = g('Destination')
        error = (dest-expected).length()
        yaw, pitch = angles(expected)
        # Check against the former, slightly wider acquisition limit too.
        outside = abs(pitch)>24.7 or abs(yaw)>55.75
        beyond = outside and g('InTransit')
        self.edge['beyond'] += int(beyond)
        self.edge['max_error_cm'] = max(self.edge['max_error_cm'], error)
        self.edge['worst_excess_cm'] = max(self.edge['worst_excess_cm'], error-step)
        self.edge['frames'].append(dict(n=n, clock=a('FleetClock'), target=c(pt), expected=c(expected),
                                         destination=c(dest), projectile=c(g('Ordnance')), step_cm=step,
                                         error_cm=error, pitch=pitch, yaw=yaw, outside=outside,
                                         valid=g('ValidLock'), airborne=g('InTransit'),
                                         gun=[a('BastionYaw'),a('BastionPitch')]))
        if g('Strikes') == 1:
            self.impact = n
            self.edge.update(impact=n, strike_error_cm=(g('Ordnance')-expected).length(),
                             tip_disagreement_cm=(g('Ordnance')-dest).length(),
                             hull_disagreement_cm=(get(target,'StrikePosition')-dest).length())

    def verify(self):
        a = lambda k: get(self.node, k)
        g = lambda k: get(self.cannon, k)
        v = lambda k: get(self.p, k)
        frames = self.edge['frames']
        self.edge.update(aux=g('AuxHits'), flag=g('FlagHits'), fleet=v('FleetScore'),
                         losses=v('OfflineCount'), down=get(self.pressed,'Dormant'))
        self.checks.update(
            crossing=self.edge['beyond']>=2 and not frames[0]['outside'],
            mechanical_limits=all(abs(f['gun'][0])<=kit.YAW_LIMIT+.01 and
                                  abs(f['gun'][1])<=kit.PITCH_LIMIT+.01 for f in frames),
            continuous=len(frames)==self.impact-self.shots[0]['fired']+1 and all(f['valid'] for f in frames),
            tracked=self.edge['worst_excess_cm']<=.05 and self.edge['strike_error_cm']<=frames[-1]['step_cm']+.05,
            impact=self.edge['tip_disagreement_cm']<=.05 and self.edge['hull_disagreement_cm']<=.05,
            single=len(self.shots)==a('BastionSpent')==a('BastionStrikes')==1 and a('BastionCount')==plan.LIMIT-1,
            escort=g('AuxHits')==1 and self.edge['down'] and not get(self.pressed,'Capital') and
                   not get(self.pressed,'Relief') and a('BastionTotal')==a('BastionScore')==1,
            not_flagship=g('FlagHits')==a('BastionFrigates')==a('VanguardSunk')==0,
            isolated=v('FleetScore')==v('OfflineCount')==v('BastionCredited')==
                     a('BastionDrones')==a('BastionSystems')==a('BastionTroops')==0,
            exited=not v('OnBastion') and self.p.get_actor_enable_collision() and not v('Downed'))
        assert all(self.checks.values()), (self.checks, frames[-1])

    def frame(self,n,t):
        self.record(n,t)
        v = lambda k: get(self.p,k)
        g = lambda k: get(self.cannon,k)
        if v('Checkpoint') == 7 and not self.detached:
            assert not v('Downed') and t < 68., self.timeline[-3:]
            keys = {}
            if self.impact is not None:
                if not v('OnBastion'):
                    self.verify()
                    self.detached = True
                    if not self.rescue:
                        self.select(n,{})
                        self.summary()
                        self.report['finished'] = True
                        return True
                elif n-self.impact > 1.5*HZ and not v('BastionLeaving'):
                    keys['E'] = 1
            elif not v('OnBastion'):
                self.operate(n,t,keys)
            elif g('Winding') or g('Spent'):
                self.observe(n)
            elif v('BastionAge')>.89:
                self.line_up(n,keys)
            if not self.detached:
                self.select(n,keys)
                return
        end = qa_starlane.Case.frame(self,n,t)
        if end:
            self.checks.update(rescued=self.detached and v('AtReturn') and v('Rescued') and v('Reentered'),
                               fleet=13<=v('FleetScore')==v('OfflineCount')<=16 and v('ShieldLoss')==3,
                               no_more_rounds=g('Spent')==g('Strikes')==g('AuxHits')==1 and g('FlagHits')==0)
            assert all(self.checks.values()), self.checks
        return end
