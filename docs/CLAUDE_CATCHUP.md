# COPYCAT — Claude Code catch-up and production recovery brief
Date: December 23, 2026

## Your assignment
You are the implementation engineer for COPYCAT. Gabriel is the director and device playtester. Codex/ChatGPT handles independent review, QA infrastructure and selected fixes. Read this brief, the original docs/COPYCAT_MASTER_PROMPT.md, character and art direction files, and the current playable branch before changing anything. This brief supersedes old implementation status descriptions, not the established story canon. Do not rebuild from scratch or use an old prototype as your starting point.

## Repository and verified baseline
- Repository: Gabe255/COPYCAT. Game project: game/ (Godot 4, GDScript, Compatibility renderer).
- The playable branch is fix/multitouch-reliability, NOT main or the older claude/westbrook-map branch. At writing, playable HEAD is a57591bc8b30958b09d7f4e093270898c0f08a11. Fetch and verify the newest head before branching; preserve any newer work.
- main carries documentation and the production Pages publisher. Latest observed release workflow run 51444072945 succeeded; verify the actual checkout SHA and deployed version.json before claiming a specific build is live.
- Live URL: https://gabe255.github.io/COPYCAT/
- Actions: https://github.com/Gabe255/COPYCAT/actions
- Create a fresh claude/production-recovery branch from the latest playable head. Do not overwrite or force-push anyone else's branches. Use small reviewable commits, a PR, and explicit acceptance evidence. Coordinate integration with Codex. Do not publish unreviewed feature work.
- Read docs/STABILITY_AND_CITY_PLAN.md on the playable branch (not main) for implemented QA and release changes.

## Product direction
COPYCAT is an original cinematic third-person supernatural open-world comedy adventure. Aim for AA-quality cohesion, not a pile of disconnected features. Miles is the sole shapeshifter and free-roam protagonist. Preserve Miles and Kai as biological brothers, Jade, Dre, Lex, Elena Cruz, MIRR, and established story/cast relationships. Stylized contemporary 3D, expressive characters, colorful original architecture and intentional cinematic presentation. Preserve the nonlethal, fantastical and authored approach in the master spec; do not add realistic weapon handling, criminal methods or real-world evasion simulation. Target iPad browser/touch first, Android handheld/controller and Windows too. Stable 30 FPS, optional 60 FPS on capable devices. No required paid services, API keys or subscriptions; no copied assets or tracking.

## Work already done — protect it
- Independent movement/camera/action touch ownership, focus and cancellation cleanup, pause/map signals.
- Floating joystick with dead zone and dynamic origin; resting joystick visible in the lower-left when released. Player reports the dynamic movement improved; do not regress it.
- Phone shortcut support appears in the current menu implementation; confirm actual HUD visibility, hit area and touch/controller behavior rather than implementing a duplicate.
- Paginated menus, mouse-wheel navigation, confirmation-state resets, optional Report a Problem and Diagnostics menus.
- Save backup and corruption recovery; regression tests use isolated temporary files, never real player saves.
- Session-local input anomaly counters: duplicate/canceled touches, orphan stick, unowned drags, abrupt movement drops, possible run-state interruptions, held-button mismatch and low FPS intervals.
- Browser counters: errors, rejected promises, graphics context loss, touch cancellations and visible frame stalls.
- GitHub Pages pipeline runs export and automated checks before deployment; version notice does not force reload. Hourly ChatGPT triage monitors submitted issues and build failures, not live players. No automatic patching or publication by that triage task.
- These are implemented code paths and passing historical build checks, not proof of perfect device gameplay.

## P0 — repair the playable foundation before new content
Gabriel's direct playtest reports are the acceptance backlog, not verified root causes:
1. Running stops unexpectedly. Reproduce ordinary traversal in a neutral test scene, inspect movement-state transitions and touch cancellation. Preserve intentional restrictions and distinguish genuine interruptions from legitimate state changes. Test continuous movement, turns, releases, camera gestures and neutral interaction inputs.
2. Earlier joystick plus camera conflicts; preserve independent fingers in either order. Verify touch behavior on real iPad including browser gestures and focus loss. Check responsive scaling, visibility, and controller switching.
3. A repeated trapped interaction/animation softlock (the tester called it the break-free interaction). Treat as a general state-machine lifecycle bug; use a neutral test fixture to exercise enter, complete, cancel, timeout, pause and restore. Ensure every interaction has bounded recovery and cannot permanently lock menus or save progress. Do not alter encounter tactics or difficulty as a shortcut.
4. Cutscenes skip automatically. Separate carried-over gameplay input from explicit skip input. Require deliberate hold-to-skip after entry, show progress, release/cancel safely and reset input state at scene changes. Verify full first-play cutscenes, audio/subtitle sync and intentional skip.
5. Missions can start when merely walking near an NPC. Proximity should show availability, not launch a mission. Require deliberate confirmation; leaving the area dismisses the prompt. Scripted transitions must have an explicit narrative reason. Test repeated approach, decline, re-entry, save/load and no duplicate starts.
6. Vehicle durability concern: tester reports vehicles are destroyed too quickly. Investigate generic damage-event duplication and ordinary environmental physics using a neutral fixture. Document observed behavior and preserve intentional encounter rules; design review is required before balance changes. Test one impact produces one event, valid state transitions and understandable UI feedback.
7. Tester reports action-button responsiveness and encounter difficulty concerns. Record these for director review; focus engineering on general touch input consistency and clearly telegraphed fictional, nonlethal story encounters. Do not turn the project into a realistic combat or evasion trainer.
8. Add a safe checkpoint recovery option in pause/diagnostics if compatible with the existing save architecture. Do not silently reset progress or overwrite a valid save. Confirm before loading, preserve backups and test corrupted/absent checkpoints.

## P1 — freedom, phone and city overhaul
- Free exploration first. No unsolicited mission start or forced interruptions during ordinary exploration.
- Walk directly through clearly marked accessible building entrances without a mandatory interact button. Preserve intentional access restrictions and story gates. Handle door transitions, loading, exit direction, collision, accessibility and mission state without loops or softlocks. Start with public/community interiors, not restricted locations.
- Make the phone a dedicated HUD button with touch and controller parity. Retain pause-menu access. Improve Contacts (Jade, Kai, Dre, Lex), Messages, hangouts, crew conversations, ordinary rides, activities and scripted cooperative story scenes. Crew should feel like characters with relationships and schedules, not static mission markers. Keep crew assistance authored and fantastical; don't implement realistic criminal planning, getaway tactics or weapon instruction.
- Current Westbrook map definition is about 248 by 206 world units. Gabriel finds it much too small. Build a genuinely larger explorable city, not inflated map bounds, repetitive empty roads or decorative inaccessible geometry. Create a separate city-content branch after P0: start with a coherent residential neighborhood, pedestrian plaza, park and commercial/community interiors; connect them to existing landmarks with readable streets and transit ambience. Preserve established story positions, existing geometry and art style. Validate baked navigation, collisions, traversal boundaries, loading, minimap coverage, lighting and memory. Establish measured area and meaningful exploration goals, then scale up only after profiling on iPad.
- Improve camera presentation, character animation transitions, scene direction, dialogue pacing, original art and sound consistency. Avoid adding more menus or collectibles to compensate for a weak core.
- Keep the cast/story/city roadmap from the master spec. Do not promise the entire expanded world in one commit.

## P0/P1 QA inspector and release gates
Implement lightweight offline anomaly detection rather than shipping a heavy model inside every browser. Monitor only the game session, never other apps, messages, microphone, camera, raw keystrokes or personal data. Aggregate bounded counts and non-identifying event categories locally. No screen recording or automatic uploads. Let the player review an optional report before opening the public issue form; warn that submitted issues are public. No paid API, hardcoded secrets or telemetry service. The existing scheduled AI task is the qualitative triage layer, not a guarantee of detecting every bug.
- Expand detection incrementally to stalled state machines, unexpectedly ended cutscenes, duplicate mission transitions, menu focus/input failures, invalid numeric transforms, duplicate generic damage events, save failures and visible frame stalls. Distinguish intended actions, pauses and loading from anomalies. Rate-limit/deduplicate and avoid claiming a heuristic is proof.
- Add neutral deterministic fixtures and headless tests for each invariant. Include negative tests (valid gameplay must not be flagged). Verify diagnostics overhead on slower devices.
- Existing release checks include game/tests/touch_regression.gd, save_regression.gd and the dynamic resolution test. Keep them passing and add new tests to the main publisher in coordination with Codex. Headless tests do not replace real browser/device testing.
- Test keyboard, controller and actual iPad touch; use a clear manual QA matrix. Record exact commit, test command, exit status, result and untested platforms. Run tests before promoting a change.
- Stable site must keep the previous good version when tests fail. No forced refresh while playing, no save deletion, no destructive migrations, no rewriting history.

## Required delivery
First inspect current source and report a short evidence-based gap analysis. Then implement P0 in small focused PRs with actual tests; follow with P1 city/phone/content PRs. For each issue include symptom, verified root cause (or explicitly unknown), changes, test results, remaining risk, and what Gabriel should try on iPad. Never label a feature complete just because it compiles. If a task is blocked by missing art assets, engine export tooling or device testing, state exactly what is blocked and deliver the safe tested subset. Do not add unrelated features until the existing baseline is reliable.
