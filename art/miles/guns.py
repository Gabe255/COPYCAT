"""The guns, and the things he hides in: blender -b -P guns.py -- out_folder [size] [samples] [guns|props]. Side profiles cut from plate, bevelled, then dirt, wear and grain baked into one picture.
Centimetres, the hand at the origin, barrel along +x, z up. Writes <set>.glb (one mesh each; vertex colour = roughness, metal, glow) and <set>.png."""
import sys, math, random
import bpy, bmesh
import numpy as np

A = sys.argv[sys.argv.index("--") + 1:]; OUT, SIZE, SAMPLES, SET = A[0], int((A + [2048])[1]), int(A[2]) if len(A) > 2 else 24, A[3] if len(A) > 3 else "guns"; pi = math.pi
#           paint, roughness, metal, glow, what the surface is made of
MATS = dict(blue=((.050, .055, .070), .30, 1, 0, "metal"), steel=((.44, .45, .47), .24, 1, 0, "metal"), dark=((.022, .022, .026), .55, 0, 0, "grip"), poly=((.030, .031, .036), .62, 0, 0, "cast"), wood=((.235, .085, .032), .38, 0, 0, "wood"), pale=((.36, .19, .085), .42, 0, 0, "wood"),
            brass=((.72, .46, .16), .25, 1, 0, "metal"), red=((.42, .030, .022), .45, 0, 0, "cast"), pink=((.80, .070, .24), .40, 0, 0, "cast"), sun=((.85, .42, .035), .42, 0, 0, "cast"), bore=((.004, .004, .005), .9, 0, 0, "cast"), glass=((.05, .16, .30), .04, 0, .35, "cast"), cyan=((.10, .85, 1.0), .3, 0, 1, "cast"), hot=((1., .16, .06), .3, 0, 1, "cast"), canvas=((.050, .046, .062), .85, 0, 0, "cloth"), strap=((.30, .10, .62), .70, 0, 0, "cloth"), note=((.30, .46, .27), .80, 0, 0, "cast"), rubber=((.055, .055, .065), .7, 0, 0, "cast"), sack=((.52, .45, .34), .85, 0, 0, "cloth"), towel=((.62, .60, .58), .9, 0, 0, "cloth"), aqua=((.10, .42, .44), .9, 0, 0, "cloth"), eye=((.88, .88, .84), .3, 0, .42, "cast"))
NAMES = list(MATS); parts = []


def solid(bm, c, bevel=.10, seg=2, cuts=()):
    me = bpy.data.meshes.new("p"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o)
    for m in NAMES: me.materials.append(bpy.data.materials[m])
    for f in me.polygons: f.material_index = NAMES.index(c)
    for q in cuts: m = o.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = q; m.solver = "EXACT"
    if bevel: m = o.modifiers.new("edge", "BEVEL"); m.width = bevel; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(32); m.harden_normals = False
    parts.append((o, cuts)); return o


def plate(pts, w, c, bevel=.12, y=0, cuts=(), seg=2, taper=1.):
    """A side view, w thick. Points are (x, z)."""
    bm = bmesh.new(); a = [bm.verts.new((x, y - w / 2, z)) for x, z in pts]; b = [bm.verts.new((x, y + w / 2 * taper, z)) for x, z in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])) for i in range(n)]; return solid(bm, c, bevel, seg, cuts)


def turn(prof, c, z, y=0, x=0, n=36, bevel=0, cuts=(), axis="x"):
    """A profile (along, radius) spun round the barrel line."""
    bm = bmesh.new(); rows = []
    for t, r in prof: rows.append([bm.verts.new(v) for v in [{"x": (x + t, y + r * math.cos(a), z + r * math.sin(a)), "y": (x + r * math.cos(a), y + t, z + r * math.sin(a)), "z": (x + r * math.cos(a), y + r * math.sin(a), z + t)}[axis] for a in np.arange(n) * 2 * pi / n]] if r > 1e-4 else [bm.verts.new({"x": (x + t, y, z), "y": (x, y + t, z), "z": (x, y, z + t)}[axis])])
    for p, q in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n; f = [p[i % len(p)], p[j % len(p)], q[j % len(q)], q[i % len(q)]]; f = list(dict.fromkeys(f)); bm.faces.new(f) if len(f) > 2 else None
    for r in (rows[0], rows[-1]): bm.faces.new(r) if len(r) > 2 else None
    return solid(bm, c, bevel, 2, cuts)


def tube(x0, x1, z, r, c, y=0, n=36, b=.08, cuts=(), axis="x", x=0): return turn([(x0, r - b), (x0 + b, r), (x1 - b, r), (x1, r - b)], c, z, y, x, n, 0, cuts, axis)
def bore(x, z, r, c="steel", deep=3., y=0): turn([(x - .5, r + .22), (x - .06, r + .22), (x, r + .14), (x, r), (x - deep, r)], c, z, y); turn([(x - deep, 0), (x - deep + .01, r + .02)], "bore", z, y); turn([(x - .10, r * .99), (x - deep, r * .985), (x - deep, 0)], "bore", z, y)
def block(x, y, z, a, b, h, c="bore", bevel=0., lean=0., cuts=()): s = math.tan(lean) * h / 2; return plate([(x - a / 2 - s, z - h / 2), (x + a / 2 - s, z - h / 2), (x + a / 2 + s, z + h / 2), (x - a / 2 + s, z + h / 2)], b, c, bevel, y, cuts)


def gone(o):
    """Only there to be cut away."""
    parts.pop(); o.hide_render = True; o.display_type = "WIRE"; return o


def pin(x, z, half, r=.28, c="steel"): [turn([(0, r), (s * .07, r), (s * .10, r * .8), (s * .10, 0)], c, z, s * half, x, 16, axis="y") for s in (-1, 1)]; [block(x, s * (half + .10), z, r * 1.5, .03, .07, "bore", lean=.0) for s in (-1, 1)]


def trigger(x, z, c="steel", guard="blue", w=1.0, long=6.6, low=-2.4):
    """The loop and what is in it; z is the underside it hangs from."""
    hole = gone(plate([(x - 1.55, z + .3), (x - 1.45, low + 1.3), (x - .6, low + .45), (x + long - 3.2, low + .45), (x + long - 2.1, low + 1.5), (x + long - 1.9, z + .3)], w * 3, "bore"))
    plate([(x - 2.0, z + .2), (x - 1.9, low + 1.1), (x - .8, low), (x + long - 3.0, low), (x + long - 1.6, low + 1.3), (x + long - 1.4, z + .2)], w, guard, .12, cuts=[hole])
    plate([(x + .5, z + .3), (x + .15, z - 1.0), (x + .30, z - 2.0), (x + .85, z - 2.9), (x + 1.15, z - 2.8), (x + .85, z - 1.7), (x + 1.0, z - .7), (x + 1.6, z + .3)], w * .62, c, .10)


def ribs(x, z, n, step, h, half, lean=.15, wide=.24): return [gone(block(x + i * step, s * half, z, wide, .34, h, lean=lean)) for i in range(n) for s in (-1, 1)]


def grip(pts, w, c="dark", bevel=.75, seg=4): return plate(pts, w, c, bevel, seg=seg)


def pistol():
    port = gone(block(5.2, .95, 7.15, 5.2, 1.9, 1.7)); plate([(-5.0, 4.75), (-5.5, 6.0), (-4.9, 7.7), (15.0, 7.7), (15.7, 7.0), (15.7, 4.75)], 2.75, "blue", .30, cuts=ribs(-4.3, 6.1, 7, .52, 2.4, 1.40) + ribs(11.6, 6.0, 5, .52, 2.0, 1.40) + [port])
    block(5.2, .20, 6.95, 5.0, 1.7, 1.3, "steel", .08); tube(8, 16.4, 6.35, .82, "steel"); bore(16.45, 6.35, .52)
    slots = [gone(block(9.4 + i * 1.5, 0, 2.45, .7, 4, .5)) for i in range(3)]
    plate([(-6.4, 4.7), (-5.9, 4.1), (-4.3, 3.3), (-4.1, 1.4), (-6.9, -8.4), (-6.6, -9.4), (-1.9, -9.5), (-1.4, -8.5), (.5, -.4), (1.3, 1.5), (7.6, 1.7), (8.2, 2.3), (15.0, 2.4), (15.5, 3.0), (15.5, 4.7)], 2.55, "poly", .35, cuts=slots, seg=3)
    grip([(-4.35, 1.8), (-4.9, .3), (-6.6, -7.6), (-6.0, -8.2), (-2.4, -8.3), (-1.8, -7.6), (.0, .0), (.1, 1.6), (-1.0, 2.2)], 3.25); plate([(-7.3, -9.1), (-7.0, -9.8), (-1.4, -9.9), (-1.1, -9.1)], 2.7, "poly", .2)
    trigger(2.9, 1.7, "blue", "poly", 1.1, 7.0, -2.4); [pin(x, z, 1.27, .22) for x, z in ((-2.4, 3.2), (5.6, 3.3))]
    [plate([(-1.8, 4.0), (-1.6, 4.5), (2.6, 4.45), (3.4, 4.1), (2.6, 3.8)], .22, "steel", .06, s * 1.36) for s in (-1, 1)]; plate([(-5.3, 4.9), (-6.5, 5.9), (-6.3, 6.6), (-5.4, 6.3)], .8, "steel", .12)
    plate([(13.4, 7.6), (13.9, 8.35), (14.4, 8.35), (14.5, 7.6)], .45, "blue", .06); block(13.75, 0, 8.05, .1, .26, .26, "cyan"); plate([(-4.3, 7.6), (-4.2, 8.35), (-3.0, 8.35), (-2.6, 7.6)], 1.9, "blue", .08, cuts=[gone(block(-3.6, 0, 8.3, 3, .5, .6))])


def magnum():
    vents = [gone(plate([(12.8 + i * 4.6, 8.65), (13.2 + i * 4.6, 9.15), (15.6 + i * 4.6, 9.15), (16.0 + i * 4.6, 8.65)], 4, "bore")) for i in range(4)]
    plate([(9.6, 4.0), (28.6, 4.0), (30.6, 5.4), (31.0, 6.4), (31.0, 9.0), (30.4, 9.7), (9.6, 9.7)], 1.75, "steel", .30, cuts=vents, seg=3); tube(9.6, 31.1, 7.0, 1.32, "steel"); bore(31.2, 7.0, .72); tube(12, 27, 5.0, .32, "steel", y=0); block(20, 0, 5.0, 14.6, 1.0, 1.0, "bore")
    flutes = [gone(turn([(5.2, .0), (5.2, .62), (6.0, .78), (11, .78), (11, 0)], "bore", 6.2 + 2.95 * math.sin(a), 2.95 * math.cos(a), n=20)) for a in np.arange(6) * pi / 3]
    turn([(2.75, 1.2), (2.75, 2.35), (2.9, 2.5), (9.0, 2.5), (9.35, 2.2), (9.35, .5)], "steel", 6.2, n=54, cuts=flutes); [turn([(9.40, 0), (9.40, .52)], "bore", 6.2 + 1.68 * math.sin(a), 1.68 * math.cos(a), n=20) for a in np.arange(6) * pi / 3 + pi / 6]; [block(4.1, 2.44 * math.cos(a), 6.2 + 2.44 * math.sin(a), .5, .3, .3, "bore") for a in np.arange(6) * pi / 3 + pi / 6]
    gap = gone(plate([(2.6, 3.45), (2.6, 8.95), (9.6, 8.95), (9.6, 3.45)], 9, "bore"))
    plate([(-2.6, 9.0), (-1.6, 9.9), (10.6, 9.9), (11.0, 9.0), (11.0, 3.2), (9.8, 2.2), (-.4, 1.7), (-3.4, 2.2), (-3.0, 4.6), (-3.6, 6.8)], 2.1, "steel", .28, cuts=[gap], seg=3); trigger(3.2, 2.2, "steel", "steel", .95, 7.0, -2.5)
    plate([(-2.7, 6.9), (-4.6, 7.2), (-5.9, 8.8), (-6.3, 10.0), (-5.3, 10.2), (-3.6, 9.2), (-1.8, 9.0)], .85, "steel", .16, cuts=[gone(block(-5.95 + .3 * i, 0, 9.98 + .06 * i, .1, 2, .3)) for i in range(4)]); [pin(x, z, 1.05, .30) for x, z in ((-1.4, 4.0), (6.2, 2.7), (-.6, 7.8))]; plate([(-.4, 5.0), (-.2, 6.2), (1.3, 6.3), (1.5, 5.4), (.8, 4.9)], .35, "steel", .1, -1.15)
    grip([(-3.0, 4.3), (-4.4, 3.2), (-4.7, 1.2), (-4.2, -1.4), (-5.4, -4.8), (-7.6, -8.4), (-7.1, -10.2), (-3.6, -10.6), (-1.5, -9.6), (-1.3, -7.4), (-.5, -4.6), (.7, -2.9), (.3, -1.3), (1.2, .4), (1.0, 2.2), (-.8, 3.0)], 3.5, "wood", 1.15, 5); [turn([(0, .75), (s * .10, .75), (s * .16, .6), (s * .12, 0)], "brass", .6, s * 1.72, -1.9, 28, axis="y") for s in (-1, 1)]; pin(-4.6, -6.4, 1.66, .3, "brass")
    plate([(27.6, 9.6), (29.6, 11.1), (30.2, 11.1), (30.4, 9.6)], .42, "blue", .06); plate([(28.3, 10.2), (29.5, 11.06), (29.7, 10.8), (28.7, 9.95)], .44, "hot"); plate([(-1.5, 9.8), (-1.3, 10.7), (.4, 10.7), (2.2, 9.9)], 1.7, "blue", .1, cuts=[gone(block(-.4, 0, 10.6, 4, .45, .55))])


def shotgun():
    port = gone(block(5.0, 1.6, 6.5, 7.0, 2.0, 1.9)); plate([(-8.8, 3.0), (-9.6, 5.4), (-8.0, 7.9), (-6.6, 8.3), (11.4, 8.3), (12.4, 7.4), (12.4, 2.7), (8.0, 1.9), (-4.8, 1.9)], 3.5, "blue", .45, cuts=[port], seg=3); block(5.0, .55, 6.5, 6.8, 1.3, 1.7, "steel", .08)
    tube(12, 62, 6.75, 1.12, "blue"); bore(62.1, 6.75, .86, "steel", 5); tube(12, 50.5, 4.1, 1.18, "blue"); turn([(50.3, 1.32), (50.4, 1.42), (52.6, 1.42), (53.1, 1.1), (53.1, 0)], "blue", 4.1); plate([(47.6, 3.2), (47.6, 7.4), (48.0, 8.1), (49.4, 8.1), (49.8, 7.4), (49.8, 3.2), (49.3, 2.6), (48.1, 2.6)], 2.2, "blue", .3); turn([(0, .22), (.45, .22), (.62, 0)], "brass", 7.85, 0, 60.4, 16, axis="z")
    turn([(17.6, 1.3), (17.7, 2.05), (18.2, 2.3)] + [q for i in range(9) for q in ((18.9 + i * 1.75, 2.38), (19.5 + i * 1.75, 2.38), (19.75 + i * 1.75, 2.12), (20.4 + i * 1.75, 2.12))] + [(35.2, 2.35), (36.0, 2.0), (36.3, 1.3)], "wood", 4.0, n=40)
    grip([(-7.0, 7.4), (-9.4, 7.5), (-15.5, 5.4), (-40.0, 3.6), (-41.4, 2.6), (-42.2, -8.6), (-41.0, -10.0), (-38.6, -9.4), (-19.4, -2.6), (-14.0, -2.8), (-9.6, -7.0), (-6.6, -8.4), (-4.2, -7.0), (-3.5, -3.6), (-4.4, 1.0), (-4.2, 2.6)], 3.7, "wood", 1.25, 5); plate([(-41.8, 3.2), (-44.0, 2.6), (-44.8, -8.8), (-43.2, -10.3), (-42.0, -9.2)], 3.5, "dark", .5, cuts=[gone(block(-43.2, 0, 1 - i * 2.0, 5, 6, .25)) for i in range(5)])
    trigger(.6, 2.0, "steel", "blue", 1.2, 7.4, -2.3); [pin(x, z, 1.75, .3) for x, z in ((-5.4, 3.4), (2.0, 3.0), (10.2, 4.4))]
    block(1.0, -2.0, 6.2, 11.5, .5, 1.5, "dark", .15)
    for i in range(5): (turn([(0, 1.02), (.1, 1.06), (.35, 1.06), (.4, .98), (1.6, .98)], "brass", 2.8, -2.95, -3.6 + i * 2.35, 24, axis="z"), turn([(1.6, .97), (6.4, .97), (6.6, .8), (6.6, 0)], "red", 2.8, -2.95, -3.6 + i * 2.35, 24, axis="z"))


def smg():
    top = [gone(block(-8.6 + i * 1.55, 0, 9.65, .75, 3, .55)) for i in range(15)]; port = gone(block(4.4, 1.6, 6.9, 5.0, 1.6, 1.5))
    plate([(-11.6, 3.4), (-12.4, 4.2), (-12.4, 8.2), (-11.4, 8.9), (15.6, 8.9), (16.6, 8.0), (16.6, 3.9), (15.8, 3.2), (11.2, 2.9), (10.9, .6), (5.4, .6), (5.0, 2.7), (-3.0, 2.5)], 3.3, "blue", .40, cuts=[port] + ribs(-10.6, 6.2, 5, .7, 3.0, 1.68, 0), seg=3); plate([(-9.6, 8.8), (-9.4, 9.8), (14.4, 9.8), (14.8, 8.8)], 1.9, "blue", .10, cuts=top); block(4.4, .45, 6.9, 4.8, 1.2, 1.3, "steel", .06)
    holes = [gone(tube(-4, 4, 6.1 + dz, .48, "bore", n=18, axis="y", x=18.6 + i * 1.85 + (.9 if dz else 0))) for i in range(4) for dz in (0,)] + [gone(tube(2, 10, 0, .48, "bore", n=18, axis="z", x=18.6 + i * 1.85)) for i in range(4)]
    turn([(16.2, 1.5), (16.3, 1.75), (26.0, 1.75), (26.4, 1.45), (26.4, 1.1), (16.2, 1.1)], "blue", 6.1, cuts=holes); tube(14, 30.4, 6.1, .85, "steel"); bore(30.5, 6.1, .52, "steel"); turn([(27.2, .9), (27.3, 1.2), (29.9, 1.2), (30.0, .95)], "blue", 6.1)
    plate([(5.8, 1.6), (10.5, 1.6), (10.2, -4.0), (9.2, -10.0), (7.4, -16.2), (3.2, -15.2), (4.8, -9.4), (5.6, -4.0)], 2.1, "poly", .25, cuts=[gone(plate([(6.6 - .02 * k * k, -2.0 - k * 2.2), (9.6 - .05 * k * k, -2.4 - k * 2.2), (9.6 - .05 * k * k, -2.75 - k * 2.2), (6.6 - .02 * k * k, -2.35 - k * 2.2)], .3, "bore", 0, s * 1.05)) for k in range(6) for s in (-1, 1)]); plate([(2.7, -15.0), (2.4, -16.0), (7.2, -17.3), (7.7, -16.2)], 2.4, "poly", .2)
    grip([(-3.4, 3.0), (-4.4, 1.4), (-4.9, -1.2), (-6.6, -7.4), (-6.0, -8.6), (-2.6, -8.8), (-1.7, -7.8), (-.4, -2.0), (.2, 1.4), (.0, 3.0)], 3.2); trigger(1.4, 2.6, "steel", "blue", 1.1, 6.2, -2.2)
    grip([(18.0, 4.6), (18.4, -3.2), (19.2, -4.2), (21.6, -4.2), (22.4, -3.2), (22.8, 4.6)], 2.9, "dark", .8); [tube(-27, -12, z, .5, "steel", n=20) for z in (7.4, 4.8)]; plate([(-26.4, 8.6), (-27.6, 8.4), (-28.6, .2), (-27.6, -2.0), (-26.4, -1.6), (-26.8, 1.0)], 2.8, "dark", .45, seg=3)
    tube(1.55, 3.4, 7.9, .5, "steel", n=20, axis="y", x=9.2); [pin(x, z, 1.65, .28) for x, z in ((-8.4, 4.4), (-1.6, 4.2), (13.6, 4.6))]; plate([(-3.0, 4.6), (-2.8, 5.1), (-1.0, 5.3), (-.8, 4.9)], .3, "hot", .08, 1.75); plate([(12.4, 9.7), (12.8, 11.4), (13.4, 11.4), (13.8, 9.7)], .5, "blue", .1); plate([(-8.6, 9.7), (-8.4, 11.4), (-7.4, 11.4), (-7.0, 9.7)], 1.5, "blue", .12, cuts=[gone(block(-8, 0, 11.1, 4, .5, .8))])


def scope():
    turn([(12, 1.35), (14, 1.25), (40, 1.0), (66, .88), (66, 0)], "blue", 6.2); turn([(65.6, 1.0), (65.8, 1.45), (72.2, 1.45), (72.6, 1.2), (72.6, .5)], "blue", 6.2, cuts=[gone(block(67.4 + i * 1.7, s * 1.3, 6.2, .7, 1.4, 1.5)) for i in range(3) for s in (-1, 1)]); bore(72.7, 6.2, .5, "blue")
    plate([(-9.0, 4.2), (-9.4, 6.4), (-8.4, 7.7), (13.0, 7.7), (13.8, 7.0), (13.8, 4.2)], 2.9, "blue", .5, cuts=[gone(block(3.6, 1.4, 6.8, 6.6, 1.6, 1.5))], seg=3); tube(-11.4, 0, 6.2, 1.0, "steel"); tube(1.0, 4.6, 5.8, .42, "steel", n=20, axis="y", x=-3.0); turn([(4.2, 0), (4.4, .7), (5.0, 1.0), (5.6, .9), (6.1, .5), (6.2, 0)], "blue", 5.2, 0, -3.2, 24, axis="y")
    grip([(-8.6, 4.8), (-10.2, 5.4), (-16.0, 6.6), (-37.0, 6.4), (-38.6, 5.2), (-39.4, -6.0), (-38.0, -7.2), (-26.0, -4.8), (-20.0, -2.6), (-15.8, -3.4), (-10.6, -8.2), (-7.0, -9.2), (-4.4, -7.8), (-3.6, -4.0), (-3.4, .8), (4.0, 1.6), (10.0, 1.6), (40.0, 3.0), (42.0, 4.0), (42.4, 5.0), (41.6, 5.9), (13.0, 5.6), (-8.0, 5.6)], 3.6, "pale", 1.05, 4).modifiers["edge"]
    plate([(-39.0, 5.9), (-41.4, 5.4), (-42.0, -6.0), (-40.6, -7.4), (-39.2, -6.6)], 3.3, "dark", .45); plate([(-32.0, 6.2), (-31.4, 8.0), (-18.4, 8.0), (-17.6, 6.4)], 2.7, "dark", .7, seg=3); plate([(4.4, 1.9), (4.8, -1.6), (10.4, -1.2), (10.6, 1.9)], 2.0, "blue", .2); trigger(.2, 1.4, "steel", "blue", 1.1, 5.8, -2.4)
    turn([(-12.0, 1.5), (-11.8, 1.95), (-8.6, 1.95), (-8.0, 1.75), (-5.4, 1.3), (7.4, 1.3), (11.4, 2.35), (12.0, 2.5), (18.4, 2.5), (18.6, 2.2), (17.4, 2.15)], "blue", 11.4, n=40); turn([(17.5, 0), (17.7, 2.16)], "glass", 11.4); turn([(-11.7, 0), (-11.9, 1.52)], "glass", 11.4); [turn([(-9.9 + k * .5, 1.99), (-9.7 + k * .5, 1.99)], "bore", 11.4) for k in range(3)]
    turn([(0, 1.0), (.2, 1.15), (1.9, 1.15), (2.1, .95), (2.1, 0)], "blue", 12.4, 0, 1.0, 28, axis="z"); turn([(1.0, 1.0), (1.2, 1.15), (3.0, 1.15), (3.2, .95), (3.2, 0)], "blue", 11.4, 0, 1.0, 28, axis="y"); [(turn([(x - .7, 1.34), (x - .7, 1.62), (x + .7, 1.62), (x + .7, 1.34)], "blue", 11.4), plate([(x - .8, 7.5), (x - .8, 10.4), (x + .8, 10.4), (x + .8, 7.5)], 1.7, "blue", .15), pin(x, 10.2, .85, .25)) for x in (-3.4, 5.4)]
    [(tube(24, 41, 1.7, .42, "blue", y=s * 1.7, n=18), tube(20.4, 24.2, 1.7, .62, "dark", y=s * 1.7, n=18)) for s in (-1, 1)]; block(41.4, 0, 2.6, 2.2, 3.9, 1.6, "blue", .2); [pin(x, z, 1.8, .3) for x, z in ((-7.0, 2.6), (11.8, 3.4))]


def popper():
    turn([(3.0, 3.0), (3.2, 3.45), (30.0, 3.45), (30.3, 3.7), (33.4, 3.7), (33.8, 3.4), (33.8, 2.95), (6, 2.95)], "blue", 6.4, n=48); turn([(12, 0), (12.02, 2.96)], "pink", 6.4, n=48); turn([(12.0, 0), (12.6, .0), (13.4, 1.2), (12.8, 2.6), (12.1, 2.9)], "sun", 6.4, n=48)
    for i, c in enumerate(("pink", "sun", "pink")): turn([(21.6 + i * 2.3, 3.44), (21.62 + i * 2.3, 3.54), (23.5 + i * 2.3, 3.54), (23.52 + i * 2.3, 3.44)], c, 6.4, n=48)
    plate([(-7.6, 3.6), (-8.4, 6.0), (-7.4, 9.0), (-5.8, 9.9), (2.6, 9.9), (3.6, 9.0), (3.8, 2.6), (2.4, 1.8), (-5.0, 1.8)], 4.6, "blue", .5, seg=3); turn([(2.6, 3.5), (2.7, 3.9), (4.4, 3.9), (4.5, 3.5)], "steel", 6.4, n=48); plate([(-5.2, 9.8), (-4.6, 10.9), (-1.0, 10.9), (-.2, 9.8)], 1.3, "steel", .2, cuts=[gone(block(-4.2 + i * .5, 0, 10.9, .2, 3, .3)) for i in range(6)])
    turn([(8.2, 3.4), (8.3, 3.9), (8.8, 4.25)] + [q for i in range(5) for q in ((9.4 + i * 2.1, 4.35), (10.2 + i * 2.1, 4.35), (10.5 + i * 2.1, 4.05), (11.2 + i * 2.1, 4.05))] + [(19.6, 4.2), (20.2, 3.9), (20.3, 3.4)], "wood", 6.2, n=48)
    grip([(-5.4, 3.0), (-6.4, 1.8), (-6.8, -.6), (-8.4, -7.4), (-7.8, -9.0), (-4.2, -9.2), (-3.0, -8.2), (-1.4, -2.0), (-.6, 1.0), (-.6, 3.0)], 3.4, "wood", 1.1, 5); trigger(.8, 1.9, "steel", "blue", 1.3, 4.9, -2.8)
    [tube(-23.5, -7.6, z, .55, "steel", n=20) for z in (7.6, 4.4)]; plate([(-22.6, 9.4), (-24.2, 9.0), (-25.2, .4), (-23.8, -1.0), (-22.8, .6)], 3.4, "dark", .6, seg=3)
    plate([(27.0, 9.6), (27.4, 12.6), (28.2, 12.6), (28.6, 9.6)], .6, "blue", .1); plate([(12.6, 9.6), (12.4, 13.6), (13.2, 13.6), (13.6, 9.6)], 2.6, "blue", .12, cuts=[gone(block(13, 0, 12.0, 4, 1.7, 2.2))]); [pin(x, z, 2.3, .38) for x, z in ((1.4, 3.4), (-5.6, 7.0), (-2.6, 4.2))]


def zapper():
    plate([(-6.0, 3.8), (-6.4, 5.4), (-5.2, 8.0), (-3.6, 8.7), (9.6, 8.7), (12.0, 8.0), (13.0, 7.0), (13.0, 3.4), (11.4, 2.4), (6.8, 1.8), (-4.0, 2.2)], 3.7, "sun", .60, cuts=[gone(block(-3.6 + i * .9, s * 1.9, 6.4, .42, .5, 2.4, lean=.25)) for i in range(5) for s in (-1, 1)], seg=4); [plate([(1.6, 4.0), (1.2, 7.2), (8.8, 7.2), (9.8, 6.2), (9.6, 4.0)], .3, "dark", .1, s * 1.86) for s in (-1, 1)]; [block(5.6, s * 2.02, 5.7, 5.0, .10, .55, "cyan") for s in (-1, 1)]
    plate([(12.6, 3.0), (12.6, 7.5), (15.6, 7.2), (16.2, 6.4), (16.2, 3.9), (15.4, 3.0)], 3.2, "dark", .25); [(tube(15.8, 19.4, z, .30, "steel", n=16), turn([(19.3, .34), (19.9, .22), (20.4, 0)], "steel", z, n=16), tube(15.9, 17.0, z, .62, "dark", n=18)) for z in (6.4, 4.0)]; [block(16.24, s * .9, 5.2, .06, .5, .5, "cyan") for s in (-1, 1)]; tube(17.8, 18.4, 5.2, .16, "cyan", n=10)
    grip([(-4.4, 3.0), (-5.0, 1.4), (-7.4, -7.6), (-6.8, -8.8), (-2.6, -9.0), (-1.8, -8.0), (-.2, -1.4), (.4, 2.2)], 3.3); plate([(-7.9, -8.9), (-7.7, -10.2), (-1.8, -10.4), (-1.3, -9.0)], 3.1, "sun", .3); trigger(2.4, 2.0, "sun", "dark", 1.2, 6.6, -2.4); [pin(x, z, 1.85, .3) for x, z in ((-4.4, 4.0), (11.4, 4.0), (10.8, 7.2))]; plate([(-2.4, 8.6), (-2.0, 9.5), (6.0, 9.5), (6.6, 8.6)], 1.2, "dark", .12)
    turn([(0, .5), (.1, .62), (.4, .62), (.4, 0)], "hot", 7.4, -1.86, -.8, 20, axis="y")


def duffel():
    """What he carries it all home in. Hangs from the hand, so the handles are at the origin."""
    n, long = 40, 25.; rows = []; bm = bmesh.new(); rnd = [random.uniform(-.5, .5) for _ in range(9)]
    for t in np.linspace(-1, 1, 33):
        full = (1 - abs(t) ** 6) ** .5 * .16 + .84 if abs(t) < .999 else .80; ring = []
        for a in np.arange(n) * 2 * pi / n:
            c, s = math.cos(a), math.sin(a); r = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2); lump = .35 * math.sin(t * 9 + 2 * a + rnd[0]) + .30 * math.sin(t * 15 - 3 * a) * abs(s); dip = 1.6 * max(s, 0) ** 3 * (1 - t * t)
            ring.append(bm.verts.new((t * long, c * r * 12.2 * full + lump * .5, -24.5 + s * r * 11.2 * full + lump - dip)))
        rows.append(ring)
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for i in range(n)]
    bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); solid(bm, "canvas", .5, 3)
    def band(pts, w, c="strap", thick=.35):
        """A flat strap along a path; w is across it."""
        bm = bmesh.new(); pts = [np.array(p, float) for p in pts]; side = np.array([1., 0, 0]); rows = []
        for i, p in enumerate(pts): d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(side, d); u /= np.linalg.norm(u); rows.append([bm.verts.new(p + side * a * w / 2 + u * b * thick / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i])) for i in range(4)]
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); solid(bm, c, .1, 1)
    for x in (-10.5, 10.5): band([(x, 12.6 * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), -24.5 + 11.7 * math.copysign(abs(math.sin(a)) ** .62, math.sin(a)) - 1.4 * max(math.sin(a), 0) ** 3) for a in np.linspace(.62 * pi, 2.38 * pi, 40)], 3.2)
    for s in (-1, 1):                          # the two loops meet in his fist
        loop = [(10.5 * math.cos(a), s * (11.8 * (1 - math.sin(a)) ** 1.2 + .7), -15.6 + 15.6 * math.sin(a) ** .8) for a in np.linspace(0, pi, 26)]; bm = bmesh.new(); rows = [[bm.verts.new((x + ox * 1.0, y + s * oy, z + oz * 1.0)) for ox, oy, oz in ((0, -.2, -1.3), (0, .2, -1.3), (0, .2, 1.3), (0, -.2, 1.3))] for x, y, z in loop]
        for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i])) for i in range(4)]
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); solid(bm, "strap", .08, 1)
    plate([(-4.2, -1.1), (-4.0, 1.2), (4.0, 1.2), (4.2, -1.1)], 3.0, "dark", .5, seg=3)
    [block(-21 + i * 1.02, 0, -14.6 + .9 * abs(-21 + i * 1.02) ** 2 / 441 - .4, .62, 1.0, .5, "steel", .08) for i in range(9)]; block(-11.6, 0, -14.6, 1.6, 1.3, .9, "steel", .2); plate([(-12.6, -14.4), (-15.6, -12.6), (-15.2, -12.0), (-12.0, -13.9)], .5, "cyan", .1)
    for i, (x, y, a, b) in enumerate(((-3.6, .6, .5, .25), (.6, -1.2, -.35, -.3), (4.6, .9, .2, .4), (8.4, -.5, -.55, .1), (1.8, 1.6, .15, -.5))):
        m = np.array([[math.cos(a), 0], [math.sin(a), 1]]); bm = bmesh.new(); v = [bm.verts.new((x + u * math.cos(a) - w * math.sin(a), y + w * b * .5 + d, -14.8 + w * math.cos(a) + u * math.sin(a))) for d in (-.35, .35) for u, w in ((-3.1, -2), (3.1, -2), (3.1, 3.6), (-3.1, 3.6))]; [bm.faces.new([v[k] for k in f]) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]; solid(bm, "note", .06, 1)
        block(x - 1.3 * math.sin(a) , y + .5 * b, -14.8 + 1.3 * math.cos(a), 1.5, 1.1, 5.2, "sun", .05, -a * .9)


def wheels(a, b, z=0):
    for x in (-a, a):
        for y in (-b, b): turn([(-1.6, 0), (-1.6, 5.4), (-1.0, 6.2), (1.0, 6.2), (1.6, 5.4), (1.6, 0)], "rubber", 6.2 + z, y, x, 24, axis="y"); [plate([(x - 2.6, 13 + z), (x - 1.4, 5 + z), (x + 1.4, 5 + z), (x + 2.6, 13 + z)], .5, "steel", .1, y + s * 2.4) for s in (-1, 1)]; block(x, y, 13 + z, 8, 8, 1, "steel", .2)


def tub(a, b, z0, z1, wall, c, bevel=3.):
    hole = gone(block(0, 0, (z0 + z1) / 2 + wall, 2 * (a - wall), 2 * (b - wall), z1 - z0, "bore")); return block(0, 0, (z0 + z1) / 2, 2 * a, 2 * b, z1 - z0, c, bevel, cuts=[hole])


def lid():
    """For a dumpster: the hinge is the origin, it lies towards +y."""
    block(0, 59, 0, 208, 118, 6, "rubber", 1.5); [block(-78 + i * 26, 59, 3.4, 9, 104, 2.2, "rubber", .9) for i in range(7)]; block(0, 116, -3, 200, 4, 8, "rubber", 1.2); [block(s * 60, 119, .5, 22, 4, 3, "steel", .6) for s in (-1, 1)]


def cart():
    tub(64, 38, 24, 88, 1.6, "sack", 5.); wheels(52, 28); [tube(-60, 60, 18, 1.5, "steel", y=s * 34, n=16) for s in (-1, 1)]; [tube(-34, 34, 18, 1.5, "steel", x=s * 58, n=16, axis="y") for s in (-1, 1)]
    [turn([(18, 0), (18, 1.4), (91, 1.4), (91, 0)], "steel", 0, y * 36.5, s * 62.5, 14, axis="z") for s in (-1, 1) for y in (-1, 1)]; [tube(-62, 62, 90, 1.7, "steel", y=s * 37.5, n=16) for s in (-1, 1)]; [tube(-37, 37, 90, 1.7, "steel", x=s * 63.5, n=16, axis="y") for s in (-1, 1)]
    [block(x, s * 39.6, 60, 5, .8, 52, "aqua", .2) for x in (-40, 0, 40) for s in (-1, 1)]; block(0, -39.9, 62, 46, .9, 20, "aqua", .3)


def towels():
    rnd = random.Random(4)
    for i in range(17): x, y = -48 + (i % 6) * 19 + rnd.uniform(-4, 4), (-17, 2, 18)[i // 6] + rnd.uniform(-3, 3); o = block(x, y, 80 + rnd.uniform(-4, 5) - abs(x) * .06, 27, 21, 9, ("towel", "aqua", "towel", "sack")[i % 4], 3.6, lean=rnd.uniform(-.5, .5)); o.modifiers["edge"].segments = 4


def trunk():
    tub(65, 39, 14, 84, 1.6, "canvas", .6); wheels(52, 28); edge = "steel"
    for z in (15, 83): [block(0, s * 39.2, z, 131, 1.4, 4, edge, .3) for s in (-1, 1)]; [block(s * 65.2, 0, z, 1.4, 79, 4, edge, .3) for s in (-1, 1)]
    [turn([(14, 0), (14, 2.6), (84, 2.6), (84, 0)], edge, 0, y * 38, s * 64, 14, axis="z") for s in (-1, 1) for y in (-1, 1)]; [turn([(z - 4, 0), (z - 3, 3.2), (z, 4.4), (z + 3, 3.2), (z + 4, 0)], edge, 0, y * 38, s * 64, 18, axis="z") for z in (17, 81) for s in (-1, 1) for y in (-1, 1)]
    for s in (-1, 1):
        for x in (-38, 38): block(x, s * 39.8, 74, 15, 1.4, 17, edge, .5); block(x, s * 40.8, 74, 5, 1.2, 9, "bore", .3); block(x, s * 41.5, 75, 8, .8, 2.4, edge, .3)
        star = [(17 * (1 if k % 2 == 0 else .42) * math.sin(k * pi / 5), 47 + 17 * (1 if k % 2 == 0 else .42) * math.cos(k * pi / 5)) for k in range(10)]; plate(star, .8, "sun", .2, s * 39.4)
        block(s * 65.8, 0, 52, 1.4, 24, 13, "bore", .5); tube(-9, 9, 55, 1.3, edge, x=s * 67.2, n=14, axis="y")


def trunk_lid():
    """The hinge is the origin."""
    block(0, 39.6, 5, 131, 79, 10, "canvas", .6); [block(0, y, z, 132.6, 1.6, 3, "steel", .3) for y in (-.2, 79.4) for z in (1.6, 9.4)]; [block(s * 65.8, 39.6, z, 1.6, 80, 3, "steel", .3) for s in (-1, 1) for z in (1.6, 9.4)]; [block(x, 80.4, 1.5, 9, 1.4, 6, "steel", .3) for x in (-38, 38)]; [turn([(5.5, 0), (5.5, 3.6), (10.5, 3.2), (11.4, 0)], "steel", 0, y, s * 64, 16, axis="z") for s in (-1, 1) for y in (1, 78)]


def eyes():
    for s in (-1, 1): turn([(-3.4, 0)] + [(3.4 * math.sin(a), 5.2 * math.cos(a)) for a in np.linspace(-1.3, 1.3, 9)] + [(3.4, 0)], "eye", 0, 0, s * 6.6, 28, axis="y"); turn([(2.6, 0), (2.6, 2.5), (3.9, 2.1), (4.1, 0)], "bore", .2, 0, s * 6.3, 22, axis="y")


def coin(): turn([(-.35, 0), (-.35, 2.3), (-.28, 2.5), (.28, 2.5), (.35, 2.3), (.35, 0)], "brass", 0, n=32); [turn([(s * .34, 0), (s * .34, 1.7), (s * .42, 1.7), (s * .42, 1.4), (s * .36, 1.35), (s * .36, 0)], "brass", 0, n=24) for s in (-1, 1)]


def paint(name):
    """Colour x dirt in the corners, bright metal on the edges, and grain."""
    (r, g, b), rough, metal, glow, kind = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **v: (lambda q: ([setattr(q, a, c) for a, c in v.items()], q)[1])(t.nodes.new("ShaderNode" + k)); L = t.links.new
    def math_(op, a, b=0., clamp=False):
        q = N("Math", operation=op, use_clamp=clamp); [L(v, q.inputs[i]) if hasattr(v, "is_output") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return q.outputs[0]
    def mix(f, a, b): q = N("Mix", data_type="RGBA"); [L(v, q.inputs[i]) if hasattr(v, "is_output") else setattr(q.inputs[i], "default_value", v if i == 0 else (*v, 1)) for i, v in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    co = N("TexCoord").outputs["Object"]
    def noise(scale, detail=3., stretch=(1, 1, 1), warp=0.): s = N("Mapping"); s.inputs["Scale"].default_value = stretch; L(co, s.inputs[0]); q = N("TexNoise"); q.inputs["Scale"].default_value = scale; q.inputs["Detail"].default_value = detail; q.inputs["Distortion"].default_value = warp; L(s.outputs[0], q.inputs["Vector"]); return q.outputs["Fac"]
    ao = N("AmbientOcclusion", samples=12); ao.inputs["Distance"].default_value = 1.4; dirt = math_("POWER", ao.outputs["AO"], 1.5); bev = N("Bevel", samples=8); bev.inputs["Radius"].default_value = .16; geo = N("NewGeometry"); dot = N("VectorMath", operation="DOT_PRODUCT"); L(bev.outputs[0], dot.inputs[0]); L(geo.outputs["True Normal"], dot.inputs[1])
    edge = math_("MULTIPLY", math_("SUBTRACT", 1., dot.outputs["Value"]), 9.); worn = math_("MULTIPLY", edge, math_("MULTIPLY", math_("SUBTRACT", noise(.9, 5.), .40), 4.2, True), True); base = (r, g, b)
    if kind == "wood":
        grain = noise(1.1, 6., (.16, 1.7, 1.7), 1.6); fine = noise(9., 2., (.08, 1, 1)); c = mix(math_("MULTIPLY", math_("SUBTRACT", grain, .34), 2.6, True), tuple(v * .30 for v in base), tuple(v * 1.45 for v in base)); c = mix(math_("MULTIPLY", math_("SUBTRACT", fine, .52), 2.2, True), c, tuple(v * .35 for v in base)); c = mix(math_("MULTIPLY", worn, .55), c, tuple(min(v * 2.6 + .05, 1) for v in base))
    elif kind == "metal":
        c = mix(math_("MULTIPLY", noise(14., 2., (.10, 1, 1)), .5), base, tuple(v * .72 for v in base)); c = mix(math_("MULTIPLY", math_("SUBTRACT", noise(.6, 5.), .55), 1.6, True), c, tuple(v * .62 + .004 for v in base)); c = mix(math_("MULTIPLY", worn, .9), c, (.50, .49, .48) if name == "blue" else tuple(min(v * 1.7, 1) for v in base))
    elif kind == "grip":
        w1 = [N("TexWave", wave_type="BANDS", bands_direction="DIAGONAL") for _ in range(2)]
        for i, q in enumerate(w1): s = N("Mapping"); s.inputs["Scale"].default_value = (1, 0, 1 if i else -1); L(co, s.inputs[0]); L(s.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = 1.15
        c = mix(math_("MULTIPLY", w1[0].outputs["Fac"], w1[1].outputs["Fac"]), tuple(v * .35 for v in base), tuple(v * 2.1 for v in base)); c = mix(math_("MULTIPLY", worn, .35), c, tuple(v * 4 + .02 for v in base))
    elif kind == "cloth":
        weave = math_("MULTIPLY", noise(26., 1., (1, 1, .15)), noise(26., 1., (.15, 1, 1))); c = mix(math_("MULTIPLY", weave, 2.4, True), tuple(v * .55 for v in base), tuple(v * 1.5 for v in base)); c = mix(math_("MULTIPLY", math_("SUBTRACT", noise(.35, 5.), .5), 1.4, True), c, tuple(v * 1.7 + .01 for v in base)); c = mix(math_("MULTIPLY", worn, .3), c, tuple(v * 2.6 + .02 for v in base))
    else: c = mix(math_("MULTIPLY", noise(22., 1.), .5), base, tuple(v * .70 for v in base)); c = mix(math_("MULTIPLY", worn, .45), c, tuple(min(v * 2.0 + .06, 1) for v in base))
    if not glow: c = mix(math_("MULTIPLY", math_("SUBTRACT", 1., dirt), .92, True), c, tuple(v * .10 for v in base))
    e = N("Emission"); L(c, e.inputs[0]) if hasattr(c, "is_output") else None; o = N("OutputMaterial"); L(e.outputs[0], o.inputs[0]); im = N("TexImage", image=bpy.data.images["guns"]); t.nodes.active = im


def main():
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.data.images.new("guns", SIZE, SIZE); [paint(n) for n in NAMES]; done = []
    for f in dict(guns=(pistol, magnum, shotgun, smg, scope, popper, zapper, duffel), props=(lid, cart, towels, trunk, trunk_lid, eyes, coin))[SET]:
        random.seed(3); parts.clear(); f(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); made = []
        for o, _ in parts: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("q", me); sc.collection.objects.link(q); made.append(q)
        for o in list(sc.collection.objects):
            if o not in made and o not in done: bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in made]; bpy.context.view_layer.objects.active = made[0]; bpy.ops.object.join(); g = bpy.context.view_layer.objects.active; g.name = g.data.name = f.__name__; me = g.data
        me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(38); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); m = g.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 90; g.location = (0, (80 if SET == "guns" else 300) * len(done), 0); done.append(g)
        slot = [NAMES.index(m.name) for m in me.materials]; idx = np.empty(len(me.polygons), int); me.polygons.foreach_get("material_index", idx); look = np.array([(*MATS[NAMES[slot[i]]][1:4], 1.) for i in range(len(slot))]); tot = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", tot); a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); a.data.foreach_set("color_srgb", np.repeat(look[idx], tot, 0).astype("f4").ravel())
        me.calc_loop_triangles(); print(f.__name__, len(me.loop_triangles), flush=True)
    bpy.ops.object.select_all(action="DESELECT"); [g.select_set(True) for g in done]; bpy.context.view_layer.objects.active = done[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0., area_weight=.5); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012, rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; bpy.ops.object.bake(type="EMIT"); im = bpy.data.images["guns"]; im.filepath_raw = OUT + f"/{SET}.png"; im.file_format = "PNG"; im.save()
    white = bpy.data.materials.new("gun")
    for g in done: g.location = (0, 0, 0); g.scale = (.01,) * 3; g.data.materials.clear(); g.data.materials.append(white)
    bpy.ops.object.transform_apply(location=True, scale=True); bpy.ops.export_scene.gltf(filepath=OUT + f"/{SET}.glb", export_format="GLB", use_selection=True, export_apply=True, export_colors=True, export_animations=False, export_materials="EXPORT")


main()
