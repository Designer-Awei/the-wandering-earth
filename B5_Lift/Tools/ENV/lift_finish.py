"""Shared Cycles materials for the isolated, full-scale SEV inspection."""
import bpy

from kit import P, SOURCES


def _node(tree, kind, label, pos, *args):
    node = tree.nodes.new(kind)
    node.label = label
    node.location = pos
    for port, value in zip(node.inputs, args):
        if hasattr(value, 'is_output'):
            tree.links.new(value, port)
        else:
            port.default_value = value
    return node


def _range(tree, title, pos, value, low, high, start, end):
    node = _node(tree, 'ShaderNodeMapRange', title, pos, value, low, high, start, end)
    node.clamp = True
    return node.outputs[0]


def _math(tree, mode, title, pos, a, b):
    node = _node(tree, 'ShaderNodeMath', title, pos, a, b)
    node.operation = mode
    node.use_clamp = True
    return node.outputs[0]


def _mix(tree, mode, title, pos, amount, a, b):
    node = _node(tree, 'ShaderNodeMixRGB', title, pos, amount, a, b)
    node.blend_type = mode
    return node.outputs[0]


def _scale(tree, pos, uv, u, v):
    node = _node(tree, 'ShaderNodeVectorMath', 'UV per metre', pos, uv, (u, v, 1))
    node.operation = 'MULTIPLY'
    return node.outputs[0]


def _image(tree, pos, uv, filename, data=True):
    node = _node(tree, 'ShaderNodeTexImage', filename, pos, uv)
    node.image = bpy.data.images.load(str(SOURCES / filename), check_existing=True)
    node.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    node.extension = 'REPEAT'
    node.interpolation = 'Linear'
    return node.outputs['Color']


def _grain(tree, uv, pos, filename, strength):
    tex = _image(tree, pos, uv, filename)
    normal = _node(tree, 'ShaderNodeNormalMap', 'Tool marks', (pos[0] + 340, pos[1]), strength, tex)
    normal.space = 'TANGENT'
    normal.uv_map = 'UVMap'
    return normal.outputs['Normal']


def _finish(painted):
    # One node group per surface family. All colours and roughness presets
    # are supplied by the asset, so shared metalwork retains its character.
    tree = bpy.data.node_groups.new('LFT_Ceramic' if painted else 'LFT_Hardware', 'ShaderNodeTree')
    for name, kind in (('Base Color', 'Color'), ('Roughness', 'Float'), ('Metallic', 'Float')):
        for direction in ('INPUT', 'OUTPUT'):
            tree.interface.new_socket(name=name, in_out=direction, socket_type='NodeSocket' + kind)
    tree.interface.new_socket(name='Normal', in_out='OUTPUT', socket_type='NodeSocketVector')
    src = _node(tree, 'NodeGroupInput', 'Coating', (-550, 1010)).outputs
    out = _node(tree, 'NodeGroupOutput', 'Response', (1190, 180))
    coord = _node(tree, 'ShaderNodeTexCoord', 'Component coordinates', (-2220, 550)).outputs
    uv = coord['UV']
    micro = _scale(tree, (-1900, -620), uv, 1.48, .67)
    wear = _image(tree, (-1620, -620), micro, 'T_SH_Wear.png')
    dust, abrasion, pits = _node(tree, 'ShaderNodeSeparateXYZ', 'Patina and abrasion', (-1260, -620), wear).outputs
    flecks = _range(tree, 'Mist and abrasion', (-890, -620), dust, .46, .97,
                    .830 if painted else .58, 1.041 if painted else 1.055)
    coat = _mix(tree, 'MULTIPLY', 'Uneven deposit', (20, 993), 1., src['Base Color'], flecks)
    slope = _range(tree, 'Abrasion', (-644, -630), abrasion, .12, .935, -.103, .134)
    rough = _math(tree, 'ADD', 'Finish', (237, -518), src['Roughness'], slope)
    metal = src['Metallic']
    if painted:
        plate = _scale(tree, (-1900, 700), uv, .228, .172)
        pigment = _image(tree, (-1620, 840), plate, 'T_PH_Patina_Color.jpg', False)
        mask = _image(tree, (-1620, 476), plate, 'T_PH_Patina_Mask.jpg')
        ao, satin, substrate = _node(tree, 'ShaderNodeSeparateXYZ', 'AO / roughness / substrate',
                                    (-1260, 440), mask).outputs
        seam = _range(tree, 'Panel seams', (-1010, 474), ao, .66, .966, .63, 0.)
        old = _range(tree, 'Exposed undercoat', (-1010, 166), substrate, .45, .79, .42, 0.)
        joints = _math(tree, 'MAXIMUM', 'Oxidised joints', (-760, 368), seam, old)
        luma = _node(tree, 'ShaderNodeRGBToBW', 'Plate value', (-1260, 798), pigment).outputs[0]
        absorbed = _range(tree, 'Powder coat', (-860, 815), luma, .034, .124, .878, 1.08)
        # True vertical runoff even on transverse faces whose UVs are Z/X.
        obj = _node(tree, 'ShaderNodeSeparateXYZ', 'Local position', (-2220, -96), coord['Object']).outputs
        lateral = _node(tree, 'ShaderNodeMath', 'Around corners', (-2010, -42), obj[0], obj[1])
        lateral.operation = 'ADD'
        yz = _node(tree, 'ShaderNodeCombineXYZ', 'Height', (-1800, -43), lateral.outputs[0], obj[2]).outputs[0]
        streaks = _scale(tree, (-1604, -55), yz, .336, .129)
        stain = _image(tree, (-1328, -54), streaks, 'T_PH_Stain_Color.jpg', False)
        red = _node(tree, 'ShaderNodeSeparateXYZ', 'Runoff', (-1000, -168), stain).outputs[0]
        dirt = _range(tree, 'Wash', (-772, -133), red, .019, .149, .413, 0.)
        traces = _math(tree, 'MULTIPLY', 'Retention', (-514, -117), dirt, abrasion)
        streak = _math(tree, 'MULTIPLY', 'Local pitting', (-297, -117), traces, pits)
        patina = _math(tree, 'ADD', 'Scoring', (-243, 320), joints, streak)
        point = _node(tree, 'ShaderNodeNewGeometry', 'Tool edges', (-520, 670)).outputs['Pointiness']
        lip = _range(tree, 'Exposed edge', (-289, 694), point, .513, .629, 0., .96)
        abrasion_edge = _math(tree, 'MULTIPLY', 'Chipped paint', (-21, 571), lip, pits)
        chip = _math(tree, 'MAXIMUM', 'Bare substrate', (234, 397), patina, abrasion_edge)
        coat = _mix(tree, 'MULTIPLY', 'Ceramic reflectance', (253, 864), 1., coat, absorbed)
        oxide = _mix(tree, 'MIX', 'Exposed alloy', (240, 1119), .32, (.121, .129, .126, 1.), pigment)
        coat = _mix(tree, 'MIX', 'Worn layer', (559, 812), chip, coat, oxide)
        metal = _math(tree, 'ADD', 'Bare edges', (663, 326), metal, abrasion_edge)
        powder = _range(tree, 'Spray pattern', (-40, -193), satin, .386, .904, -.064, .073)
        rough = _math(tree, 'ADD', 'Topcoat', (553, -241), rough, powder)
        normal = _grain(tree, plate, (-1620, -1090), 'T_PH_Patina_Grain.jpg', .66)
    else:
        normal = _grain(tree, micro, (-1620, -1090), 'T_SH_Grain.png', .56)
    for name, value in (('Base Color', coat), ('Roughness', rough), ('Metallic', metal), ('Normal', normal)):
        tree.links.new(value, out.inputs[name])
    return tree


def _printed_ink(tree, shader):
    # The stencil atlas lies just above the coating to avoid Z fighting.
    # The ink belongs to that coating and cannot cast a second silhouette.
    output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    output.location = (610, 246)
    ray = _node(tree, 'ShaderNodeLightPath', 'Stencil rays', (-255, 791))
    clear = _node(tree, 'ShaderNodeBsdfTransparent', 'No cast shadow', (101, 639))
    mix = _node(tree, 'ShaderNodeMixShader', 'Printed ink', (342, 312),
                ray.outputs['Is Shadow Ray'], shader.outputs['BSDF'], clear.outputs['BSDF'])
    tree.links.new(mix.outputs[0], output.inputs['Surface'])


def apply(objects):
    """Adjust local kit materials only. Linked assets inherit their authored finish."""
    groups = {}
    materials = dict.fromkeys(mat for ob in objects if ob.type == 'MESH'
                              for mat in ob.data.materials if mat is not None)
    for mat in materials:
        if mat.library or mat.get('LFT_inspection') or not mat.name.startswith('MAT_') or not mat.use_nodes:
            continue
        key = mat.name[4:]
        spec = P.get(key)
        tree = mat.node_tree
        shader = tree.nodes.get('Principled BSDF')
        if shader is None:
            continue
        if key == 'SEVprint':
            _printed_ink(tree, shader)
            mat['LFT_inspection'] = True
            continue
        if not spec or spec.get('tex') or spec.get('emit') or key == 'Inlet02':
            continue
        coating = key in {'Porcelain02', 'Ash02', 'Wash02'}
        node = _node(tree, 'ShaderNodeGroup', 'Ceramic' if coating else 'Brushed metal', (-785, 160))
        if coating not in groups:
            groups[coating] = _finish(coating)
        node.node_tree = groups[coating]
        node.width = 233
        for name in ('Base Color', 'Roughness', 'Metallic'):
            node.inputs[name].default_value = shader.inputs[name].default_value
        for name in ('Base Color', 'Roughness', 'Metallic', 'Normal'):
            tree.links.new(node.outputs[name], shader.inputs[name])
        if coating:
            r, g, b, a = node.inputs['Base Color'].default_value
            node.inputs['Base Color'].default_value = (.979 * r, 1.048 * g, 1.237 * b, a)
            node.inputs['Roughness'].default_value *= .865
            shader.inputs['Coat Weight'].default_value = .19
            shader.inputs['Coat Roughness'].default_value = .237
        elif spec['metal'] > .58:
            anisotropy = shader.inputs.get('Anisotropic') or shader.inputs.get('Anisotropic IOR Level')
            if anisotropy is not None:
                anisotropy.default_value = .22
        mat['LFT_inspection'] = True


def twilight(world):
    """Continuous twilight environment, visible to camera and reflections."""
    world.use_nodes = True
    tree = world.node_tree
    coords = _node(tree, 'ShaderNodeTexCoord', 'Sky direction', (-1370, 280)).outputs['Generated']
    xyz = _node(tree, 'ShaderNodeSeparateXYZ', 'Elevation', (-1130, 240), coords).outputs
    height = _range(tree, 'Horizon', (-893, 420), xyz[2], -.40, .68, 0., 1.)
    azimuth = _range(tree, 'Sunward', (-892, 59), xyz[1], -.64, .92, .04, 1.)
    skies = []
    for i, stops in enumerate((
        ((.0, (.007, .010, .016)), (.28, (.037, .049, .068)), (.365, (.110, .131, .169)),
         (.429, (.058, .083, .131)), (.648, (.011, .024, .057)), (1., (.003, .007, .018))),
        ((.0, (.014, .012, .011)), (.28, (.073, .043, .035)), (.365, (.507, .221, .103)),
         (.429, (.193, .095, .073)), (.648, (.026, .029, .058)), (1., (.003, .007, .018))),
    )):
        ramp = _node(tree, 'ShaderNodeValToRGB', 'Airglow' if i else 'Dusk', (-631, 458 - i * 370), height)
        colors = ramp.color_ramp
        colors.interpolation = 'EASE'
        colors.elements.remove(colors.elements[1])
        for k, (pos, rgb) in enumerate(stops):
            stop = colors.elements.new(pos) if k else colors.elements[0]
            stop.color = (*rgb, 1.)
        skies.append(ramp.outputs[0])
    horizon = _mix(tree, 'MIX', 'Twilight', (-302, 204), azimuth, *skies)
    sky = tree.nodes.get('Background')
    sky.location = (0, 221)
    sky.inputs['Strength'].default_value = .83
    tree.links.new(horizon, sky.inputs['Color'])
    for output in tree.nodes:
        if output.type == 'OUTPUT_WORLD':
            output.location = (265, 221)
