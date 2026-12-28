"""Close fittings on the two withdrawing B4 feed heads.

Append in launchworks.arms, before committing the moving mesh. Local -X faces
the rider. Signed Y points out along each slide. All lines terminate on the
moving carriage and share its existing stroke and pivot.
"""
from math import cos, pi, sin

from flightkit import angles, both, cable, cap, tf


def _locks(m, d):
    """Indexed retaining rings and socket screws on the existing two pivots."""
    for s in both():
        y, z = .621*d, .887*s
        with m.at(tf((-.858, y, z), ry=-pi/2)):
            # Leave a split in the lock washer and keep the original hex pin.
            m.ring((0., 0., 0.), .133, .197, .031, 'FlightMetal', 24, .133, 2*pi-.133)
            m.ring((0., 0., .045), .078, .116, .028, 'Etched', 16)
            for a in angles(6, pi/6):
                x, u = .165*cos(a), .165*sin(a)
                m.cyl((x, u, .019), .022, .029, 'Petrol', 6)
                m.cyl((x, u, .036), .014, .016, 'Titan', 6)
            m.box((.166, 0., -.003), (.066, .032, .042), 'GripPaint')
        # Forked reinforcement at the base of the pin, inside its silhouette.
        for hand in both():
            v = d*(.621+hand*.242)
            cap(m, (-.871, v, s*.922), (.069, .176, .217), 'FlightMetal', .046)
            m.cyl((-.912, v, s*.922), .057, .036, 'Baffle', 12, 'X')
            m.cyl((-.935, v, s*.922), .035, .031, 'Titan', 6, 'X')


def _display(m, d):
    """Separate glass bead, face rails and the four real button bezels."""
    # Original placard occupies signed Y .2245..1.1715, Z -.15575.. .31775.
    # The inboard reveal stays wide enough to read it during the sideways pull.
    for z in (-.194, .356):
        m.box((-.879, .683*d, z), (.058, 1.096, .054), 'Iron')
        m.box((-.91, .683*d, z), (.027, 1.018, .023), 'Etched')
    for v in (.103, 1.263):
        cap(m, (-.856, v*d, .019), (.115, .101, 1.156), 'FlightMetal', .034)
        cap(m, (-.919, v*d, .081), (.025, .058, .728), 'Petrol', .017)
        for z in (-.473, .522):
            m.cyl((-.918, v*d, z), .039, .029, 'CapSeal', 10, 'X')
            m.cyl((-.935, v*d, z), .024, .027, 'Etched', 6, 'X')
    for i in range(4):
        y = d*(.366+.207*i)
        m.box((-.938, y, -.321), (.017, .094, .091), 'CapSeal')
        m.box((-.944, y, -.303), (.016, .061, .019), 'GripPaint' if i == 0 else 'Etched')


def _crosshead(m, d):
    """Paired guide rams with glands and a high-pressure return hose.

    These outboard parts run in front of the sleeve ribs as the 4.028 m
    stroke closes. The two thin headstocks line up with the original cable
    terminations. The centre of the striped grip remains open.
    """
    for v in (1.812, 3.946):
        cap(m, (-.876, d*v, .0), (.101, .192, 1.258), 'Iron', .068)
        cap(m, (-.929, d*v, .0), (.024, .099, .718), 'FlightMetal', .029)
        for z in (-.287, .287):
            m.cyl((-.941, v*d, z), .032, .021, 'Petrol', 6, 'X')
    for s in both():
        z = .534*s
        # Short forged arm back to the original control enclosure.
        cap(m, (-.852, 1.486*d, z), (.101, .629, .16), 'Iron', .058)
        m.box((-.913, 1.49*d, z), (.036, .327, .057), 'GripPaint')
        for v in (1.812, 3.946):
            cap(m, (-.875, v*d, z), (.124, .314, .276), 'FlightMetal', .073)
            m.cyl((-.933, v*d, z), .094, .03, 'Petrol', 16, 'X')
            m.cyl((-.944, v*d, z), .063, .016, 'Titan', 8, 'X')
        # The existing main cylinder is behind this pair of much thinner rods.
        m.cyl((-.871, d*2.412, z), .073, .989, 'Iron', 14, 'Y')
        m.cyl((-.871, d*3.397, z), .044, 1.012, 'Titan', 14, 'Y')
        for v in (2.014, 2.817, 3.746):
            m.cyl((-.874, v*d, z), .078, .086, 'Etched', 14, 'Y')
        m.cyl((-.871, 2.913*d, z), .076, .109, 'CapSeal', 14, 'Y')
        m.cyl((-.871, 2.117*d, z), .075, .114, 'GripPaint', 14, 'Y')
    # The loop has slack, yet never attaches to a fixed part of the sleeve.
    cable(m, [(-.888, d*v, z) for v, z in (
        (1.314, .563), (1.583, .978), (1.987, .997), (2.818, .796),
        (3.581, .909), (3.964, .557))], .033, 'Soot', 'Titan', 4, 10, 6)
    for v, z in ((1.314, .572), (3.964, .584)):
        m.cyl((-.889, v*d, z), .054, .156, 'Etched', 6)
        m.cyl((-.889, v*d, z+.059), .061, .042, 'Petrol', 10)


def fit_head(m, d):
    """Add fittings to one existing feed-head mesh. No new scene objects."""
    _locks(m, d)
    _display(m, d)
    _crosshead(m, d)
