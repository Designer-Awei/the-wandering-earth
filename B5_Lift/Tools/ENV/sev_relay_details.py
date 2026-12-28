"""Fixed space frames inside the LFT-02 relay. Exchange-local metres, Z up.

Append to the existing Exchange mesh once. All three relay instances then
share the same geometry, slots and parent transform. No moving parts here.
"""
from math import atan2, tau
from kit import both, circle, rot
from sev_route import JET, RX


# A 45 degree service bay on the rear quarter leaves an unobstructed vertical
# passage. The return chords step out behind the 28.9 m trailing camera path.
PITCH = tau / 32
FIRST, LAST = 19, 47
SPOKES = (20, 24, 28, 30, 32, 34, 36, 40, 44, 46)
BORE, BACK = 24.24, 26.04


def _guide(m, side):
    """Triangular girder with a recessed return across the service bay."""
    near = -14.85 if side < 0 else 17.14
    far = near + 1.96 * side
    mid = (near + far) * .5
    chords = ((BORE, near, .31, .24, 'Film02'),
              (BORE, far, .23, .27, 'Gimbal02'),
              (BACK, mid, .34, .38, 'Oil02'))
    for r, z, width, height, finish in chords:
        m.ring((0, 0, z), r-width*.5, r+width*.5, height, finish, 84,
               FIRST*PITCH, LAST*PITCH)
        r_back = 31.23 + (r-BORE)*.81
        m.ring((0, 0, z), r_back-width*.5, r_back+width*.5, height,
               finish, 12, LAST*PITCH, (FIRST+32)*PITCH)
        for j in (FIRST, LAST):
            m.beam(circle(r, j*PITCH, z), circle(r_back, j*PITCH, z),
                   width, height, finish)

    for i in range(96):
        a = (FIRST + i/3)*PITCH
        b = a + PITCH/3
        inner, outer = (BORE, BACK) if i < 84 else (31.23, 32.688)
        low, high = (far, near) if i % 2 else (near, far)
        m.beam(circle(inner, a, low), circle(inner, b, high), .118, .134, 'Wash02')
        m.beam(circle(inner, a, low), circle(outer, a, mid), .14, .16, 'Film02')
        m.beam(circle(inner, b, high), circle(outer, a, mid), .116, .132, 'Gimbal02')
        if i % 2 == 0:
            m.beam(circle(inner, a, near), circle(inner, a, far), .17, .18, 'Oil02')
            m.beam(circle(inner, a, far), circle(outer, a, mid), .14, .16, 'Film02')
            m.beam(circle(inner, a, far), circle(outer, b, mid), .099, .106, 'Film02')

    for j in (FIRST, LAST):
        with m.at(rot(j*PITCH)):
            for k in range(3):
                x = BORE + k*2.33
                z, end = (near, far) if k % 2 else (far, near)
                m.beam((x, 0, z), (x+2.33, 0, end), .19, .24, 'Film02')
            for x in (BORE, 31.23):
                m.box((x, 0, mid), (.57, .56, 2.36), 'Oil02')
                m.box((x, 0, far), (.72, .68, .24), 'Wash02')
            # Seat the return on the inner rolled flange of the original drum.
            heel = -13.59 if side < 0 else 14.37
            m.beam((32.69, 0, mid), (36.88, 0, heel), .46, .39, 'Film02')
            # The service return is offset radially. Carry its free edge into
            # the next drum panel with a flared diagonal, a cross-laced web
            # and recessed lamps on the two lip nodes. Keep the centre clear
            # for the moving maintenance carriage / trailing mount.
            s = -1 if j == FIRST else 1
            nose, root = (24.24, 0, far), (30.68, 4.61*s, far)
            m.beam(nose, root, .32, .37, 'Film02')
            m.beam((24.24,0,near),(30.68,4.61*s,near),.29,.36,'Wash02')
            m.beam((25.98,0,mid),(32.32,4.73*s,mid),.34,.31,'Gimbal02')
            for q in range(3):
                u, v = q/3, (q+1)/3
                m.beam((24.24+6.44*u, 4.61*u*s, far if q%2 else near),
                       (24.24+6.44*v, 4.61*v*s, near if q%2 else far), .19,.23,'Wash02')
                m.beam((24.24+6.44*v, 4.61*v*s, far),
                       (25.98+6.34*v, 4.73*v*s, mid), .18,.21,'Oil02')
            m.box((30.68, 4.61*s, mid), (.83,.94,2.48), 'Oil02')
            m.box((24.18, .03*s, mid), (1.12,1.47,2.17), 'Gimbal02')
            m.box((24.18, .03*s, far + side*.17), (.85,1.28,.3),'Oil02')
            m.box((24.18, .03*s, far + side*.34), (.19,.85,.075),'WhiteTube')
    # Pairs of steel hangers sit on the existing longitudinal race girders.
    for i in both():
        for j in both():
            with m.at(rot(atan2(j*JET, i*RX))):
                track = -12.797 if side < 0 else 16.056
                for s in both():
                    y = 1.937*s
                    m.beam((24.16, y, near), (24.16, y, track), .36, .38, 'Film02')
                    m.beam((25.96, y, mid), (27.0, y, track), .26, .27, 'Gimbal02')
                    m.box((24.16, y, near), (.64, .72, .44), 'Wash02')
    return near, mid, far


def _cantilever(m, side, near, mid):
    """Tapered three-chord spine. The broad face carries shear in plan."""
    shoulder = -13.59 if side < 0 else 14.72
    heel = -10.08 if side < 0 else 11.45

    def node(k):
        t = k / 4
        x = BACK + (37.42 - BACK) * t
        w = .95 + .96*t
        z = mid + (shoulder-mid)*t
        return ((x, -w, z), (x, w, z),
                (BORE + (36.88-BORE)*t, 0, near + (heel-near)*t))

    tip, root = node(0), node(4)
    for i in range(3):
        m.beam(tip[i], root[i], .31, .34, 'Film02' if i == 2 else 'Gimbal02')
    for k in range(5):
        frame = node(k)
        m.beam(frame[0], frame[1], .22, .19, 'Oil02')
        for i in (0, 1):
            m.beam(frame[i], frame[2], .17, .19, 'Film02')
        if k == 4:
            break
        end = node(k+1)
        m.beam(frame[k % 2], end[1-k % 2], .17, .19, 'Wash02')
        for i in (0, 1):
            a, b = (frame[i], end[2]) if k % 2 else (frame[2], end[i])
            m.beam(a, b, .14, .16, 'Gimbal02')
    for s in both():
        m.box((BACK, s*.95, mid), (.58, .47, .68), 'Oil02')
        m.box((37.42, s*1.91, shoulder), (.82, .67, .57), 'Film02')
        # End sockets land on the middle drum's rolled chords, above and
        # below the induction lamps. The two lines fan out in azimuth.
        foot = (BORE+.13, s*.36, near)
        anchor = (32.32, s*3.51, .13 if side < 0 else 3.81)
        m.rod(foot, anchor, .073, 'Cord02', 6)
        for pt, other in ((foot, anchor), (anchor, foot)):
            collar = tuple(a + .072*(b-a) for a, b in zip(pt, other))
            m.rod(pt, collar, .195, 'Gimbal02', 8, r2=.113)
        m.box(anchor, (.62, .59, .69), 'Oil02')
    m.chamfer((BORE, 0, near), (.98, 1.47, .68), .18, 'Film02')


def _inspection(m, near, mid, far):
    """A service landing, switchgear and handrails at selected load nodes."""
    # The bottom face is a webbed floor pan, not another illuminated block.
    floor = far-.16
    m.chamfer((25.6, 0, floor), (3.31, 4.07, .29), .34, 'Oil02')
    for y in (-1.39, -.56, .56, 1.39):
        m.box((25.6, y, floor-.194), (2.91, .119, .157), 'Gimbal02')
    for s in both():
        y = s*1.82
        m.beam((24.3, y, floor), (24.23, y, near), .16, .19, 'Film02')
        m.beam((27.0, y, floor), (25.97, y, mid), .18, .21, 'Film02')
        m.box((25.53, y, floor-.201), (2.92, .24, .172), 'Wash02')
        for x in (24.34, 25.52, 26.94):
            m.box((x, y, floor+.62), (.08, .08, 1.16), 'Gimbal02')
        for z in (.68, 1.18):
            m.box((25.67, y, floor+z), (2.73, .078, .078), 'Gilt02')
    m.chamfer((24.18, .37, mid), (1.11, 1.86, 1.99), .15, 'Film02')
    m.box((23.61, .37, mid), (.132, 1.48, 1.69), 'Heat02')
    m.box((23.53, .13, mid+.38), (.133, .97, .71), 'Wash02')
    for k in range(4):
        m.box((23.51, .13, mid-.59+.145*k), (.12, .93, .084), 'Gimbal02')
    for i in (0, 1):
        m.cyl((23.64, .88+i*.198, mid), .093, 1.64, 'Gilt02' if i else 'Gimbal02', 6)
    m.box((24.15, .37, near+.13), (1.12, 1.68, .18), 'Gimbal02')


def _bus(m):
    """Paired feed lines, saddles and isolators on the central drum."""
    for r, z, width, finish in ((28.43, .12, .24, 'Oil02'), (28.61, .63, .17, 'Gimbal02'),
                                (28.85, .98, .136, 'Gilt02')):
        m.ring((0, 0, z), r-width/2, r+width/2, width, finish, 84,
               FIRST*PITCH, LAST*PITCH)
    for j in range(FIRST, LAST+1):
        with m.at(rot(j*PITCH)):
            m.box((28.64, 0, .55), (.69, .24, 1.21), 'Film02')
            m.beam((28.44, 0, .12), (32.43, 0, .13), .23, .24, 'Film02')
            m.beam((28.64, 0, .94), (32.48, 0, 3.81), .16, .18, 'Oil02')
            if j % 4 == 0:
                m.chamfer((29.67, 0, .57), (1.86, 1.69, 1.69), .18, 'Oil02')
                m.box((28.77, 0, .61), (.164, 1.38, 1.18), 'Film02')
                for y in (-.56, 0, .56):
                    m.cyl((29.49, y, 1.61), .189, .62, 'Gimbal02', 8)
                    m.cyl((29.49, y, 1.81), .23, .135, 'Wash02', 8)
                    m.rod((29.49, y, 1.93), (32.47, y, 3.79), .071, 'Cord02', 6)


def accumulator(m):
    """A ribbed pressure vessel foot with a recessed annular inspection light."""
    from kit import tr
    with m.at(tr((47.16, 0, -10.6))):
        # The base closes against the top plate. The light is hidden behind
        # a pressure lip so only the full underside shows its entire arc.
        m.ring((0, 0, -.104), 1.64, 2.22, .288, 'Gimbal02', 24)
        m.ring((0, 0, -.322), 1.81, 2.29, .174, 'Film02', 24)
        m.ring((0, 0, -.221), 1.19, 1.46, .222, 'Magnet02', 24)
        m.cyl((0, 0, -.18), 1.22, .52, 'Oil02', 24, r2=1.64)
        m.cyl((0, 0, -.51), .77, .18, 'Gimbal02', 12)
        m.cyl((0, 0, -.614), .43, .114, 'Heat02', 12)
        for i in range(8):
            with m.at(rot((i+.5)*tau/8)):
                m.box((1.59,0,-.439),(1.24,.217,.212),'Film02' if i%2 else 'Wash02')
                m.cyl((1.984,0,-.581), .131,.119,'Oil02',6)
                if not i%2:
                    m.beam((2.16,0,-.314),(2.72,0,3.16),.32,.384,'Gimbal02')
                    m.box((2.587,0,2.51),(.56,.592,.41),'Wash02')


def reinforce_exchange(m):
    """Call after the stock cage, immediately before registering Exchange."""
    for side in both():
        near, mid, far = _guide(m, side)
        for j in SPOKES:
            with m.at(rot(j*PITCH)):
                _cantilever(m, side, near, mid)
                if side < 0 and j % 4 == 0:
                    _inspection(m, near, mid, far)
    _bus(m)
