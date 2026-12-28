"""Read-only Blender audit. Source topology, not evaluated render triangles.

No modifier application, depsgraph evaluation, pixel grabs, or implicit baking.
Identical geometry is only a reuse candidate: UVs, rigging and shading may differ.
"""

from array import array
from collections import Counter, defaultdict
from hashlib import blake2b
import os
from pathlib import Path
import re
import struct
from zlib import crc32


def _placements(scene, errors):
    """Count repeated collection placements without expanding them in memory."""
    memo = {}

    def count(objects, stack):
        placements = Counter(objects)
        for obj in objects:
            group = obj.instance_collection if obj.instance_type == 'COLLECTION' else None
            if not group:
                continue
            if group in stack:
                errors.append(f"Collection instance cycle at {group.name_full}")
                continue
            if group not in memo:
                memo[group] = count(group.all_objects, stack | {group})
            placements.update(memo[group])
        return placements

    return count(scene.objects, set())


def _fingerprint(attrs, cap):
    """Bound scratch allocations to one buffer, only for matching counts."""
    if sum(len(items) * stride * 4 for items, _, _, stride in attrs) > cap:
        return None
    digest = blake2b(digest_size=16)
    for items, prop, kind, stride in attrs:
        if len(items):
            buf = array(kind, [0]) * (len(items) * stride)
            items.foreach_get(prop, buf)
            digest.update(buf)
            del buf
    return digest.digest()


def _surface(mesh, slots, cap):
    """Read UV and material assignment only after a source geometry match."""
    uv = _fingerprint([(layer.uv, 'vector', 'f', 2) for layer in mesh.uv_layers], cap)
    faces = _fingerprint([(mesh.polygons, 'material_index', 'i', 1)], cap)
    return (None if uv is None else (uv, tuple((layer.name, layer.active_render) for layer in mesh.uv_layers)),
            None if faces is None else (faces, tuple(mesh.materials), slots))


def _geometry(scene, metrics, details, errors, warnings, limits):
    placements = _placements(scene, errors)
    meshes, materials, actions = Counter(), Counter(), Counter()
    slots = defaultdict(set)
    for obj, copies in placements.items():
        if obj.type == 'MESH' and obj.data is not None:
            meshes[obj.data] += copies
            slots[obj.data].add(tuple((s.link, s.material) for s in obj.material_slots))
        for slot in obj.material_slots:
            if slot.material is not None:
                materials[slot.material] += copies
        if obj.animation_data and obj.animation_data.action:
            actions[obj.animation_data.action] += copies
        if obj.is_missing or (obj.data is not None and obj.data.is_missing):
            errors.append(f"Missing linked geometry or object: {obj.name_full}")
    for block in (*materials, *actions):
        if block.is_missing:
            errors.append(f"Missing linked material or action: {block.name_full}")
    metrics.update(objects=len(placements), object_placements=sum(placements.values()),
                   mesh_objects=sum(o.type == 'MESH' for o in placements),
                   unique_materials=len(materials), shared_material_slots=sum(materials.values())-len(materials),
                   object_actions=len(actions), shared_object_actions=sum(actions.values())-len(actions),
                   collection_instances=sum(n for o, n in placements.items() if o.instance_type == 'COLLECTION'),
                   unique_meshes=len(meshes), mesh_placements=sum(meshes.values()),
                   linked_instances=sum(meshes.values()) - len(meshes))
    counts = defaultdict(list)
    for mesh, n in meshes.items():
        faces = len(mesh.polygons)
        triangles = max(0, len(mesh.loops) - 2 * faces)
        metrics['faces_unique'] += faces
        metrics['faces_instances'] += faces * n
        metrics['triangles_unique'] += triangles
        metrics['triangles_instances'] += triangles * n
        if len(mesh.vertices):
            counts[len(mesh.vertices), len(mesh.edges), len(mesh.loops), faces].append(mesh)
    duplicates, checks = [], []
    cap = limits.get('hash_mesh_bytes', 32 << 20)
    for group in counts.values():
        if len(group) < 2:
            continue
        seen, surfaces = {}, {}
        for mesh in group:
            key = _fingerprint([(mesh.vertices, 'co', 'f', 3), (mesh.edges, 'vertices', 'i', 2),
                                (mesh.loops, 'vertex_index', 'i', 1), (mesh.polygons, 'loop_start', 'i', 1)], cap)
            if key is None:
                metrics['hash_skipped'] += 1
            elif key in seen:
                metrics['duplicate_meshes'] += 1
                first = seen[key]
                if first not in surfaces:
                    surfaces[first] = _surface(first, slots[first], cap)
                changes = []
                for name, left, right in zip(('uv', 'material'), surfaces[first], _surface(mesh, slots[mesh], cap)):
                    if left is None or right is None:
                        changes.append(name + '_unverified')
                    elif left != right:
                        metrics['duplicate_' + name + '_different'] += 1
                        changes.append(name)
                metrics['duplicate_unverified'] += int(any(s.endswith('_unverified') for s in changes))
                metrics['duplicate_data_different'] += int('uv' in changes or 'material' in changes)
                if len(duplicates) < 24:
                    duplicates.append([first.name_full, mesh.name_full])
                    checks.append(changes)
            else:
                seen[key] = mesh
    details['duplicate_candidates'] = duplicates
    details['duplicate_checks'] = checks
    if duplicates:
        warnings.append(f"Geometry matches: {metrics['duplicate_meshes']}; distinct UV or material assignments: "
                        f"{metrics['duplicate_data_different']}. No interchangeability implied.")
    if metrics['hash_skipped']:
        warnings.append("Geometry fingerprint budget exceeded; some duplicates are unverified")
    return placements


def _modifiers(scene, objects, metrics, details, warnings, limits):
    heavy, unbaked, unknown = [], [], []
    groups = {}

    def nodes(tree):
        if tree is None or tree in groups:
            return groups.get(tree, set())
        groups[tree] = result = set()
        for node in tree.nodes:
            if not node.mute:
                result.add(node.bl_idname)
                if node.type == 'GROUP':
                    result.update(nodes(node.node_tree))
        return result

    def check_cache(label, cache):
        if cache is None:
            unknown.append(label)
        elif not cache.is_baked or getattr(cache, 'is_outdated', False):
            unbaked.append(label)
        metrics['simulations'] += 1

    for obj, copies in objects.items():
        metrics['hair_objects'] += int(obj.type == 'CURVES')
        if obj.type == 'CURVES' and obj.data:
            metrics['hair_segments_estimate'] += max(0, len(obj.data.points) - len(obj.data.curves)) * copies
        for mod in obj.modifiers:
            if not mod.show_render:
                continue
            kind, label = mod.type, f"{obj.name_full}/{mod.name} ({mod.type})"
            expensive = kind in {'REMESH', 'VOLUME_TO_MESH', 'MESH_TO_VOLUME', 'CLOTH', 'SOFT_BODY'}
            if kind in {'SUBSURF', 'MULTIRES'}:
                expensive = mod.render_levels >= limits.get('subdivision_level', 3)
                label += f" level {mod.render_levels}"
            elif kind == 'ARRAY':
                expensive = mod.fit_type != 'FIXED_COUNT' or mod.count >= limits.get('array_count', 256)
            elif kind == 'BOOLEAN':
                expensive = mod.solver == 'EXACT'
            elif kind in {'CLOTH', 'SOFT_BODY'}:
                check_cache(label, getattr(mod, 'point_cache', None))
            elif kind == 'DYNAMIC_PAINT' and mod.canvas_settings:
                expensive = True
                for surface in mod.canvas_settings.canvas_surfaces:
                    if surface.is_active:
                        check_cache(f"{label}/{surface.name}", getattr(surface, 'point_cache', None))
            elif kind == 'FLUID' and mod.fluid_type == 'DOMAIN':
                expensive = True
                domain = mod.domain_settings
                metrics['simulations'] += 1
                if not domain or not domain.has_cache_baked_data:
                    unbaked.append(label)
            elif kind == 'NODES':
                kinds = nodes(mod.node_group)
                expensive = bool(kinds & {'GeometryNodeRealizeInstances', 'GeometryNodeVolumeToMesh',
                                           'GeometryNodeSimulationOutput', 'GeometryNodeSubdivisionSurface'})
                if 'GeometryNodeSimulationOutput' in kinds or 'GeometryNodeBake' in kinds:
                    # Blender's Python API does not expose completion for every bake type.
                    check_cache(label, None)
            if expensive:
                heavy.append(label)
        for ps in obj.particle_systems:
            settings = ps.settings
            if settings is None:
                continue
            metrics['particle_systems'] += 1
            metrics['particle_count'] += settings.count
            metrics['hair_systems'] += int(settings.type == 'HAIR')
            children = settings.rendered_child_count if settings.child_type != 'NONE' else 0
            metrics['particle_children_estimate'] += settings.count * children * copies
            count = settings.count * (1 + children) * copies
            if settings.render_type == 'PATH':
                metrics['hair_segments_estimate'] += count * (1 << settings.render_step)
            elif settings.render_type == 'OBJECT' and settings.instance_object:
                model = settings.instance_object
                if model.type == 'MESH' and model.data:
                    metrics['particle_triangles_estimate'] += count * (len(model.data.loops) - 2 * len(model.data.polygons))
            if (ps.use_hair_dynamics if settings.type == 'HAIR' else settings.physics_type not in {'NO', 'KEYED'}):
                check_cache(f"{obj.name_full}/{ps.name}", ps.point_cache)
    if scene.rigidbody_world and scene.rigidbody_world.enabled:
        check_cache("Rigid body world", scene.rigidbody_world.point_cache)
    for key, names in [('modifiers_heavy', heavy), ('simulations_unbaked', unbaked),
                       ('simulations_unverified', unknown)]:
        metrics[key] = len(names)
        details[key] = names[:24]
        if names:
            warnings.append(f"{key}: {len(names)} (first: {names[0]})")


def _png_payload(file):
    """Verify every chunk without allocating a full 8K image or trusting chunk lengths."""
    file.seek(33)
    found = False
    while True:
        head = file.read(8)
        if len(head) < 8:
            raise ValueError("Incomplete PNG or missing IEND")
        left, kind = int.from_bytes(head[:4], 'big'), head[4:]
        checksum = crc32(kind)
        found |= kind == b'IDAT' and left > 0
        while left:
            data = file.read(min(left, 1 << 18))
            if not data:
                raise ValueError("Truncated PNG chunk")
            checksum = crc32(data, checksum)
            left -= len(data)
        if file.read(4) != checksum.to_bytes(4, 'big'):
            raise ValueError("PNG checksum mismatch")
        if kind == b'IEND':
            if not found:
                raise ValueError("Empty PNG")
            return


def _header(file):
    """Dimensions of common external textures. Never decode every file into RAM."""
    png = str(getattr(file, 'name', '')).lower().endswith('.png')
    data = file.read(33 if png else 65536)
    if png or data.startswith(b'\x89PNG\r\n\x1a\n'):
        if (len(data) < 33 or data[:16] != b'\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR'
                or crc32(data[12:29]) != int.from_bytes(data[29:33], 'big')
                or min(struct.unpack_from('>II', data, 16)) == 0):
            raise ValueError("Invalid PNG signature or IHDR")
        _png_payload(file)
        return struct.unpack_from('>II', data, 16)
    if data.startswith(b'\xff\xd8'):
        i = 2
        while i + 9 <= len(data) and data[i] == 255:
            code = data[i+1]
            if 192 <= code <= 207 and code not in {196, 200, 204}:
                h, w = struct.unpack_from('>HH', data, i+5)
                return w, h
            if code in {217, 218}:
                break
            i += 2 + int.from_bytes(data[i+2:i+4], 'big')
    if data.startswith(b'\x76\x2f\x31\x01'):
        marker = data.find(b'dataWindow\x00box2i\x00\x10\x00\x00\x00')
        if marker >= 0 and marker + 37 <= len(data):
            left, top, right, bottom = struct.unpack_from('<iiii', data, marker + 21)
            return right - left + 1, bottom - top + 1
    m = re.search(rb'\n[-+]Y (\d+) [-+]X (\d+)', data[:1024])
    if m:
        return int(m[2]), int(m[1])
    return None


def _resources(bpy, objects, metrics, details, errors, warnings):
    paths, textures, unresolved = set(), [], {}
    current = Path(bpy.data.filepath).resolve() if bpy.data.filepath else None

    def resource(raw, owner, library, required):
        if not raw or raw == '<builtin>':
            return None
        p = Path(bpy.path.abspath(raw, library=library)).resolve()
        try:
            valid = p.is_file() and p.stat().st_size > 0
        except OSError:
            valid = False
        if not valid:
            if p not in unresolved or (required and not unresolved[p]):
                (errors if required else warnings).append(f"Missing or empty file for {owner}: {p}")
                unresolved[p] = required
            return None
        if p != current:
            if not raw.startswith('//'):
                metrics['nonrelative_resources'] += 1
            paths.add(str(p))
        return p

    for lib in bpy.data.libraries:
        if not lib.packed_file:
            resource(lib.filepath, lib.name_full, lib.parent, True)
    for group in ('sounds', 'fonts', 'movieclips', 'cache_files', 'volumes'):
        for item in getattr(bpy.data, group):
            if not getattr(item, 'packed_file', None):
                resource(item.filepath, item.name_full, item.library, bool(item.users))
                metrics['external_caches'] += int(group == 'cache_files')
                if getattr(item, 'is_sequence', False) or getattr(item, 'source', '') in {'MOVIE', 'SEQUENCE'}:
                    metrics['sequences'] += 1
    for obj in objects:
        for mod in obj.modifiers:
            if mod.type == 'MESH_CACHE' and mod.show_render:
                metrics['external_caches'] += 1
                resource(mod.filepath, obj.name_full, obj.library, True)
    editor = bpy.context.scene.sequence_editor
    for strip in getattr(editor, 'strips_all', getattr(editor, 'sequences_all', ())):
        if strip.type == 'MOVIE':
            metrics['sequences'] += 1
            resource(strip.filepath, strip.name, None, True)
        elif strip.type == 'IMAGE':
            metrics['sequences'] += int(len(strip.elements) > 1)
            for elem in strip.elements:
                resource(os.path.join(strip.directory, elem.filename), strip.name, None, True)
    for img in bpy.data.images:
        if img.source == 'VIEWER' or img.type in {'RENDER_RESULT', 'COMPOSITING'}:
            continue
        metrics['textures'] += 1
        if img.source in {'MOVIE', 'SEQUENCE'}:
            metrics['sequences'] += 1
        tiled = img.source == 'TILED'
        packed = bool(img.packed_file)
        if not packed and img.source != 'GENERATED':
            if not img.filepath.strip():
                unresolved[img.name_full] = bool(img.users)
                (errors if img.users else warnings).append(f"Empty external image path: {img.name_full}")
                continue
            if not img.filepath.startswith('//'):
                metrics['nonrelative_textures'] += 1
        for tile in img.tiles if tiled else [None]:
            raw = img.filepath
            if tile:
                v, u = divmod(tile.number - 1001, 10)
                raw = raw.replace('<UDIM>', str(tile.number)).replace('<UVTILE>', f"u{u+1}_v{v+1}")
                packed = any(part.tile_number == tile.number for part in img.packed_files)
            p = None
            if not packed and img.source != 'GENERATED':
                p = resource(raw, img.name_full, img.library, bool(img.users))
            dims = None
            if p and (p.suffix.lower() == '.png' or not img.has_data or tiled):
                try:
                    with p.open('rb') as file:
                        dims = _header(file)
                except (ValueError, OSError) as exc:
                    metrics['invalid_textures'] += 1
                    (errors if img.users else warnings).append(f"Cannot read texture {img.name_full}: {exc}")
                    continue
            if not dims and img.has_data and not tiled:
                dims = tuple(img.size)
            elif img.source == 'GENERATED':
                dims = (img.generated_width, img.generated_height)
            if not dims or min(dims) <= 0:
                metrics['texture_unknown'] += 1
                continue
            w, h = dims
            bpp = 16 if (img.has_data and img.is_float) or raw.lower().endswith(('.exr', '.hdr')) else 4
            metrics['texture_max_px'] = max(metrics['texture_max_px'], w, h)
            metrics['texture_bytes'] += w * h * bpp
            textures.append((w * h * bpp, img.name_full, w, h))
    metrics['missing_resources'] = len(unresolved)
    details['largest_textures_bytes_name_w_h'] = sorted(textures, reverse=True)[:16]
    if metrics['nonrelative_textures']:
        warnings.append(f"External textures without Blender-relative // paths: {metrics['nonrelative_textures']}")
    if metrics['texture_unknown']:
        warnings.append("Some image sizes are unavailable without decoding; texture memory is a partial estimate")
    if metrics['sequences']:
        warnings.append("Time-dependent media require checking individual frames before delivery")
    return sorted(paths)


def audit(bpy, limits=None):
    """Return JSON-compatible diagnostics. Thresholds never rewrite scene settings."""
    limits = limits or {}
    metrics = dict.fromkeys(('faces_unique', 'faces_instances', 'triangles_unique', 'triangles_instances',
                             'duplicate_meshes', 'duplicate_uv_different', 'duplicate_material_different',
                             'duplicate_data_different', 'duplicate_unverified', 'hash_skipped',
                             'hair_objects', 'hair_systems', 'particle_systems', 'external_caches',
                             'hair_segments_estimate', 'particle_triangles_estimate', 'nonrelative_textures',
                             'nonrelative_resources',
                             'particle_count', 'particle_children_estimate', 'simulations', 'sequences',
                             'textures', 'texture_unknown', 'invalid_textures', 'texture_max_px', 'texture_bytes'), 0)
    details = {'scope': 'Scene source meshes incl. collection placements; excludes generated render geometry.',
               'texture_basis': 'Base RGBA pixels, 4 or 16 bytes per pixel; not measured VRAM.'}
    errors, warnings = [], []
    scene = bpy.context.scene
    # The shot master carries the seat and drive attachment contract. Do
    # not impose its conventions on other users' scenes or the source kits.
    if 'Socket_contract' in scene:
        anchors = [o for o in scene.objects if 'TWE_socket' in o]
        metrics['attachment_sockets'] = len(anchors)
        if len(anchors) != scene.get('Socket_count'):
            errors.append('Assembly attachment count changed')
        expected = set()
        for o in anchors:
            key = (o.parent, o['TWE_socket'])
            if (o.type != 'EMPTY' or not o.parent or o.parent.type != 'MESH' or
                    o.parent.get('LFT_source') != o.get('LFT_source') or key in expected):
                errors.append('Orphaned or duplicate attachment: ' + o.name)
            expected.add(key)
        details['sockets'] = sorted((o.name, o.parent.name if o.parent else '', o['TWE_socket'])
                                    for o in anchors)
    placements = _geometry(scene, metrics, details, errors, warnings, limits)
    _modifiers(scene, placements, metrics, details, warnings, limits)
    deps = _resources(bpy, placements, metrics, details, errors, warnings)
    for key, default in [('objects', 20000), ('triangles_unique', 5000000),
                         ('triangles_instances', 20000000), ('texture_max_px', 8192),
                         ('texture_bytes', 4 << 30), ('particle_count', 100000),
                         ('particle_children_estimate', 100000), ('hair_segments_estimate', 1000000),
                         ('particle_triangles_estimate', 5000000)]:
        threshold = limits.get(key, default)
        if metrics[key] > threshold:
            warnings.append(f"{key}: {metrics[key]} > {threshold}")
    unsafe = ('sequences', 'simulations', 'external_caches', 'missing_resources', 'invalid_textures')
    return dict(metrics=metrics, details=details, errors=errors, warnings=warnings,
                dependencies=deps, cache_safe=not errors and not any(metrics[k] for k in unsafe))
