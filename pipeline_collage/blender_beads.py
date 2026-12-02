"""Silver letter beads (puffy rounded cubes with black-filled engraved letters) for the BMHC Do's vs Don'ts carousel.
Run: blender -b -P blender_beads.py -- [letter:rx:ry:rz ...]   -> workspace_collage/assets/bead_<letter>.png (RGBA)
Also writes a 48-frame wobble turntable for the animated cover: workspace_collage/assets/bead_<L>_spin/0000.png"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_collage/assets'
os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['V:8:-14:-10', 'S:-6:12:9']
SPIN = '--spin' in args
STYLE = os.environ.get('BEAD_STYLE', 'silver')
args = [a for a in args if a != '--spin']


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 128
    sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = 640
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    # a studio world with soft light and dark bands, so the chrome has something to reflect
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.6
    nz.inputs['Detail'].default_value = 1.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.42, (0.03, 0.03, 0.035, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.62, (1.0, 1.0, 1.0, 1)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.1
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 85
    cam.location = (0, -9.0, 1.6)
    cam.rotation_euler = (math.radians(80), 0, 0)
    for loc, en, sz in (((-3.5, -4, 4.5), 700, 3), ((4, -2, 2), 260, 2.5), ((0, 4, 3), 300, 3)):
        L = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA'))
        L.data.energy, L.data.size = en, sz
        L.location = loc
        L.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(L)


def material(col, rough, metal):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    # a little hammered / worn texture on the metal
    nt = m.node_tree
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 18
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.06 if metal else 0.0
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def bead(letter, rot):
    if STYLE == 'hulk':                            # Hulk Marketing: glossy black bead, lime inlaid letter
        silver = material((0.006, 0.007, 0.008, 1), 0.12, 0.0)
        silver.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0
        black = material((0.33, 0.85, 0.14, 1), 0.35, 0.0)
        bb = black.node_tree.nodes['Principled BSDF']
        bb.inputs['Emission Color'].default_value = (0.33, 0.85, 0.14, 1)
        bb.inputs['Emission Strength'].default_value = 0.6
    else:
        silver = material((0.80, 0.80, 0.82, 1), 0.2, 1.0)
        black = material((0.003, 0.003, 0.004, 1), 0.85, 0.0)
        black.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.15
    bpy.ops.mesh.primitive_cube_add(size=2)
    cube = bpy.context.active_object
    bv = cube.modifiers.new('b', 'BEVEL')
    bv.width, bv.segments = 0.42, 8
    bpy.ops.object.modifier_apply(modifier='b')
    sub = cube.modifiers.new('s', 'SUBSURF')
    sub.levels = 2
    bpy.ops.object.modifier_apply(modifier='s')
    cube.scale = (1, 0.82, 1)                      # beads are a bit flatter front to back
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    cube.data.materials.append(silver)
    # the engraved letter
    bpy.ops.object.text_add(location=(0, -0.82, 0), rotation=(math.radians(90), 0, 0))
    t = bpy.context.active_object
    t.data.body = letter
    t.data.font = bpy.data.fonts.load(f'{ROOT}/workspace_sol/fonts/Inter-800.ttf')
    t.data.size = 1.95
    t.data.extrude = 0.07
    t.data.bevel_depth = 0.012
    t.data.align_x, t.data.align_y = 'CENTER', 'CENTER'
    bpy.ops.object.convert(target='MESH')
    t = bpy.context.active_object
    t.location.y = -0.80                           # black inlay, its face just proud of the domed front
    t.data.materials.append(black)
    e = bpy.data.objects.new('g', None)
    bpy.context.scene.collection.objects.link(e)
    cube.parent = e
    t.parent = e
    e.rotation_euler = tuple(math.radians(r) for r in rot)
    return e


for a in args:
    L, rx, ry, rz = a.split(':')
    rot = (float(rx), float(ry), float(rz))
    reset()
    g = bead(L, rot)
    sc = bpy.context.scene
    if not SPIN:
        sc.render.filepath = f'{OUT}/bead_{L}.png' if STYLE == 'silver' else f'{OUT}/bead_{STYLE}_{L}.png'
        bpy.ops.render.render(write_still=True)
    else:                                           # a gentle wobble loop for the moving cover
        sc.cycles.samples = 48
        sc.render.resolution_x = sc.render.resolution_y = 420
        d = f'{OUT}/bead_{L}_spin'
        os.makedirs(d, exist_ok=True)
        for f in range(48):
            ph = 2 * math.pi * f / 48
            g.rotation_euler = (math.radians(rot[0] + 6 * math.sin(ph)), math.radians(rot[1] + 8 * math.sin(ph + 1.3)),
                                math.radians(rot[2] + 22 * math.sin(ph)))
            sc.render.filepath = f'{d}/{f:04d}.png'
            bpy.ops.render.render(write_still=True)
    print('bead', L, flush=True)
