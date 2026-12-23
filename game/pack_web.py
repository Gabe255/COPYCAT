"""Turns Godot's web export into the page's files (text only, in pieces). Usage: pack_web.py <export folder> <page folder>"""
import base64, gzip, os, re, shutil, sys
R, W = sys.argv[1:3]; os.makedirs(W, exist_ok=True); b = open(R + "/index.pck", "rb").read(); half = len(b) // 6 * 3
open(W + "/index.pck.txt", "wb").write(base64.b64encode(b[:half])); open(W + "/index.pck2.txt", "wb").write(base64.b64encode(b[half:]))
open(W + "/index.wasm.txt", "wb").write(base64.b64encode(gzip.compress(open(R + "/index.wasm", "rb").read(), 9, mtime=0)))
for f in ("index.js", "index.png", "index.icon.png", "index.apple-touch-icon.png", "index.audio.worklet.js", "index.audio.position.worklet.js"): shutil.copy(R + "/" + f, W)
s = open(R + "/index.html").read(); loader = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_loader.js")).read()
about = "COPYCAT: early playable build of a third-person open-world heist game (Godot). As Miles, steal from the shops of one night-time city block, get chased by the police, and copy other people's faces to lose them. Touch, controller or keyboard."
s = re.sub(r"<title>.*?</title>", lambda m: '<title>COPYCAT</title>\n\t\t<meta name="claude:search" content="%s">' % about, s)
assert s.count('<script src="index.js"></script>') == 1
s = s.replace('<script src="index.js"></script>', "<script>\n" + loader + "\t\t</script>\n\t\t<script src=\"index.js\"></script>")
s = s.replace("#242424", "#0e0917").replace("#5b3943", "#2a1740").replace("#9b3943", "#8a4fd0")
open(W + "/index.html", "w").write(s); print("pck", len(b))
