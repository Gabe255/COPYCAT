"""What every spot of a finished body is made of and how hidden it is, written into its .glb for player/toon.gdshader:
vertex red = how open it is to the light (0 deep in a fold), vertex green = skin 0, cloth .25, fleece .5, leather .75, hair 1. Hair, brows and jewellery keep their colour and are only darkened.
Run after alive.py, once per rebuilt body: blender -b -P surface.py -- ../../game/assets/miles/miles.glb ..."""
import json, os, struct, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tidy import tidy
KIND = {5126: "f4", 5123: "u2", 5121: "u1", 5125: "u4"}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
SKIN, CLOTH, FLEECE, LEATHER, HAIR = 0, .25, .5, .75, 1.0
GLOVES = dict(vincent=CLOTH, dre=LEATHER)
for path in sys.argv[sys.argv.index("--") + 1:]:
    raw = bytearray(open(path, "rb").read()); size = struct.unpack("<I", raw[12:16])[0]; doc = json.loads(raw[20:20 + size]); base = 28 + size; who = os.path.basename(path)[:-4]
    if "surface" in doc["asset"].get("extras", ""): print(path, "already done"); continue

    def get(i):
        a = doc["accessors"][i]; k = WIDE[a["type"]]; v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(raw, KIND[a["componentType"]], a["count"] * k, base + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)      # a view: writing to it writes the file
    prims = [(doc["materials"][q["material"]]["name"], q) for m in doc["meshes"] for q in m["primitives"]]; prims = [(n, q) for n, q in prims if n != "eye"]
    V, F, at = [], [], 0
    for n, q in prims: v = get(q["attributes"]["POSITION"]); V.append(v); F.append(get(q["indices"]).reshape(-1, 3).astype("i4") + at); at += len(v)
    V, F = np.concatenate(V), np.concatenate(F)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 48; s.cycles.use_denoising = False; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); s.cycles.max_bounces = 0
    me = bpy.data.meshes.new("b"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype("f4").ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.polygons.foreach_set("loop_total", np.full(len(F), 3)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update()
    me.materials.append(bpy.data.materials.new("m")); lit = me.color_attributes.new("ao", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = lit
    o = bpy.data.objects.new("b", me); s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT"}, target="VERTEX_COLORS")
    c = np.empty(F.size * 4, "f4"); lit.data.foreach_get("color", c); c = c.reshape(-1, 4)[:, 0]
    _, same = np.unique(np.round(V * 4000), axis=0, return_inverse=True); same = same.ravel(); g = same[F.ravel()]; k = same.max() + 1      # points on a seam share their light
    ao = np.bincount(g, c, k) / np.maximum(np.bincount(g, minlength=k), 1); e = same[F]; e = np.concatenate([e[:, [0, 1]], e[:, [1, 2]], e[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    ao = ao * .5 + .5 * np.bincount(e[:, 0], ao[e[:, 1]], k) / np.maximum(np.bincount(e[:, 0], minlength=k), 1); ao = np.clip(ao, 0, 1)[same]
    group = np.arange(k)                                            # pieces that are not joined anywhere are different things
    for _ in range(400):
        new = group.copy(); np.minimum.at(new, e[:, 0], group[e[:, 1]]); new = new[new]
        if (new == group).all(): break
        group = new
    at, bones = 0, [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    for n, q in prims:
        A = q["attributes"]; col = get(A["COLOR_0"]); m = slice(at, at + len(col)); at += len(col); a = ao[m]
        if n != "body": col[:, :3] = (col[:, :3] * (a[:, None] if n == "hair" else .55 + .45 * a[:, None])).astype("u2"); continue
        v, u, w, j, lab = get(A["POSITION"]), get(A["TEXCOORD_0"]), get(A["WEIGHTS_0"]).astype(float), get(A["JOINTS_0"]), group[same[m]]; kind = np.full(len(v), CLOTH); found = {}
        head = None
        for g in dict.fromkeys(lab.tolist()):
            p = lab == g; bone = bones[np.bincount(j[p, 0], weights=w[p, 0], minlength=len(bones)).argmax()]; lo, hi = v[p, 1].min(), v[p, 1].max(); many = p.sum(); x = CLOTH
            if bone == "Head":
                if head is None and many > 2500: head, x = g, SKIN
                elif hi - lo < .02 or many < 60: x = SKIN                       # chips of the lips
                elif lo > 1.70 and who != "dre": x = FLEECE if who == "kai" else CLOTH           # caps
                else: x = HAIR
            elif bone[:4] == "Hand" or bone[:6] == "Finger": x = GLOVES.get(who, SKIN)
            elif bone[:4] in ("Foot", "Toe" + bone[3:4]): x = LEATHER
            elif bone in ("Chest", "Neck") and lo > 1.38 and hi > 1.62: x = FLEECE      # hoods
            elif (1.08 < lo < 1.105 and 1.595 < hi < 1.605 and 900 < many < 2600 and who != "elena") or (who == "dre" and bone[:3] == "Arm"): x = SKIN      # throat, chest and bare arms
            kind[p] = x; found[f"{bone} {lo:.2f}-{hi:.2f}"] = x
        if who in ("shore", "sun"):                                    # short sleeves: the arm is one piece with the shirt
            p = (np.abs(v[:, 0]) > .30) & (kind == CLOTH) & (v[:, 1] > .93) & (v[:, 1] < 1.24); kind[p] = SKIN
        face = (kind == SKIN) & (v[:, 1] > 1.58) & (v[:, 2] > .035); a = np.where(face, np.maximum(a, .62), a)      # the painted face already has its own shadows
        real = u[:, 0] < 1.5; col[real, 0] = (a[real] * 65535).astype("u2"); col[real, 1] = (kind[real] * 65535).astype("u2"); col[real, 2] = 0
        tidy(v, get(A["NORMAL"]), u, col, .026 if who in ("jade", "lex", "elena", "lady", "sun", "blazer", "mom") else .034)
        print(who, "open", np.round(np.percentile(a, [5, 50, 95]), 2), found)
    doc["asset"]["extras"] = doc["asset"].get("extras", "") + " surface"; text = json.dumps(doc, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4); blob = raw[base:]
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)
