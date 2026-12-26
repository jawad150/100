"""Hulk Marketing static "The Eye Test", 3D - rendered with Blender (bpy, Cycles, CPU), run with the bpy venv:
/home/user/bpyenv/bin/python pipeline_hulkeye/render_eye3d.py [samples] [scale]
A stepped matte podium in a charcoal studio sweep; each step is one line of an eye chart in extruded black letters,
smaller on each step (CAN / YOUR / CUSTOMERS / SEE YOU?), and on the lowest step tiny lime letters read
ON PAGE 2 OF GOOGLE?, magnified by a real glass magnifying glass leaning on the step. One soft key light, a fill
and a rim. -> workspace_hulkeye/eye3d.png (the 2D type is added by post_eye3d.py)"""
import os, sys, math
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_hulkeye'
FONT = f'{ROOT}/workspace_sol/fonts/Poppins-Bold.ttf'
SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 160
SCALE = int(sys.argv[2]) if len(sys.argv) > 2 else 100
os.makedirs(WS, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
sc.render.resolution_percentage = SCALE
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.cycles.max_bounces = 8
sc.cycles.glossy_bounces = 4
sc.cycles.transmission_bounces = 8


def mat(name, col, rough=0.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['IOR'].default_value = ior
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    return m


def srgb(r, g, b):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b))


M_SWEEP = mat('sweep', srgb(30, 33, 36), 0.85)
M_POD = mat('podium', srgb(222, 219, 211), 0.6)
M_INK = mat('ink', srgb(18, 18, 20), 0.32, coat=0.3)
M_LIME = mat('lime', srgb(157, 239, 105), 0.38, coat=0.2)
M_GLASS = mat('glass', (1, 1, 1), 0.0, trans=1.0, ior=1.52)
M_RIM = mat('rim', srgb(20, 20, 22), 0.25, metal=0.6)
M_HANDLE = mat('handle', srgb(157, 239, 105), 0.35, coat=0.4)

# ------------------------------------------------------------------ studio sweep: a floor that curves up into a wall
bpy.ops.mesh.primitive_plane_add(size=1)
sw = bpy.context.object
verts, faces = [], []
N = 40
for i in range(N + 1):
    a = i / N
    if a < 0.5:
        y, z = -6 + 12 * a * 1.0, 0.0
    else:
        th = (a - 0.5) * 2 * (math.pi / 2)
        y, z = 0 + 3 * math.sin(th), 3 - 3 * math.cos(th)
    if a == 1:
        z = 14
    verts.append((-12, y, z))
    verts.append((12, y, z))
for i in range(N):
    faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
me = bpy.data.meshes.new('sweepmesh')
me.from_pydata(verts, [], faces)
sw.data = me
sw.data.materials.append(M_SWEEP)
bpy.ops.object.shade_smooth()
sw.location.y = 2.2

# ------------------------------------------------------------------ the stepped podium and the chart rows
STEPS = [  # (text, letter height, material)
    ('CAN', 0.78, M_INK), ('YOUR', 0.52, M_INK), ('CUSTOMERS', 0.30, M_INK), ('SEE YOU?', 0.24, M_INK),
    ('ON PAGE 2 OF GOOGLE?', 0.17, M_LIME)]
DEPTH, RISE, WIDTH = 0.7, 0.4, 4.2
n = len(STEPS)
for i, (txt, size, m) in enumerate(STEPS):
    k = n - 1 - i                                # the first row sits on the highest step at the back
    h = RISE * (k + 1)
    y = k * DEPTH - (n - 1) * DEPTH * 0.5
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, h / 2))
    st = bpy.context.object
    st.scale = (WIDTH, DEPTH, h)
    bpy.ops.object.transform_apply(scale=True)
    bev = st.modifiers.new('bevel', 'BEVEL')
    bev.width = 0.025
    bev.segments = 4
    st.data.materials.append(M_POD)
    bpy.ops.object.shade_smooth()
    bpy.ops.object.text_add(location=(0, y - DEPTH * 0.12, h))
    tx = bpy.context.object
    tx.data.body = txt
    tx.data.font = bpy.data.fonts.load(FONT)
    tx.data.align_x = 'CENTER'
    tx.data.size = size / 0.72
    tx.data.space_character = 1.18
    tx.data.extrude = max(0.012, size * 0.07)
    tx.data.bevel_depth = size * 0.012
    tx.data.bevel_resolution = 3
    tx.rotation_euler = (math.radians(90), 0, 0)
    tx.data.materials.append(m)
    # fit the row inside the step width
    bpy.context.view_layer.update()
    dims = tx.dimensions
    if dims.x > WIDTH * 0.9:
        f = WIDTH * 0.9 / dims.x
        tx.scale = (f, f, f)
        dims = Vector(dims) * f
    if i == n - 1:
        TWO_X = -dims.x / 2 + dims.x * (8.5 / len(txt))       # the middle of the "2" in the lowest row
        TEXT_Y, TEXT_Z = y - DEPTH * 0.12, h + size * 0.5
FRONT_Y = -(n - 1) * DEPTH * 0.5
FRONT_H = RISE

# ------------------------------------------------------------------ a magnifying glass leaning on the lowest step
R_LENS = 0.3
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=(0, 0, 0))
lens = bpy.context.object
lens.scale = (R_LENS, R_LENS, 0.1)
lens.data.materials.append(M_GLASS)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=R_LENS + 0.03, minor_radius=0.035, major_segments=96, minor_segments=24)
rim = bpy.context.object
rim.data.materials.append(M_RIM)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.9, location=(0, -(R_LENS + 0.5), 0), rotation=(math.radians(90), 0, 0))
handle = bpy.context.object
handle.data.materials.append(M_HANDLE)
bpy.ops.object.shade_smooth()
bpy.ops.object.empty_add(location=(0, 0, 0))
pivot = bpy.context.object
for o in (lens, rim, handle):
    o.parent = pivot
# stand the lens upright in front of the punchline's left half, tilted back against the step
# the lens hovers over the punchline's left half, turned towards the camera, the handle reaching down to the floor
# the lens hovers in front of the "2" on the line of sight, clear of the step, the handle reaching down
view = (Vector((0, -8.4, 5.2)) - Vector((TWO_X, TEXT_Y, TEXT_Z))).normalized()
c = Vector((TWO_X, TEXT_Y, TEXT_Z)) + view * 0.38
pivot.rotation_euler = (math.radians(60), 0, math.radians(-6))
pivot.location = c

# ------------------------------------------------------------------ lights and camera
def area(name, loc, rot, size, energy, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot)
    L = bpy.context.object
    L.data.size = size
    L.data.energy = energy
    L.data.color = col
    return L


area('key', (-4.5, -4.0, 6.5), (math.radians(45), 0, math.radians(-40)), 4.5, 900)
area('fill', (5.0, -5.0, 2.5), (math.radians(70), 0, math.radians(42)), 5.0, 160, (0.92, 0.96, 1.0))
area('rim', (0, 4.5, 5.0), (math.radians(-35), 0, 0), 3.0, 500)
w = bpy.data.worlds.new('world')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.012, 0.013, 0.014, 1)

bpy.ops.object.camera_add(location=(0, -8.4, 5.2))
cam = bpy.context.object
cam.data.lens = 58
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 5.6
target = Vector((0, 0.25, 0.95))
cam.data.dof.focus_distance = (target - cam.location).length
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam.data.shift_y = 0.07
sc.camera = cam

sc.render.filepath = f'{WS}/eye3d.png'
bpy.ops.render.render(write_still=True)
print('rendered', sc.render.filepath)
