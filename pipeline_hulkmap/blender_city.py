"""3D assets for Hulk Marketing "Is your business on the map?" (new for this reel).
Run: blender -b -P blender_city.py -- city|pins|star [draft]
  city -> workspace_hulkmap/assets/city.png (1620x2880, night mini city, main street, shop A dull, shop B lit)
          + city_points.json (screen positions of shop A / shop B pin anchors and the street line)
  pins -> pin_green.png, pin_grey.png (RGBA)
  star -> star_spin/0000..0023.png (RGBA, a lime-green 3D star flipping round)"""
import bpy, bmesh, sys, os, math, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_hulkmap/assets'
os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['city']
DRAFT = 'draft' in args
random.seed(7)


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def reset(rx, ry, samples, transparent=True, world=(0.02, 0.025, 0.03), wstr=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24 if DRAFT else samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = world + (1,)
    w.node_tree.nodes['Background'].inputs[1].default_value = wstr
    return sc


def mat(col, rough=0.4, metal=0.0, coat=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col) if isinstance(col, str) else col
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = estr
    return m


def box(sx, sy, sz, x, y, z, m, bev=0.03):
    bpy.ops.mesh.primitive_cube_add(location=(x, y, z + sz / 2))
    o = bpy.context.active_object
    o.scale = (sx / 2, sy / 2, sz / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bev, 2
    o.data.materials.append(m)
    return o


def area(loc, target, en, size, col=(1, 1, 1)):
    L = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA'))
    L.data.energy, L.data.size, L.data.color = en, size, col
    L.location = loc
    L.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(L)
    return L


def camera(loc, target, lens):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return cam


# ------------------------------------------------------------------ the city
def city():
    sc = reset(1620, 2880, 96, transparent=False, world=(0.03, 0.04, 0.05), wstr=1.0)
    ground = mat('#0C0F12', 0.9)
    road = mat('#16191D', 0.75)
    lane = mat('#9DEF69', 0.5, emit='#9DEF69', estr=1.6)
    walk = mat('#23272C', 0.8)
    bmats = [mat(c, 0.5, coat=0.25) for c in ('#2A3138', '#323A42', '#262C32', '#38414A')]
    win = mat('#FFD9A0', 0.4, emit='#FFC27A', estr=2.2)
    win_dim = mat('#303840', 0.5, emit='#7FA0B8', estr=0.25)
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(ground)
    # main street along x, cross streets along y
    box(80, 3.2, 0.02, 0, 0, 0, road, 0)
    for x in (-9, -3, 3, 9):
        box(2.4, 80, 0.015, x if x else 0, 0, 0, road, 0)
    for i in range(-20, 21):
        box(0.7, 0.07, 0.03, i * 1.6, 0, 0, lane, 0)
    box(80, 0.9, 0.08, 0, -2.05, 0, walk, 0)
    box(80, 0.9, 0.08, 0, 2.05, 0, walk, 0)
    # north side: the shop row on the street, taller blocks behind; south side: a low foreground row
    for bx in (-12, -6, 0, 6, 12):
        for by in (2.6, 6.2, 9.8, 13.4, 17.0, 20.6, -5.0):
            for k in range(2):
                x = bx - 1.3 + k * 2.6
                if by == 2.6 and abs(x) < 3.0:
                    continue                                    # the two shops go here
                w = 2.4 if k == 0 else 2.0
                if by < 0:
                    h = random.uniform(0.35, 0.7)
                elif by == 2.6:
                    h = random.uniform(1.4, 2.6)
                else:
                    h = random.uniform(1.8, 5.2)
                y0 = by if by > 0 else by - 2.6
                box(w, 2.6, h, x, y0 + 1.3, 0, random.choice(bmats))
                if by > 0:
                    for f in range(int(h / 0.62)):
                        if random.random() < 0.6:
                            box(w * 0.72, 0.04, 0.15, x, y0 - 0.02, 0.3 + f * 0.62,
                                win if random.random() < 0.38 else win_dim, 0)
    # the two shops, side by side on the same street, fronts facing the camera: A dull, B lit
    box(2.6, 2.4, 1.9, -1.6, 2.6 + 1.2, 0, mat('#4A5057', 0.85))
    box(2.1, 0.05, 0.85, -1.6, 2.6 - 0.03, 0.18, mat('#15181B', 0.7), 0)                  # dark, empty window
    box(1.9, 0.06, 0.28, -1.6, 2.6 - 0.04, 1.32, mat('#2A2E33', 0.8), 0)                  # blank sign
    box(2.6, 2.4, 1.9, 1.6, 2.6 + 1.2, 0, mat('#1E3324', 0.45, coat=0.3))
    box(2.1, 0.05, 0.85, 1.6, 2.6 - 0.03, 0.18, mat('#FFE2B0', 0.3, emit='#FFC27A', estr=7.0), 0)  # glowing window
    box(1.9, 0.06, 0.28, 1.6, 2.6 - 0.04, 1.32, mat('#60D417', 0.35, emit='#60D417', estr=3.0), 0)  # lit green sign
    box(2.4, 0.55, 0.06, 1.6, 2.6 - 0.3, 1.1, mat('#101215', 0.5), 0)                     # awning
    # street lamps
    for x in range(-14, 15, 4):
        box(0.06, 0.06, 1.1, x + 0.5, -2.2, 0.08, mat('#2A2F35', 0.5), 0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(x + 0.5, -2.2, 1.25))
        bpy.context.active_object.data.materials.append(mat('#FFE7BD', 0.3, emit='#FFD08A', estr=12))
    cam = camera((0, -14.0, 13.0), (0, 4.5, 0.5), 36)
    area((-8, -12, 14), (0, 4, 0), 2600, 16, (0.72, 0.84, 1.0))      # cool moonlight on the south faces
    area((10, 8, 12), (0, 4, 0), 900, 10, (0.55, 0.9, 0.5))          # green rim from behind
    area((1.6, -1.5, 2.5), (1.6, 2.6, 0.8), 180, 3, (0.7, 1.0, 0.55))  # green spill in front of shop B
    sc.render.filepath = f'{OUT}/city.png'
    bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update()

    def scr(p):
        v = world_to_camera_view(sc, cam, Vector(p))
        return [v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y]
    pts = {'A': scr((-1.6, 3.8, 1.95)), 'B': scr((1.6, 3.8, 1.95)), 'street_l': scr((-16, 0, 0)), 'street_r': scr((16, 0, 0)),
           'A_base': scr((-1.6, 2.6, 0)), 'B_base': scr((1.6, 2.6, 0)), 'size': [sc.render.resolution_x, sc.render.resolution_y]}
    json.dump(pts, open(f'{OUT}/city_points.json', 'w'), indent=1)
    print('city', pts, flush=True)


# ------------------------------------------------------------------ pins
def pins():
    for name, col in (('pin_green', '#60D417'), ('pin_grey', '#6E757C')):
        sc = reset(600, 800, 128, world=(0.6, 0.65, 0.7), wstr=0.6)
        m = mat(col, 0.18, coat=1.0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 3.0), segments=64, ring_count=32)
        head = bpy.context.active_object
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.84, radius2=0.0, depth=2.6, location=(0, 0, 1.55), rotation=(math.pi, 0, 0))
        cone = bpy.context.active_object
        bpy.ops.object.select_all(action='DESELECT')
        head.select_set(True)
        cone.select_set(True)
        bpy.context.view_layer.objects.active = head
        bpy.ops.object.join()
        pin = bpy.context.active_object
        r = pin.modifiers.new('r', 'REMESH')
        r.mode, r.voxel_size = 'VOXEL', 0.03
        s = pin.modifiers.new('s', 'SMOOTH')
        s.factor, s.iterations = 0.8, 6
        bpy.ops.object.shade_smooth()
        pin.data.materials.append(m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(0, -0.78, 3.05), segments=48, ring_count=24)
        dot = bpy.context.active_object
        dot.scale = (1, 0.35, 1)
        bpy.ops.object.shade_smooth()
        dot.data.materials.append(mat('#F3F5F0' if name == 'pin_green' else '#B9BEC3', 0.3, coat=0.5))
        camera((0, -13.5, 2.6), (0, 0, 2.0), 60)
        area((-5, -6, 7), (0, 0, 2), 700, 5)
        area((5, -2, 4), (0, 0, 2), 260, 4, (0.8, 1.0, 0.8))
        area((0, 6, 6), (0, 0, 2), 500, 4)
        sc.render.filepath = f'{OUT}/{name}.png'
        bpy.ops.render.render(write_still=True)
        print('pin', name, flush=True)


# ------------------------------------------------------------------ star
def star():
    sc = reset(420, 420, 64, world=(0.5, 0.55, 0.5), wstr=0.7)
    bm = bmesh.new()
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = 1.0 if i % 2 == 0 else 0.45
        pts.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    f = bm.faces.new(pts)
    me = bpy.data.meshes.new('star')
    bm.to_mesh(me)
    o = bpy.data.objects.new('star', me)
    sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    sol = o.modifiers.new('s', 'SOLIDIFY')
    sol.thickness, sol.offset = 0.32, 0
    bev = o.modifiers.new('b', 'BEVEL')
    bev.width, bev.segments, bev.limit_method = 0.09, 4, 'ANGLE'
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat('#9DEF69', 0.2, coat=1.0))
    bpy.ops.object.shade_smooth()
    camera((0, -6.5, 0), (0, 0, 0), 50)
    area((-3, -4, 4), (0, 0, 0), 300, 3)
    area((4, -2, -2), (0, 0, 0), 120, 3, (0.8, 1.0, 0.7))
    d = f'{OUT}/star_spin'
    os.makedirs(d, exist_ok=True)
    for i in range(24):
        o.rotation_euler = (math.radians(90), 0, 2 * math.pi * i / 24)
        sc.render.filepath = f'{d}/{i:04d}.png'
        bpy.ops.render.render(write_still=True)
    print('star', flush=True)


for a in args:
    if a in ('city', 'pins', 'star'):
        globals()[a]()
