"""Eight little shops, seen through their windows: blender -b -P rooms.py -- out_folder [which]. rooms.png is all of them (textures.py rooms joins them)."""
import sys, math, random
import bpy

OUT = sys.argv[sys.argv.index("--") + 1]; ONLY = [int(v) for v in sys.argv[sys.argv.index("--") + 2:]]
W, D, H = 6.4, 5.0, 3.2                      # the window is W x H and the back wall is D behind it
R = random.Random(4)
mats = {}


def mat(c, rough=.6, emit=0., metal=0., clear=0.):
    k = (tuple(c), rough, emit, metal, clear)
    if k not in mats:
        m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in c], 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if emit: b.inputs["Emission Color"].default_value = (*[v ** 2.2 for v in c], 1); b.inputs["Emission Strength"].default_value = emit
        if clear: b.inputs["Alpha"].default_value = 1 - clear
        mats[k] = m
    return mats[k]


def put(o, m, bevel=0.):
    o.data.materials.append(m)
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width = bevel; q.segments = 2
    return o


def box(x, y, z, a, b, h, c, bevel=.012, turn=0., **k):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2), rotation=(0, 0, turn)); o = bpy.context.object; o.scale = (a, b, h); bpy.ops.object.transform_apply(location=False, rotation=False); return put(o, mat(c, **k), min(bevel, a / 3, b / 3, h / 3))


def cyl(x, y, z, r, h, c, r2=None, tilt=(0, 0, 0), n=24, **k):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z + h / 2), rotation=tilt); o = bpy.context.object; bpy.ops.object.shade_smooth(use_auto_smooth=True); return put(o, mat(c, **k))


def ball(x, y, z, r, c, sq=1., **k):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = (1, 1, sq); bpy.ops.object.shade_smooth(); return put(o, mat(c, **k))


def ring(x, y, z, r, q, c, tilt=(0, 0, 0), **k):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=q, major_segments=24, minor_segments=10, location=(x, y, z), rotation=tilt); bpy.ops.object.shade_smooth(); return put(bpy.context.object, mat(c, **k))


def lamp(x, y, z, col, power, size=.5):
    bpy.ops.object.light_add(type="AREA", location=(x, y, z)); o = bpy.context.object.data; o.color = col; o.energy = power; o.size = size


def person(x, y, z, top, skin, hair, turn=0.):
    """Somebody who works here."""
    cyl(x, y, z, .17, .62, top, .13); ball(x, y, z + .60, .17, top, .5); cyl(x, y, z + .62, .05, .12, skin); ball(x, y, z + .86, .125, skin, 1.12); ball(x, y + .03, z + .91, .135, hair, 1.0)
    [cyl(x + s * .09, y, 0, .07, z + .04, (.16, .16, .22), .09) for s in (-1, 1)]
    for s in (-1, 1): cyl(x + s * .19, y - .04, z + .12, .05, .46, top, .055, (0.2, s * .16, 0))


def shell(wall, floor, tiles=None, ceil=(.92, .88, .82), dado=None):
    box(0, D + .05, 0, W + 2.4, .1, H, wall, 0); [box(s * (W / 2 + .55), D / 2, 0, .1, D, H, wall, 0) for s in (-1, 1)]; box(0, D / 2, H, W + 2.4, D, .1, ceil, 0); box(0, D / 2, -.1, W + 2.4, D, .1, floor, 0, rough=.25)
    if tiles:
        for i in range(-7, 8):
            for j in range(9):
                if (i + j) % 2: box(i * .58, .3 + j * .58, 0, .58, .58, .004, tiles, 0, rough=.22)
    if dado: box(0, D, 0, W + 2.4, .06, 1.1, dado); box(0, D - .02, 1.1, W + 2.4, .1, .06, (.95, .9, .8)); [box(s * (W / 2 + .5), D / 2, 0, .04, D, 1.1, dado) for s in (-1, 1)]


def goods(x0, x1, y, z, kind="box", pal=None, d=.24):
    x = x0
    while x < x1 - .06:
        w = R.uniform(.07, .17); h = R.uniform(.12, .30); c = R.choice(pal)
        if kind == "spine": w = R.uniform(.03, .06); h = R.uniform(.22, .30); box(x + w / 2, y, z, w * .92, d, h, c, .004)
        elif kind == "bottle" or R.random() < .4: cyl(x + w / 2, y, z, w * .40, h * .7, c, rough=.15); cyl(x + w / 2, y, z + h * .7, w * .16, h * .3, c, rough=.15)
        else: box(x + w / 2, y, z, w * .88, d, h, c, .008)
        x += w + .008


def shelves(x0, x1, y, zs, wood, **k):
    for z in zs: box((x0 + x1) / 2, y, z - .035, x1 - x0, .32, .035, wood); goods(x0 + .04, x1 - .04, y, z, **k)
    for x in (x0, x1): box(x, y, 0, .05, .34, zs[-1] + .5, wood)


BRIGHT = [(.85, .28, .22), (.95, .72, .25), (.25, .55, .45), (.30, .42, .70), (.92, .88, .78), (.70, .35, .50), (.45, .62, .30), (.95, .55, .30)]


def deli():
    shell((.93, .84, .62), (.55, .30, .22), (.90, .85, .74), dado=(.30, .48, .38)); shelves(-3.3, -.5, D - .25, (.5, .95, 1.4, 1.85, 2.3), (.50, .32, .20), pal=BRIGHT)
    for x in (.35, 1.5, 2.65): box(x, D - .4, 0, 1.1, .7, 2.3, (.25, .28, .30)); box(x, D - .77, .3, .92, .02, 1.8, (.72, .88, .95), 0, emit=1.4); [goods(x - .42, x + .42, D - .82, .34 + i * .44, "bottle", BRIGHT, .05) for i in range(4)]
    box(-1.3, 2.3, 0, 3.4, .8, .95, (.80, .30, .22)); box(-1.3, 2.3, .95, 3.6, .95, .05, (.93, .90, .84), rough=.2); box(-2.1, 2.3, 1.0, 1.7, .7, .45, (.85, .93, .95), rough=.05, clear=.86); [ball(-2.7 + i * .22, 2.3, 1.12, .08, R.choice([(.75, .35, .25), (.92, .75, .45), (.85, .6, .4)]), .7) for i in range(6)]; box(-.3, 2.3, 1.0, .4, .35, .35, (.22, .22, .25)); person(-1.0, 3.0, .75, (.92, .92, .90), (.62, .42, .30), (.15, .1, .08))
    for i in range(7): cyl(-3.0 + i * .28, 3.2, 2.45, .05, .42, (.62, .25, .18))
    box(2.2, 1.6, 0, 1.5, .6, .5, (.55, .38, .24)); [ball(1.6 + (i % 7) * .19, 1.45 + (i // 7) * .18, .56, .085, [(.92, .45, .15), (.55, .75, .2), (.85, .2, .18)][i // 7], rough=.35) for i in range(21)]
    box(1.4, D - .08, 2.45, 3.2, .04, .5, (.16, .22, .20)); [box(.2 + i * .8, D - .11, 2.5 + (i % 2) * .16, .55, .01, .05, (.95, .92, .85), 0, emit=.6) for i in range(4)]
    [(cyl(x, 2.2, 2.62, .24, .18, (.20, .42, .36), .06), lamp(x, 2.2, 2.58, (1, .82, .58), 42, .3)) for x in (-2, 0, 2)]; lamp(0, 3.6, 3.1, (1, .88, .7), 60, 2.4)


def laundry():
    shell((.72, .86, .90), (.88, .90, .92), (.55, .70, .82), dado=(.28, .45, .62))
    for row, y, n, z0 in ((0, D - .45, 7, 0), (1, D - .4, 7, 1.12)):
        for i in range(n): x = -2.7 + i * .9; box(x, y, z0, .84, .8, 1.06, (.93, .94, .95), .03, rough=.25); ring(x, y - .41, z0 + .48, .25, .035, (.75, .78, .82), (math.pi / 2, 0, 0), metal=1., rough=.2); cyl(x, y - .42, z0 + .23, .23, .02, (.18, .28, .38), tilt=(math.pi / 2, 0, 0), rough=.05).location.z = z0 + .48; ball(x + R.uniform(-.05, .05), y - .36, z0 + .40, .16, R.choice(BRIGHT), .7); box(x, y - .41, z0 + .86, .6, .02, .10, (.25, .40, .62)); box(x + .28, y - .43, z0 + .88, .05, .02, .05, (.5, 1, .6), 0, emit=3)
    box(0, 2.1, 0, 3.6, .9, .85, (.95, .80, .42)); box(0, 2.1, .85, 3.8, 1.0, .05, (.96, .95, .92), rough=.2)
    for i in range(5): x = -1.4 + i * .5; [box(x, 2.1, .9 + j * .07, .36, .3, .06, R.choice(BRIGHT + [(1, 1, 1)]), .02) for j in range(R.randint(1, 5))]
    cyl(2.7, 1.4, 0, .32, .55, (.95, .55, .35), .40); [ball(2.7 + R.uniform(-.15, .15), 1.4 + R.uniform(-.15, .15), .58, .17, R.choice(BRIGHT), .6) for _ in range(5)]; [(cyl(x, 1.1, 0, .03, .42, (.6, .6, .65)), box(x, 1.1, .42, .5, .5, .06, (.92, .40, .30), .03), box(x, 1.32, .5, .5, .05, .45, (.92, .40, .30), .03)) for x in (-2.7, -2.1)]
    person(1.2, 2.9, .72, (.95, .55, .50), (.45, .30, .22), (.1, .08, .08)); [(box(x, 2.6, H - .07, .25, 3.4, .05, (1, 1, 1), 0, emit=5), lamp(x, 2.6, H - .1, (.85, .94, 1), 70, 1.6)) for x in (-1.7, 1.7)]


def arcade():
    shell((.22, .14, .34), (.10, .08, .16), (.20, .12, .32), ceil=(.08, .06, .12)); glow = [(1, .35, .65), (.3, .85, 1), (1, .75, .3), (.55, 1, .55), (.75, .45, 1)]
    def cab(x, y, turn, c, g):
        o = [box(0, 0, 0, .72, .8, 1.75, c, .03), box(0, -.38, 1.0, .60, .05, .48, g, .01, emit=2.2), box(0, -.42, 1.52, .66, .1, .22, g, .01, emit=3.2), box(0, -.55, .84, .70, .34, .08, (.12, .12, .16), .02), cyl(-.15, -.58, .92, .02, .10, (.8, .8, .8)), ball(-.15, -.58, 1.04, .035, (.9, .2, .2)), *[cyl(.05 + i * .09, -.58, .92, .03, .015, R.choice(glow), emit=1.5) for i in range(3)], box(0, -.41, .2, .4, .02, .4, (.05, .05, .08))]
        for q in o: px, py = q.location.x, q.location.y; q.location.x, q.location.y = x + px * math.cos(turn) - py * math.sin(turn), y + px * math.sin(turn) + py * math.cos(turn); q.rotation_euler.z += turn
        lamp(x + .6 * math.sin(turn), y - .7 * math.cos(turn), 1.4, g, 9, .4)
    for i in range(6): cab(-2.75 + i * 1.1, D - .5, 0, [(.18, .25, .55), (.60, .16, .25), (.15, .15, .2), (.15, .42, .42), (.5, .3, .1), (.35, .15, .5)][i], glow[i % 5])
    for i in range(3): cab(-3.2, 1.2 + i * 1.05, math.pi / 2, (.2, .2, .28), glow[(i + 2) % 5]); cab(3.2, 1.2 + i * 1.05, -math.pi / 2, (.45, .15, .25), glow[(i + 4) % 5])
    box(0, 2.0, 0, 1.2, 1.0, 1.0, (.9, .3, .35), .04); box(0, 2.0, 1.0, 1.12, .92, .95, (.8, .9, 1), .02, rough=.05, clear=.86); [ball(R.uniform(-.4, .4), R.uniform(1.65, 2.3), 1.1 + R.uniform(0, .2), .12, R.choice(BRIGHT)) for _ in range(12)]; box(0, 2.0, 1.95, 1.2, 1.0, .2, (1, .8, .3), .03, emit=1.5); person(1.5, 2.6, .72, (.2, .5, .6), (.75, .55, .42), (.35, .2, .1))
    for i in range(4): ring(-1.8 + i * 1.2, D - .06, 2.45, .28, .025, glow[i], (math.pi / 2, 0, 0), emit=7)
    lamp(0, 2.5, 3.1, (.65, .35, 1), 60, 2.4); lamp(0, .8, 3.0, (1, .4, .7), 30, 1.5)


def books():
    shell((.52, .22, .26), (.42, .28, .20), None, dado=(.30, .18, .14)); [shelves(x, x + 1.5, D - .22, (.35, .75, 1.15, 1.55, 1.95, 2.35), (.42, .26, .16), kind="spine", pal=BRIGHT + [(.2, .16, .2), (.35, .25, .2)]) for x in (-3.3, -1.7, .2, 1.8)]
    for x, y in ((-1.9, 2.5), (0.2, 2.5), (2.2, 2.4)): box(x, y, 0, 1.5, .9, .75, (.55, .36, .22), .02); [box(x - .62 + i * .05, y, .72, .035, .72, .30 + R.uniform(-.02, .03), R.choice(BRIGHT), .003) for i in range(25)]
    for i, x in enumerate((-2.6, -1.8, 1.9, 2.7)): box(x, 1.05, .9, .5, .03, .5, R.choice(BRIGHT), .01); cyl(x, 1.02, 1.0, .16, .02, (.08, .08, .1), tilt=(math.pi / 2, 0, 0)).location.z = 1.15
    box(-2.2, 1.1, 0, 1.6, .5, .9, (.34, .20, .14)); box(2.3, 1.1, 0, 1.6, .5, .9, (.34, .20, .14)); cyl(-.75, D - .7, 0, .02, 1.5, (.8, .6, .3)); cyl(-.75, D - .7, 1.45, .2, .26, (1, .82, .5), .1, emit=2.5); person(-.75, 3.5, .72, (.35, .45, .55), (.85, .68, .55), (.75, .72, .7))
    [(ball(x, 2.6, 2.55, .15, (1, .85, .6), emit=6), lamp(x, 2.6, 2.4, (1, .78, .5), 38, .3)) for x in (-2.2, 0, 2.2)]; lamp(0, 1.0, 3.1, (1, .85, .65), 40, 2)


def donuts():
    shell((.98, .78, .80), (.96, .92, .88), (.95, .52, .60), dado=(.95, .52, .60)); ice = [(.98, .50, .66), (.42, .22, .14), (.98, .94, .86), (.55, .80, .78), (.98, .80, .35)]
    for z in (1.25, 1.7, 2.15):
        box(-.6, D - .28, z - .04, 5.0, .5, .04, (.95, .92, .88))
        for i in range(15): x = -2.9 + i * .33; ring(x, D - .3, z + .13, .10, .055, (.85, .58, .32), (1.25, 0, 0)); ring(x, D - .33, z + .137, .10, .048, ice[(i // 3 + int(z * 4)) % 5], (1.25, 0, 0), rough=.25)
    box(-.6, 2.7, 0, 5.2, .8, 1.0, (.98, .97, .94), .03); [box(-2.95 + i * .47, 2.29, .1, .4, .02, .8, [(.95, .45, .58), (.55, .80, .78)][i % 2]) for i in range(11)]; box(-.6, 2.7, 1.0, 5.4, .95, .05, (.95, .45, .58), rough=.2); box(-1.6, 2.7, 1.05, 2.6, .7, .42, (.86, .94, .96), .02, rough=.05, clear=.86)
    for i in range(14): x = -2.75 + (i % 7) * .38; ring(x, 2.55 + (i // 7) * .3, 1.12, .10, .055, (.85, .58, .32)); ring(x, 2.55 + (i // 7) * .3, 1.135, .10, .05, ice[i % 5], rough=.25)
    ring(2.75, D - .1, 1.9, .42, .19, (.85, .58, .32), (math.pi / 2, 0, 0)); ring(2.75, D - .16, 1.9, .42, .17, (.98, .50, .66), (math.pi / 2, 0, 0), rough=.25); person(.9, 3.4, .74, (.98, .97, .94), (.55, .38, .28), (.12, .1, .1)); box(.9, 3.38, 1.70, .2, .2, .08, (.95, .45, .58)); box(1.2, 2.7, 1.05, .4, .35, .3, (.55, .80, .78))
    for x in (-2, 0, 2): cyl(x, 1.4, 0, .04, .62, (.8, .8, .84), metal=1., rough=.2); cyl(x, 1.4, .62, .22, .09, (.95, .45, .58)); cyl(x, 2.0, 2.45, .22, .2, (.55, .80, .78), .08); lamp(x, 2.0, 2.42, (1, .88, .72), 45, .3)
    lamp(0, 3.4, 3.1, (1, .92, .86), 80, 2.4)


def clothes():
    shell((.90, .86, .80), (.62, .44, .30), None, dado=None); pal = [(.80, .30, .28), (.22, .34, .48), (.92, .78, .45), (.35, .50, .42), (.94, .92, .88), (.55, .35, .50), (.20, .18, .22), (.85, .58, .45)]
    for x, y, L in ((-1.9, D - .5, 2.2), (1.4, D - .5, 2.8), (-2.2, 2.4, 1.6), (2.1, 2.5, 1.7)):
        cyl(x - L / 2, y, 0, .02, 1.65, (.75, .60, .35), metal=1., rough=.25); cyl(x + L / 2, y, 0, .02, 1.65, (.75, .60, .35), metal=1., rough=.25); box(x, y, 1.63, L, .03, .03, (.75, .60, .35), metal=1., rough=.25)
        for i in range(int(L / .11)): c = R.choice(pal); h = R.uniform(.7, 1.0); q = x - L / 2 + .08 + i * .11; box(q, y, 1.58 - h, .07, .42, h, c, .03, R.uniform(-.1, .1)); box(q, y, 1.52, .05, .30, .06, c, .02)
    for x, c, c2 in ((-.55, (.86, .40, .30), (.22, .26, .36)), (.55, (.95, .82, .50), (.35, .28, .24))): cyl(x, 1.3, 0, .24, .05, (.2, .2, .22)); [cyl(x + s * .08, 1.3, .05, .06, .8, c2, .09) for s in (-1, 1)]; cyl(x, 1.3, .82, .13, .55, c, .19); ball(x, 1.3, 1.36, .19, c, .4); cyl(x, 1.3, 1.4, .045, .12, (.92, .86, .78)); ball(x, 1.3, 1.64, .11, (.92, .86, .78), 1.25); [cyl(x + s * .21, 1.28, .84, .045, .55, c, .055, (0, s * .10, 0)) for s in (-1, 1)]
    box(-3.0, D - .1, .3, .9, .04, 2.0, (.75, .60, .35)); box(-3.0, D - .13, .38, .76, .02, 1.84, (.75, .85, .9), 0, rough=.02, metal=1.); box(0, D - .25, 2.05, 3.0, .35, .05, (.55, .36, .22)); [box(-1.2 + i * .35, D - .25, 2.1, .28, .2, .13 + .05 * (i % 3), pal[i % 8], .03) for i in range(8)]
    person(.1, 3.6, .74, (.22, .24, .30), (.82, .62, .48), (.3, .16, .1)); box(.1, 3.2, 0, 1.4, .5, .95, (.55, .36, .22)); [(cyl(x, 2.2, 2.75, .06, .25, (.15, .15, .17)), lamp(x, 2.2, 2.7, (1, .88, .72), 46, .3)) for x in (-2.2, -.7, .7, 2.2)]; lamp(0, 3.8, 3.1, (1, .9, .8), 50, 2.4)


def ink():
    shell((.16, .18, .22), (.92, .92, .92), (.10, .10, .12), ceil=(.12, .12, .14))
    for i in range(21): x = -2.9 + (i % 7) * .72; z = 1.15 + (i // 7) * .58; w = R.uniform(.38, .52); box(x, D - .03, z, w, .04, .46, (.75, .60, .32), .01); box(x, D - .06, z + .04, w - .08, .02, .38, (.95, .92, .84), 0); c = R.choice([(.80, .18, .16), (.12, .14, .2), (.15, .42, .40)]); [lambda: ball(x, D - .08, z + .22, .09, c, 1.2), lambda: ring(x, D - .08, z + .22, .09, .025, c, (math.pi / 2, 0, 0)), lambda: box(x, D - .08, z + .12, .16, .01, .2, c, 0, .0)][i % 3]()
    for x in (-1.4, 1.5): cyl(x, 2.6, 0, .30, .08, (.7, .7, .74), metal=1., rough=.2); cyl(x, 2.6, 0, .06, .5, (.7, .7, .74), metal=1., rough=.2); box(x, 2.6, .5, .62, .75, .14, (.70, .10, .12), .05, rough=.25); o = box(x, 3.05, .55, .58, .14, .85, (.70, .10, .12), .05, rough=.25); o.rotation_euler.x = -.35; box(x, 1.95, .28, .5, .5, .1, (.70, .10, .12), .04, rough=.25); [box(x + s * .38, 2.55, .72, .1, .5, .06, (.08, .08, .1), .02) for s in (-1, 1)]
    box(3.0, 3.0, 0, .6, 1.8, .9, (.35, .08, .10), .03); [cyl(2.95, 2.4 + i * .16, .9, .04, .13, BRIGHT[i % 8]) for i in range(8)]; person(-.1, 3.2, .74, (.10, .10, .12), (.85, .66, .52), (.65, .15, .3)); o = [ring(0, D - .1, 2.75, .20, .022, (1, .15, .15), (math.pi / 2, 0, 0), emit=9), box(-1.0, D - .1, 2.73, 1.2, .03, .04, (1, .15, .15), 0, emit=9), box(1.0, D - .1, 2.73, 1.2, .03, .04, (1, .15, .15), 0, emit=9)]
    lamp(0, D - .6, 2.7, (1, .15, .12), 26, 1.0); [(cyl(x, 2.4, 2.55, .26, .2, (.08, .08, .1), .08), lamp(x, 2.4, 2.52, (1, .92, .82), 60, .3)) for x in (-1.4, 1.5)]; lamp(0, 1.0, 3.1, (.8, .85, 1), 30, 2)


def bar():
    shell((.18, .34, .34), (.36, .22, .16), None, ceil=(.2, .14, .12), dado=(.42, .24, .16)); [(box(-.2, D - .24, z - .04, 4.6, .3, .04, (.45, .27, .17)), goods(-2.45, 2.0, D - .24, z, "bottle", [(.85, .52, .20), (.30, .55, .35), (.75, .22, .20), (.92, .85, .60), (.35, .48, .65)])) for z in (1.3, 1.75, 2.2)]; box(-.2, D - .06, 1.2, 4.6, .02, 1.5, (1, .72, .38), 0, emit=.55)
    box(-.2, 3.0, 0, 5.0, .7, 1.05, (.48, .27, .17), .02); [box(-2.5 + i * .46, 2.64, .12, .38, .02, .8, (.58, .34, .21), .01) for i in range(11)]; box(-.2, 3.0, 1.05, 5.2, .85, .06, (.70, .44, .28), rough=.15)
    for i in range(6): x = -2.3 + i * .85; cyl(x, 2.2, 0, .18, .03, (.7, .6, .4), metal=1., rough=.25); cyl(x, 2.2, 0, .03, .68, (.7, .6, .4), metal=1., rough=.25); cyl(x, 2.2, .68, .19, .09, (.72, .20, .16)); (cyl(x, 2.9, 1.11, .13, .09, (.95, .92, .85), .16), cyl(x, 2.9, 1.19, .13, .01, (.90, .65, .30))) if i % 2 else cyl(x, 2.85, 1.11, .035, .13, (.95, .70, .30), rough=.1)
    for i in range(7): x = -2.8 + i * .93; ball(x, 2.5, 2.45, .20, (1, .42, .22) if i % 2 else (1, .78, .45), .9, emit=2.4); lamp(x, 2.5, 2.2, (1, .62, .36), 13, .2)
    person(.6, 3.7, .76, (.12, .13, .16), (.66, .46, .34), (.12, .1, .1)); person(-1.45, 2.15, .72, (.75, .55, .30), (.88, .7, .56), (.4, .22, .12)); box(2.9, 2.0, 0, .8, 1.6, .5, (.55, .14, .14), .05); box(2.9, 2.75, .5, .8, .18, .7, (.55, .14, .14), .05); lamp(0, 1.0, 3.1, (1, .75, .5), 36, 2)


ROOMS = [deli, laundry, arcade, books, donuts, clothes, ink, bar]
if __name__ == "__main__":
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 110; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.cycles.use_denoising = False; sc.cycles.sample_clamp_indirect = 2.0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.use_fast_gi = True; sc.render.resolution_x, sc.render.resolution_y = 1024, 512; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = .75; sc.render.threads_mode = "FIXED"; sc.render.threads = 3
    for i, f in enumerate(ROOMS):
        if ONLY and i not in ONLY: continue
        bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(); mats.clear(); R.seed(i * 7 + 3); f()
        bpy.ops.object.camera_add(location=(0, -8.5, 1.6), rotation=(math.pi / 2, 0, 0)); c = bpy.context.object; c.data.sensor_width = 32; c.data.lens = 32 * 8.5 / W; sc.camera = c; c.data.shift_y = 0
        sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.25, .22, .30, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .35
        sc.render.filepath = f"{OUT}/room{i}.png"; bpy.ops.render.render(write_still=True); print("ROOM", i, flush=True)
