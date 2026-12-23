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
