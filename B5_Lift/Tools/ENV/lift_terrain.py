"""Cycles look for the surveyed B4 basin. All projections use District metres."""

from kit import P
from lift_finish import _image, _math, _mix, _node, _range, _scale


def _dot(tree, label, location, vector, axis):
    n = _node(tree, 'ShaderNodeVectorMath', label, location, vector, axis)
    n.operation = 'DOT_PRODUCT'
    return n.outputs['Value']


def _plan(tree, point, y, span, offset, label):
    # Both survey rasters store the -Y edge in the top row of the PNG.
    scale = _scale(tree, (-2950, y), point, 1/span, -1/span)
    uv = _node(tree, 'ShaderNodeVectorMath', label, (-2690, y), scale, (*offset, 0.))
    uv.operation = 'ADD'
    return uv.outputs[0]


def _surface(tree, point, y, title, filename, size, u, v):
    # Oblique axes carry the strata up steep faces without the cost of three
    # projections. The second, finer field crosses the first at another angle.
    def component(axis, dy):
        return _dot(tree, title, (-2940, y+dy), point, tuple(c/size for c in axis))
    uv = _node(tree, 'ShaderNodeCombineXYZ', title, (-2660, y), component(u, 0), component(v, -206))
    return _image(tree, (-2390, y), uv.outputs[0], filename, data=False)


def _haze(tree, bs, color):
    # Only the visible camera path receives airlight. Distant snow does not
    # become a light source for the elevator, its reflections or the valley.
    ray = _node(tree, 'ShaderNodeLightPath', 'Primary rays', (-1365, -1250)).outputs
    depth = _range(tree, 'Path beyond the pad', (-1080, -1240), ray['Ray Length'],
                   145., 7150., 0., 7005.)
    transmittance = _math(tree, 'POWER', 'Air transmittance', (-819, -1240), .999845, depth)
    veil = _math(tree, 'SUBTRACT', 'Visible haze', (-541, -1240), ray['Is Camera Ray'], transmittance)
    incoming = _node(tree, 'ShaderNodeNewGeometry', 'View', (-1365, -1770)).outputs['Incoming']
    sun = _dot(tree, 'Towards the low sun', (-1080, -1760), incoming, (.367, -.892, -.238))
    rim = _range(tree, 'Forward scattering', (-819, -1760), sun, .32, .99, 0., 1.)
    tint = _mix(tree, 'MIX', 'Dusk airlight', (-541, -1760), rim,
                (.064, .094, .146, 1.), (.333, .175, .104, 1.))
    surface = _mix(tree, 'MIX', 'Terrain transmission', (732, 889), veil, color, (0., 0., 0., 1.))
    for key, value in (('Base Color', surface), ('Emission Color', tint), ('Emission Strength', veil)):
        tree.links.new(value, bs.inputs[key])


def _basin(mat, maps):
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.location = (1050, 744)
    bs.inputs['Emission Strength'].default_value = 0.
    bs.inputs['Metallic'].default_value = 0.
    for node in tree.nodes:
        if node.type == 'OUTPUT_MATERIAL':
            node.location = (1430, 744)
    point = _node(tree, 'ShaderNodeTexCoord', 'Survey space', (-3250, 840)).outputs['Object']
    # cirque_data.py samples 2049 points over 12,160 m and omits the last
    # row/column. Address texel centres and extend the last cell at the rim.
    grid = _plan(tree, point, 1800, 12160., (.5+1/4096, .5-1/4096), 'Survey XY')
    grade = _image(tree, (-2370, 1820), grid, maps['Grade'])
    basalt = _image(tree, (-2370, 2270), grid, maps['Ranges'])
    grade.node.extension = basalt.node.extension = 'EXTEND'
    snow, _, cavity = _node(tree, 'ShaderNodeSeparateXYZ', 'Snow / sun / shelter',
                            (-2010, 1740), grade).outputs
    # R stores (Nx+1)/2, G stores (1-Ny)/2, B is the signed upward component.
    # Restore the Blender object-space encoding before combining with fine relief.
    normal = _node(tree, 'ShaderNodeVectorMath', 'Restore survey normal',
                   (-2010, 2270), basalt, (1., -1., .5), (0., 1., .5))
    normal.operation = 'MULTIPLY_ADD'
    slope = _node(tree, 'ShaderNodeNormalMap', 'Ridge normals', (-1670, 2270), .84, normal.outputs[0])
    slope.space = 'OBJECT'
    rock = _surface(tree, point, 1160, 'Rock bedding', maps['Schist'], 213.,
                    (.453, -.825, .081), (.293, .218, 1.))
    powder = _surface(tree, point, 682, 'Wind drift', maps['Ice'], 63.5,
                      (.711, -.74, 0.), (-.31, -.617, -.4))
    grit = _surface(tree, point, 170, 'Scree', 'T_PH_Grit_Color.jpg', 29.2,
                    (1., 0., .561), (0., 1., -.879))
    # A small optical modulation breaks smooth catchment edges. Keep normal
    # detail in the surface, not in the emission or a screen-space noise pass.
    cracks = _node(tree, 'ShaderNodeRGBToBW', 'Fissures', (-1980, 1220), rock).outputs[0]
    fracture = _range(tree, 'Rock exposure', (-1690, 1220), cracks, .056, .272, -.159, .136)
    settled = _math(tree, 'ADD', 'Drift depth', (-1420, 1450), snow, fracture)
    cover = _range(tree, 'Snow retention', (-1140, 1450), settled, .297, .857, 0., 1.)
    cover.node.interpolation_type = 'SMOOTHSTEP'
    stone = _mix(tree, 'MULTIPLY', 'Schist', (-1590, 774), 1., rock, (.46, .722, 1.094, 1.))
    snow_tint = _mix(tree, 'MULTIPLY', 'Fresh snow', (-1590, 431), 1., powder,
                     (1.543, 1.673, 1.811, 1.))
    terrain = _mix(tree, 'MIX', 'Ridge and snow', (-820, 964), cover, stone, snow_tint)
    # apron_data.point uses (192, -48) as the pad centre. CLIP keeps this
    # survey local, so marks and service roads never repeat up the mountain.
    uv = _plan(tree, point, -446, 1792., (.5-192/1792, .5-48/1792), 'Apron XY')
    works = _image(tree, (-2370, -446), uv, maps['Yard'])
    works.node.extension = 'CLIP'
    lane, _, pad = _node(tree, 'ShaderNodeSeparateXYZ', 'Tracks / shadow / lots',
                         (-1990, -437), works).outputs
    tracks = _range(tree, 'Ploughed tracks', (-1610, -345), lane, .141, .917, 0., .96)
    lots = _range(tree, 'Compacted gravel', (-1610, -691), pad, .057, .78, 0., .759)
    cleared = _math(tree, 'MAXIMUM', 'Apron footprint', (-1290, -311), tracks, lots)
    tyres = _range(tree, 'Wheel marks', (-1290, -699), lane, .827, .994, 1.14, .653)
    ballast = _mix(tree, 'MULTIPLY', 'Packed stone', (-989, -211), 1., grit, tyres)
    ground = _mix(tree, 'MIX', 'Service roads', (-480, 632), cleared, terrain, ballast)
    occlusion = _range(tree, 'Gully shelter', (-540, 1320), cavity, .26, .954, .486, 1.015)
    color = _mix(tree, 'MULTIPLY', 'Basin', (-163, 969), 1., ground, occlusion)
    rough = _range(tree, 'Packed and loose snow', (204, 377), cover, 0., 1., .768, .596)
    tree.links.new(rough, bs.inputs['Roughness'])
    relief = _mix(tree, 'MIX', 'Fine relief', (15, -231), cleared, rock, grit)
    bump = _node(tree, 'ShaderNodeBump', 'Small scree', (494, -211))
    bump.inputs['Strength'].default_value = .218
    bump.inputs['Distance'].default_value = .042
    tree.links.new(relief, bump.inputs['Height'])
    tree.links.new(slope.outputs['Normal'], bump.inputs['Normal'])
    tree.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    _haze(tree, bs, color)
    mat['LFT_terrain'] = True


def finish(objects):
    """Replace only the local UE Cirque placeholder, once per shared material."""
    for obj in objects:
        if obj.type != 'MESH':
            continue
        for mat in obj.data.materials:
            if not mat or mat.library or mat.get('LFT_terrain'):
                continue
            key = mat.name.partition('.')[0]
            if not key.startswith('MAT_'):
                continue
            spec = P.get(key[4:], {})
            if spec.get('shader') == 'Cirque':
                _basin(mat, spec['maps'])
