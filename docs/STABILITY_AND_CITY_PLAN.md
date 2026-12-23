# Stability and city expansion

## Release acceptance
- Test simultaneous joystick, camera, and noncombat interaction inputs on an actual iPad and controller.
- Test pausing, resuming, browser focus loss, and cancellation without stuck controls.
- Check accessibility, save and reload, local diagnostic counts, and consent before opening a public report.
- Verify frame pacing in busy public spaces, with rendering scale adjusted only when it improves performance.
- Run headless regression tests before releasing; preserve the prior build if tests fail.

## Westbrook expansion (planned, not implemented)
The existing City definition references an approximately 248 by 206 world-unit map with a baked navigation mesh and exported geometry. Expand exploration in an incremental content branch, preserving existing landmarks and mission coordinates. Start with a residential neighborhood, pedestrian plaza, park, and community interiors; add original street assets and public transport ambience. Update map bounds only after geometry, navigation, collision, and route validation are complete. Check frame rate and memory on iPad before integration. A larger map requires new art exports and in-engine testing; it is not achieved by changing map bounds alone.

## Release notes
Local touch diagnostic counters, orphan joystick recovery, optional report preview, and regression coverage for canceled and duplicate touches. Automatic publishing is intended to run from the default branch after a trusted release branch signal. Runtime verification remains required.

## Menu and save polish
- Readable paginated menus, mouse wheel navigation, and canceling hold-to-confirm when selection changes.
- Verify writes before replacing save files; preserve backups and recover from unreadable JSON.
- Isolated save regression test and render-scaling regression exit status.
- Release checks must pass before the live site changes.

## Release recovery
Record the deployed game commit from version.json. If a release regresses, restore the last known-good game content in a new reviewed release commit. Do not rewrite branch history or delete saves. Run the build and regression suite again before redeploying.

## Runtime monitoring
The web session counts browser errors, unhandled promise rejections, graphics context losses, canceled touches and visible frame stalls. The engine also counts inconsistent touch state and sustained low FPS. Only bounded aggregate numbers are stored in memory; no video, audio, screenshots, typed content, raw error messages, device identifiers or touch coordinates are recorded by the monitor. View the counts in Pause > Diagnostics and explicitly choose whether to include them in a public issue draft. The scheduled AI task triages submitted issues and failed builds; it does not observe live gameplay. These rules cannot detect every bug. Camera multitouch was updated to support independent finger positions in either touch order; real-device verification is still needed.

## Input anomaly monitoring
Session-only counters now flag canceled owned touches, unowned drags, abrupt joystick strength drops, possible ordinary run-state interruptions, and discrepancies between held buttons and engine action state. These are diagnostic signals, not proof of bugs: deliberate movements can produce some of the same patterns. Gameplay rules are unchanged. No external inference service or API key is required. The hourly AI triage task reviews player-approved reports; qualitative feedback still requires a description from a tester.
