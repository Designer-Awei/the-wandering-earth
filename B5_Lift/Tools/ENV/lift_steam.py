"""Editable Cycles counterpart of the launch-pad deluge in ue_launch_vapor.

One stationary volume in District coordinates. The pressure wave expands in
metres inside it. The two tower vents open before thrust reaches the deck.
"""

from math import exp

import bpy

from lift_path import segment
from sev_route import CX, RX, JET, thrust


DECK = -7.555
SIZE = (70., 80., 32.)
START, STOP = 1.27, 9.07


def _controls():
    """Sparse breakpoints. All exponential arguments are non-positive."""
    spread = (2.39, 2.56, 2.79, 3.11, 3.53, 4.2, 5.19, 6.57, STOP)
    ages = [(t, max(0., t-2.39)) for t in spread]
    valve = (START, 1.37, 1.56, 1.66, 2.87, 3.18, 3.82, 4.13)
    foam = (2.393, 2.478, 2.646, 2.731, 4.92, 5.91, 6.91, 7.89, 8.89)
    power = (2.32, 2.55, 2.81, 3.18, 3.53, 4.39, 4.86, 5.32, 5.78, 6.25)
    return {
        'Radius': [(t, 1.47+17.89*(1.-exp(-.821*a))) for t, a in ages],
        'Lift': [(t, 1.19+7.34*(1.-exp(-1.12*a))+1.42*a) for t, a in ages],
        'Steam': [(t, segment(t, 2.393, 2.731)*(1.-segment(t, 4.92, 8.89))) for t in foam],
        'Heat': [(t, thrust(t)*(1.-segment(t, 4.39, 6.25))) for t in power],
        'Bleed': [(t, segment(t, START, 1.66)*(1.-segment(t, 2.87, 4.13))) for t in valve],
        'Reach': [(START, 1.31), (START+1/.703, 14.83)],
        'Age': [(2.39, 0.), (STOP, STOP-2.39)],
        'Flow': [(START, 0.), (2.39, 1.96*(2.39-START)),
                 (STOP, 1.96*(2.39-START)+2.83*(STOP-2.39))],
    }


def _material(frame):
    mat = bpy.data.materials.new('LFT_PadSteam')
    mat.use_nodes = True
    mat.cycles.volume_step_rate = .91
    mat.cycles.volume_sampling = 'DISTANCE'
    mat.cycles.emission_sampling = 'NONE'
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, title, x, y, *args, **options):
        n = tree.nodes.new('ShaderNode'+kind)
        n.name = n.label = title
        n.location = (x*226, y*244)
        for key, value in options.items():
            setattr(n, key, value)
        for port, value in zip(n.inputs, args):
            if hasattr(value, 'is_output'):
                tree.links.new(value, port)
            else:
                port.default_value = value
        return n

    def op(mode, name, x, y, *args):
        return node('Math', name, x, y, *args, operation=mode).outputs[0]

    def fade(name, x, y, value, start, end, a=1., b=0.):
        return node('MapRange', name, x, y, value, start, end, a, b,
                    interpolation_type='SMOOTHSTEP', clamp=True).outputs[0]

    def length(name, x, y, a, b):
        v = node('CombineXYZ', name+' axes', x, y, a, b, 0.).outputs[0]
        return node('VectorMath', name, x+1, y, v, operation='LENGTH').outputs['Value']

    settings = _controls()

    def key(name, x, y):
        out = node('Value', name, x, y).outputs[0]
        for seconds, value in settings[name]:
            out.default_value = value
            out.keyframe_insert(data_path='default_value', frame=frame(seconds))
        return out

    p = node('TexCoord', 'Pad metres', -13, 1).outputs['Object']
    x, y, z = node('SeparateXYZ', 'Deck axes', -12, 1, p).outputs
    # Advection uses signed coordinates, never the four-way folded distances.
    # A single 3-D noise evaluation supplies shape, curl and optical breakup.
    clock = key('Age', -12, 6)
    exposure = fade('Wind above deck', -12, 5, z, 0., 8.8, 0., 1.)
    drift = op('MULTIPLY', 'Drift age', -11, 6, clock, exposure)
    px = op('MULTIPLY_ADD', 'Downwind X', -10, 6, drift, .862, x)
    py = op('MULTIPLY_ADD', 'Downwind Y', -10, 5, drift, 1.36, y)
    pz = op('SUBTRACT', 'Rising eddies', -10, 4, z, key('Flow', -11, 4))
    advect = node('CombineXYZ', 'Steam coordinates', -9, 6, px, py, pz).outputs[0]
    flow = node('TexNoise', 'Turbulent transport', -8, 6, advect, noise_dimensions='3D')
    for name, value in (('Scale', .173), ('Detail', 2.25), ('Roughness', .59), ('Distortion', .24)):
        flow.inputs[name].default_value = value
    texture, curl, roll = node('SeparateXYZ', 'Billow and curl', -7, 6, flow.outputs['Color']).outputs
    billow = fade('Broken vapour', 3, 4, texture, .312, .691, .06, 1.54)

    # Four nozzle pairs feed a common rolling front beneath the car.
    ax = op('ABSOLUTE', 'Jet bank', -9, 2, px)
    ay = op('ABSOLUTE', 'Jet row', -9, 1, py)
    dx = op('SUBTRACT', 'Jet offset X', -8, 2, ax, RX)
    dy = op('SUBTRACT', 'Jet offset Y', -8, 1, ay, JET)
    radius = length('Jet distance', -7, 2, dx, dy)
    r = op('DIVIDE', 'Relative radius', -4, 2, radius, key('Radius', -5, 1.65))
    h = op('DIVIDE', 'Relative height', -4, .9, z, key('Lift', -5, .63))
    r = op('ADD', 'Uneven front', -3, 2, r, op('MULTIPLY_ADD', 'Shear', -4, 4, curl, .37, -.185))
    h = op('ADD', 'Plume break', -3, .9, h, op('MULTIPLY_ADD', 'Overturn', -4, 3, roll, .43, -.215))
    rr = op('MULTIPLY_ADD', 'Crest width', -2, 3, r, 2.83, -2.004)
    hh = op('MULTIPLY_ADD', 'Crest height', -2, 2, h, 1.79, -1.015)
    crown = fade('Curled crest', 1, 3, length('Roll section', -1, 3, rr, hh), .04, 1.65, .312, 0.)
    fringe = fade('Ground spread', -2, .93, r, .51, 1.2)
    layer = fade('Ground layer', -2, -.52, h, 0., .639, .247, 0.)
    feed = key('Heat', -.95, -.53)
    sheet = op('MULTIPLY', 'Deluge sheet', -.95, .93, fringe, layer)
    front = op('MULTIPLY_ADD', 'Pressure wave', 2, 2, sheet, feed, crown)
    side = op('ABSOLUTE', 'Side distance', -5, -.58, y)
    away = fade('Side banks', -.2, -1.7, side, 2.14, 10.73, 0., 1.)
    floor = fade('Low mist', -.2, -3.1, z, 1.22, 6.35)
    clear = op('MAXIMUM', 'Clear passenger axis', 1, -1.9, away, floor)
    gate = op('MULTIPLY', 'Afterwash', 2, -.9, clear, key('Steam', 1, -.61))
    wash = op('MULTIPLY', 'Foam extinction', 3, 2, front, gate)

    # The two outriggers are staggered. Blender +Y is UE -Y.
    sign = op('SIGN', 'Gantry side', -11, -2, y)
    mast = op('MULTIPLY_ADD', 'Offset towers', -10, -2, sign, .39, 12.55)
    port = op('SUBTRACT', 'Outlet X', -9, -2, x, mast)
    lane = op('ADD', 'Asymmetric bays', -11, -3, y, 1.374)
    run = op('SUBTRACT', 'Distance from vent', -9, -3, op('ABSOLUTE', 'Bays', -10, -3, lane), 9.53)
    step = node('MapRange', 'Vent run', -8, -3, run, 0., 14., 0., 14., clamp=True).outputs[0]
    dx = op('MULTIPLY_ADD', 'Bent stream', -6, -2.6, step, .132, port)
    rise = op('MULTIPLY_ADD', 'Rising column', -7, -3.9, step, .031, .128)
    height = op('MULTIPLY_ADD', 'Vent centre', -6, -3.9, rise, step, 4.24)
    dz = op('SUBTRACT', 'Vent offset', -5, -3.9, z, height)
    span = op('MULTIPLY_ADD', 'Spreading plume', -4, -4.6, step, .289, .58)
    pipe = length('Outlet cross section', -4, -3.1, dx, dz)
    duct = op('DIVIDE', 'Crossflow', -2, -3.45, pipe, span)
    spray = fade('Steam jet', -1, -4.45, duct, 0., 3.11, .435, 0.)
    phase = op('DIVIDE', 'Opening', -5, -6.1, run, key('Reach', -6, -6.15))
    valve = fade('Nozzle throat', -4, -6.1, run, -.67, .19, 0., 1.)
    tip = fade('Bleed front', -4, -7.55, phase, .57, 1.)
    bleed = op('MULTIPLY', 'Vent flow', -3, -6.2, valve, tip)
    bleed = op('MULTIPLY', 'Valve timing', -2, -6.2, bleed, key('Bleed', -3, -7.3))
    cap = fade('Vent ceiling', -1, -6.3, z, 12.2, 17.83)
    pipe = op('MULTIPLY', 'Tower relief', 0, -5.3, spray, cap)
    air = op('MULTIPLY_ADD', 'Combined extinction', 4, 1, pipe, bleed, wash)

    # Bring extinction to zero inside every domain face. Bounded splines
    # take the place of exponential shader expressions on secondary rays.
    margin = node('VectorMath', 'Plan extents', -9, -8, p,
                  (2./SIZE[0], 2./SIZE[1], 0.), operation='MULTIPLY').outputs[0]
    edges = node('VectorMath', 'Fold edges', -8, -8, margin, operation='ABSOLUTE').outputs[0]
    u, v, _ = node('SeparateXYZ', 'Margins', -7, -8, edges).outputs
    outer = fade('Pad taper', -1, -8, op('MAXIMUM', 'Nearest edge', -6, -8, u, v), .861, .989)
    top = fade('Upper taper', 0, -8, z, 23., 30.9)
    base = fade('Caisson taper', 0, -9.5, z, 0., .44, 0., 1.)
    bounds = op('MULTIPLY', 'Enclosed height', 1, -8, top, base)
    bounds = op('MULTIPLY', 'Enclosed field', 2, -8, bounds, outer)
    density = op('MULTIPLY', 'Cloud structure', 5, 1.5, air, billow)
    density = op('MULTIPLY', 'Steam per metre', 6, 1.5, density, bounds)

    # Isolated absorption plus density-weighted in-scattering. Only the
    # engine rig lights nearby hardware. No stochastic volume light bounces.
    incoming = node('NewGeometry', 'Camera direction', 2, 8).outputs['Incoming']
    sun = node('VectorMath', 'Low sun', 3, 8, incoming, (-.981, .06, -.185),
               operation='DOT_PRODUCT').outputs['Value']
    lobe = fade('Forward scatter', 4, 8, sun, .28, .994, .39, 1.)
    thin = fade('Penumbra', 4, 6.5, density, .024, .388, 1., .166)
    glow = op('MULTIPLY', 'Rim light', 5, 7.8, lobe, thin)
    col = node('MixRGB', 'Backlit steam', 6, 7.8, glow, (.111, .131, .162, 1.),
               (1.147, .697, .362, 1.)).outputs[0]
    hot = fade('Jet proximity', 3, 5.48, radius, 0., 6.87)
    warm = fade('Heat loss', 3, 7.01, z, 0., 10.7)
    heat = op('MULTIPLY', 'Thermal pocket', 5, 5.48, hot, warm)
    heat = op('MULTIPLY', 'Throttle spill', 6, 5.48, heat, feed)
    source = node('MixRGB', 'Amber core', 7, 7.8, heat, col, (2.92, .982, .236, 1.))
    source.blend_type = 'ADD'
    gas = node('VolumePrincipled', 'Deluge steam', 8.5, 4)
    gas.inputs['Color'].default_value = (0., 0., 0., 1.)
    gas.inputs['Absorption Color'].default_value = (0., 0., 0., 1.)
    attribute = gas.inputs.get('Density Attribute')
    if attribute is not None:
        attribute.default_value = ''
    tree.links.new(density, gas.inputs['Density'])
    tree.links.new(density, gas.inputs['Emission Strength'])
    tree.links.new(source.outputs[0], gas.inputs['Emission Color'])
    out = node('OutputMaterial', 'Cycles steam', 10, 4)
    tree.links.new(gas.outputs['Volume'], out.inputs['Volume'])
    for curve in tree.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = 'LINEAR'
    return mat


def build(objects, collection):
    """Create the local pad field after applying the shared hardware finishes."""
    sc = bpy.context.scene
    fps = sc.render.fps/sc.render.fps_base

    def frame(t):
        return sc.frame_start+round(t*fps)

    a, b, h = SIZE[0]/2, SIZE[1]/2, SIZE[2]
    mesh = bpy.data.meshes.new('LFT_PadSteam_bounds')
    vertices = [(x, y, z) for z in (0., h) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i+1)%4, 4+(i+1)%4, 4+i) for i in range(4)]
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(_material(frame))
    obj = bpy.data.objects.new('LFT_PadSteam', mesh)
    collection.objects.link(obj)
    obj.parent = objects['District']
    obj.location = (CX, 0., DECK)
    obj.display_type = 'WIRE'
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_volume_scatter = False
    for t, hidden in ((0., True), (START, False), (STOP, True)):
        obj.hide_render = hidden
        obj.keyframe_insert(data_path='hide_render', frame=frame(t))
    for curve in obj.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = 'CONSTANT'
    return obj
