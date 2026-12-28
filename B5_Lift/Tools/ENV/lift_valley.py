"""Low-altitude inspection clouds, in District metres. Cycles only.

The local deck ends below the orbital weather. One closed annular domain
keeps the cabin and its instruments outside the participating medium.
"""
from math import cos, sin, tau

import bpy
from lift_path import height, segment


def _domain():
    mesh = bpy.data.meshes.new('LFT_ValleyBounds')
    verts, faces = [], []
    n = 48
    # Leave a clear updraft over the relay yard. The volume shader feathers
    # to zero before reaching either wall, including between polygon corners.
    for i in range(n):
        a = i*tau/n
        for r, z in ((39., 18.), (3140., 18.), (3140., 542.), (39., 542.)):
            verts.append((r*cos(a), r*sin(a), z))
        a, b = i*4, (i+1) % n*4
        for j in range(4):
            k = (j+1) % 4
            faces.append((a+j, b+j, b+k, a+k))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return mesh


def _atmosphere(fps):
    mat = bpy.data.materials.new('LFT_Valley_Scattering')
    mat.use_nodes = True
    mat.cycles.volume_sampling = 'DISTANCE'
    mat.cycles.volume_step_rate = 1.65
    tree = mat.node_tree
    tree.nodes.clear()

    def wire(slot, arg):
        if hasattr(arg, 'is_output'):
            tree.links.new(arg, slot)
        else:
            slot.default_value = arg

    def node(kind, title, x, y, *args, **props):
        n = tree.nodes.new('ShaderNode'+kind)
        n.name = n.label = title
        n.location = (211*x, 234*y)
        for key, value in props.items():
            setattr(n, key, value)
        for slot, arg in zip(n.inputs, args):
            wire(slot, arg)
        return n

    def calc(op, title, x, y, *args):
        return node('Math', title, x, y, *args, operation=op).outputs[0]

    def vec(op, title, x, y, *args):
        out = node('VectorMath', title, x, y, *args, operation=op).outputs
        return out['Value'] if op == 'LENGTH' else out[0]

    def ramp(title, x, y, value, low, high, start=0., end=1.):
        return node('MapRange', title, x, y, value, low, high, start, end,
                    interpolation_type='SMOOTHSTEP', clamp=True).outputs[0]

    def noise(title, x, y, pos, detail):
        n = node('TexNoise', title, x, y, pos, noise_dimensions='3D')
        n.inputs['Scale'].default_value = 1.
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .53
        n.inputs['Distortion'].default_value = 0.
        return n.outputs['Fac']

    def keys(title, x, y, samples):
        port = node('Value', title, x, y).outputs[0]
        for t, val in samples:
            port.default_value = val
            port.keyframe_insert(data_path='default_value', frame=1+round(t*fps))
        return port

    # Move the field through the valley, never the sampling position with
    # the camera. Unreal +Y is Blender -Y in the shared survey.
    clock = keys('Wind time', -11, 6, ((0., -9.), (23., 14.)))
    fading = keys('Orbital handover', 1, -5, [(0., 1.)]+[
        (i*.5, 1.-segment(height(i*.5), .487, .577)) for i in range(36, 47)])
    for curve in tree.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = 'LINEAR'
    local = node('TexCoord', 'District metres', -12, 3).outputs['Object']
    xyz = node('SeparateXYZ', 'Valley axes', -11, 3, local).outputs
    plane = node('CombineXYZ', 'Footprint', -10, 1.5, xyz[0], xyz[1], 0.).outputs[0]
    radius = vec('LENGTH', 'Range', -9, 1.5, plane)
    wind = node('VectorMath', 'Advection', -10, 6, (2.03, 5.06, .421), operation='SCALE')
    wire(wind.inputs['Scale'], clock)
    p = vec('SUBTRACT', 'Air column', -9, 5.7, local, wind.outputs[0])
    scale = (.00206, .00258, .00314)
    q = vec('MULTIPLY', 'Cumulus scale', -8, 6, p, scale)
    q = vec('ADD', 'Basin origin', -7, 6, q, (.881, 2.061, .391))
    mass = noise('Buoyancy', -6, 6, q, 2.1)
    sub = vec('MULTIPLY', 'Surface scale', -8, 8, p, (.0078, .00836, .00971))
    sub = noise('Lifting edge', -6, 8, sub, 1.65)

    # Raised flanks, a lower central inversion and a notch aligned with the
    # mountain pass. The same field moves the crest and its sunward sample.
    side = calc('MULTIPLY_ADD', 'Pass axis', -9, 3.4, xyz[0], .185, xyz[1])
    kink = calc('MULTIPLY_ADD', 'Wind bend', -5, 5.2, mass, 276., -138.)
    side = calc('ADD', 'Bent trough', -4, 4.3, side, kink)
    side = calc('ABSOLUTE', 'To flank', -3, 4.3, side)
    side = calc('MULTIPLY_ADD', 'Notch width', -2, 4.3, radius, .032, side)
    flank = ramp('Foothills', -1, 4.3, side, 59., 386., 0., 118.)
    slot = ramp('Saddle opening', -1, 2.8, side, 36., 303., 94., 0.)
    front = ramp('Valley mouth', -2, 1.2, xyz[0], 80., 310.)
    opening = calc('MULTIPLY', 'Low pass', 0, 2.6, front, slot)
    base = ramp('Rising valley', -2, -.5, radius, 128., 679., 126., 146.)
    spine = calc('ADD', 'Broad crest', 0, 4.3, flank, base)
    spine = calc('SUBTRACT', 'Inversion', 1, 4.3, spine, opening)
    depth = calc('SUBTRACT', 'Below inversion', 2, 4.3, spine, xyz[2])
    lift = calc('MULTIPLY_ADD', 'Rolling bank', -3, 6, mass, 581., -290.5)
    rough = calc('MULTIPLY_ADD', 'Smaller folds', -3, 8, sub, 213., -106.5)
    rise = calc('ADD', 'Cloud relief', 1, 6, lift, rough)
    below = calc('ADD', 'Depth into cloud', 3, 5.6, depth, rise)
    cap = ramp('Condensation', 4, 6, below, -48., 54.)

    # Four smooth fades exclude the deck, the guideway, the high sky and
    # the ends of the survey. Keep a connected mass instead of punching
    # noisy holes in the dense parts. Extinction units are inverse metres.
    floor = calc('MULTIPLY_ADD', 'Cloud base', -3, -2.3, rough, .43, xyz[2])
    floor = ramp('Lift off the yard', -2, -2.3, floor, 49., 112.)
    ceiling = ramp('Stable upper air', -2, -3.9, xyz[2], 446., 527., 1., 0.)
    height_mask = calc('MULTIPLY', 'Vertical bounds', 0, -2.8, floor, ceiling)
    near = ramp('Riser clearance', -4, -.4, radius, 46., 182.)
    far = ramp('Survey limit', -4, -2.3, radius, 1690., 3060., 1., 0.)
    area = calc('MULTIPLY', 'Local range', -1, -1, near, far)
    air = calc('MULTIPLY', 'Low deck', 1, -1, area, height_mask)
    strength = ramp('Extinction per metre', 1, .9, mass, .27, .69, .0018, .0151)
    strength = calc('MULTIPLY', 'Water content', 2, -.2, strength, air)
    strength = calc('MULTIPLY', 'Cloud body', 4, -.2, strength, cap)
    sigma = calc('MULTIPLY', 'Local extinction', 5, -.2, strength, fading)

    # A short sunward probe approximates self-shadowing. Use the actual
    # late-sun orientation when present. No recursive volume scattering,
    # scene-depth textures or unbounded transmittance approximations.
    lamp = bpy.data.objects.get('Late_Sun')
    sun = lamp.matrix_basis.to_3x3().col[2].normalized() if lamp else (-.371, .897, .239)
    step = 114.
    offset = tuple(step*d*s for d, s in zip(sun, scale))
    probe = vec('ADD', 'Towards the sun', -6, 10, q, offset)
    sample = noise('Upwind shadow', -5, 10, probe, 2.1)
    shade = calc('MULTIPLY_ADD', 'Lit relief', -3, 10, sample, 581., -290.5-step*sun[2])
    shade = calc('ADD', 'Sunward depth', 3, 9, depth, shade)
    direct = ramp('Sun penetration', 4, 9, shade, -45., 103., .83, 0.)
    edge = ramp('Fine edge', 4, 7.5, below, -42., 78., .17, 0.)
    sunlit = calc('ADD', 'Cap lighting', 5, 8.5, direct, edge)
    sky = ramp('Skylight', 3, 3.4, xyz[2], 61., 350.)
    shade = node('MixRGB', 'Sky in shadow', 5, 3, sky,
                 (.042, .068, .122, 1.), (.187, .241, .311, 1.)).outputs[0]
    rim = node('MixRGB', 'Warm crown', 5, 4.5, sky,
               (.91, .419, .207, 1.), (1.32, .91, .593, 1.)).outputs[0]
    tint = node('MixRGB', 'Single scatter source', 6, 5.7, sunlit, shade, rim).outputs[0]
    gas = node('VolumePrincipled', 'Local transport', 7, 4.1)
    gas.inputs['Color'].default_value = (0., 0., 0., 1.)
    gas.inputs['Absorption Color'].default_value = (0., 0., 0., 1.)
    # Cycles integrates extinction and source over the same world distance.
    # Emission tends to zero with density, including at the outer boundary.
    wire(gas.inputs['Density'], sigma)
    wire(gas.inputs['Emission Strength'], sigma)
    wire(gas.inputs['Emission Color'], tint)
    out = node('OutputMaterial', 'Valley air', 8.5, 4.1)
    wire(out.inputs['Volume'], gas.outputs['Volume'])
    return mat


def build(objects, collection):
    """Attach a single local cloud volume after creating the District and sun."""
    render = bpy.context.scene.render
    fps = render.fps/render.fps_base
    mesh = _domain()
    mesh.materials.append(_atmosphere(fps))
    obj = bpy.data.objects.new('LFT_ValleyCloud', mesh)
    collection.objects.link(obj)
    obj.parent = objects['District']
    obj.display_type = 'WIRE'
    obj.visible_shadow = False
    obj.visible_glossy = False
    obj.visible_diffuse = False
    obj.visible_volume_scatter = False
    # Once the handover finishes, avoid tracing several kilometres of
    # completely empty volume in each downward orbital view.
    for t, hidden in ((0., False), (23., True)):
        obj.hide_render = hidden
        obj.keyframe_insert(data_path='hide_render', frame=1+round(t*fps))
    for curve in obj.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = 'CONSTANT'
    return obj
