"""Pictures of the pieces. args: out size spp cam(x,y,z,tx,ty,tz,fov) mode items(key,x,z,ry,choice ...)"""
import bpy, sys, pickle, math, numpy as np
from mathutils import Matrix, Vector
out, size, spp, cam, mode, *its = sys.argv[1:]
D = {k: pickle.load(open(f"/tmp/sg/{k}.pkl", "rb")) for k in {i.split(",")[0] for i in its}}; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H = map(int, size.split("x"))
def mat(name, c=None, gloss=.4, metal=0, img=None, emit=0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 1 - gloss; b.inputs["Metallic"].default_value = metal
    if c: b.inputs["Base Color"].default_value = (*c, 1)
    if img: t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img, check_existing=True); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); alpha and m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return m
M = {"black": mat("black", (.03, .028, .025), .1), "ink": mat("ink", (.03, .028, .025), .1), "grime": mat("grime", None, .05, 0, "/tmp/sg/grime.png", 0, True)}
for k in D: M["worn_" + k] = mat("worn_" + k, None, .10, 0, f"/tmp/sg/{k}.png")
M["glow"] = mat("glow", (1, .3, .01), 0, 0, None, 9 if mode == "night" else 5)
from PIL import Image
import os
if not os.path.exists("/tmp/sg/badge.png"): Image.open("/tmp/sg/mod/images/art/companyBadgeRound.dds").convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM if 1 else 0).save("/tmp/sg/badge.png")
M["logo"] = mat("logo", None, .3, 0, "/tmp/sg/badge.png", 0, True)
def mesh(vf, m, mw):
    v, f = vf; me = bpy.data.meshes.new("x"); me.from_pydata([q[:3] for q in v], [], f); uv = me.uv_layers.new(); [setattr(uv.data[l.index], "uv", v[l.vertex_index][6:8]) for l in me.loops]
    me.normals_split_custom_set_from_vertices([q[3:6] for q in v]); o = bpy.data.objects.new("x", me); me.materials.append(M[m]); o.matrix_world = mw; sc.collection.objects.link(o)
YZ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
font = bpy.data.fonts.load("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf")
for it in its:
    k, x, z, ry, ch = it.split(","); q = D[k]; mw = YZ @ Matrix.Translation((float(x), 0, float(z))) @ Matrix.Rotation(math.radians(float(ry)), 4, "Y")
    for m, vf in q["body"].items(): mesh(vf, "worn_" + k if m == "worn" else m, mw)
    if q["plates"]: [mesh(vf, "worn_" + k, mw) for m, vf in q["plates"][int(ch)].items()]
    if q["frames"] and mode != "off": [mesh(vf, m, mw) for m, vf in q["frames"][int(ch)].items()]
    for kind, _, t, r, s in q["faces"]:
        if kind != "generic": continue
        a = list(map(float, r.split())); l = mw @ Matrix.Translation(list(map(float, t.split()))) @ Matrix.Rotation(math.radians(a[1]), 4, "Y") @ Matrix.Rotation(math.radians(a[0]), 4, "X"); h = s / 2
        mesh(([(-h, -h, 0, 0, 0, 1, 0, 0), (h, -h, 0, 0, 0, 1, 1, 0), (h, h, 0, 0, 0, 1, 1, 1), (-h, h, 0, 0, 0, 1, 0, 1)], [(0, 1, 2), (0, 2, 3)]), "logo", l)
    for t, r, s, w in q["lines"]:
        a = list(map(float, r.split())); c = bpy.data.curves.new("t", "FONT"); c.body = "Your Firm Name"; c.font = font; c.align_x = "CENTER"; c.align_y = "CENTER"; c.size = s * 1.45; c.materials.append(M["black"]); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); bpy.context.view_layer.update(); f = min(1, w / o.dimensions.x)
        o.matrix_world = mw @ Matrix.Translation(list(map(float, t.split()))) @ Matrix.Rotation(math.radians(a[1]), 4, "Y") @ Matrix.Rotation(math.radians(a[0]), 4, "X") @ Matrix.Scale(f, 4)
    if mode == "night" and "beaconBox" == k: l = bpy.data.lights.new("p", "POINT"); l.color = (1, .35, .03); l.energy = 90; l.shadow_soft_size = .1; o = bpy.data.objects.new("p", l); o.location = mw @ Vector((.56, 1.95, 0)); sc.collection.objects.link(o)
if mode != "icon":
    G = mat("ground", (.20, .185, .165), .1); M["ground"] = G; mesh(([(-40, 0, 40, 0, 1, 0, 0, 0), (40, 0, 40, 0, 1, 0, 0, 0), (40, 0, -40, 0, 1, 0, 0, 0), (-40, 0, -40, 0, 1, 0, 0, 0)], [(0, 1, 2), (0, 2, 3)]), "ground", YZ)
if mode in ("day", "night"):
    M["wall"] = mat("wall", (.10, .16, .12), .3)
    v, f = [], []
    for i in range(140): a = -10 + i * .16; p = [(a, 0), (a + .05, .035), (a + .11, .035), (a + .16, 0)]; k = len(v); v += [(x, y, z - 1.8, 0, 0, 1, 0, 0) for x, z in p for y in (0, 4)]; f += [t for j in range(3) for t in ((k + 2 * j, k + 2 * j + 2, k + 2 * j + 3), (k + 2 * j, k + 2 * j + 3, k + 2 * j + 1))]
    mesh((v, f), "wall", YZ)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .72, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .03 if mode == "night" else .75
l = bpy.data.lights.new("s", "SUN"); l.energy = .04 if mode == "night" else 3; l.angle = .03; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(48), 0, math.radians(28)); sc.collection.objects.link(o)
c = [float(v) for v in cam.split(",")]; cd = bpy.data.cameras.new("c"); cd.angle = math.radians(c[6]); o = bpy.data.objects.new("c", cd); a, b = YZ @ Vector(c[:3]), YZ @ Vector(c[3:6]); o.location = a; o.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = "CYCLES"; sc.cycles.samples = int(spp); sc.cycles.use_denoising = True; sc.render.film_transparent = mode == "icon"; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
