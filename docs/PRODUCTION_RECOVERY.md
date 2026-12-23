# Production recovery, P0

Branch `claude/production-recovery`, from the playable head `a57591b`. That head was the live build: release run 51444072945 checked it out and deployed it. Game code tested: `8ba9bd72842adfd1e0169a14c0226c441bade0ea`, Godot 4.8-stable (same as the publisher).

## What was reported, what it was, what changed

| # | Report | Root cause (proven by a failing test first, unless noted) | Change | Test |
|---|---|---|---|---|
| 1 | Running stops | One frame with the stick near the middle, or a raised arm, cancelled the run for good (read in code; not reproduced headless on a straight run, so other causes on a real iPad are possible). A thumb held through a cut or a pause was dead until lifted (reproduced). | The run ends after a quarter second of really letting go. A held thumb carries on. | `recovery` PART 1 |
| 1b | "Joystick doesn't move", "stops me from running when I'm moving" (after the first release) | Browsers may number a finger below zero, and iPads are known to. "Below zero" meant "no finger" in `touch_pad.gd`, so the stick was reset every frame. Reproduced in a browser with such numbers. Every earlier test used 0, 1, 2. | Finger numbers are made positive on the way in. | `touch_regression` (runs before every release), PART 1 twice |
| 2 | Stick and camera together | Codex's finger ownership holds in both orders. New find: after a controller, the small map sits where the thumb goes, so the first touch opened the map. | The first touch after a controller only brings the touch controls back. | PART 1, `touch_regression` |
| 3 | Trapped in "break free" | An evenly matched struggle had no end (20 s and still going). After an arrest he was still inside his hiding place, with no collision. A door that never finished kept the controls for ever. | Settled after 8 s. Arrests empty hiding places and hands. Doors give up after 10 s and it is counted (`stuck_state`). | PART 4: enter, finish, cancel, time out, pause, scene, arrest, knock-out |
| 4 | Cutscenes skip themselves | Any press counted as "hold to skip", also one already held, and some never cleared (a double tap, shift + key, a lost release). After one of those every scene ended in 0.8 s. | A skip button (or the jump key or button), held 1.1 s, pressed during the scene, with a bar that fills. Cleared at every cut and on losing focus. | PART 2; `FULL=1` plays all twelve jobs with every scene to the end; no caption ends before its voice (every recorded line the game uses) |
| 5 | Jobs start by walking past | Coming within 2.6 m started the job. After a failure it restarted at once if he stood there. | START has to be held. Walking off takes it away. | PART 3, PART 6 (after loading) |
| 6 | Cars die too fast | One crash hurt the other car several times, once for every moment they touched. | One crash, one hit, until they part or something hits harder. Damage numbers unchanged. A bar shows the car's condition. | PART 5 |
| 8 | Way back when stuck | There was none. | "Back to last save" in the pause menu. Held to confirm, never writes, uses the backup if the file is broken, greyed out with nothing saved. | PART 6 |

Also fixed: a guard given a shorter round froze (script error in `person.gd`), mission text ran under the phone icon, the old "broken save" check in `tests/start.gd` predated the backup file. New counter: `save_failed`.

The two scripted openings (jobs 0 and 1) still start by themselves: that is the first night. So do the landings in Miami and Los Angeles, which are the second half of a job he already accepted.

## Results

All exit 0 on the commit above, apart from the last help text line, which was changed after the full run and checked by loading every script.

- `godot --headless --path game --script res://tests/touch_regression.gd` and `save_regression.gd`: 0 failures
- `godot --headless --path game res://tests/smooth.tscn`: 0 bad
- `PART=1..6 godot --headless --path game --fixed-fps 60 res://tests/recovery.tscn`: 0 bad
- `story` jobs 0 to 11, scenes skipped and again with `FULL=1`: pass
- shop, gems, bank, flat, heist, hangout, gigs, street, start, away, walk, city, stealth, wheels, thief, guns, house, moves, arms, friends, talk, parkour, body: pass
- Web export in Chromium with touch, and with a made-up handheld controller: loads, plays, no errors

**Not tested:** a real iPad, an AYN Thor, Windows, Safari, frame rate on any device.

## For Gabriel to decide (nothing changed)

- **Officers can grab again at once.** The one he shakes off needs 2.2 s. Any other needs a third of a second. A second of grace would feel fairer.
- **Breaking free:** about 1.2 s to react at two stars. Three taps a second only just holds on; five wins in about two seconds.

## For Codex

- Please add to `publish-web.yml` on `main`, after the dynamic resolution step: `for n in 1 2 3 4 5 6; do PART=$n godot --headless --path game --fixed-fps 60 res://tests/recovery.tscn; done`. It exits 1 on a failure.
- `astra/lighting` has a commit that is not in the playable branch (`13eac55`).

## What to try on the iPad

1. Run and swing the stick straight from one side to the other. He should turn, not stop.
2. Hold the stick, and keep holding through a cutscene. The scene should play, and he should walk on when it ends.
3. Hold "Hold to skip", top right.
4. Walk up to Jade at the garage. START appears and nothing else happens until it is held.
5. Crash a car and watch the yellow bar under health.
6. Pause, then "Back to last save".
