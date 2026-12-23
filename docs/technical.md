# Technical plan
Godot 4 Compatibility renderer initially; touch and controller parity; iPad and Android handheld targets. Shared humanoid rigs, reusable animations, data-driven dialogue, offline assets, no paid dependencies. Start with a compact neighborhood and test performance at 30 FPS. Native iOS signing requirements need validation. No actual build yet.
## The thief loop (playable)

- **The rule:** police look for a *face* (`Game.hot`), not for Miles. Changing face out of sight loses them; changing in front of an officer makes the new face wanted too.
- **Who does what:** `game/world/game.gd` holds the night (loot, money, heat), `game/world/person.gd` everyone else (sight, patrol, chase, search), `game/player/thief.gd` taking, pickpocketing and copying faces, `game/world/hud.gd` the screen, `game/world/sound.gd` the sounds.
- **Where people can walk** is worked out ahead of time: after changing the map run `godot --headless --path game res://tests/bake_nav.tscn`.
- **Made by code:** loot from `art/miles/loot.py`, sounds and music from `art/sound.py`, portraits from `game/tests/faces.tscn`.
- **Tests:** `godot --headless --path game --fixed-fps 60 res://tests/thief.tscn` plays the whole loop with real button presses; `tests/walk.tscn` walks the map.
- **Web build:** export the Web preset, then `python3 game/pack_web.py <export folder> <page folder>`.
- **The party** (`game/world/party.gd`): about 28 guests, lights and a floor that follow the music (`Sound.beat`). Standing still on the dance floor makes Miles dance, and officers look past him. The roof rests while he is on the street.
- **How the screen looks:** torn paper, paint strokes and marker pen, like the character sheets. `art/ui.py` makes the pieces and cuts Kai's six faces out of `kai-teal.png`; `game/world/hud.gd` puts them together.
- **Kai's lines** live in one list, `KAI` in `game.gd`: words, which word he leans on (between stars), and which face he makes. After changing a line, record it again with `art/voice.py`. The voice is made up and a placeholder.
- **Not built yet:** saving, favourites and the full transformation wheel (faces are picked from a row of portraits), voices for anyone but Kai.
