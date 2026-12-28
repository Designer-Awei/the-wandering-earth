"""SEV-02 pressure fittings in metres. Append to the existing rigid parts.

Do not put decoration in the moving lock or cable tunnels. All visible runs
terminate in the shell or a manifold and follow their host, not a camera.
"""
from math import cos, pi, sin

from atelier import V, X, angles, both, cap, octagon, rot, spline, tf, tr
from sev_route import CX, RX, RY


def _reveal(m, x, y, z, width, height, face, depth=.065):
    """Folded lip, dark seal and inset lid. Local +X faces the technician."""
    a, b = width * .5, height * .5
    step = min(.044, a * .19, b * .19)
    vertices, faces, ids = [], [], []
    for level, (offset, inset, finish) in enumerate((
        (-.21, 0, 'Oil02'), (.70, 0, 'Film02'), (1, .75, 'Gimbal02'),
        (1, 1.35, 'Wash02'), (.38, 1.8, 'Oil02'), (.38, 2.48, 'Oil02'),
        (.65, 3.05, face),
    )):
        u, v = a - step * inset, b - step * inset
        cut = min(2.1 * step - .36 * inset * step, u * .6, v * .6)
        vertices.extend((x + depth * offset, yy, zz) for yy, zz in octagon(y, z, u, v, cut))
        if level:
            for j in range(8):
                k = level * 8 + j
                l = level * 8 + (j + 1) % 8
                faces.append((k - 8, l - 8, l, k))
                ids.append(finish)
    faces.extend((tuple(reversed(range(8))), tuple(range(len(vertices) - 8, len(vertices)))))
    m.add(vertices, faces, ids + ['Oil02', face])


def _hose(m, bends, radius, finish):
    """One continuous swept hose instead of overlapping cylinders and balls."""
    pts = spline(bends, 3)
    sides = 11
    u = V(X)
    vertices, faces = [], []
    for i, pt in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - t * t.dot(u)).normalized()
        v = t.cross(u)
        vertices.extend(pt + radius * (cos(a) * u + sin(a) * v) for a in angles(sides))
        if i:
            for j in range(sides):
                a = i * sides + j
                b = i * sides + (j + 1) % sides
                faces.append((a - sides, b - sides, b, a))
    faces.extend((tuple(reversed(range(sides))), tuple(range(len(vertices) - sides, len(vertices)))))
    m.add(vertices, faces, finish, smooth=[True] * (len(faces) - 2) + [False, False])


def _shoe_feeds(m, d):
    # Outside the 643 mm clear bore, high enough to clear the lower race.
    for j, (r, finish) in enumerate(((.062, 'Oil02'), (.047, 'Gimbal02'))):
        y = 10.414 + .204 * j
        _hose(m, [(RX + x, d * yy, z) for x, yy, z in (
            (.54, y, 1.36), (.67, y, 1.75), (.83, y - .08, 2.31),
            (.84, y - .03, 3.05), (.69, y + .04, 3.67), (.54, y, 4.07)
        )], r, finish)
        for z in (1.54, 3.91):
            m.cyl((RX + .60, d * y, z), r * 1.6, .15, 'Film02', 10)
            m.cyl((RX + .60, d * y, z), r * 1.74, .054, 'Gilt02', 8)
    m.box((RX + .74, d * 10.47, 2.341), (.378, .559, .105), 'Film02')
    for sign in both():
        m.cyl((RX + .93, d * (10.47 + sign * .216), 2.341), .035, .051, 'Gimbal02', 6, 'X')
    # Grease lands are continuous; external anti-rotation keys are segmented.
    for z, ri, ro, h, finish in (
        (6.473, .875, .938, .074, 'Oil02'),
        (7.13, .881, .93, .053, 'Gimbal02'),
        (7.617, .872, .908, .063, 'Oil02'),
        (-.197, .885, .943, .085, 'Gimbal02'),
    ):
        m.ring((RX, RY * d, z), ri, ro, h, finish, 32)
    with m.at(tr((RX, RY * d, 6.825))):
        for a in angles(4, pi * .25):
            with m.at(rot(a)):
                cap(m, (.898, 0., 0.), (.118, .242, .735), 'Film02', .057)
                for z in (-.222, .222):
                    m.cyl((.966, 0., z), .048, .056, 'Gimbal02', 6, 'X')
    # Stepped telescoping tie ends on the outer bearing brace.
    p, q = V((RX + 1.037, d * 12.1, 5.91)), V((RX + 1.037, d * 9.693, 7.227))
    for a, b, r, finish in ((.1, .53, .101, 'Film02'), (.118, .166, .13, 'Gimbal02'),
                              (.483, .544, .127, 'Oil02'), (.544, .575, .091, 'Gilt02')):
        m.rod(p.lerp(q, a), p.lerp(q, b), r, finish, 12)


def _pod(m, d, service):
    # The service face is on the outboard cheek. Retain the broad white ID field.
    with m.at(tr((RX + 1.821, d * 12.492, 0.))):
        _reveal(m, .044, .004, 3.717, 1.267, .375, 'Ash02', .053)
        m.box((.086, d * .415, 3.717), (.042, .241, .058), 'Film02')
        m.cyl((.246, 0., 2.558), .087, 1.158, 'Gimbal02', 14)
        for z, radius, h, finish in ((2.14, .143, .23, 'Oil02'), (2.181, .157, .05, 'Film02'),
                                     (3.02, .139, .256, 'Film02'), (2.926, .143, .048, 'Gilt02')):
            m.cyl((.246, 0., z), radius, h, finish, 12)
        # Pin the upper end to the back of the pocket.
        m.box((.163, 0., 3.076), (.223, .279, .297), 'Oil02')
        for sign in both():
            y = sign * .566
            if sign == service:
                _reveal(m, .044, y, 1.632, .365, .881, 'Film02')
                for k in range(4):
                    m.box((.098, y, 1.586 + k * .116), (.061, .201, .059), 'Oil02', rot(.41, 'Y'))
            else:
                m.box((.051, y, 2.51), (.038, .223, .486), 'Wash02')
                for z in (2.398, 2.612):
                    m.cyl((.078, y, z), .061, .052, 'Film02', 10, 'X')
                    m.cyl((.108, y, z), .033, .044, 'Gimbal02', 6, 'X')
        for y in (-.928, .928):
            m.box((.053, y, .788), (.062, .259, .113), 'Gimbal02')
    # Flush service keys at the root of the load-bearing C, not a second truss.
    for z in (.082, 5.546):
        _reveal(m, RX + 1.586, d * 7.258, z, .657, .713, 'Ash02', .083)
        m.cyl((RX + 1.656, d * 7.258, z), .109, .071, 'Film02', 14, 'X')
        m.cyl((RX + 1.696, d * 7.258, z), .073, .059, 'Gimbal02', 8, 'X')
    with m.at(tf((RX, d * 13.711, 2.886), rz=d * pi / 2)):
        for sign in both():
            m.box((.094, sign * 1.109, -1.011), (.116, .063, 2.133), 'Film02')
            for z in (.32, 1.4):
                m.box((.091, sign * 1.109, z), (.079, .154, .289), 'Wash02')
                m.cyl((.138, sign * 1.109, z), .049, .052, 'Gimbal02', 6, 'X')


def running_gear(m):
    for i in both():
        with m.at(tf((CX, 0., 0.), rz=0 if i > 0 else pi)):
            for d in both():
                _shoe_feeds(m, d)
                _pod(m, d, i * d)


def roof_services(m):
    for d in both():
        with m.at(tf((CX, 0., 0.), rz=0 if d > 0 else pi)):
            # One fill port and one filter cover per shoulder, on opposite diagonals.
            x = -2.627
            m.cyl((x, 5.203, 6.945), .441, .099, 'Film02', 24)
            m.ring((x, 5.203, 6.992), .311, .401, .089, 'Gimbal02', 24)
            m.cyl((x, 5.203, 6.999), .302, .071, 'Oil02', 20)
            m.cyl((x, 5.203, 7.031), .223, .062, 'Ash02', 12)
            m.box((x, 5.203, 7.06), (.32, .072, .051), 'Film02')
            for a in angles(6):
                m.cyl((x + .355 * cos(a), 5.203 + .355 * sin(a), 7.048), .039, .047, 'Oil02', 6)
            with m.at(tf((2.603, 5.071, 6.914), ry=-pi * .5)):
                _reveal(m, 0., 0., 0., 1.186, .866, 'Wash02', .094)
                for k in range(5):
                    m.box((.072, -.296 + k * .125, 0.), (.061, .051, .521), 'Film02', rot(.34, 'Z'))
            # Shallow stiffening rails stay below the existing lamp guards.
            for k in range(2):
                y = 2.906 + k * .171
                m.cyl((0., y, 6.469), .064, 5.856, 'Gimbal02' if k else 'Film02', 12, 'X')
            for i in (-2.815, -1.477, 0., 1.477, 2.815):
                m.box((i, 2.994, 6.465), (.113, .419, .198), 'Oil02')
                m.box((i, 2.994, 6.567), (.119, .367, .052), 'Wash02')


def portals(m):
    for s in both():
        with m.at(tf((CX, 0., 0.), rz=pi if s < 0 else 0.)):
            for d in both():
                # Keep all opaque pieces outside the observation glazing.
                y = 6.709 * d
                _reveal(m, 4.889, y, 4.35, .613, .721, 'Ash02')
                m.box((4.946, y, 4.288), (.069, .302, .076), 'Film02')
                m.box((4.948, y, 4.39), (.061, .302, .038), 'Gimbal02')
                _reveal(m, 4.887, y, 1.73, .673, .499, 'Wash02')
                for j in (-1, 1):
                    m.cyl((4.943, y + .164 * j, 1.73), .051, .064, 'Film02', 8, 'X')
                if s > 0:
                    continue
                # Behind the boarding shutter. Keep X below 4.9 m inside
                # |Y| < 4.39 m, the outside limit of its parking travel.
                for j in range(2):
                    z = 3.131 + j * .154
                    m.cyl((4.796, d * 4.677, z), .062, 2.055,
                          'Gimbal02' if j else 'Oil02', 12, 'Y')
                for k, offset in enumerate((3.687, 4.467, 5.648)):
                    m.box((4.771, offset * d, 3.211), (.233, .132, .451), 'Film02')
                    m.box((4.874, offset * d, 3.211), (.043, .086, .356), 'Wash02')
                    if k:
                        m.cyl((4.9, d * offset, 3.282), .038, .044, 'Oil02', 6, 'X')
                for z in (1.724, 2.74):
                    y = d * 5.601
                    m.box((4.885, y, z), (.122, .264, .142), 'Film02')
                    m.cyl((4.956, y, z), .065, .278, 'Gimbal02', 12)
                    m.box((4.938, y, z), (.127, .282, .068), 'Wash02')
                # Distinct service labels on the existing broad pressure caps.
                y = d * (5.124 if d < 0 else 4.638)
                m.box((4.868, y, 1.889), (.041, .503, .058), 'Wash02')
                m.box((4.888, y + .283 * d, 1.889), (.049, .097, .058), 'Signal02')


def leaf(m, d):
    """In the existing shutter frame. No accessory spans its moving joint."""
    y = 1.558 * d
    _reveal(m, 5.166, y, 2.092, .409, .887, 'Wash02', .066)
    if d < 0:
        # Recessed pull in two return brackets.
        for z in (1.899, 2.285):
            m.box((5.24, y, z), (.115, .127, .09), 'Oil02')
        m.cyl((5.294, y, 2.092), .036, .419, 'Gimbal02', 12)
    else:
        for z in (1.933, 2.251):
            m.cyl((5.225, y, z), .112, .076, 'Oil02', 16, 'X')
            m.cyl((5.265, y, z), .081, .041, 'Gimbal02', 12, 'X')
            m.box((5.285, y, z), (.035, .108, .039), 'Film02', rot(.46, 'X'))
    for z, h in ((1.333, .661), (2.946, .379)):
        m.box((5.188, .045 * d, z), (.062, .05, h), 'Film02')
    for k in range(3):
        m.box((5.191, (.534 + .196 * k) * d, 2.848), (.061, .152, .039), 'Wash02')


def belly(m):
    # One inspection bay on either side, between the original heat tiles.
    for d in both():
        with m.at(tf((CX, 0., 0.), rz=0 if d > 0 else pi)):
            with m.at(tf((4.634, 0., -1.547), ry=.473)):
                cap(m, (0., 0., 0.), (.228, 2.083, 1.787), 'Oil02', .117)
                _reveal(m, .112, 0., .312, 1.697, .837, 'Film02', .142)
                for j in both():
                    y = j * .471
                    m.cyl((.228, y, .3), .231, .143, 'Heat02', 18, 'X')
                    m.cyl((.302, y, .3), .153, .079, 'Gimbal02', 12, 'X')
                    m.cyl((.349, y, .3), .091, .074, 'Oil02', 8, 'X')
                    cap(m, (.131, j * .858, -.39), (.311, .189, .584), 'Film02', .049)
                for j in range(2):
                    z = -.261 - .234 * j
                    _hose(m, [(.189, -.92, z), (.316, -.614, z + .081), (.37, -.104, z),
                              (.317, .571, z - .096), (.181, .926, z)],
                          .064, 'Gimbal02' if j else 'Film02')
                m.box((.369, -.162, -.37), (.172, .126, .524), 'Oil02')
                m.box((.45, -.162, -.37), (.052, .133, .443), 'Gimbal02')
            # Twin elbows terminate at the peripheral return lines on the keel.
            for j in range(2):
                y = .487 + .188 * j
                _hose(m, [(3.45, y, -3.061), (3.713, y, -3.201), (3.949, y, -3.01),
                          (4.113, y, -2.641), (4.235, y, -2.314)],
                      .061, 'Film02' if j else 'Gimbal02')
            m.chamfer((3.537, .581, -3.099), (.321, .476, .207), .052, 'Oil02')
            m.chamfer((4.167, .58, -2.494), (.267, .491, .212), .068, 'Film02')
            for y in (-.436, .436):
                m.cyl((.842, y, -3.863), .109, .104, 'Heat02', 12)
                m.cyl((.842, y, -3.933), .062, .064, 'Gimbal02', 6)
