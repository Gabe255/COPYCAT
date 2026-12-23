# Lighting: how it works and who owns what

The look is AAA cartoon, like the character sheets: bold colour, soft shadows, strong light and dark. Not photo-real.
New York is a warm night, Miami a pink dusk, Los Angeles a golden hour. Each must stay recognisable at a glance.

## How a city is lit
The game runs in a phone and iPad browser (Godot 4.7, Compatibility renderer), so almost nothing is lit live.
1. `art/westbrook/town.py` (New York), `miami.py` and `losangeles.py` build the shapes and place the lamps: `K.light((x, y, z), (r, g, b), power, size)`, metres, z up.
2. `bake.py` works out light, shadow and bounce for every corner in Blender. `mood=[...]` in each city's `write(...)` line is: sky overhead (3), sky low down (3), sky strength, sun strength, sun colour (3), direction towards the sun (3).
3. `export.py` adds the exposure (`EXPOSE`) and the lowest shadow colour, and writes `game/assets/<city>/block.glb` and `lights.json`. Light sits in vertex colour as `sqrt(light / 6)`.
4. `game/world/baked.gdshader` multiplies it onto the paint. People and cars take the nearest lamp from `lights.json` (`StreetLight.lamp_at`) plus the scene's `Sun` and ambient.
5. Glow, fog, tone and contrast are the `Environment` in `game/world/<city>.tscn`.

Rebuild: `art/westbrook/bake.sh losangeles 24` (24 for a quick look, 200 to keep). Then `godot --headless --path game --import`.
Pictures: `CITY=losangeles TAG=0 OUT=/tmp/shots AT="0,3,20>10,14,-140 -20,2,-1>-44,3,-36" godot --path game res://tests/city.tscn` (each view is camera>target in Godot metres).

## Files the lighting work may change
- `art/westbrook/bake.py`, `art/westbrook/export.py`
- in `town.py`, `block.py`, `dress.py`, `miami.py`, `losangeles.py`: only `mood=[...]` and `K.light(...)`
- `game/world/*.gdshader`, `*.gdshaderinc`, and the `Environment`, `Sun` and sky in `game/world/{westbrook,miami,losangeles}.tscn`
- the baked results: `game/assets/<city>/block.glb`, `lights.json`, `env.png`

Not these: any `.gd` script, tests, story, people, or moving, adding or removing any shape. Jobs, police and walking paths depend on exact spots.
Nobody else changes the files above while the lighting branch is open.

## Must stay true
- No live shadows or extra live lights: it has to hold 60 frames on an iPad. Better light comes from the bake, the shaders and the Environment.
- The global shader values in `project.godot` (`party, shine, pops, pops_tone, beams, dim, key`) are set by the game. Keep their names and meaning.
- Faces stay readable everywhere a player can stand.
- Before handing back: `godot --headless --path game --fixed-fps 60 res://tests/walk.tscn` and `thief.tscn` say `RESULT PASS`, and there are before and after pictures of the same views.
