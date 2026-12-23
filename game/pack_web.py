"""Turns Godot's web export into the page's files (text only, in pieces). Usage: pack_web.py <export folder> <page folder>"""
import base64, re, sys
R, W = sys.argv[1:3]; b = open(R + "/index.pck", "rb").read(); half = len(b) // 6 * 3
open(W + "/index.pck.txt", "wb").write(base64.b64encode(b[:half])); open(W + "/index.pck2.txt", "wb").write(base64.b64encode(b[half:]))
s = open(W + "/index.html").read(); s = re.sub(r'"index\.pck":\d+', '"index.pck":%d' % len(b), s)
s = re.sub(r"<title>.*?</title>", "<title>COPYCAT</title>", s)
s = re.sub(r'<meta name="claude:search" content=".*?">', '<meta name="claude:search" content="COPYCAT: early playable build of a third-person open-world game (Godot). Walk, run and jump as Miles around one night-time city block: a rooftop party, a fire escape, shops, a basketball court and a garage. Touch, controller or keyboard.">', s)
s = s.replace("#242424", "#0e0917").replace("#5b3943", "#2a1740").replace("#9b3943", "#8a4fd0")
open(W + "/index.html", "w").write(s); print("pck", len(b))
