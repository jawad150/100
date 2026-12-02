"""3D receipt printer for Organic Fostering "The Fostering Receipt" (glossy plum body, cream top with the paper slot,
green status light). Paper is added in the edit (it rises out of the slot).
Run: blender -b -P blender_printer.py -- [draft] -> workspace_receipt/assets/printer.png (RGBA) + printer.json (slot)"""
import bpy, sys, os, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_receipt/assets'
os.makedirs(OUT, exist_ok=True)
DRAFT = 'draft' in sys.argv


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def mat(col, rough=0.3, coat=0.6, emit=None, estr=0.0):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = estr
    return m


def rbox(sx, sy, sz, loc, m, bev=0.12, seg=6):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object
    o.scale = (sx / 2, sy / 2, sz / 2)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = bev, seg
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24 if DRAFT else 128
sc.cycles.use_denoising = True
RX, RY = 1200, 1000
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.film_transparent = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.95, 0.9, 0.95, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.45

plum = mat('#5B174F', 0.28, 0.9)
cream = mat('#FCF8F5', 0.35, 0.5)
dark = mat('#1E0F1C', 0.6, 0.0)
mag = mat('#B7006E', 0.3, 0.8)
green = mat('#61A80A', 0.3, 0.3, emit='#9BE04A', estr=6.0)
# body: wide, rounded; slot runs across the top towards the back
rbox(3.2, 2.2, 1.5, (0, 0, 0.75), plum, 0.3, 8)
rbox(2.9, 1.9, 0.12, (0, 0.05, 1.52), cream, 0.05, 4)                 # cream top panel
rbox(2.5, 0.14, 0.06, (0, -0.15, 1.585), dark, 0.03, 3)               # paper slot
rbox(2.6, 0.22, 0.08, (0, -0.42, 1.6), mag, 0.06, 4)                  # magenta tear bar in front of the slot
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(1.15, -1.08, 1.18))
bpy.context.active_object.data.materials.append(green)               # status light on the front face
bpy.ops.object.shade_smooth()
rbox(1.2, 0.05, 0.3, (-0.6, -1.11, 0.55), mat('#4A1340', 0.4, 0.4), 0.04, 3)   # front label plate
for x in (-1.25, 1.25):
    for y in (-0.8, 0.8):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.08, location=(x, y, 0.0))
        bpy.context.active_object.data.materials.append(dark)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 70
cam.location = (0, -9.5, 4.6)
cam.rotation_euler = (Vector((0, 0, 0.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
for loc, en, sz, col in (((-4, -5, 6), 700, 4, (1, 0.95, 0.95)), ((5, -3, 3), 260, 3, (0.9, 1.0, 0.85)), ((0, 5, 5), 500, 4, (1, 0.85, 0.95))):
    L = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA'))
    L.data.energy, L.data.size, L.data.color = en, sz, col
    L.location = loc
    L.rotation_euler = (Vector((0, 0, 0.7)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(L)
sc.render.filepath = f'{OUT}/printer.png'
bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update()


def scr(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RX, (1 - v.y) * RY]


json.dump({'slot_l': scr((-1.25, -0.15, 1.6)), 'slot_r': scr((1.25, -0.15, 1.6)), 'size': [RX, RY]}, open(f'{OUT}/printer.json', 'w'))
print('printer', json.load(open(f'{OUT}/printer.json')), flush=True)
