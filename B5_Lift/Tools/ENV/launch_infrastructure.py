"""B4's ground service plant. All coordinates in the original port datum.

The four machined pads on GantryWorks carry the two pressure stations and
two unequal access towers. Their galleries lead to the existing Quay frames.
Use the LiftPort attachment convention so only District moves at departure.
"""
from math import atan2, ceil, cos, hypot, pi, sin, tau

from flightkit import Mesh, Matrix, angles, both, circle, placard, rot, tf, tr
from pilgrim import emit


WEST, EAST, BANK = -13.32, 21.32, 15.243
FOOT = -3.875                  # top of the existing load buttons + 62.5 mm
RISE = 6.6875                  # floors 2 and 10 meet DepartureDeck_1 and _2
SPAN = (EAST - WEST - 5.32) / 4
MAINS = ((-.471, -1.226, .316), (.321, -1.174, .364), (-.194, -.581, .108))
JIB_YAW = .761
RELAY_FLOOR = -1.75            # keep the roof below the departing aft sightline


def _rail(m, start, end, toe=True):
    """Post spacing follows the real run, including the sloped flights."""
    x, y, z = start
    dx, dy, dz = (b-a for a, b in zip(start, end))
    count = max(1, ceil(hypot(dx, dy) / 1.39))
    for i in range(count+1):
        u = i / count
        p, q, h = x+u*dx, y+u*dy, z+u*dz
        m.box((p, q, h+.51), (.044, .044, 1.09), 'Iron')
        m.box((p, q, h+.069), (.078, .078, .146), 'Etched')
    for h, r, color in ((1.064, .026, 'Safety'), (.536, .018, 'Etched')):
        m.rod((x, y, z+h), (x+dx, y+dy, z+dz+h), r, color, 8)
    if toe:
        m.box((x+dx/2, y+dy/2, z+.064), (hypot(dx, dy), .032, .132),
              'Iron', rot(atan2(dy, dx)))


def _elbow(m, center, radius, pipe, start, color='Titan'):
    # Circular bends in the XZ plane, not overlapping cylinders at a corner.
    profile = [(radius+pipe*cos(a), pipe*sin(a)) for a in angles(12)]
    with m.at(tf(center, rx=pi/2)):
        m.lathe(profile, color, 8, start, start+pi/2)


def _light(m, x, y, z, side=1):
    """Hooded industrial strip, with an inset lens and paired mounting clips."""
    m.box((x, y, z), (.707, .168, .178), 'Petrol')
    m.box((x, y+.086*side, z-.012), (.577, .027, .068), 'WhiteTube')
    m.box((x, y+.067*side, z+.089), (.766, .255, .029), 'Etched')
    for d in both():
        m.box((x+d*.322, y, z), (.038, .202, .219), 'Iron')


def _saddle():
    m = Mesh()
    # The existing black concentric isolator remains visible between the legs.
    m.cyl((0, 0, -.032), .61, .073, 'Etched', 24)
    m.cyl((0, 0, .078), .82, .159, 'Iron', 24, r2=1.11)
    for a in angles(12):
        m.cyl(circle(.952, a, .168), .054, .089, 'Etched', 6)
    for d in both():
        x = d*1.83
        m.box((x, .987, -.138), (.282, 6.106, .361), 'Iron')
        m.box((x, .987, -.343), (.446, 6.106, .068), 'Etched')
        for s in both():
            y = s*1.974
            m.chamfer((x, y, -3.306), (1.08, .865, 1.002), .147, 'TankCoat')
            m.box((x, y, -2.763), (.877, .72, .102), 'Petrol')
            m.beam((x, y, -2.718), (d*1.514, s*1.361, -.152), .347, .391, 'Iron')
            m.beam((x, y, -2.697), (d*.377, s*1.692, -.225), .208, .194, 'Etched')
            for dx in both():
                m.cyl((x+.337*dx, y, -2.692), .058, .083, 'Etched', 6)
            if d > 0:
                m.box((0, y, -.166), (4.197, .232, .367), 'Iron')
                m.box((0, y+.119*s, -.133), (1.787, .041, .142), 'Safety')
        m.beam((x, 2., -2.441), (x, 3.764, -.231), .194, .209, 'Iron')
        # Paired terminal blocks allow either end of the skid to take a span.
        m.chamfer((d*2.226, 3.297, -.881), (.688, 2.202, 1.507), .096, 'Iron')
        for py, pz, radius in MAINS:
            m.cyl((d*2.616, 3.312+py, .128+pz), radius+.051, .141, 'Etched', 14, 'X')
            m.cyl((d*2.693, 3.312+py, .128+pz), radius+.019, .037, 'Petrol', 14, 'X')
    m.chamfer((0, .395, .017), (4.689, 5.412, .151), .273, 'Slate')
    m.box((0, 3.621, .023), (5.37, 1.007, .148), 'Etched')
    return m


def _stairs(m):
    """Two 18-riser industrial flights per tier. Keep the stairwell open."""
    half = RISE/2
    for d in both():
        z = 0. if d == 1 else half
        y = 2.144 if d == 1 else 3.24
        for side in both():
            edge = y+side*.473
            m.beam((-1.841*d, edge, z-.111), (1.841*d, edge, z+half-.111), .113, .154, 'Iron')
            _rail(m, (-1.795*d, edge, z+.024), (1.795*d, edge, z+half+.024), False)
        for i in range(18):
            x, h = d*3.62*((i+.5)/18-.5), z+half*(i+1)/18
            m.box((x, y, h-.031), (.246, .955, .062), 'Etched')
            m.box((x-.108*d, y, h-.029), (.036, .967, .068),
                  'Safety' if i in (0, 17) else 'Iron')
        # Landings span both flights. The outside edge is bracketed to a chord.
        x = 2.276*d
        m.box((x, 2.66, z+half-.089), (1.069, 2.342, .178), 'Slate')
        m.beam((1.56*d, 1.34, z+half-1.63), (x, 3.462, z+half-.176), .171, .172, 'Iron')
        _rail(m, (x+d*.505, 1.528, z+half), (x+d*.505, 3.776, z+half))
        _rail(m, (x-d*.504, 3.776, z+half), (x+d*.46, 3.776, z+half))
        _light(m, x, 3.823, z+half-.148)


def _tier():
    m = Mesh()
    h = RISE
    for d in both():
        for s in both():
            x, y = d*1.54, s*1.33
            # Fabricated H-sections, fishplates and actual splice bolts.
            m.box((x, y, h/2), (.124, .354, h), 'Iron')
            for q in both():
                m.box((x, y+q*.174, h/2), (.386, .057, h), 'Slate')
                m.box((x+q*.078, y, .296), (.048, .301, .744), 'Etched')
                for t in (.112, .494):
                    m.cyl((x+q*.113, y, t), .044, .054, 'Petrol', 6, 'X')
            m.box((x, y, h-.224), (.493, .488, .466), 'Iron')
            m.box((x, y+s*.251, h-.247), (.446, .032, .117), 'Carmine')
        for z in (.09, h/2, h-.058):
            m.box((d*1.54, 0., z), (.253, 2.701, .263), 'Iron')
            m.box((0., d*1.33, z), (3.06, .243, .259), 'Iron')
        for i in range(2):
            z, q = i*h/2, (-1 if i else 1)
            m.beam((d*1.54, -1.329*q, z), (d*1.54, 1.329*q, z+h/2), .172, .163, 'Etched')
        m.beam((d*1.53, -1.364, .12), (-d*1.53, -1.364, h-.16), .177, .197, 'Iron')
        for j in range(2):
            y = .59 if j else -.623
            x = d*.611
            m.cyl((x, y, h/2), .333 if j else .437, h, 'TankCoat' if j else 'Titan', 16)
            for k in (.617, h/2, h-.618):
                m.cyl((x, y, k), .387 if j else .494, .153, 'Iron', 16)
            if not j:
                m.cyl((x, y, 1.21), .444, .367, 'Carmine', 16)
                m.cyl((x, y, 1.47), .444, .064, 'Etched', 16)
        for k in range(3):
            y = -.45+k*.449
            m.cyl((d*1.857, y, h/2), .119 if k else .151, h, 'Petrol' if k else 'Titan', 10)
        for z in (.741, h/2, h-.716):
            m.box((d*1.839, .0, z), (.431, 1.609, .135), 'Etched')
    m.box((0., 0., h-.141), (3.152, 2.74, .234), 'Slate')
    m.box((0., -1.36, h/2), (.573, .328, .699), 'Etched')
    # Small instrumentation cabinets interrupt the long vertical pipe rhythm.
    m.chamfer((.0, -1.582, h/2), (1.915, .531, 1.391), .098, 'Slate')
    for d in both():
        m.box((.453*d, -1.86, h/2), (.874, .066, 1.214), 'TankCoat')
        for i in range(5):
            m.box((d*.453, -1.904, h/2-.36+i*.093), (.631, .066, .044), 'Petrol')
    _light(m, 0., -1.929, h/2+.424, -1)
    _stairs(m)
    return m


def _gallery(length, pipeway):
    """A plate girder carries the crew deck. Twin mains run in the dry bay."""
    m = Mesh()
    n = 6 if pipeway else 8
    for side in both():
        y = .949*side
        for z, w in ((-.216, .341), (-1.82, .298)):
            m.box((0, y, z), (length, .133, w), 'Iron')
            for d in both():
                m.box((0, y, z+d*w/2), (length, .253, .048), 'Etched')
        for j in range(n):
            x = (j/n-.5)*length
            z0, z1 = (-1.761, -.254) if j % 2 else (-.254, -1.761)
            m.beam((x, y, z0), (x+length/n, y, z1), .129, .123, 'Iron')
            m.box((x, y, z0), (.272, .223, .41), 'Slate')
            if j % 2 == 0:
                m.box((x, y, -1.009), (.14, .17, 1.48), 'Iron')
                if side > 0:
                    m.box((x, 0, -1.72), (.176, 1.936, .167), 'Etched')
        for z in (-1.721, -.278):
            m.box((length/2, y, z), (.267, .265, .369), 'Slate')
        _rail(m, (-length/2, y, 0.), (length/2, y, 0.))
        for j in range(n):
            x = ((j+.5)/n-.5)*length
            m.box((x, y*1.121, -.216), (length/n-.041, .048, .211),
                  'Safety' if j in (1, 2) else 'Slate')
        _light(m, length*.175*side, 1.122*side, -1.82, side)
    for i in range(n):
        x = length*((i+.5)/n-.5)
        m.box((x, 0., -.057), (length/n-.014, 1.941, .114), 'Slate')
        for k in range(4):
            m.box((x+(k-1.5)*length/n*.222, 0., .007), (.039, 1.529, .022), 'Etched')
    for i, (y, z, r) in enumerate(MAINS):
        m.cyl((0, y, z), r, length, 'Titan' if i == 1 else 'Iron', 14, 'X')
        for j in range(3):
            x = (j-1)*length*.406
            m.cyl((x, y, z), r+.054, .112, 'Etched', 12, 'X')
            m.cyl((x+.122, y, z), r+.008, .069, 'Carmine' if i == 1 else 'Safety', 12, 'X')
    if pipeway:
        # Deflection rods and a bowed cable tray form the side silhouette.
        for side in both():
            m.rod((-length*.494, side, -1.86), (0., side, -2.694), .061, 'Titan', 9)
            m.rod((length*.494, side, -1.86), (0., side, -2.694), .061, 'Titan', 9)
            m.box((0., side, -2.246), (.137, .122, 1.083), 'Iron')
        m.box((0., 0., -2.679), (.173, 2.111, .177), 'Etched')
        # Keep this leg inboard of the five existing power ducts.
        m.chamfer((0., -1.716, -3.417), (.963, .863, .937), .131, 'TankCoat')
        m.box((0., -1.716, -2.951), (.766, .729, .143), 'Petrol')
        m.box((0., -1.716, -2.283), (.364, .391, 1.396), 'Iron')
        m.beam((0., -1.721, -2.829), (0., -.936, -1.842), .181, .197, 'Etched')
        m.box((0., -1.311, -1.828), (.428, 1.244, .213), 'Iron')
        m.box((0., -1.718, -2.222), (.382, .412, .184), 'Safety')
    return m


def _balcony():
    """Wrap a landing round the risers only on floors served by a gallery."""
    m = Mesh()
    m.box((0., -2.493, -.112), (6.11, 1.209, .224), 'Slate')
    for d in both():
        m.box((2.551*d, -.182, -.093), (1.028, 3.414, .186), 'Etched')
        m.box((2.55*d, -.167, -.262), (.184, 3.571, .213), 'Iron')
        m.beam((d*1.524, -1.337, -2.369), (d*2.949, -2.931, -.224), .183, .216, 'Iron')
        m.beam((d*1.524, 1.337, -1.66), (d*2.951, 1.124, -.209), .139, .18, 'Etched')
        _rail(m, (d*3.017, -.96, 0.), (d*3.017, 1.461, 0.))
        m.box((2.481*d, -2.388, -.279), (1.206, 1.342, .172), 'Iron')
        _light(m, d*2.117, -3.146, -.126, -1)
    _rail(m, (-.935, -3.021, 0.), (.935, -3.021, 0.))
    m.box((0., -3.125, -.103), (2.639, .078, .214), 'Safety')
    return m


def _handwheel(m, x, y, z, radius):
    with m.at(tf((x, y, z), rx=pi/2)):
        m.cyl((0., 0., -.168), .045, .452, 'Titan', 10)
        m.torus((0., 0., 0.), radius, .023, 'Carmine', 18, 6)
        for a in angles(3):
            m.rod((0., 0., .015), circle(radius, a), .016, 'Etched', 6)
        m.cyl((0., 0., .039), .063, .081, 'Petrol', 6)


def _eye(m, x, y, z):
    """Welded lifting eye. The pin bore remains open for a shackle."""
    m.chamfer((x, y, z+.025), (.331, .196, .069), .044, 'Iron')
    with m.at(tf((x, y, z+.111), rx=pi/2)):
        m.ring((.0, .0, .0), .043, .102, .065, 'GripPaint', 16)
    for d in both():
        m.cyl((x+d*.131, y, z+.068), .021, .031, 'Etched', 6)


def _trunk(m, left, right, y, z, stations):
    """Three separate service lines, their saddles and the swaged end blocks."""
    center, length = (left+right)/2, right-left
    for x in (left, right):
        m.box((x, y, (z-.243)/2), (.317, .546, z-.227), 'Petrol')
        m.chamfer((x, y, z-.03), (.391, .691, .449), .074, 'Iron')
        m.chamfer((x, y, z+.203), (.321, .581, .051), .053, 'Etched')
        m.box((x, y, z+.234), (.061, .528, .021), 'GripPaint')
    for j, (offset, r, c) in enumerate(((-.201, .077, 'Petrol'), (.0, .093, 'Etched'),
                                        (.173, .045, 'Carmine'))):
        m.cyl((center, y+offset, z), r, length, c, 12, 'X')
        for d in both():
            x = center+d*(length/2-.253)
            m.cyl((x, y+offset, z), r+.029, .157, 'Etched' if j == 0 else 'Iron', 10, 'X')
            m.cyl((x-.092*d, y+offset, z), r+.014, .038, 'GripPaint', 10, 'X')
    for x in stations:
        m.box((x, y, z-.104), (.172, .699, .175), 'Iron')
        m.box((x, y, z+.044), (.082, .681, .149), 'Etched')
        for d in both():
            m.cyl((x, y+d*.313, z+.129), .026, .041, 'Petrol', 6)


def _fan(m, x, y, z):
    """Low-profile rotor inside the roof exhaust, below a concentric guard."""
    with m.at(tr((x, y, z))):
        m.cyl((0., 0., .009), .729, .037, 'Petrol', 32)
        m.ring((0., 0., .078), .613, .686, .142, 'Iron', 32)
        m.ring((0., 0., .146), .631, .699, .037, 'Etched', 32)
        for a in angles(9):
            with m.at(rot(a)):
                m.extrude([(.102, -.047), (.381, -.136), (.557, -.24),
                           (.599, -.103), (.57, .017), (.135, .072)], .046, .088, 'Slate')
        m.cyl((.0, .0, .089), .163, .152, 'Etched', 16, r2=.117)
        m.cyl((.0, .0, .169), .068, .047, 'Petrol', 8)
        for i in range(3):
            r = .245+i*.144
            m.ring((0., 0., .133), r-.009, r+.009, .038, 'Etched', 28)
        for a in angles(6, pi/6):
            m.rod(circle(.094, a, .144), circle(.647, a, .144), .013, 'Iron', 6)


def _pier_roof():
    """Fixed portal above the moving Jetway, registered to west_terminal.portal.

    Local floor is the snow cap (5.177 m). Keep every new fitting above the
    fixed roof slab. The sleeve translates 8.613 m underneath it at departure.
    """
    m = Mesh()
    # Register to the three visible vent bases. The fourth lies under the lift.
    for i in range(3):
        x = -16.544-2.687*i
        with m.at(tr((x, .617, .295))):
            m.chamfer((0., 0., -.089), (2.147, 3.367, .232), .176, 'Iron')
            m.chamfer((0., 0., .036), (1.941, 3.199, .061), .121, 'Petrol')
            for d in both():
                m.box((d*.965, 0., .086), (.121, 2.929, .127), 'Etched')
                m.box((0., d*1.547, .081), (1.817, .11, .117), 'Slate')
                for j in (-1, 0, 1):
                    m.cyl((d*.967, j*1.31, .151), .033, .041, 'Petrol', 6)
                _eye(m, d*.786, d*1.548, .137)
            if i == 1:
                for d in both():
                    _fan(m, .0, d*.753, .061)
            else:
                # Bent vanes sit in a genuinely recessed, dark plenum.
                for j in range(11):
                    m.box(((j-5)*.158, .0, .129), (.127, 2.949, .056),
                          'Slate', rot(.52, 'Y'))
                for d in both():
                    m.box((0., d*.619, .179), (1.918, .061, .062), 'Etched')
            m.box((.0, -1.554, .145), (.343, .111, .036), 'GripPaint')
    # Clear inspection strip between the louvers and the service mains.
    for d in both():
        m.box((-18.876, -1.812+d*.424, .056), (9.831, .063, .131), 'Iron')
    for i in range(5):
        x = -14.94-i*1.968
        m.chamfer((x, -1.812, .153), (1.966, 1.116, .118), .062, 'Iron')
        m.chamfer((x, -1.812, .214), (1.872, .908, .038), .069, 'Slate')
        for d in both():
            m.box((x, -1.812+d*.501, .227), (1.853, .041, .037), 'GripPaint')
            for s in both():
                m.cyl((x+.862*d, -1.812+s*.381, .239), .027, .031, 'Etched', 6)
        if i in (0, 3):
            placard(m, 4 if i == 0 else 2, (x, -1.812, .236), .78, 'Z')
        else:
            for j in range(9):
                m.box((x+(j-4)*.186, -1.812, .24), (.043, .657, .021), 'Etched')
    _trunk(m, -23.771, -14.351, -2.941, .289, [-15.264-i*2.687 for i in range(4)])
    # The opposite edge carries a low guide rail and its captive rollers.
    m.box((-18.998, 2.969, .191), (9.854, .449, .149), 'Iron')
    m.cyl((-18.998, 2.969, .281), .096, 9.896, 'Etched', 12, 'X')
    for i in range(4):
        x = -15.264-i*2.687
        m.box((x, 2.969, .071), (.441, .394, .162), 'Iron')
        m.chamfer((x, 2.969, .266), (.477, .543, .298), .067, 'Slate')
        m.cyl((x, 2.969, .341), .163, .571, 'Petrol', 16, 'Y')
        m.cyl((x, 2.969, .341), .094, .603, 'Etched', 10, 'Y')
    # The station wall takes the ladder load at the step up to the concourse.
    for d in both():
        m.box((-23.816, -1.799+d*.349, .717), (.063, .062, 1.108), 'Etched')
        m.box((-23.957, -1.799+d*.349, 1.079), (.377, .081, .085), 'Iron')
    for i in range(3):
        m.cyl((-23.816, -1.799, .413+.287*i), .031, .768, 'GripPaint', 10, 'Y')
    return m


def _head_roof():
    """Upper landing and transverse service tracks on the glazed lift head."""
    m = Mesh()
    # Keep the sightline low and the exposed field of snow between the two runs.
    ribs = [-25.91-i*1.98 for i in range(7)]
    _trunk(m, -38.196, -25.297, -5.146, .371, ribs)
    for x in ribs:
        for y in (-5.146, .471):
            m.box((x, y, .124), (.317, .928, .261), 'Iron')
        m.box((x, -2.278, .276), (.154, 4.799, .053), 'Etched')
    for y in (-.081, 1.024):
        m.box((-31.667, y, .283), (14.287, .139, .192), 'Iron')
        m.box((-31.667, y, .381), (14.431, .212, .027), 'Etched')
    for i in range(7):
        x = -25.071-i*1.961
        m.chamfer((x, .472, .367), (1.891, .963, .114), .091, 'Slate')
        if i == 1:
            placard(m, 14, (x, .472, .427), .854, 'Z')
        else:
            for j in range(9):
                m.box((x+(j-4)*.196, .471, .427), (.047, .718, .022), 'Iron')
    # Two access covers with hinged dog latches, flush hatch and tie-down eyes.
    for x in (-26.9, -32.84):
        m.chamfer((x, -2.407, .087), (1.684, 3.506, .212), .185, 'Iron')
        m.chamfer((x, -2.407, .226), (1.521, 3.292, .099), .149, 'Etched')
        m.chamfer((x, -2.407, .274), (1.398, 3.126, .043), .133, 'Slate')
        for d in both():
            m.box((x, -2.407+1.404*d, .302), (1.171, .096, .046), 'GripPaint')
            for j in range(3):
                y = -2.407+(j-1)*1.143
                m.box((x+d*.714, y, .296), (.234, .237, .097), 'Iron')
                m.cyl((x+d*.714, y, .327), .077, .301, 'Etched', 10, 'Y')
            _eye(m, x+.497*d, -2.407+.963*d, .293)
        placard(m, 14, (x, -2.407, .299), 1.015, 'Z')
    # Low curved conduit returns and footings tie the beacon pair into the roof.
    for i in range(2):
        y = -3.116+i*1.492
        m.cyl((-34.91, y, .183), .319, .371, 'Iron', 16)
        m.cyl((-34.91, y, .379), .261, .071, 'GripPaint', 16)
        m.cyl((-34.91, y, .514), .173, .229, 'Etched', 12)
        for d in both():
            m.cyl((-34.91+.23*d, y, .421), .037, .058, 'Petrol', 6)
        m.cyl((-34.576, y, .263), .068, .317, 'Etched', 12, 'X')
        m.cyl((-34.543, y, .263), .091, .066, 'Iron', 12, 'X')
        joint = y+.193*(1-2*i)
        with m.at(tf((-34.42, joint, .263), rx=-pi/2)):
            _elbow(m, (0., 0., 0.), .193, .068, -pi/2 if i == 0 else 0., 'Etched')
        m.cyl((-34.227, joint, .263), .086, .087, 'Iron', 12, 'Y')
    m.cyl((-34.227, -2.37, .263), .068, 1.081, 'Etched', 12, 'Y')
    m.box((-34.227, -2.37, .163), (.213, .113, .343), 'Iron')
    # Recessed edge gutter with anchor tabs against the south fascia.
    m.box((-31.819, -6.587, .009), (11.592, .283, .085), 'Petrol')
    for j in range(6):
        x = -26.991-j*1.928
        m.box((x, -6.718, .062), (1.917, .074, .141), 'Etched')
        _eye(m, x, -6.562, .048)
    return m


def _buffer():
    m = Mesh()
    # Two insulated accumulators per skid. The vessel shoulders are spun
    # profiles with distinct flanges, gauge stubs and equalisation lines.
    for d in both():
        x = d*1.093
        with m.at(tr((x, .257, 0.))):
            m.cyl((0., 0., .31), .946, .438, 'Iron', 24)
            m.cyl((0., 0., .571), .832, .169, 'Etched', 24)
            m.lathe([(.179, .48), (.59, .51), (.781, .624), (.865, .813),
                     (.894, 1.), (.894, 4.828), (.871, 5.017), (.803, 5.188),
                     (.664, 5.356), (.486, 5.451), (.224, 5.508), (.179, 5.521)],
                    'TankCoat', 28)
            for j in range(3):
                m.cyl((0., 0., 1.068+1.713*j), .921, .109, 'Etched', 28)
            m.cyl((0., 0., 4.19), .898, .374, 'Carmine' if d > 0 else 'Petrol', 28)
            m.cyl((0., 0., 5.514), .274, .203, 'Iron', 20)
            m.cyl((0., 0., 5.621), .308, .072, 'Etched', 20)
            m.cyl((0., 0., 5.852), .112, .459, 'Titan', 14)
            _elbow(m, (-.318*d, 0., 6.077), .318, .112, 0. if d > 0 else pi/2)
            for a in angles(8):
                m.cyl(circle(.25, a, 5.67), .026, .052, 'Petrol', 6)
        m.cyl((x, -.988, 1.326), .161, 1.282, 'Titan', 14, 'Y')
        for y in (-.724, -.833, -1.139):
            m.cyl((x, y, 1.326), .224, .071, 'Iron', 14, 'Y')
        m.chamfer((x, -1.313, 1.326), (.467, .395, .448), .092, 'Iron')
        _handwheel(m, x, -1.862, 1.326, .243)
        m.cyl((x, -.826, 2.712), .063, 2.464, 'Etched', 10)
        m.cyl((x, -.871, 2.407), .169, .208, 'Petrol', 16, 'Y')
        m.cyl((x, -.984, 2.407), .132, .027, 'TankCoat', 16, 'Y')
        m.rod((x, -1.006, 2.407), (x-.072*d, -1.006, 2.476), .014, 'Iron', 6)
        m.box((x, -.65, 3.352), (.776, .096, .411), 'Iron')
        placard(m, 11 if d > 0 else 14, (x, -.705, 3.352), .748, 'Y', 1)
        m.cyl((2.046*d, 1.279, 2.218), .153, 4.213, 'Titan', 12)
        for k in range(4):
            m.cyl((2.046*d, 1.279, .633+k*1.056), .188, .113, 'Iron', 12)
        m.cyl((1.607*d, 1.282, 3.496), .142, .942, 'Etched', 12, 'X')
        m.cyl((x, .974, 3.496), .142, .924, 'Etched', 12, 'Y')
        _rail(m, (2.274*d, -2.172, .107), (2.274*d, 1.727, .107))
    m.cyl((.0, .257, 6.395), .112, 1.55, 'Titan', 14, 'X')
    m.cyl((.0, -1.313, 1.326), .134, 2.119, 'Titan', 14, 'X')
    m.cyl((.0, -1.313, .623), .159, 1.434, 'Iron', 14)
    m.cyl((.0, -1.313, .344), .233, .094, 'Safety', 14)
    _rail(m, (-2.285, -2.259, .098), (2.285, -2.259, .098))
    m.box((0., 2.485, .282), (3.823, 1.054, .364), 'Iron')
    for j in range(9):
        m.box(((j-4)*.419, 2.47, .469), (.322, .874, .063), 'Etched')
    return m


def _rack():
    """An open-sided relay bay just outside the boarding bridge clearance."""
    m = Mesh()
    for d in both():
        x = 2.013*d
        for q in both():
            y = 1.153*q
            m.chamfer((x, y, -5.667), (.876, .874, .985), .168, 'TankCoat')
            m.box((x, y, -.759), (.207, .201, 9.051), 'Iron')
            m.box((x, y-q*.121, -.765), (.316, .048, 9.049), 'Etched')
            for z in (-5.079, -2.504, -.362, 3.473):
                m.chamfer((x, y, z), (.42, .432, .411), .047, 'Slate')
                m.cyl((x, y+.214*q, z), .072, .114, 'Titan', 8, 'Y')
            m.beam((x, y, -2.521), (x, -y, -.341), .135, .143, 'Etched')
            m.beam((x, y, -2.524), (x, -y, -5.021), .155, .153, 'Iron')
        m.beam((x, 1.094, -.337), (x, -1.123, 3.377), .191, .153, 'Iron')
        m.beam((x, -1.122, -1.527), (x, -2.071, -.293), .135, .159, 'Etched')
        m.box((0., d*1.16, 3.489), (4.363, .229, .321), 'Slate')
        m.box((0., d*1.209, -.227), (4.364, .277, .314), 'Iron')
        m.box((0., d*1.186, -2.476), (4.199, .233, .204), 'Etched')
        m.cyl((d*.641, .29, -1.668), .218, 8.498, 'Titan', 16)
        m.cyl((d*1.268, .363, -1.667), .126, 8.486, 'Iron', 12)
        for k in range(6):
            z = -5.23+k*1.44
            m.cyl((d*.641, .29, z), .259, .133, 'Iron', 14)
            m.cyl((d*1.268, .363, z), .167, .115, 'Etched', 12)
            m.box((d*.968, .662, z), (1.193, .17, .168), 'Iron')
        _elbow(m, (d*.297, .29, 2.575), .344, .218, 0. if d > 0 else pi/2)
        m.cyl((d*.64, -.353, 1.234), .143, 1.107, 'Etched', 14, 'Y')
        m.cyl((d*.64, -.716, 1.234), .245, .093, 'Iron', 14, 'Y')
        _handwheel(m, d*.64, -1.018, 1.234, .213)
    m.cyl((0., .29, 2.919), .218, .611, 'Titan', 16, 'X')
    # Fall protection, tread grating, drip edge and a rear louvre wall.
    m.chamfer((0., -.354, -.077), (4.547, 3.674, .217), .179, 'Slate')
    for i in range(26):
        m.box(((i-12.5)*.163, -1.531, .051), (.136, 1.081, .043), 'Etched')
    for d in both():
        _rail(m, (d*.411, -2.119, .058), (d*2.123, -2.119, .058))
    m.chamfer((0., 0., 3.779), (4.684, 2.946, .233), .193, 'Iron')
    m.chamfer((0., .143, 3.917), (4.52, 2.412, .069), .141, 'TankCoat')
    for d in both():
        m.chamfer((d*1.127, .128, 3.979), (1.724, 1.876, .101), .161, 'Iron')
        for j in range(8):
            m.box((d*1.127, .128+(j-3.5)*.207, 4.052), (1.537, .164, .062),
                  'Etched', rot(.406, 'X'))
        _eye(m, d*1.886, -1.026, 3.948)
    for j in range(15):
        m.box((0., 1.217, .272+j*.203), (3.806, .308, .063), 'Slate', rot(.571, 'X'))
    m.box((0., -1.438, 3.448), (1.409, .126, .629), 'Petrol')
    placard(m, 14, (0., -1.505, 3.448), 1.138, 'Y', 1)
    for d in both():
        _light(m, d*1.385, -1.251, 3.49, -1)
        m.box((d*2.127, -1.272, 2.018), (.193, .233, 1.611), 'Petrol')
        m.box((d*2.127, -1.395, 2.369), (.071, .027, .621), 'Sodium')
    # An access ladder and a landing hoop below the relay room.
    for d in both():
        m.box((d*.247, -2.287, -2.539), (.058, .064, 6.578), 'Iron')
        for z in (-4.881, -3.397, -1.861, -.37):
            m.box((d*.247, -1.722, z), (.064, 1.181, .071), 'Etched')
    for i in range(19):
        m.cyl((0., -2.287, -5.679+i*.3), .019, .552, 'Etched' if i % 6 else 'Safety', 8, 'X')
    for j in range(4):
        m.ring((.0, -2.277, -3.847+j*1.081), .383, .409, .065, 'Iron', 12, pi, tau)
    for a in (1.251*pi, 1.5*pi, 1.749*pi):
        m.box((.394*cos(a), -2.277+.394*sin(a), -2.217), (.041, .041, 3.331), 'Etched')
    return m


def _derrick():
    """A single fixed service derrick, parked outboard with its hook stowed."""
    m = Mesh()
    with m.at(rot(-JIB_YAW)):
        m.chamfer((0., 0., .171), (3.966, 2.969, .433), .257, 'Slate')
    for r, h, z, c in ((1.794, .339, .463, 'Petrol'), (1.713, .111, .681, 'Etched'),
                       (1.562, .479, .923, 'Iron'), (1.674, .177, 1.202, 'Carmine')):
        m.cyl((0., 0., z), r, h, c, 36)
    for a in angles(24):
        m.cyl(circle(1.627, a, .757), .051, .103, 'Iron', 6)
    m.chamfer((-2.732, 0., 1.594), (9.147, 3.303, .647), .426, 'Iron')
    for j in range(4):
        m.chamfer((-5.833, 0., 2.166+j*.511), (2.618, 3.11, .492), .212, 'TankCoat')
    for s in both():
        m.box((-2.672, s*1.615, 1.641), (9.249, .206, .229), 'Safety')
        m.beam((-4.741, s*1.08, 1.921), (-.469, s*.66, 8.484), .372, .313, 'Iron')
        m.beam((.771, s*1.08, 1.816), (-.469, s*.66, 8.484), .308, .334, 'Carmine')
        _rail(m, (-6.916, s*1.603, 1.911), (-2.593, s*1.603, 1.911))
        _light(m, -5.869, s*1.654, 3.713, s)
    m.cyl((-.469, 0., 8.484), .326, 1.974, 'Etched', 18, 'Y')
    m.cyl((-.469, 0., 8.959), .151, .463, 'Petrol', 10)
    m.cyl((-.469, 0., 9.247), .111, .184, 'Warning', 10)
    m.cyl((-3.226, 0., 2.723), .596, 1.771, 'Petrol', 20, 'Y')
    for j in range(15):
        m.cyl((-3.226, (j-7)*.104, 2.723), .628, .044, 'Titan', 20, 'Y')
    # The foot of the jib pivots on the same axis as the heel blocks.
    for s in both():
        m.chamfer((1.056, s*1.13, 2.069), (.721, .431, .747), .079, 'Iron')
    m.cyl((1.056, 0., 2.25), .204, 2.849, 'Etched', 16, 'Y')
    # A taper in all three chords, panelled in constant-width bays.
    def chord(j, edge):
        return (1.056+1.598*j, edge*(1.13-.058*j), 2.25+.356*j+(0. if edge else 2.223-.136*j))
    for d in (-1, 0, 1):
        r = .154 if d else .173
        m.rod(chord(0, d), chord(11, d), r, 'Carmine', 10)
        for j in (2, 8):
            m.rod(chord(j, d), chord(j+2, d), r+.009, 'TankCoat', 10)
    for j in range(11):
        for s in both():
            m.rod(chord(j, s), chord(j, 0), .088, 'Iron', 8)
            m.rod(chord(j, s), chord(j+1, 0), .097, 'Etched', 8)
        m.rod(chord(j, 1), chord(j, -1), .085, 'Iron', 8)
        m.rod(chord(j, 1), chord(j+1, -1), .071, 'Iron', 8)
    for s in both():
        m.rod(chord(11, s), chord(11, 0), .11, 'Iron', 8)
        m.rod((-.469, .65*s, 8.484), chord(11, s), .052, 'Titan', 8)
        m.rod((-.469, .65*s, 8.484), chord(6, s), .038, 'Titan', 8)
        m.rod((-3.21, .47*s, 3.26), (-.469, .47*s, 8.763), .039, 'Titan', 8)
    # Sheaves and four reeved falls. The lifting eye stays out of the shaft.
    x, _, z = chord(11, 1)
    m.cyl((x, .0, z), .471, 1.219, 'Iron', 20, 'Y')
    m.cyl((x, .0, z), .174, 1.486, 'Etched', 16, 'Y')
    for s in both():
        for d in both():
            m.cyl((x+.247*s, .221*d, z-5.477), .028, 10.951, 'Titan', 7)
    m.chamfer((x, .0, z-11.213), (1.023, .91, .972), .163, 'Safety')
    for j in range(4):
        m.box((x, .0, z-10.953-.159*j), (1.052, .643, .076), 'Petrol')
    m.cyl((x, .0, z-11.907), .143, .634, 'Iron', 12)
    with m.at(tf((x, .0, z-12.538), rx=pi/2)):
        m.ring((.0, .0, 0.), .269, .421, .202, 'Etched', 23, .496, tau-.905)
    # A cantilevered cabin on the access side, with a recessed window band.
    m.box((-.201, -1.976, 1.523), (2.831, 1.704, .268), 'Iron')
    m.chamfer((-.237, -2.069, 2.115), (2.453, 1.473, 1.007), .224, 'TankCoat')
    m.chamfer((-.237, -2.069, 3.17), (2.417, 1.417, 1.231), .214, 'BlackGlass')
    m.chamfer((-.237, -2.069, 3.896), (2.745, 1.701, .254), .203, 'Etched')
    for i in range(4):
        m.box((-1.182+i*.631, -2.778, 3.17), (.071, .071, 1.221), 'Iron')
    _light(m, -.194, -2.862, 2.331, -1)
    return m


def install(a):
    """Export the service plant and fixed west roofs. All move with District."""
    for key, build in (
            ('YardSaddle', _saddle), ('YardTier', _tier), ('YardLanding', _balcony),
            ('YardFlume', lambda: _gallery(SPAN, True)), ('YardTie', lambda: _gallery(6.5, False)),
            ('YardAccumulator', _buffer), ('YardRelay', _rack), ('YardDerrick', _derrick)):
        a.part(key, build())
    for key, build, z in (('YardPierRoof', _pier_roof, 5.177), ('YardHeadRoof', _head_roof, 6.303)):
        a.part(key, build())
        emit(a, key, tr((0., 0., z)), zone='LiftPort')
    for d, side, levels in ((1, 'N', 10), (-1, 'S', 5)):
        def place(key, xyz, tag='', heading=0., stretch=1.):
            transform = tf(xyz, rz=heading) @ Matrix.Diagonal((stretch, 1., 1., 1.))
            emit(a, 'Yard'+key, transform, 'Yard'+key+'_'+side+tag, zone='LiftPort')

        yaw = 0. if d > 0 else pi
        for x, tag in ((WEST, '_W'), (EAST, '_E')):
            place('Saddle', (x, d*BANK, FOOT), tag, yaw)
        place('Accumulator', (WEST, d*BANK, FOOT), heading=yaw)
        place('Relay', (-9.826, d*5.961, RELAY_FLOOR), heading=yaw)
        for j in range(4):
            place('Flume', (WEST+2.66+(j+.5)*SPAN, d*(BANK+3.312), FOOT+.128), f'_{j}', yaw)
        for j in range(levels):
            place('Tier', (EAST, d*BANK, FOOT+j*RISE), f'_{j}', yaw)
        # The asymmetric quay offsets are taken from launchworks.gantry.
        # Tie lengths follow the anchors rather than scaling the whole tower.
        x0, y0 = 11.87+.39*d+1.568, 9.53*d-1.374+1.086*d
        x1, y1 = EAST-2.682, d*(BANK-2.507)
        delta = (x1-x0, y1-y0)
        for j in ((2, 6, 10) if d > 0 else (2, 5)):
            z = FOOT+j*RISE
            place('Landing', (EAST, d*BANK, z), f'_{j}', yaw)
            place('Tie', ((x0+x1)/2, (y0+y1)/2, z-.014), f'_{j}',
                  atan2(delta[1], delta[0]), hypot(*delta)/6.5)
    emit(a, 'YardDerrick', tf((EAST, BANK, FOOT+10*RISE), rz=JIB_YAW), zone='LiftPort')
