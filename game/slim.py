"""Keeps the download small: pictures saved like photos, models without copies nobody uses. Run after adding assets, then import again. Usage: slim.py"""
import os, re
n = 0
for r, _, fs in os.walk("assets"):
    for f in fs:
        p = os.path.join(r, f); s = t = open(p).read() if f.endswith(".import") else ""
        if f.endswith(".png.import") and os.path.getsize(p[:-7]) > 50000 and not re.search(r"_light|probes|env\.png", f):      # light is measured, not looked at: those stay exact
            t = re.sub(r"compress/lossy_quality=[\d.]+", "compress/lossy_quality=0.88", s.replace("compress/mode=0", "compress/mode=1"))
        if f.endswith(".glb.import"):                                                                                       # nothing here casts a real shadow or wears a normal map
            t = s.replace("meshes/create_shadow_meshes=true", "meshes/create_shadow_meshes=false").replace("meshes/ensure_tangents=true", "meshes/ensure_tangents=false")
        if t != s: open(p, "w").write(t); n += 1
print(n, "changed")
