# blender -b -P probes.py -- raw.npz out.npz samples x z width depth : the light that reaches a person, from all six sides, every 2 m of the city.
# Two floors per spot: the lowest place to stand and the highest (roofs). grade_probes.py then turns it into game/assets/<city>/probes.png.
import sys, numpy as np
from pathlib import Path
exec(Path(__file__).with_name("bake.py").read_text().split("bpy.ops.object.bake(")[0])      # the same city, sky and lamps as the walls get
from mathutils.bvhtree import BVHTree
x0, z0, wide, deep = map(float, a[3:7]); W, H = round(wide / 2), round(deep / 2); pts = d["v"][used]
tree = BVHTree.FromPolygons(pts.tolist(), f.tolist()); spot = np.zeros((2, H, W, 3), "f4")
for j in range(H):
    for i in range(W):
        x, y, top, floors, over = x0 + 2 * i + 1, -(z0 + 2 * j + 1), 90.0, [], 90.0
        for _ in range(24):
            at, n, _i, _d = tree.ray_cast((x, y, top), (0, 0, -1))
            if at is None: break
            if abs(n.z) > .7 and over - at.z > 1.8: floors.append(at.z)
            over = at.z; top = at.z - .02
        spot[0, j, i] = x, y, floors[-1] if floors else 0; spot[1, j, i] = x, y, floors[0] if floors else 0
c0 = spot.reshape(-1, 3) + [0, 0, 1.1]; n = len(c0)
side = np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0)], float)        # Godot's +x -x +y -y +z -z
tri = []
for s_ in side:
    u = np.cross(s_, (0, 0, 1) if abs(s_[2]) < .5 else (1, 0, 0)); w_ = np.cross(s_, u); tri.append([s_ * .03 + .02 * (u * np.cos(t) + w_ * np.sin(t)) for t in (0, 2.0944, 4.18879)])
co = (c0[:, None, None] + np.array(tri)[None]).reshape(-1, 3); pm = bpy.data.meshes.new("probes"); pm.vertices.add(len(co)); pm.vertices.foreach_set("co", co.ravel())
k = len(co); pm.loops.add(k); pm.loops.foreach_set("vertex_index", np.arange(k)); pm.polygons.add(k // 3); pm.polygons.foreach_set("loop_start", np.arange(0, k, 3)); pm.polygons.foreach_set("loop_total", np.full(k // 3, 3)); pm.update()
pm.materials.append(bpy.data.materials.new("white")); lit = pm.color_attributes.new("light", "FLOAT_COLOR", "CORNER"); pm.color_attributes.active_color = lit
q = bpy.data.objects.new("probes", pm); s.collection.objects.link(q); q.visible_shadow = q.visible_diffuse = False
o.select_set(False); q.select_set(True); bpy.context.view_layer.objects.active = q
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
v = np.empty(k * 4, "f4"); lit.data.foreach_get("color", v); v = v.reshape(2, H, W, 6, 3, 4)[..., :3].mean(4)
np.savez(a[1], light=v, floor=spot[..., 2], at=c0.reshape(2, H, W, 3)); print("PROBES", W, H, "mean", float(v.mean()), "dark", float((v.max((3, 4)) < .004).mean()))
