"""Small, self-contained scale and material test. No production assets."""

from math import pi


def build(bpy):
    """Build in an empty scene. The caller owns render settings, saving and I/O."""
    import bmesh
    from mathutils import Vector

    scene = bpy.context.scene
    if scene.objects:
        raise ValueError("Use a fresh, empty Blender scene for calibration")
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'METERS'

    def group(name):
        col = bpy.data.collections.new("QA_" + name)
        scene.collection.children.link(col)
        return col

    stage, scale, samples, lights, views = map(
        group, ("Stage", "Reference", "Samples", "Lighting", "Cameras")
    )

    def place(group, name, data, position):
        obj = bpy.data.objects.new("QA_" + name, data)
        group.objects.link(obj)
        obj.location = position
        return obj

    def material(name, rgb, roughness, metal=0.0):
        mat = bpy.data.materials.new("QA_" + name)
        mat.use_nodes = True
        mat.diffuse_color = (*rgb, 1)
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*rgb, 1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metal
        return mat

    def geometry(name, mat, dimensions=None):
        mesh = bpy.data.meshes.new("QA_" + name)
        bm = bmesh.new()
        if dimensions:
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, vec=dimensions, verts=list(bm.verts))
        else:
            bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=.235)
            for face in bm.faces:
                face.smooth = True
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        return mesh

    def soften(obj, radius):
        bevel = obj.modifiers.new("Edge radius", 'BEVEL')
        bevel.width = radius
        bevel.segments = 4
        bevel.harden_normals = True

    graphite = material("Graphite", (.042, .052, .067), .32, .35)
    floor = material("Matte", (.061, .071, .085), .78)
    white = material("Porcelain", (.74, .72, .66), .29)
    copper = material("Copper", (.92, .38, .16), .28, 1.0)
    nickel = material("Nickel", (.63, .68, .71), .22, 1.0)
    blue = material("Glaze", (.023, .17, .22), .21)
    place(stage, "Ground", geometry("Floor", floor, (32, 32, .1)), (0, 0, -.05))
    base = place(stage, "Plinth", geometry("Deck", graphite, (3.4, 1.82, .12)), (0, 0, .06))
    soften(base, .024)
    cube = place(scale, "Metre", geometry("Unit", white, (1, 1, 1)), (-.93, .11, .62))
    soften(cube, .035)
    lettering = bpy.data.curves.new("QA_Marking", 'FONT')
    lettering.body = "1 m"
    lettering.size = .18
    lettering.materials.append(graphite)
    label = place(scale, "ScaleLabel", lettering, (-1.32, -.391, .23))
    label.rotation_euler.x = pi / 2
    # 1.000 m between the outer mark centres. Each minor interval is 50 mm.
    tick = geometry("Graduation", white, (.012, .046, .001))
    for i in range(21):
        mark = place(scale, f"Tick_{i:02d}", tick, (-1.43 + i * .05, -.66, .1205))
        mark.scale.x = 1.5 if i % 10 == 0 else 1
        mark.scale.y = 3 if i % 10 == 0 else 2 if i % 2 == 0 else 1

    # Put the low coupons in front so each pair can be compared even from
    # the low side view. Each finish is shared across the two linked meshes.
    ball = geometry("Ball", copper)
    tile = geometry("Coupon", copper, (.5, .5, .055))
    for i, finish in enumerate((copper, nickel, blue)):
        x = -.03 + .61 * i
        sphere = place(samples, f"Ball_{i}", ball, (x, .325, .355))
        chip = place(samples, f"Chip_{i}", tile, (x, -.395, .1475))
        soften(chip, .012)
        for obj in (sphere, chip):
            slot = obj.material_slots[0]
            slot.link = 'OBJECT'
            slot.material = finish

    def look(obj, focus):
        obj.rotation_euler = (Vector(focus) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    scene.world = bpy.data.worlds.new("QA_Ambient")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.42, .49, .58, 1)
    bg.inputs["Strength"].default_value = .19
    for name, pos, size, color, power in (
        ("Key", (-1.95, -3.8, 4.6), (2.7, 4.0), (1, .80, .60), 515),
        ("Edge", (2.2, 2.8, 3.3), (1.2, 3.4), (.46, .70, 1), 290),
        ("Strip", (3.8, -1.8, 1.6), (.6, 3.2), (1, .96, .9), 50),
    ):
        light = bpy.data.lights.new("QA_" + name, 'AREA')
        light.shape = 'RECTANGLE'
        light.size, light.size_y = size
        light.color, light.energy = color, power
        look(place(lights, name, light, pos), (0, 0, .35))

    for name, pos, focus_z, focal in (
        ("Main", (1.95, -7.6, 4.15), .37, 67),
        ("Side", (4.9, -5.35, 3.10), .33, 52),
        ("High", (0, -1.4, 7.1), .22, 59),
    ):
        lens = bpy.data.cameras.new("QA_" + name)
        lens.lens = focal
        lens.sensor_fit = 'HORIZONTAL'
        camera = place(views, name, lens, pos)
        look(camera, (0, 0, focus_z))
        if name == "Main":
            scene.camera = camera
    bpy.context.view_layer.update()
    return scene
