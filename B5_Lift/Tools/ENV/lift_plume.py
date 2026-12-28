"""Native Cycles exhaust for the editable LFT assembly, in nozzle-local metres.

Each pair of bells shares one closed gas boundary. Two separate radial fields
inside it add together as the streams expand. Nothing here is exported to UE.
"""
from math import cos, exp, pi, sin

import bpy
from lift_path import DURATION, segment
from sev_route import EXIT, engine_xy, thrust


def _envelope(pitch):
    """A capsule section encloses both streams, with outward caps for inside views."""
    mesh = bpy.data.meshes.new('LFT_PairedFlow_bounds')
    vertices, faces = [], []
    half = 12
    n = 2*(half+1)
    depths = (0., .18, .44, .81, 1.32, 2.02, 2.92, 4.05, 5.6, 7.7, 11., 17., 28., 50.)
    for k, z in enumerate(depths):
        radius = .473 + .056*z + .87*(1.-exp(-.388*z))
        for side in (1, -1):
            for i in range(half+1):
                a = pi*i/half
                vertices.append((side*radius*cos(a), side*(pitch+radius*sin(a)), -z))
        if k:
            for j in range(n):
                a, b = k*n+j, k*n+(j+1) % n
                faces.append((a-n, a, b, b-n))
    faces.append(tuple(range(n)))
    faces.append(tuple(reversed(range(len(vertices)-n, len(vertices)))))
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    return mesh


def _curve(socket, fps, function, tolerance=.00065):
    """Retain breakpoints until every frame is within an absolute tolerance."""
    values = [function(i/fps) for i in range(round(DURATION*fps)+1)]
    keep = {0, len(values)-1}
    ranges = [(0, len(values)-1)]
    while ranges:
        a, b = ranges.pop()
        if b <= a+1:
            continue
        slope = (values[b]-values[a])/(b-a)
        error, key = max((abs(values[i]-values[a]-slope*(i-a)), i) for i in range(a+1, b))
        if error > tolerance:
            keep.add(key)
            ranges.extend(((a, key), (key, b)))
    for i in sorted(keep):
        socket.default_value = values[i]
        socket.keyframe_insert(data_path='default_value', frame=i+1)


def _flow(pitch, fps):
    mat = bpy.data.materials.new('LFT_Exhaust_PairedFlow')
    mat.use_nodes = True
    mat.cycles.volume_step_rate = .54
    # No importance samples from the many-metre transparent outer hull.
    # The four area lights under the car supply its direct bounce.
    mat.cycles.emission_sampling = 'NONE'
    mat.cycles.volume_sampling = 'DISTANCE'
    tree = mat.node_tree
    tree.nodes.clear()

    def plug(port, value):
        if hasattr(value, 'is_output'):
            tree.links.new(value, port)
        else:
            port.default_value = value

    def node(kind, label, x, y, *args, **props):
        n = tree.nodes.new('ShaderNode'+kind)
        n.name = n.label = label
        n.location = (x*212, y*230)
        for key, value in props.items():
            setattr(n, key, value)
        for port, value in zip(n.inputs, args):
            plug(port, value)
        return n

    def math(op, title, x, y, *args):
        return node('Math', title, x, y, *args, operation=op).outputs[0]

    def scale(title, x, y, vector, gain):
        n = node('VectorMath', title, x, y, vector, operation='SCALE')
        plug(n.inputs['Scale'], gain)
        return n.outputs[0]

    def fade(title, x, y, v, a, b, low=1., high=0.):
        return node('MapRange', title, x, y, v, a, b, low, high,
                    interpolation_type='SMOOTHERSTEP', clamp=True).outputs[0]

    def decay(title, x, y, v, rate):
        return math('EXPONENT', title, x+1, y, math('MULTIPLY', title+' slope', x, y, v, -rate))

    def control(title, x, y, fn):
        port = node('Value', title, x, y).outputs[0]
        _curve(port, fps, fn)
        return port

    # Only these three inputs are keyed. No scene-frame driver or script
    # handler is needed after the file has been saved.
    power = control('01 Throttle', -8, 0, thrust)
    space = control('02 High altitude', 0, -3, lambda t: segment(t, 5.92, 14.08))
    clock = control('03 Flow phase', -8, -5, lambda t: 1.58*t)
    for curve in tree.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'

    local = node('TexCoord', 'Local manifold', -9, 4).outputs['Object']
    xyz = node('SeparateXYZ', 'Metres', -8, 4, local).outputs
    plane = node('CombineXYZ', 'Bell section', -7, 6, xyz[0], xyz[1], 0.).outputs[0]
    # A secondary ray may enter through the side and leave through a bell.
    # Bound the domain before the inverse length and all exponentials. Even
    # a zero-density mixed sample must stay finite on the upstream side.
    signed = math('MULTIPLY', 'Downstream distance', -7, 4, xyz[2], -1.)
    z = math('MAXIMUM', 'Gas side', -6, 4, signed, 0.)
    inside = fade('Exit plane', -5, -1, signed, -.004, .002, 0., 1.)
    stretch = math('POWER', 'Expansion', -7, 0, power, .644)
    length = math('MULTIPLY_ADD', 'Length ratio', -6, 0, stretch, .956, .044)
    u = math('DIVIDE', 'Normalised distance', -5, 0, z, length)
    # Keep both kernels inside the mesh even between its sampled sections.
    bell = decay('Mixing layer', -6, 3, z, .388)
    radius = math('MULTIPLY_ADD', 'Entrained gas', -4, 3, bell, -.813, 1.265)
    radius = math('MULTIPLY_ADD', 'Outer radius', -3, 3, z, .056, radius)
    throat = math('MULTIPLY_ADD', 'Hot radius', -4, 6, z, .018, .41)
    lobes, trails = [], []
    for s, row, band, name in ((1, 8, 4.5, 'A'), (-1, 6.7, 3, 'B')):
        r = node('VectorMath', 'Bell '+name, -5, row, plane, (0., s*pitch, 0.),
                 operation='DISTANCE').outputs['Value']
        lobes.append(fade('Core '+name, -2, row, r, 0., throat))
        trails.append(fade('Wake '+name, -2, band, r, 0., radius))
    core = math('ADD', 'Twin cores', -1, 7.3, *lobes)
    wake = math('ADD', 'Merging tails', -1, 3.9, *trails)

    # Decreasing cell frequency keeps the short hot portion readable in
    # steep views. The wake cools independently, long after the core fades.
    freq = math('MULTIPLY_ADD', 'Cell spacing', -4, 1.6, u, .085, 1.)
    cell = math('DIVIDE', 'Cell position', -3, 1.6, u, freq)
    cell = math('MULTIPLY_ADD', 'Pressure angle', -2, 1.6, cell, 5.15, -.84)
    cell = math('COSINE', 'Pressure', -1, 1.6, cell)
    cell = math('MULTIPLY_ADD', 'Shock cells', 0, 1.6, cell, .5, .5)
    flash = math('MULTIPLY', 'Hot cap', 2, 5.9, cell, decay('Shock fade', 0, 5.9, u, .55))
    hot = scale('Incandescence', 3, 5.9, (17., 13.8, 10.9), flash)
    hot = node('VectorMath', 'Orange mantle', 4, 5.9, hot, (8.57, 1.85, .352),
               operation='ADD').outputs[0]
    kernel = math('MULTIPLY', 'Core energy', 2, 7.3, core, decay('Core fade', 0, 7.3, u, .366))
    hot = scale('Flame', 5, 6.8, hot, kernel)
    quick = decay('Rapid cooling', 0, 4.4, u, .255)
    slow = decay('Distant cooling', 0, 3, u, .081)
    slow = math('MULTIPLY', 'Dilute gas', 2, 3, slow, .31)
    tail = math('MULTIPLY_ADD', 'Scattered heat', 3, 4.2, quick, 1.41, slow)
    hue = node('MixRGB', 'Low / high atmosphere', 3, 2.5, space,
               (1., .418, .113, 1.), (.425, .65, .83, 1.)).outputs[0]
    energy = math('MULTIPLY', 'Exhaust light', 4, 4.2, wake, tail)
    tail = scale('Cool flow', 5, 4.2, hue, energy)
    color = node('VectorMath', 'Combined radiance', 6, 5.8, hot, tail, operation='ADD').outputs[0]

    # Advect one low-octave 3D field down each pair. A fixed per-instance
    # phase avoids visibly synchronised turbulence or frame-to-frame jitter.
    seed = node('ObjectInfo', 'Pair ID', -8, -3).outputs['Random']
    phase = math('MULTIPLY_ADD', 'Travel', -7, -4, seed, 8.78, clock)
    flow = node('CombineXYZ', 'Local advection', -6, -4, 0., 0., phase).outputs[0]
    uv = node('VectorMath', 'Stretch eddies', -7, -2, local, (1.36, 1.36, .39),
              operation='MULTIPLY').outputs[0]
    uv = node('VectorMath', 'Moving eddies', -5, -3, uv, flow, operation='ADD').outputs[0]
    noise = node('TexNoise', 'Gas shear', -4, -3, uv, noise_dimensions='3D')
    for name, value in (('Scale', 1.), ('Detail', 1.6), ('Roughness', .52), ('Distortion', .11)):
        noise.inputs[name].default_value = value
    shear = fade('Filaments', -3, -3, noise.outputs['Fac'], .23, .77, .46, 1.44)
    ramp = fade('Ignition', -4, -1, power, .002, .079, 0., 1.)
    gain = math('MULTIPLY_ADD', 'Beam intensity', -3, -1, power, .781, .26)
    gain = math('MULTIPLY', 'Shutoff', -2, -1, gain, ramp)
    limit = fade('Soft endpoint', -2, .45, u, 29., 50.)
    gain = math('MULTIPLY', 'Taper', -1, -.6, gain, limit)
    gain = math('MULTIPLY', 'Domain gate', 1, -.6, gain, inside)
    gain = math('MULTIPLY', 'Emission gain', 4, .4, gain, shear)
    gas = node('VolumePrincipled', 'Optically thin exhaust', 7, 4.8)
    gas.inputs['Density'].default_value = 0.
    plug(gas.inputs['Emission Color'], color)
    plug(gas.inputs['Emission Strength'], gain)
    output = node('OutputMaterial', 'Cycles gas', 8.5, 4.8)
    plug(output.inputs['Volume'], gas.outputs['Volume'])
    return mat


def build(objects, collection):
    """Build after applying the car finishes. Toggle the whole input collection."""
    parent = objects['VectorBells']
    exits = list(engine_xy())
    if len(exits) != 8:
        raise ValueError('Expected eight LFT bell exits')
    pitch = abs(exits[1][1]-exits[0][1])*.5
    locations = []
    for (x, a), (other, b) in zip(exits[::2], exits[1::2]):
        if abs(other-x) > 1e-5 or abs(abs(b-a)-2*pitch) > 1e-5 or a*b <= 0:
            raise ValueError('Mismatched LFT nozzle pair')
        locations.append((x, (a+b)*.5, EXIT-.005))
    render = bpy.context.scene.render
    mesh = _envelope(pitch)
    mesh.materials.append(_flow(pitch, render.fps/render.fps_base))
    volumes = []
    for i, p in enumerate(locations):
        obj = bpy.data.objects.new(f'LFT_PairedFlow_{i+1:02d}', mesh)
        collection.objects.link(obj)
        obj.parent = parent
        obj.location = p
        obj.display_type = 'WIRE'
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_volume_scatter = False
        volumes.append(obj)
    return volumes
