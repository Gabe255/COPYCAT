# COPYCAT — Open-world research implementation plan

## Scope and references
Use original assets/code and public design references, not leaked GTA source or extracted assets. GTA San Andreas: cities and customization. GTA IV: friendships and environmental audio. GTA V: independent character routines, connected activities, personal vehicles and cinematic transitions. GTA VI: publicly documented regional identity and environmental detail only. Driver: San Francisco: supernatural comedy and authored character reactions. Watch Dogs 2: crew chemistry, streetwear, colorful districts and fictional technology UI. LEGO City Undercover: accessible exploration, costume variety, vehicle collections and comedy. Hi-Fi Rush: expressive animation, musical timing and transitions. The Big Con: colorful characters and comedic dialogue. These are inspiration, not copied assets, stories, source code or realistic criminal techniques.

Potential legitimate references: https://github.com/godotengine/godot-demo-projects and https://github.com/gdquest-demos/godot-4-3d-third-person-controller/ . Verify code and asset licenses individually before importing; retain notices. No external code has been imported by this change.

## Approved living-world expansion
The earlier master specification remains authoritative. Additional approved work:
- Living city: destinations, pedestrian routines, traffic, transit, changing crowds, conversations, performers, shopping bags, umbrellas, business hours, recurring NPCs, neighborhood-specific fashion, festivals and dynamic weather dialogue.
- Independent crew lives: Jade scenic drives, Kai gaming and workshop, Dre garage activities, Lex photos and exploration, Elena story-dependent calls, family dinners. Invitations, calls, spontaneous hangouts and context-specific passenger dialogue. No change to Miles-only free roam.
- Personalization: saved outfits, clothing collections, previews, fictional brands, character-specific walks, detailed original vehicles, persistent ownership, paint/wheels/interior customization, garages, working radios, entry/exit animation, dashboard lights, automatic headlights, phone-based personal vehicle delivery.
- Connected locations: elevators, enterable restaurants, food ordering animations, seamless interiors, animated displays, buses/trains/taxis, landmarks, extra apartments/garages.
- Phone: calls/messages, invitations, shopping, fictional websites, news reacting to story, photos, entertainment, notifications.
- Audio: positional ambience, passing radios, indoor/outdoor transitions, distant trains, rain on awnings, pedestrian conversations, headphones and original music, resume interrupted dialogue.
- Presentation: cinematic driving camera, smooth scene-to-gameplay transitions, character animation, mission recaps, dynamic loading artwork, story recaps, gameplay clip capture/editing (device-dependent), TV shows and fictional commercials.
- Exploration: authored contextual comedy encounters, NPC conversation memory, collectibles and unlocks, skill progression for sports/driving/supernatural mastery, environmental storytelling, neighborhood histories, advertisements and world changes across the campaign.

## Implementation order
1. Establish shared world clock, schedule IDs, story flags, weather state, persistent vehicle ownership, NPC memory and invitations. First portable state model committed in game/research/living_city_state.gd.
2. Integrate into existing Westbrook systems after coordinating branches. Main had design files; claude/westbrook-map contained game/project.godot, Game, Traffic, Person, Save, Sound, Story and Rides. Do not duplicate these systems. Use state as a small dependency of Game, map logical schedule activity IDs to existing authored points, connect signals to UI and environment; use existing navigation and traffic. Keep city time paused during menus/cinematics where appropriate. Existing scripts include material that conflicts with the nonlethal master spec; resolve that separately with director and keep this feature nonlethal.
3. Add smartphone inbox with invite/reply/status, story unlocks, and saved vehicle garage UI. Wire snapshot into existing versioned save data with fallback for older saves; do not overwrite player saves or rely on new state until tested.
4. Build one dense Westbrook block: scheduled businesses, recurring friendly NPCs, garage and café, street ambience and weather. Visual pedestrian updates use distance-based throttling; do not spawn crowds just because time changes. Measure frame pacing on handheld/iPad target hardware.
5. Add authored crew activities, dialogue interruption/resumption, environmental sounds, vehicle customization presentation, transit, interior interactions and cinematic transitions. Layer optional systems only after playable tests.
6. Expand districts/cities and world evolution, then extras such as editor, TV, collectibles and additional properties.

## Acceptance
State regression tests: in the integrated Godot project run `godot --headless --path game --script res://research/test_living_city.gd`. Tests cover clock rollover, business hours, schedules, story gating, weather state, NPC memory, invitations, vehicle records, save snapshot round-trip and invalid version rejection. No Godot executable was available in the current authoring environment; tests have not been run. These are portable data/state systems, not yet connected to existing gameplay or rendered assets. No existing game files, saves or other branches are modified.

Before merging: run tests with the target Godot version, review branch integration, verify saves and actual gameplay on controller/touch, profile city, report missing presentation features honestly. All approved research features remain backlog requirements; do not mark them implemented from this document alone.
