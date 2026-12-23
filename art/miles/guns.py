"""The guns, and the things he hides in: blender -b -P guns.py -- out_folder [size] [samples] [guns|props|street]. Side profiles cut from plate, bevelled, then dirt, wear and grain baked into one picture.
Centimetres, the hand at the origin, barrel along +x, z up. Writes <set>.glb (one mesh each; vertex colour = roughness, metal, glow) and <set>.png."""
import sys, math, random
import bpy, bmesh
import numpy as np

A = sys.argv[sys.argv.index("--") + 1:]; OUT, SIZE, SAMPLES, SET = A[0], int((A + [2048])[1]), int(A[2]) if len(A) > 2 else 24, A[3] if len(A) > 3 else "guns"; pi = math.pi
#           paint, roughness, metal, glow, what the surface is made of
MATS = dict(blue=((.050, .055, .070), .30, 1, 0, "metal"), steel=((.44, .45, .47), .24, 1, 0, "metal"), dark=((.022, .022, .026), .55, 0, 0, "grip"), poly=((.030, .031, .036), .62, 0, 0, "cast"), wood=((.235, .085, .032), .38, 0, 0, "wood"), pale=((.36, .19, .085), .42, 0, 0, "wood"),
            brass=((.72, .46, .16), .25, 1, 0, "metal"), red=((.42, .030, .022), .45, 0, 0, "cast"), pink=((.80, .070, .24), .40, 0, 0, "cast"), sun=((.85, .42, .035), .42, 0, 0, "cast"), bore=((.004, .004, .005), .9, 0, 0, "cast"), glass=((.05, .16, .30), .04, 0, .35, "cast"), cyan=((.10, .85, 1.0), .3, 0, 1, "cast"), hot=((1., .16, .06), .3, 0, 1, "cast"), canvas=((.050, .046, .062), .85, 0, 0, "cloth"), strap=((.30, .10, .62), .70, 0, 0, "cloth"), note=((.30, .46, .27), .80, 0, 0, "cast"), rubber=((.055, .055, .065), .7, 0, 0, "cast"), sack=((.52, .45, .34), .85, 0, 0, "cloth"), towel=((.62, .60, .58), .9, 0, 0, "cloth"), aqua=((.10, .42, .44), .9, 0, 0, "cloth"), eye=((.88, .88, .84), .3, 0, .42, "cast"),
            bin=((.007, .007, .010), .20, 0, 0, "cast"), card=((.40, .245, .12), .85, 0, 0, "cast"), teal=((.030, .27, .30), .32, 0, 0, "cast"), leaf=((.075, .24, .085), .70, 0, 0, "cast"), lamp=((.95, .90, .74), .3, 0, .8, "cast"), rust=((.30, .085, .11), .92, 0, 0, "cloth"), stone=((.34, .32, .31), .8, 0, 0, "cast"), chalk=((.030, .040, .042), .9, 0, 0, "cast"), hide=((.200, .078, .038), .42, 0, 0, "cast"), felt=((.030, .150, .165), .9, 0, 0, "cloth"), plum=((.150, .040, .210), .5, 0, 0, "cast"), navy=((.030, .060, .160), .5, 0, 0, "cast"), marble=((.66, .60, .50), .30, 0, 0, "cast"), pane=((.95, .62, .28), .05, 0, .55, "cast"))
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


# ---- what stands about on the pavement: feet at z 0, its back towards +y
def bent(pts, r, c, n=8):
    """Tube through corners."""
    bm = bmesh.new(); P = [np.array(p, float) for p in pts]; rows = []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, [.13, .31, .94]); u /= np.linalg.norm(u); w = np.cross(d, u); rows.append([bm.verts.new(p + (u * math.cos(a) + w * math.sin(a)) * r) for a in np.arange(n) * 2 * pi / n])
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for i in range(n)]
    bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); return solid(bm, c, 0)


def vender():
    """Cold drinks, warm light."""
    hole = gone(block(-8, -39, 112, 62, 30, 108, "bore")); block(0, 0, 95, 96, 76, 178, "teal", 2.4, cuts=[hole]); block(0, 0, 4, 88, 66, 8, "bore", 1.); block(-8, -23.5, 112, 60, 1, 106, "lamp")
    for k in range(5):
        block(-8, -30, 62 + k * 21, 61, 14, 1.4, "steel", .2)
        for i in range(6): turn([(0, 2.6), (.8, 3.3), (10.4, 3.3), (11.6, 2.5), (11.6, 0)], ("red", "sun", "aqua", "pink", "note", "brass")[(k * 5 + i * (1 + k % 2)) % 6], 62.7 + k * 21, -31, -33 + i * 10, 12, axis="z")
    [block(x, -38.4, 112, 3, 1.6, 112, "steel", .5) for x in (-41, 25)]; [block(-8, -38.4, z, 69, 1.6, 3, "steel", .5) for z in (57, 167)]
    block(0, -38.6, 176, 86, 1.4, 11, "hot", .4); block(-8, -38.4, 32, 60, 2, 22, "bore", 1.); block(-8, -39.4, 40, 60, 1, 3, "steel", .3); block(37, -38.6, 126, 13, 1.4, 34, "bore", .6); [block(33 + i % 3 * 4, -39.6, 134 - i // 3 * 5, 2.6, .9, 3.2, "lamp", .3) for i in range(12)]; block(37, -39, 98, 9, 1.4, 5, "steel", .4); block(37, -39.4, 148, 11, 1, 6, "cyan", .3)


def sack_(x, y, r, h, c="bin", seed=0):
    """A tied bag, sagging."""
    q = random.Random(seed); k = [q.uniform(0, 6.3) for _ in range(5)]; bm = bmesh.new(); n = 44; rows = []
    for t in np.linspace(0, 1, 19):
        w = r * (math.sin(pi * min(t * .62 + .24, 1.)) ** .8 if t < .82 else .36 - (t - .82) * 1.3) if t < .93 else r * (.20 + (t - .93) * 2.); z = h * t * (1. if t < .93 else 1.05)
        rows.append([bm.verts.new((x + (w * (1 + .10 * math.sin(3 * a + k[0] + t * 2) + .07 * math.sin(7 * a + k[1]) * (.4 + t) + .04 * math.sin(11 * a + k[2]))) * math.cos(a), y + (w * (1 + .10 * math.sin(3 * a + k[0] + t * 2) + .07 * math.sin(7 * a + k[1]) * (.4 + t))) * math.sin(a), max(z + 1.6 * math.sin(4 * a + k[3]) * t, 0))) for a in np.arange(n) * 2 * pi / n])
    for p, q_ in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % n], q_[(i + 1) % n], q_[i])) for i in range(n)]
    bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); solid(bm, c, 0)


def carton(x, y, z, a, b, h, turn_=0., open_=False):
    c, s = math.cos(turn_), math.sin(turn_); before = len(parts); hole = gone(block(0, 0, h / 2 + 3, a - 2, b - 2, h, "bore")) if open_ else None
    block(0, 0, h / 2, a, b, h, "card", .5, cuts=[hole] if hole else ())
    if open_: [plate([(sx * a / 2, h), (sx * (a / 2 + 11), h - 9), (sx * (a / 2 + 11.4), h - 8.4), (sx * a / 2, h + .7)], b * .94, "card", .1) for sx in (-1, 1)]
    else: block(0, 0, h + .1, 6, b + .3, .5, "sack", .1); block(0, -b / 2 - .1, h - 6, 6, .5, 12, "sack", .1)
    block(a * .22, -b / 2 - .15, h * .4, a * .26, .4, h * .26, "towel", .05)
    for o in [p[0] for p in parts[before:]] + ([hole] if hole else []): o.rotation_euler = (0, 0, turn_); o.location = (x, y, z)


def bags():
    for i, (x, y, r, h) in enumerate(((-52, 6, 30, 62), (2, 10, 34, 70), (54, 4, 29, 58), (-22, -28, 25, 46), (30, -30, 24, 44), (4, 4, 24, 104))): sack_(x, y, r, h, "bin" if i != 3 else "canvas", i) if i < 5 else None
    carton(88, 14, 0, 38, 30, 28, .3, True)


def boxes(): carton(-28, 6, 0, 62, 46, 44, .06); carton(34, 10, 0, 48, 40, 36, -.18); carton(-22, 8, 45, 46, 38, 32, .35); carton(36, 8, 37, 38, 34, 26, .12, True); carton(4, -34, 0, 34, 28, 22, .7)


def crate_(x, y, z, c, a=0.):
    before = len(parts); hole = gone(block(0, 0, 17, 29, 29, 30, "bore")); slots = [gone(block(sx, 0, 15, 5.4, 60, 9, "bore")) for sx in (-9, 0, 9)] + [gone(block(0, sy, 15, 60, 5.4, 9, "bore")) for sy in (-9, 0, 9)]
    block(0, 0, 14, 32, 32, 28, c, .8, cuts=[hole] + slots); block(0, 0, 27, 34, 34, 2.4, c, .6, cuts=[hole]); block(0, 0, 2, 30, 30, 1.4, c, .3)
    for o in [p[0] for p in parts[before:]] + [hole] + slots: o.rotation_euler = (0, 0, a); o.location = (x, y, z)


def bottle(x, y, z, c): turn([(0, 2.6), (.5, 3.2), (13, 3.2), (17, 1.3), (22, 1.2), (22.4, 1.5), (23.4, 1.5), (23.4, 0)], c, z, y, x, 12, axis="z")


def crates():
    crate_(-20, 6, 0, "red", .05); crate_(-19, 7, 28.4, "strap", -.09); crate_(20, 8, 0, "teal", .12); [bottle(-19 + i % 3 * 8 - 8, 7 + i // 3 * 8 - 8, 31, ("note", "leaf", "pale")[i % 3]) for i in range(9) if i != 5]; [bottle(20 + i * 9 - 9, 10, 3, "leaf") for i in range(3)]; bottle(2, -20, 0, "note")


def newsbox():
    for x, c in ((-26, "red"), (26, "sun")):
        hole = gone(block(x, -22, 84, 33, 12, 34, "bore")); block(x, 0, 74, 46, 38, 66, c, 2.2, cuts=[hole]); plate([(x - 23, 107), (x + 23, 107), (x + 20, 118), (x - 20, 118)], 38, c, 1.6); block(x, -16.5, 84, 32, .6, 33, "towel"); [block(x - 7 + (i % 2) * 14, -17, 96 - i // 2 * 5, 11, .5, 2, "bore") for i in range(8)]; block(x, -17.2, 98.5, 27, .6, 4, "bore")
        block(x, -19.6, 60, 28, 1.6, 3, "steel", .4); block(x + 15, -19.6, 112, 6, 1.4, 6, "steel", .5); [turn([(0, 0), (0, 1.8), (43, 1.8), (43, 0)], "bore", 0, sy, x + sx, 10, axis="z") for sx in (-17, 17) for sy in (-13, 13)]; block(x, 0, 1, 44, 36, 2, "bore", .4)


def couch():
    """Free to a good home."""
    c = "rust"; block(0, 6, 22, 196, 78, 26, c, 4., cuts=()); block(0, 38, 56, 190, 22, 60, c, 9.); [block(s * 92, 2, 40, 24, 88, 50, c, 9.) for s in (-1, 1)]; [parts[-1 - i][0].modifiers["edge"].__setattr__("segments", 4) for i in range(3)]
    for i, x in enumerate((-54, 1, 55)): o = block(x, -4, 43 + (i == 1) * -2, 53, 66, 17, c, 6., lean=(0, .06, -.04)[i]); o.modifiers["edge"].segments = 4
    for x in (-52, 2, 54): o = block(x, 24, 72, 52, 15, 42, c, 7.); o.modifiers["edge"].segments = 4
    o = block(-60, 8, 66, 40, 13, 34, "sun", 6., lean=.35); o.modifiers["edge"].segments = 4; [block(x, y, 5, 7, 7, 10, "pale", .6) for x in (-88, 88) for y in (-28, 40)]; block(30, -36.5, 30, 34, .8, 24, "towel", .1); [block(30, -37.1, 36 - i * 7, (24, 18, 26)[i], .5, 2.4, "bore") for i in range(3)]


def table():
    turn([(72, 0), (72, 32), (73.6, 33), (75, 32.4), (75, 0)], "towel", 0, n=32, axis="z"); turn([(0, 22), (1.4, 22), (2.6, 4), (70, 2.4), (72, 9)], "bore", 0, n=20, axis="z"); turn([(75, 0), (75, 3.6), (84, 4.4), (84, 0)], "red", 0, 8, -10, 14, axis="z"); bottle(9, -6, 75, "leaf")
    for s in (-1, 1):
        x = s * 62; turn([(44, 0), (44, 19), (46.4, 19.6), (47.4, 18.6), (47.4, 0)], ("teal", "sun")[s > 0], 0, 0, x, 24, axis="z")
        for a in (.8, 2.35, 3.93, 5.5): bent([(x + 13 * math.cos(a), 13 * math.sin(a), 45), (x + 19 * math.cos(a), 19 * math.sin(a), 0)], 1.1, "bore")
        back = [(x + s * (17 + 5 * max(t - .3, 0)), 17 * math.cos(q), 46 + 40 * math.sin(q)) for q, t in ((q, q / pi) for q in np.linspace(0, pi, 15))]; bent(back, 1.3, "bore"); [bent([(x + s * 18, y, 47), (x + s * 20, y, 46 + 40 * (1 - (y / 17) ** 2) ** .5)], .8, "bore", 6) for y in (-8.5, 0, 8.5)]


def planter():
    turn([(0, 0), (0, 25), (4, 27), (38, 33), (40, 36), (47, 36), (47, 31), (41, 30), (41, 0)], "stone", 0, n=28, axis="z"); turn([(0, 0), (0, 29.6), (.6, 0)], "bore", 41, n=20, axis="z"); q = random.Random(7)
    for i in range(74):
        a = i * 2.4 + q.uniform(-.3, .3); up = q.uniform(.15, 1.25); L = q.uniform(30, 60); w = q.uniform(5, 8.5); d = np.array([math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)]); s = np.array([-math.sin(a), math.cos(a), 0]); bm = bmesh.new(); P = [np.array([0, 0, 42.]) + np.array([math.cos(a), math.sin(a), 0]) * 7 + d * L * t - np.array([0, 0, 24.]) * t * t for t in (.12, .45, .78, 1.)]; W_ = (1.2, w, w * .72, 0.)
        up_ = np.cross(d, s) * -1.; up_ = up_ if up_[2] > 0 else -up_; rows = [[bm.verts.new(p + s * k * ww + up_ * lift) for k, lift in ((-1, 1.6), (0, 0), (1, 1.6))] for p, ww in zip(P[:3], W_)]; tip = bm.verts.new(P[3])
        for a_, b_ in zip(rows, rows[1:]): [bm.faces.new((a_[j], a_[j + 1], b_[j + 1], b_[j])) for j in range(2)]
        [bm.faces.new((rows[-1][j], rows[-1][j + 1], tip)) for j in range(2)]; g = bmesh.ops.duplicate(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=(0, 0, -.25), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)]); me = bpy.data.meshes.new("p")
        dup = [f for f in g["geom"] if isinstance(f, bmesh.types.BMFace)]; first = [f for f in bm.faces if f not in dup]; bm.normal_update(); [f.normal_flip() for f in first if f.normal.z < 0]; [f.normal_flip() for f in dup if f.normal.z > 0]; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o); [me.materials.append(bpy.data.materials[m]) for m in NAMES]
        for f in me.polygons: f.material_index = NAMES.index("leaf")
        parts.append((o, ()))


def board():
    """What's on today."""
    for s in (-1, 1):
        o = [block(0, 0, 50, 58, 2.4, 100, "pale", .6), block(0, s * 1.5, 52, 48, .8, 80, "chalk", .1)]
        if s < 0: o += [block(0, -2.0, 82, 36, .3, 4, "towel"), block(-6, -2.0, 72, 24, .3, 2.6, "sun"), block(4, -2.0, 64, 30, .3, 2.6, "towel"), plate([(9 * (1 if k % 2 == 0 else .42) * math.sin(k * pi / 5), 36 + 9 * (1 if k % 2 == 0 else .42) * math.cos(k * pi / 5)) for k in range(10)], .3, "pink", 0, -2.0), block(0, -2.0, 20, 40, .3, 2.6, "aqua")]
        for q in o: q.rotation_euler = (s * .20, 0, 0); q.location = (0, s * 21, 0)


def barrier():
    for z in (52, 86): block(0, 0, z, 150, 3, 20, "towel", .5); [plate([(x - 9, z - 10.3), (x + 3, z - 10.3), (x + 11, z + 10.3), (x - 1, z + 10.3)], 3.5, "hot" if False else "sun", .1) for x in range(-60, 70, 27)]
    for x in (-58, 58): [plate([(x - 2.4, 0), (x + 2.4, 0), (x + 2.4, 98), (x - 2.4, 98)], 3, "steel", .3, y) for y in (-3.6, 3.6)]; block(x, 0, 2, 7, 62, 4, "steel", .5)
    [turn([(0, 0), (0, 6), (2, 6.6), (6, 6.6), (8, 6), (8, 0)], "hot", 98, 0, x, 18, axis="z") for x in (-58, 58)]
    for x, y in ((98, -14), (-104, 6)): block(x, y, 1.6, 34, 34, 3.2, "bin", .8); turn([(3, 13), (66, 3), (68, 2.4), (68, 0)], "sun", 0, y, x, 22, axis="z"); turn([(28, 9.5), (44, 6.9), (44, 0)], "towel", 0, y, x, 22, axis="z")


# What stands in Dre's garage. Each of these swallows the plain box that art/westbrook built in its place, so none may be smaller than that.
def can(x, y, z, c, r=3.3, h=12.): turn([(0, r * .8), (.6, r), (h - 1, r), (h, r * .8), (h, 0)], c, z, y, x, 12, axis="z")
def spray(x, y, z, c): turn([(0, 3.1), (.4, 3.3), (15, 3.3), (17.5, 1.6), (17.5, 0)], "steel", z, y, x, 12, axis="z"); turn([(1.2, 3.42), (13.6, 3.42)], c, z, y, x, 12, axis="z"); turn([(17.5, 1.7), (21, 1.7), (21.6, 1.1), (21.6, 0)], c, z, y, x, 12, axis="z")


def pail(x, y, z, c, drip=0.):
    turn([(0, 8.6), (.5, 9), (18, 9), (18.4, 9.5), (19.4, 9.5), (19.4, 8.4), (17.6, 8.2), (17.6, 0)], "steel", z, y, x, 20, axis="z"); turn([(3, 9.12), (15, 9.12)], "towel", z, y, x, 20, axis="z"); turn([(17.7, 8.1), (17.9, 0)], c, z, y, x, 20, axis="z")
    [plate([(x + 9.3 * math.sin(a) - 1.2, z + 19), (x + 9.3 * math.sin(a) + 1.2, z + 19), (x + 9.3 * math.sin(a) + .7, z + 19 - q), (x + 9.3 * math.sin(a) - .7, z + 19 - q)], .7, c, .2, y - 9.4 * math.cos(a)) for a, q in ((drip, 9), (drip + .32, 5), (drip - .3, 13))]


def star(x, z, r, c, y, w=.3): plate([(x + r * (1 if k % 2 == 0 else .42) * math.sin(k * pi / 5), z + r * (1 if k % 2 == 0 else .42) * math.cos(k * pi / 5)) for k in range(10)], w, c, 0, y)


def bench():
    """Six metres of it, and he knows where everything is."""
    block(0, 0, 45.5, 604, 101, 91, "bore", .5); block(0, -1, 95, 614, 108, 8, "pale", 1.4)
    for i in range(5):
        x = -240 + i * 120
        if i % 2 == 0:
            for k in range(4): block(x, -51.4, 14 + k * 20.4, 113, 2.4, 18.6, "red", .8); block(x, -53.6, 19 + k * 20.4, 56, 2.2, 2.6, "steel", .9)
        else:
            for q in (-1, 1): block(x + q * 28.6, -51.4, 45, 55.4, 2.4, 80, "navy", .9); block(x + q * 5.5, -53.6, 52, 2.6, 2.4, 22, "steel", 1.)
    star(-92, 60, 9, "sun", -52.8); block(150, -52.8, 62, 20, .3, 9, "towel", .3); block(150, -53, 62, 16, .3, 3, "hot"); block(93, -52.8, 30, 13, .3, 13, "aqua", 2.)
    v = -262; block(v, -34, 102, 20, 24, 6, "bore", 1.); block(v, -32, 111, 13, 22, 14, "aqua", 1.6); block(v, -47, 119, 19, 5, 10, "aqua", 1.2); block(v, -57, 119, 19, 5, 10, "aqua", 1.2); tube(-72, -30, 113, 2.2, "steel", 0, 14, axis="y", x=v); tube(v - 11, v + 11, 113, .9, "steel", -71, 10)          # the vise
    hole = gone(block(-188, -8, 118, 44, 18, 30, "bore")); block(-188, -8, 110, 50, 24, 22, "red", 1.4, cuts=[hole]); tube(-211, -165, 128, 1.7, "steel", -8, 14); [block(-188 + q * 22, -8, 124, 2, 6, 12, "steel", .6) for q in (-1, 1)]; [tube(-204 + k * 7, -198 + k * 7 + 22, 119 + k % 2 * 3, 1.3, ("steel", "sun", "steel", "note")[k], -13 + k * 3.4, 10) for k in range(4)]
    [spray(-140 + k * 8.2 + k % 2, 22 + k % 3 * 4, 99, ("pink", "aqua", "sun", "strap", "leaf", "hot", "red")[k]) for k in range(7)]; pail(-72, 18, 99, "aqua", .2); pail(-50, 8, 99, "sun", -.4); block(-62, -22, 99.6, 16, 3.4, 1.6, "wood", .4, lean=0); block(-52, -22, 99.8, 8, 5, 1.2, "bore", .3)
    b = 40; block(b, 14, 113, 62, 20, 28, "canvas", 3.); [turn([(0, 10.4), (-1.2, 10.4), (-1.2, 9.2), (.6, 8.6), (.2, 3.2), (-1.4, 2.4), (-1.6, 0)], "bore" if k else "steel", 112, 4, b + q * 18, 24, axis="y") for q in (-1, 1) for k in (0,)]; block(b, 3.6, 119, 12, 1, 7, "sun", .5); [turn([(0, 1.5), (-1.6, 1.4), (-1.6, 0)], "steel", 108, 3.8, b - 4 + k * 4, 10, axis="y") for k in range(3)]; bent([(b - 26, 14, 127), (b - 25, 14, 136), (b + 25, 14, 136), (b + 26, 14, 127)], 1.3, "steel")          # the radio
    e = 128; block(e, -8, 107, 26, 22, 15, "steel", 1.6); [turn([(0, 5), (0, 5.6), (7, 5.6), (7, 4.6), (2, 4.4), (2, 0)], "steel", 114, -8, e + q * 7, 20, axis="z") for q in (-1, 1)]; block(e + 17, -8, 106, 9, 6, 5, "brass", 1.); tube(e - 22, e - 12, 107, 2.2, "bore", -10, 12); block(e, -9, 99.4, 52, 40, .7, "sack", .2)                            # the carburetor nobody may sit on
    bent([(205, 26, 99), (205, 26, 132), (190, 6, 150), (178, -8, 146)], 1.2, "bore"); turn([(0, 9), (1.4, 9), (1.4, 0)], "bore", 98.6, 26, 205, 20, axis="z"); turn([(-9, 10.5), (0, 4), (4, 3.2), (4, 0)], "sun", 146, -8, 178, 20, axis="z"); turn([(-8.4, 0), (-8.4, 9.6)], "lamp", 146, -8, 178, 20, axis="z")
    turn([(0, 3.6), (.4, 4), (9.4, 4), (9.4, 3.5), (8, 3.4), (8, 0)], "towel", 99, -20, 226, 18, axis="z"); bent([(230, -20, 107), (233.4, -20, 105.6), (233, -20, 102), (229.8, -20, 101)], .7, "towel", 8); [block(262 + k % 2 * 3, 12, 101.5 + k * 4.4, 34 - k * 3, 26, 4.2, ("red", "sack", "navy", "sun")[k], .4) for k in range(4)]; can(280, -18, 99, "hot")
    for k, (x, w, c) in enumerate(((-10, 24, "steel"), (-4, 20, "steel"), (86, 26, "steel"))): block(x, -34 - k % 2 * 5, 99.7, w, 2.4, 1., c, .3); block(x + w / 2, -34 - k % 2 * 5, 99.8, 5.4, 5.4, 1.3, c, .5)


def chest():
    block(0, 0, 58, 86, 57, 94, "red", 2.4); block(0, 0, 8, 78, 50, 10, "bore", 1.); [tube(-2.2, 2.2, 5.4, 5.4, "bore", y, 16, axis="x", x=x) for x in (-34, 34) for y in (-20, 20)]
    for k, h in enumerate((20, 17, 13, 10, 10)): z = (21.6, 41.2, 57.2, 69.6, 80.6)[k]; block(0, -28.8, z, 76, 2.2, h, "red", .7); block(0, -30.8, z + h / 2 - 2.6, 66, 2.6, 2.2, "steel", .8)
    [bent([(q * 43, -14, 88), (q * 49, -14, 88), (q * 49, 14, 88), (q * 43, 14, 88)], 1.3, "steel") for q in (-1, 1)]; lid = block(0, 0, 19, 84, 3, 40, "red", 1.); lid.rotation_euler = (-.16, 0, 0); lid.location = (0, 26, 104); block(0, -2, 105.6, 78, 44, 1.6, "canvas", .3)
    [tube(-32 + k * 9, -32 + k * 9 + 1, 107, 3 + k % 2, "steel", -14, 14, axis="z") for k in range(0)]; [block(-28 + k * 11, -2 + k % 2 * 5, 107.6, 3.2, 32 - k * 3, 2.2, ("steel", "steel", "sun", "steel", "note", "steel")[k], .7) for k in range(6)]; star(-26, 57, 6, "sun", -30.2); block(22, -30.2, 41, 15, .3, 8, "aqua", 1.5); block(20, -30.2, 21, 18, .3, 6, "towel", .3)


def tires():
    q = random.Random(4)
    for k in range(3):
        z, x, y = k * 24.4, q.uniform(-.8, .8), q.uniform(-.8, .8); turn([(1.6, 23), (0, 27), (0, 33), (1.8, 37.0), (4, 38.6), (7.4, 39), (7.8, 38), (8.8, 38), (9.2, 39.1), (11.4, 39.1), (11.7, 38), (12.7, 38), (13, 39.1), (15.2, 39.1), (15.6, 38), (16.6, 38), (17, 39), (20.4, 38.6), (22.6, 37), (24.4, 33), (24.4, 27), (22.8, 23)], "rubber", z, y, x, 40, axis="z")
        turn([(23.0, 0), (23.0, 23.6)], "bore", z, y, x, 24, axis="z")
        for a in np.arange(26) * 2 * pi / 26: o = block(0, 0, 0, 1.0, 2.6, 19, "bore"); o.location = (x + 38.6 * math.cos(a), y + 38.6 * math.sin(a), z + 12.2); o.rotation_euler = (.35 * (1 if k % 2 else -1), 0, a) if False else (0, 0, a + pi / 2)


def engine():
    """Eight cylinders and a promise."""
    for q in (-1, 1): block(-2, q * 20, 9, 92, 6, 6, "sun", .8); [tube(q * 20 - 2, q * 20 + 2, 3.8, 3.8, "bore", 0, 14, axis="y", x=x) for x in (-42, 38)]
    block(-42, 0, 7, 7, 50, 6, "sun", .8); block(-40, 0, 40, 8, 8, 64, "sun", .8); tube(-38, -22, 66, 7, "steel", 0, 20); [bent([(-24, 0, 66), (-22, a, 66 + b), (-14, a, 66 + b)], 1.6, "sun") for a, b in ((13, 13), (-13, 13), (13, -13), (-13, -13))]
    block(8, 0, 60, 48, 40, 34, "steel", 1.6); block(8, 0, 40, 44, 30, 12, "bore", 2.); block(8, 0, 34, 28, 20, 8, "bore", 3.)
    for q in (-1, 1):
        o = block(8, 0, 0, 48, 17, 18, "steel", 1.2); o.rotation_euler = (q * .75, 0, 0); o.location = (0, q * -19, 78); o = block(8, 0, 0, 46, 15, 8, "red", 2.6); o.rotation_euler = (q * .75, 0, 0); o.location = (0, q * -28.5, 87); [turn([(0, 2.4), (6, 2.0), (6, 0)], "bore", 66 - 0, q * -26, -8 + k * 11, 12, axis="z") for k in range(4)]
        tube(-14, 34, 52, 3.4, "rust", q * 25, 14); bent([(-14, q * 25, 52), (-22, q * 25, 50), (-26, q * 25, 40)], 3., "rust", 12)
        for k in range(4): bent([(-9 + k * 11, q * 21, 71), (-9 + k * 11, q * 27.6, 66), (-7 + k * 11, q * 26.4, 53)], 2.0, "rust", 10); bent([(-8 + k * 11, q * -30, 92), (-8 + k * 11, q * -16, 101), (0 + k * 4, q * -6, 99)], .7, "hot", 6)
    block(8, 0, 88, 40, 18, 10, "steel", 1.6); block(8, 0, 97, 22, 16, 8, "steel", 1.2); turn([(0, 15), (1, 16), (7, 16), (8, 15), (8.6, 4), (10, 3), (10, 0)], "red", 101, 0, 8, 28, axis="z")
    for x, y, z, w in ((33, 0, 50, 9), (33, 12, 78, 6.5), (33, -13, 76, 6)): turn([(0, w), (.8, w), (1.4, w - 1.4), (2.8, w - 1.4), (3.4, w), (4.4, w), (4.4, w - 3), (3, w - 3.4), (3, 0)], "steel", z, y, x - 1, 24)
    bent([(35, 8.6, 47), (35, 18, 77), (35, 12, 84), (35, -13, 82), (35, -19, 75), (35, -8, 46), (35, 0, 41), (35, 8.6, 47)], .9, "bore", 6)


def lounge(w, c, pillow, n):
    soft = lambda o, k=4: o.modifiers["edge"].__setattr__("segments", k); soft(block(0, -1, 26, w - 4, 104, 40, c, 4.)); soft(block(0, 42, 56, w - 10, 28, 76, c, 9.)); [soft(block(q * (w / 2 - 15), -2, 37, 31, 109, 69, c, 9.)) for q in (-1, 1)]; [block(x, y, 3, 6, 6, 7, "wood", .6) for x in (-w / 2 + 12, w / 2 - 12) for y in (-46, 46)]
    a = (w - 62) / n
    for i in range(n): x = (i - (n - 1) / 2) * a; soft(block(x, -13, 56.5, a - 1.2, 82, 18.5, c, 6.)); o = block(0, 0, 0, a - 3, 17, 42, c, 7.); soft(o); o.rotation_euler = (-.14, 0, 0); o.location = (x, 24, 84); [turn([(0, 1.3), (-.5, 1.1), (-.8, 0)], c, 84 + dz * 10, 15.4 - dz * .8, x + dx * a * .24, 10, axis="y") for dx in (-1, 1) for dz in (0,)]
    o = block(0, 0, 0, 44, 14, 38, pillow, 6.); soft(o); o.rotation_euler = (-.3, .18, .1); o.location = (-w / 2 + 54, 6, 84)


def settee():
    lounge(226, "hide", "sun", 2); block(58, 38, 95.4, 64, 44, 1.8, "plum", .8); [block(58, 38 + (k - 2) * 8.6, 96.2, 64.4, 4, .8, "sack", .2) for k in range(5)]
    for k in range(5): o = block(0, 0, 0, 64, 2, 8.8, "sack" if k % 2 else "plum", .4); o.rotation_euler = (-.14, 0, 0); o.location = (58, 15.2 - k * 1.2, 100 - k * 8.7)          # Mom's blanket


def sofa(): lounge(328, "felt", "pink", 3)


def low():
    """Dinner."""
    block(0, 0, 21, 142, 72, 41, "bore", .6); block(0, 0, 45, 152, 82, 5, "wood", 1.); [block(x, -36.6, 22, 66, 1.6, 34, "wood", .6) for x in (-36, 36)]; [block(x, -38, 26, 14, 1.6, 2, "brass", .6) for x in (-36, 36)]
    block(30, 10, 49.8, 46, 46, 4.6, "card", .3); lid_ = block(0, 0, 0, 46, 46, 1.2, "card", .2); lid_.rotation_euler = (1.25, 0, 0); lid_.location = (30, 41, 74); turn([(0, 19), (.8, 19.6), (1.8, 19), (1.8, 0)], "sack", 52, 10, 30, 28, axis="z"); turn([(0, 17.2), (.4, 0)], "sun", 53.9, 10, 30, 28, axis="z")
    [turn([(0, 2.2), (.4, 2.2), (.4, 0)], "red", 54.2, 10 + 11 * math.sin(a), 30 + 11 * math.cos(a), 10, axis="z") for a in np.arange(6) * 1.05]; cut = block(0, 0, 0, 1.4, 38, .4, "bore"); cut.location = (30, 10, 54.6); cut = block(0, 0, 0, 38, 1.4, .4, "bore"); cut.location = (30, 10, 54.6)
    can(-14, 18, 47.5, "hot"); can(-4, 24, 47.5, "cyan"); can(62, -22, 47.5, "leaf"); turn([(0, 7), (3, 11), (8, 14), (8, 13.2), (4, 10), (3, 0)], "teal", 47.5, 16, -52, 24, axis="z"); q = random.Random(2); [turn([(0, 2.6), (1.2, 2.0), (1.2, 0)], "sun", 52.4 + q.uniform(0, 3), 16 + q.uniform(-8, 8), -52 + q.uniform(-8, 8), 7, axis="z") for _ in range(16)]
    for x, y, a in ((-36, -16, .4), (-8, -20, -.5)):
        before = len(parts); block(0, 0, 0, 15, 8, 3.4, "bore", 1.4); [turn([(-1.4, 2.6), (1.4, 2.2)], "bore", 0, -5, q_ * 6.4, 12, axis="z") for q_ in (-1, 1)]; [turn([(1.4, 1.2), (3, 1.4), (3, 0)], "steel", 0, -1, q_ * 3.4, 10, axis="z") for q_ in (-1, 1)]; [turn([(1.4, .7), (2.2, .6), (2.2, 0)], c, 0, 2 + dy, 5.4 + dx, 8, axis="z") for c, dx, dy in (("hot", 1, 0), ("cyan", -1, 0), ("sun", 0, 1), ("leaf", 0, -1))]
        for o in [p_[0] for p_ in parts[before:]]: o.rotation_euler = (0, 0, a); o.location = (x, y, 49.4)
    block(-30, 8, 48, 22, 29, .8, "strap", .2); block(-30, 8, 48.6, 15, 9, .3, "sun")


def desk():
    """Kai's. Do not touch."""
    block(0, 0, 37.5, 442, 101, 75, "bore", .5); block(0, 0, 78, 450, 108, 4, "wood", .8); block(0, -53.4, 73.6, 440, 1, 1.6, "cyan"); [block(-150 + k * 100, -51.2, 36, 94, 1.6, 66, "canvas", .8) for k in range(4)]; [block(-150 + k * 100, -52.6, 62, 22, 1.6, 2.2, "steel", .7) for k in range(4)]
    for x, w in ((-20, 46), (120, 38)):
        block(x, -30, 81, w, 16, 2.4, "bore", .7)
        for j in range(4): [block(x - w / 2 + 2.4 + i * 3.1, -35.4 + j * 3.6, 82.8, 2.5, 2.9, 1.4, "cyan" if (i * 7 + j * 3) % 11 == 0 else "hot" if (i + j * 5) % 23 == 0 else "rubber", .3) for i in range(int((w - 3) / 3.1))]
    o = block(24, -30, 82, 6.4, 10.5, 3.4, "bore", 1.5); block(24, -28, 80.2, 30, 26, .5, "strap", .2); [can(60 + k * 9, 6 + k % 2 * 8, 80, ("cyan", "hot", "cyan", "leaf")[k]) for k in range(4)]; can(-92, -20, 80, "cyan")
    turn([(0, 3.6), (.4, 4), (9.4, 4), (9.4, 3.5), (8, 3.4), (8, 0)], "pink", 80, -8, -62, 18, axis="z"); bent([(-66, -8, 88), (-69.4, -8, 86.6), (-69, -8, 83), (-65.8, -8, 82)], .7, "pink", 8)
    bent([(-128, 4, 86), (-128, 4, 96), (-121, 4, 103), (-112, 4, 103), (-105, 4, 96), (-105, 4, 86)], 1.5, "bore", 10); [turn([(0, 5), (1, 5.6), (4, 5.6), (5, 4.6), (5, 0)], "teal", 86, 4, -128 + q * 21.6, 18) for q in (0, 1)]
    d = 176; block(d, -14, 87, 15, 11, 5, "sun", 1.8); turn([(0, 2.2), (-1.4, 2.0), (-1.4, 0)], "glass", 87, -19.4, d, 14, axis="y"); [(bent([(d + a * 6, -14 + b * 4, 88), (d + a * 14, -14 + b * 11, 89)], .8, "bore", 6), turn([(0, 1.3), (2.4, 1.3), (2.6, 7.4), (3, 7.4), (3.2, 0)], "steel", 89, -14 + b * 11, d + a * 14, 16, axis="z")) for a in (-1, 1) for b in (-1, 1)]; [block(d + a * 5, -14, 82, 1.2, 9, 5, "bore", .4) for a in (-1, 1)]          # the drone
    [block(-190 + k % 2 * 2, 2, 82 + k * 4, 26 - k, 34, 3.8, ("navy", "red", "sack")[k], .4) for k in range(3)]; block(-150, -24, 80.4, 21, 29, .6, "towel", .1); [block(-150, -34 + k * 4, 80.9, 14 - k % 3 * 3, .8, .2, "navy") for k in range(6)]


def seat():
    for a in np.arange(5) * 2 * pi / 5: bent([(0, 0, 11), (28 * math.cos(a), 28 * math.sin(a), 6.4)], 2., "bore", 8); tube(-1.6, 1.6, 3.4, 3.4, "rubber", 29 * math.sin(a), 12, axis="x", x=29 * math.cos(a))
    tube(9, 44, 0, 2.6, "steel", 0, 14, axis="z"); soft = lambda o: o.modifiers["edge"].__setattr__("segments", 4); soft(block(0, 0, 49, 50, 50, 11, "canvas", 4.5)); [soft(block(q * 21, 0, 55, 9, 46, 9, "teal", 3.)) for q in (-1, 1)]
    for z, w, h, c in ((84, 48, 58, "canvas"), (122, 32, 20, "teal")): o = block(0, 0, 0, w, 12, h, c, 4.5); soft(o); o.rotation_euler = (-.12, 0, 0); o.location = (0, 24 + (z - 84) * .12, z)
    [soft(o_) for o_ in [block(0, 17.6, 72, 28, 4, 13, "teal", 2.)]]; [(bent([(q * 24, 4, 50), (q * 31, 4, 54), (q * 31, 4, 70)], 1.6, "bore", 8), block(q * 31, 0, 72, 9, 28, 3.6, "bore", 1.4)) for q in (-1, 1)]


def cabinet(c, c2, foes, shot):
    side = [(-44, 2), (42, 2), (42, 198), (-14, 198), (-22, 184), (-6, 174), (8, 122), (-44, 104), (-44, 92), (-38, 84), (-38, 10)]
    for q in (-1, 1):
        bm = bmesh.new(); f = [bm.verts.new((q * 43.2, y, z)) for y, z in side]; b = [bm.verts.new((q * 40.4, y, z)) for y, z in side]; n = len(side); bm.faces.new(f); bm.faces.new(b[::-1]); [bm.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n])) for i in range(n)]; solid(bm, c, .5, 2)
        bm = bmesh.new(); P = [(-30, 60), (30, 96), (36, 120), (30, 122), (-34, 80)]; f = [bm.verts.new((q * 43.5, y, z)) for y, z in P]; bm.faces.new(f if q > 0 else f[::-1]); solid(bm, c2, 0)
    block(0, 2, 51, 80.6, 81, 101, c, .6); block(0, 25, 146, 80.6, 32, 96, "bore", .6); block(0, -40.4, 46, 40, 1.6, 52, "bore", .8); [block(q * 9, -41.6, 58, 9, 1.4, 14, "steel", .7) for q in (-1, 1)]; [block(q * 9, -42.5, 61, 1.2, .6, 5, "hot") for q in (-1, 1)]
    before = len(parts); block(0, 0, 0, 80.4, 38, 4, "bore", .8); turn([(2, 3), (2.6, 3), (2.6, 0)], "steel", 0, 0, -22, 16, axis="z"); tube(2, 11, 0, .9, "steel", 0, 10, axis="z", x=-22); turn([(10, 0), (11, 2.2), (13, 3), (15, 2.2), (16, 0)], "hot", 0, 0, -22, 16, axis="z"); [turn([(2, 2.4), (3, 2.4), (3.6, 1.8), (3.6, 0)], k, 0, 3 - i % 2 * 7, 4 + i * 8, 14, axis="z") for i, k in enumerate(("hot", "sun", "cyan", "leaf"))]
    for o in [p_[0] for p_ in parts[before:]]: o.rotation_euler = (.33, 0, 0); o.location = (0, -20, 113)
    before = len(parts); block(0, 0, 0, 80.4, 2, 58, "bore", .2); block(0, -1.2, 0, 62, .4, 47, "chalk")                                  # the screen, and an ordinary Tuesday on it
    px = 2.2
    for (gx, gy, rows, k) in [(i * 13 - 19.5, 13 - j * 11, foes[(i + j) % len(foes)], ("cyan", "pink", "sun")[(i * 2 + j) % 3]) for i in range(4) for j in range(2)]: [block(gx + (a - 2) * px * .9, -1.6, gy - b * px * .9, px * .9, .3, px * .9, k) for b, row in enumerate(rows) for a, t in enumerate(row) if t == "#"]
    [block(a * 2 - 4, -1.6, -19 + b * 2, 2, .3, 2, "leaf") for a, b in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (1, 1), (2, 1), (3, 1), (2, 2))]; [block(shot + i * 5, -1.6, -11 + i * 6, 1, .3, 3.4, "lamp") for i in range(2)]; [block(-24 + i * 4, -1.6, 20.6, 2.6, .3, 1.8, "lamp") for i in range(5)]
    for o in [p_[0] for p_ in parts[before:]]: o.rotation_euler = (.27, 0, 0); o.location = (0, 1.5, 147)
    o = block(0, 0, 0, 80.4, 2.4, 20, "lamp", .4); o.location = (0, -18, 189); o.rotation_euler = (.0, 0, 0); [star(q * 28, 189, 7, c2, -19.6) for q in (-1, 1)]; [block(-15 + i * 7.6, -19.6, 189, 5.2, .5, (11, 8, 11, 8, 11)[i], c) for i in range(5)]; block(0, 12, 199, 86.4, 60, 2, "bore", .6)


def cab_a(): cabinet("plum", "pink", (("#...#", ".###.", "#.#.#", "#####", ".#.#."), (".###.", "#####", "#.#.#", ".###.", "#...#")), -6)
def cab_b(): cabinet("navy", "sun", (("..#..", ".###.", "#####", "#.#.#", ".#.#."), ("##.##", "#####", ".###.", ".#.#.", "##.##")), 9)


def rail():
    """Other people's jackets."""
    tube(-106, 106, 190, 1.7, "steel", 0, 14, axis="y"); [(tube(4, 190, 0, 1.7, "steel", y, 14, axis="z"), tube(-26, 26, 4, 1.7, "steel", y, 12)) for y in (-104, 104)]
    q = random.Random(8); C = ("strap", "sack", "canvas", "red", "felt", "sun", "navy", "towel", "plum")
    for i in range(9):
        y = (i - 4) * 20; low_ = 100 - q.uniform(0, 14); w = 28 + q.uniform(0, 3); c = C[i]
        o = plate([(-w, low_), (w, low_), (w + 1, 150), (w - 1, 172), (15, 182), (7, 186), (-7, 186), (-15, 182), (-w + 1, 172), (-w - 1, 150)], 13.4, c, 3.4, y); o.modifiers["edge"].segments = 3; [block(k * (w + 3.4), y, 146 - 6, 9, 11, 60, c, 3.4, lean=k * .05) for k in (-1, 1)]; [plate([(k * 3, 187), (k * 12, 184), (k * 7, 166), (k * 2, 178)], 15, "bore" if i % 2 else c, .8, y) for k in (-1, 1)]; bent([(0, y, 184), (0, y, 189), (2.6, y, 192.4), (4.4, y, 190)], .5, "steel", 6)


def fridge():
    """Older than the shop."""
    soft = lambda o, k=4: o.modifiers["edge"].__setattr__("segments", k); soft(block(0, 0, 100, 90, 88, 194, "sun", 5.)); soft(block(0, -45, 62, 87, 5, 112, "sun", 2.)); soft(block(0, -45, 157, 87, 5, 72, "sun", 2.)); block(0, 0, 3, 82, 80, 7, "bore", .6)
    [bent([(-36, -48, z - h), (-36, -52.6, z - h + 2), (-36, -52.6, z + h - 2), (-36, -48, z + h)], 1.5, "steel", 10) for z, h in ((94, 15), (142, 11))]; block(20, -47.8, 184, 26, .6, 4, "steel", .4)
    for x, z, w, h, c in ((10, 158, 15, 19, "towel"), (26, 150, 12, 9, "aqua"), (-8, 172, 10, 10, "pink"), (18, 96, 18, 13, "towel"), (-6, 84, 11, 14, "sack")): block(x, -47.9, z, w, .4, h, c, .05); block(x, -48.4, z + h / 2 - 1.4, 2.4, .9, 2.4, "hot" if w > 12 else "navy", .5); [block(x - w * .08, -48.2, z + 1 - k * 3, w * (.6 - k * .12), .2, .9, "navy") for k in range(2)]
    star(-20, 60, 7, "plum", -47.9); star(28, 40, 5, "teal", -47.9); carton(-14, 6, 197, 40, 34, 20, .2)


def kitchen():
    block(0, 0, 45, 404, 82, 90, "bore", .5); block(0, -1, 92.6, 410, 88, 5, "stone", .8); block(0, 25.6, 226, 404, 44, 83, "bore", .5); block(0, 41, 140, 404, 2, 92, "towel", .3)
    for i in range(6): x = -168 + i * 67; block(x, -41.4, 46, 64, 2.2, 82, "teal", .9); block(x + (24 if i % 2 == 0 else -24), -43.4, 70, 2.4, 2.4, 16, "brass", .9); block(x, 2.8, 226, 64, 2.2, 80, "teal", .9); block(x + (24 if i % 2 == 0 else -24), .8, 196, 2.4, 2.4, 12, "brass", .9)
    [block(-200 + (i % 27) * 15 + (i // 27 % 2) * 7.4, 39.6, 101 + i // 27 * 8, 14.2, 1, 7.2, "pale" if (i * 7) % 5 == 0 else "towel", .3) for i in range(27 * 6) if -200 + (i % 27) * 15 + (i // 27 % 2) * 7.4 < 196]
    block(-70, -2, 95.4, 62, 44, .9, "steel", .3); block(-70, -2, 95.8, 54, 36, .6, "bore", 3.); bent([(-70, 26, 95), (-70, 26, 122), (-70, 18, 130), (-70, 6, 128), (-70, 4, 120)], 1.5, "steel", 12); [turn([(0, 2), (.5, 9 - k), (1.4, 9.4 - k), (1.4, 0)], ("towel", "aqua", "towel", "pink")[k], 95.6 + k * 1.5, 16, -26, 22, axis="z") for k in range(4)]
    m = 60; block(m, 12, 111, 54, 38, 31, "steel", 1.4); block(m - 7, -7.4, 111, 34, 1, 22, "bore", .8); block(m + 19, -7.4, 111, 11, 1, 25, "bore", .5); block(m + 19, -8.1, 120, 8, .5, 4, "cyan"); [block(m + 16 + k % 3 * 3, -8.1, 113 - k // 3 * 3.4, 2, .5, 2, "steel", .2) for k in range(9)]
    c = 120; block(c, 14, 98, 26, 30, 5, "bore", 1.); block(c, 24, 112, 26, 11, 30, "red", 1.6); block(c, 12, 125, 26, 32, 9, "red", 1.6); turn([(0, 7), (1, 8), (9, 8.4), (13, 6), (14, 6.4), (14, 5.6), (3, 0)], "glass", 100.6, 6, c, 20, axis="z"); bent([(c + 8, 6, 111), (c + 13, 6, 110), (c + 13, 6, 103), (c + 8, 6, 102)], .9, "bore", 6)
    for k, (x, y, q) in enumerate(((150, -14, "hot"), (162, -4, "navy"), (0, -20, "sun"))): turn([(0, 3.6), (.4, 4), (9.4, 4), (9.4, 3.5), (8, 3.4), (8, 0)], q, 95.2, y, x, 16, axis="z"); bent([(x + 4, y, 103.6), (x + 7.4, y, 102), (x + 7, y, 98.6), (x + 3.8, y, 97.6)], .7, q, 6)
    [block(-190 + k * 9, 20, 110 + k % 2 * 2, 7.4 - k % 3, 20, 30 - k % 2 * 4, ("hot", "sun", "aqua", "plum")[k], .4) for k in range(4)]; [bottle(-140 + k * 9, 24 + k % 2 * 5, 95.2, ("leaf", "brass", "note")[k]) for k in range(3)]; turn([(0, 8), (5, 15), (8, 17), (8, 16), (3, 6), (3, 0)], "wood", 95.2, 8, 20, 24, axis="z"); [turn([(-4.4, 0), (-3.4, 3), (0, 4.4), (3.4, 3), (4.4, 0)], q, 105, 8 + b, 20 + a, 12, axis="z") for a, b, q in ((-5, 0, "hot"), (5, 3, "leaf"), (1, -7, "sun"), (0, 6, "hot"))]


def stand():
    block(0, 0, 28.6, 268, 56, 55, "wood", .8); [block(x, -28.4, 28, 84, 1.6, 44, "wood" if x else "bore", .6) for x in (-88, 0, 88)]; block(-20, -29.6, 24, 30, 2, 8, "towel", 1.); block(-20, -30.8, 24, 26, .6, 1.2, "cyan"); block(22, -29.6, 26, 9, 2, 26, "bore", 1.); [block(x, -30, 44, 16, 1.6, 2, "brass", .6) for x in (-88, 88)]
    for q in (-1, 1): block(q * 121, -2, 76, 22, 24, 40, "wood", 1.); [turn([(0, r_ + .8), (-1.2, r_ + .8), (-1.2, r_), (.4, r_ * .8), (0, r_ * .25), (-.8, 0)], "bore", z, -14, q * 121, 20, axis="y") for r_, z in ((8, 68), (4, 86))]
    block(-60, -14, 57.6, 34, 24, 4, "bore", .6); [block(60 + k * 4.2, -10, 66, 3.4, 15, 19, ("hot", "teal", "sun", "plum", "towel")[k], .2) for k in range(5)]


def post():
    """One side of the lift; the arm reaches towards +x."""
    block(8, 0, 1.6, 74, 86, 3.2, "steel", .6); [turn([(3, 3), (5, 3), (5, 0)], "steel", 0, y, x, 6, axis="z") for x in (-22, 38) for y in (-36, 36)]
    slot = gone(block(17, 0, 170, 6, 14, 296, "bore")); block(0, 0, 153, 34, 44, 304, "red", 1.6, cuts=[slot]); block(12, 0, 152, 5, 12, 290, "bore"); block(0, 0, 306, 40, 50, 5, "steel", .8)
    [plate([(-15 + 0, z), (-15, z + 9), (15, z + 22), (15, z + 13)], .4, "sun", 0, q * 22.2) for z in (18, 44, 70, 96) for q in (-1, 1)]; block(18, 0, 141, 12, 50, 52, "sun", 1.6); block(54, 0, 140, 92, 19, 13, "steel", 1.2); turn([(6, 7), (10, 7), (11, 5.6), (11, 0)], "rubber", 140, 0, 92, 18, axis="z")
    block(-6, -25, 150, 18, 8, 26, "steel", 1.); [turn([(0, 2.6), (-1.6, 2.6), (-1.6, 0)], k, 157 - i * 9, -29, -6, 14, axis="y") for i, k in enumerate(("leaf", "hot"))]; bent([(-6, -25, 163), (-6, -25, 220), (-6, -23, 292)], 1.1, "bore", 6); bent([(2, -24, 137), (2, -26, 60), (2, -24, 4)], 1.1, "bore", 6)


def pegs():
    """Every one has its outline."""
    block(0, 0, 81, 606, 15, 166, "pale", .8); f = -8.
    def spanner(x, z, L, c="steel", w=2.4):
        hole = gone(block(x, f - 1, z + L / 2 + 2.4, w * 1.1, 6, 6.4, "bore")); block(x, f - .8, z, w, 1.5, L - 6, c, .5); turn([(0, w * 1.6), (-1.7, w * 1.6), (-1.7, 0)], c, z + L / 2 - 1, f, x, 16, axis="y", cuts=[hole]); turn([(0, w * 1.4), (-1.7, w * 1.4), (-1.7, w * .7), (-.2, w * .7), (-.2, 0)], c, z - L / 2 + 2, f, x, 16, axis="y")
    for i in range(9): spanner(-284 + i * 12, 112 - i * 1.6, 46 - i * 3.2, "steel", 2.9 - i * .13)
    for i in range(7): x = -160 + i * 9; tube(82, 98, 0, 1.7, ("hot", "sun", "cyan" if False else "teal", "leaf", "hot", "sun", "teal")[i], f - 2.2, 12, axis="z", x=x); tube(98, 122 + i % 3 * 6, 0, .55, "steel", f - 2.2, 8, axis="z", x=x)
    for x, c in ((-78, "wood"), (-52, "red")): block(x, f - 2, 96, 3.2, 3, 44, c, 1.2); block(x, f - 2.6, 120, 22, 5, 6.4, "steel", 1.2); plate([(x - 11, 123), (x - 19, 117), (x - 18, 115), (x - 11, 117)], 3.6, "steel", .5, f - 2.6)
    plate([(-30, 92), (34, 106), (34, 111), (-30, 116)], .9, "steel", .1, f - 1.4); block(-36, f - 2, 104, 17, 3.4, 27, "wood", 3., cuts=[gone(block(-36, f - 2, 104, 6, 9, 13, "bore"))])          # a saw
    for i in range(4): x = 58 + i * 17; [block(x + q * 2.2, f - 1.6, 92, 2.6, 2.6, 26, ("hot", "navy", "sun", "hot")[i], 1., lean=q * -.10) for q in (-1, 1)]; [plate([(x + q * .3, 104), (x + q * 3.4, 105), (x + q * 2.6, 116), (x + q * .3, 121)], 2., "steel", .4, f - 1.4) for q in (-1, 1)]
    [turn([(0, 9 + k), (-1.2, 9 + k), (-1.2, 7 + k), (0, 7 + k)], "bore", 118, f - k, 140, 24, axis="y") for k in range(3)]; turn([(0, 13), (-3, 13), (-3, 11.6), (0, 11.6)], "hot", 112, f, 172, 24, axis="y")          # hoses and a lead
    block(214, f - 1.4, 108, 44, 1.6, 30, "towel", .2); block(214, f - 2.3, 118, 38, .4, 5, "hot"); [block(214 - 3 * k, f - 2.3, 110 - k * 5, 30 - 6 * k, .4, 1.8, "navy") for k in range(3)]; [spanner(252 + i * 10, 108, 34 - i * 3, "steel", 2.) for i in range(4)]
    block(-150, f - 5, 50, 180, 11, 2, "steel", .4); [can(-226 + k * 15, f - 5, 51, ("hot", "sun", "teal", "leaf", "navy", "pink", "hot", "sun", "teal", "plum", "leaf")[k], 4.4, 11 + k % 3 * 2) for k in range(11)]; block(120, f - 5, 50, 220, 11, 2, "steel", .4); [block(24 + k * 24, f - 5, 57.4, 20, 9.4, 12.6, ("red", "navy", "sun", "teal")[k % 4], .8) for k in range(9)]; [block(24 + k * 24, f - 10, 59, 9, .5, 4, "towel", .2) for k in range(9)]


def letters(line, x, z, high, c, y, deep=2.):
    """Cut out of plate and bolted on."""
    q = bpy.data.curves.new("w", "FONT"); q.body = line; q.size = high; q.extrude = deep / 2; q.align_x = "CENTER"; q.align_y = "CENTER"; q.resolution_u = 3; q.font = bpy.data.fonts.load(__file__.rsplit("/", 2)[0] + "/westbrook/fonts/Bungee-Regular.ttf")
    o = bpy.data.objects.new("w", q); bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(bpy.data.meshes.new_from_object(o)); bpy.data.objects.remove(o); bmesh.ops.rotate(bm, matrix=__import__("mathutils").Matrix.Rotation(pi / 2, 3, "X"), verts=bm.verts); bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts); return solid(bm, c, 0)


def bankfront():
    """What money thinks it looks like: a temple, stuck on the front of a brick building."""
    W = 1060; block(0, -34, 4, W + 40, 128, 8, "stone", 1.); block(0, -4, 190, W, 10, 376, "marble", 1.)
    for x in (-470, -300, -118, 118, 300, 470):                                # columns, fluted, with a brass collar
        block(x, -46, 18, 66, 66, 20, "marble", 2.); turn([(28, 27), (33, 29), (38, 27), (42, 24.5)], "marble", 0, -46, x, 28, axis="z"); turn([(42, 24), (180, 23), (306, 20.5)], "marble", 0, -46, x, 28, axis="z")
        [turn([(48, 0), (48, 2.4), (300, 2.0), (300, 0)], "marble", 0, -46 - math.cos(k) * 22.4, x + math.sin(k) * 22.4, 8, axis="z") for k in (-1.25, -.75, -.25, .25, .75, 1.25)]
        turn([(304, 22), (308, 24), (312, 22)], "brass", 0, -46, x, 28, axis="z"); turn([(310, 21), (324, 31), (330, 31)], "marble", 0, -46, x, 28, axis="z"); block(x, -46, 335, 68, 68, 12, "marble", 1.5)
    block(0, -44, 362, W + 24, 84, 44, "marble", 2.); block(0, -47, 388, W + 44, 96, 10, "marble", 2.); block(0, -87.4, 343, W + 24, 2, 5, "brass", .6)
    plate([(-W / 2 - 20, 393), (W / 2 + 20, 393), (0, 470)], 70, "marble", 2., -38); plate([(-W / 2 + 70, 403), (W / 2 - 70, 403), (0, 456)], 4, "stone", .5, -73); [plate([(q * (W / 2 + 34), 393), (q * (W / 2 + 34), 402), (0, 484), (0, 472)][::q], 96, "marble", 1.5, -46) for q in (-1, 1)]
    turn([(0, 26), (-4, 28), (-7, 26), (-7, 0)], "brass", 428, -75, 0, 36, axis="y"); letters("M", 0, 428, 36, "marble", -83.4)
    block(0, -87, 366, 860, 4, 34, "navy", .6); letters("MERIDIAN TRUST", 0, 366, 62, "sun", -90.5, 3.)
    # the doors, and windows either side with the lights on behind them
    block(0, -11, 150, 176, 12, 284, "brass", 1.5); block(0, -15, 126, 152, 10, 236, "wood", 1.)
    for q in (-1, 1): block(q * 38, -20.6, 140, 56, 3, 176, "pane", .6); [block(q * 38, -22.4, z, 58, 3, 5, "brass", .5) for z in (54, 112, 170, 226)]; block(q * 38, -20, 30, 62, 4, 34, "wood", 1.); bent([(q * 8, -21, 96), (q * 8, -28, 100), (q * 8, -28, 142), (q * 8, -21, 146)], 1.6, "brass", 10)
    block(0, -20.6, 268, 150, 3, 34, "pane", .5); [block(x, -22.6, 268, 3, 3, 36, "brass", .3) for x in (-38, 0, 38)]
    for x in (-385, -209, 209, 385):
        w = 104 if abs(x) > 300 else 112; block(x, -10, 196, w + 14, 10, 226, "brass", 1.5); block(x, -14.6, 196, w, 2, 212, "pane", .5); [block(x + k * w / 4, -16.4, 196, 2.6, 2.4, 212, "brass", .3) for k in (-1, 0, 1)]; [block(x, -16.4, z, w, 2.4, 2.6, "brass", .3) for z in (130, 196, 262)]; block(x, -18, 78, w + 26, 26, 9, "marble", 1.5); block(x, -10, 44, w + 6, 8, 52, "stone", 1.)
    for q in (-1, 1): block(q * 158 - q * 0, -30, 214, 9, 26, 5, "brass", .6); turn([(-17, 5), (-14, 11), (14, 13), (17, 8)], "lamp", 224, -46, q * 158, 18, axis="z"); turn([(16, 14), (22, 6), (26, 0)], "brass", 224, -46, q * 158, 18, axis="z")


def paint(name):
    """Colour x dirt in the corners, bright metal on the edges, and grain."""
    (r, g, b), rough, metal, glow, kind = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **v: (lambda q: ([setattr(q, a, c) for a, c in v.items()], q)[1])(t.nodes.new("ShaderNode" + k)); L = t.links.new
    def math_(op, a, b=0., clamp=False):
        q = N("Math", operation=op, use_clamp=clamp); [L(v, q.inputs[i]) if hasattr(v, "is_output") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return q.outputs[0]
    def mix(f, a, b): q = N("Mix", data_type="RGBA"); [L(v, q.inputs[i]) if hasattr(v, "is_output") else setattr(q.inputs[i], "default_value", v if i == 0 else (*v, 1)) for i, v in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    co = N("TexCoord").outputs["Object"]
    def noise(scale, detail=3., stretch=(1, 1, 1), warp=0.): s = N("Mapping"); s.inputs["Scale"].default_value = stretch; L(co, s.inputs[0]); q = N("TexNoise"); q.inputs["Scale"].default_value = scale; q.inputs["Detail"].default_value = detail; q.inputs["Distortion"].default_value = warp; L(s.outputs[0], q.inputs["Vector"]); return q.outputs["Fac"]
    ao = N("AmbientOcclusion", samples=12); ao.inputs["Distance"].default_value = 16. if SET in ("street", "den", "bank") else 1.4; dirt = math_("POWER", ao.outputs["AO"], 1.5); bev = N("Bevel", samples=8); bev.inputs["Radius"].default_value = 1.1 if SET in ("street", "den", "bank") else .16; geo = N("NewGeometry"); dot = N("VectorMath", operation="DOT_PRODUCT"); L(bev.outputs[0], dot.inputs[0]); L(geo.outputs["True Normal"], dot.inputs[1])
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
    for f in dict(guns=(pistol, magnum, shotgun, smg, scope, popper, zapper, duffel), props=(lid, cart, towels, trunk, trunk_lid, eyes, coin), street=(vender, bags, boxes, crates, newsbox, couch, table, planter, board, barrier), bank=(bankfront,), den=(bench, chest, tires, engine, settee, sofa, low, desk, seat, cab_a, cab_b, rail, fridge, kitchen, stand, post, pegs))[SET]:
        random.seed(3); parts.clear(); f(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); made = []
        for o, _ in parts: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("q", me); sc.collection.objects.link(q); q.matrix_world = o.matrix_world.copy(); made.append(q)
        for o in list(sc.collection.objects):
            if o not in made and o not in done: bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in made]; bpy.context.view_layer.objects.active = made[0]; bpy.ops.object.join(); g = bpy.context.view_layer.objects.active; g.name = g.data.name = f.__name__; me = g.data
        me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(38); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); m = g.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 90; g.location = (0, (80 if SET == "guns" else 400) * len(done), 0); done.append(g)
        slot = [NAMES.index(m.name) for m in me.materials]; idx = np.empty(len(me.polygons), int); me.polygons.foreach_get("material_index", idx); look = np.array([(*MATS[NAMES[slot[i]]][1:4], 1.) for i in range(len(slot))]); tot = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", tot); a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); a.data.foreach_set("color_srgb", np.repeat(look[idx], tot, 0).astype("f4").ravel())
        me.calc_loop_triangles(); print(f.__name__, len(me.loop_triangles), flush=True)
    bpy.ops.object.select_all(action="DESELECT"); [g.select_set(True) for g in done]; bpy.context.view_layer.objects.active = done[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0., area_weight=.5); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012, rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; bpy.ops.object.bake(type="EMIT"); im = bpy.data.images["guns"]; im.filepath_raw = OUT + f"/{SET}.png"; im.file_format = "PNG"; im.save()
    white = bpy.data.materials.new("gun")
    for g in done: g.location = (0, 0, 0); g.scale = (.01,) * 3; g.data.materials.clear(); g.data.materials.append(white)
    bpy.ops.object.transform_apply(location=True, scale=True); bpy.ops.export_scene.gltf(filepath=OUT + f"/{SET}.glb", export_format="GLB", use_selection=True, export_apply=True, export_colors=True, export_animations=False, export_materials="EXPORT")


main()
