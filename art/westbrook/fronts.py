"""Where the shutters and the shop windows are, for what the game hangs and stands there. fronts.py out.json  (Godot metres: x, z of the left end, which way it runs, how long, and a shop's kind)"""
import json, os, sys, tempfile
import kit
got = dict(shutter=[], shop=[])


def heard(name, plain):
    def f(self, o, hu, width, h, *a, **k): got[name].append([round(float(o[0]), 2), round(-float(o[1]), 2), round(float(hu[0]), 2), round(-float(hu[1]), 2), round(float(width), 2)] + ([a[0]] if name == "shop" else [])); return plain(self, o, hu, width, h, *a, **k)
    return f


for n in got: setattr(kit.Kit, n, heard(n, getattr(kit.Kit, n)))
out = os.path.abspath(sys.argv[1]); t = tempfile.mkdtemp(); sys.argv = ["town.py", t + "/raw.npz", t + "/map.json"]
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town.py")).read(), "town.py", "exec"), {"__name__": "__main__"})
json.dump(got, open(out, "w")); print({k: len(v) for k, v in got.items()}, got["shop"][:2])
