# blender -b -P bake.py -- raw.npz light.npz samples : soft shadows and bounced light for every vertex
import bpy, mathutils, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = int(a[2]); s.cycles.use_denoising = False
s.cycles.max_bounces = 2; s.cycles.diffuse_bounces = 2; s.cycles.sample_clamp_indirect = 4
d = np.load(a[0]); sky = [float(x) for x in d["mood"]]
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; b.inputs[1].default_value = sky[6]
geo, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(geo.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs[0])      # low sky to high sky
ramp.color_ramp.elements[0].color = (*sky[3:6], 1); ramp.color_ramp.elements[1].color = (*sky[:3], 1); ramp.color_ramp.elements[1].position = .55
mats = list(d["mats"]); skip = [i for i, m in enumerate(mats) if m in ("windows", "signs", "marks", "glow", "towers", "neon", "col", "vice", "north", "lobby", "lot", "reel", "leds", "rooms")]
keep = ~np.isin(d["m"], skip); f = d["f"][keep]; m = d["m"][keep]
used = np.unique(f); back = np.full(len(d["v"]), -1); back[used] = np.arange(len(used)); f = back[f]
me = bpy.data.meshes.new("block"); me.vertices.add(len(used)); me.vertices.foreach_set("co", d["v"][used].ravel())
me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3)); me.polygons.foreach_set("loop_total", np.full(len(f), 3))
me.update()
L_ = 0
tone = dict(asphalt=.06, sidewalk=.3, plain=.5, roof=.09, brick_white=.5, brick_tan=.35, brick_red=.16, brick_plum=.12, metal=.35, wood=.18, sand=.6, grass=.14)
for n in mats:
    k = bpy.data.materials.new(n); k.use_nodes = True; t = k.node_tree; p = t.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
    at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "tint"; mx = t.nodes.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; mx.inputs[3].default_value = tone.get(n, .3)
    t.links.new(at.outputs["Color"], mx.inputs[0]); t.links.new(mx.outputs[0], p.inputs["Base Color"])
    if n in ("leaves", "fence", "frond"): p.inputs["Alpha"].default_value = dict(leaves=.45, fence=.12, frond=.5)[n]
    me.materials.append(k)
me.polygons.foreach_set("material_index", m.astype("i4")); me.polygons.foreach_set("use_smooth", np.zeros(len(f), bool))
c = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.c_[np.clip(d["c"][used], 0, 1), np.ones(len(used))].astype("f4").ravel())
out = me.color_attributes.new("light", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = out; me.color_attributes.render_color_index = me.color_attributes.find("light")
o = bpy.data.objects.new("block", me); s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
for x, y, z, r, g, bl, power, size, _ in d["lights"]:
    l = bpy.data.lights.new("l", "POINT"); l.energy = power * 5; l.color = (r, g, bl); l.shadow_soft_size = size; q = bpy.data.objects.new("l", l); q.location = (x, y, z); s.collection.objects.link(q)
moon = bpy.data.lights.new("moon", "SUN"); moon.energy = sky[7]; moon.angle = .1; moon.color = sky[8:11]; q = bpy.data.objects.new("moon", moon); q.rotation_euler = mathutils.Vector(sky[11:14]).to_track_quat("Z", "Y").to_euler(); s.collection.objects.link(q)
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
v = np.empty(f.size * 4, "f4"); out.data.foreach_get("color", v); v = v.reshape(-1, 4)[:, :3]
# average everything that meets at the same point on the same plane
p = d["v"][used][f]; nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
key = np.c_[np.round(d["v"][used][f.ravel()] * 200), np.round(np.repeat(nrm, 3, 0) * 4)].astype("i8")
_, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv)
avg = np.stack([np.bincount(inv, v[:, i]) / n for i in range(3)], 1)[inv]
L = np.zeros((len(d["v"]), 3)); cnt = np.zeros(len(d["v"])); idx = used[f.ravel()]
np.add.at(L, idx, avg); np.add.at(cnt, idx, 1); L /= np.maximum(cnt, 1)[:, None]
np.savez(a[1], light=L.astype("f4")); print("BAKED", len(used), float(L[used].mean()), np.percentile(L[used], [50, 90, 99]))
