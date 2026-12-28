# BloodMedia

An original media display mod for Minecraft 26.4.1, written in Blood for Marrow. The goal is to watch YouTube on an in-world display using the official embedded player.

**Development checkpoint 0.0.1. The block saves video assignments. It cannot play video in Minecraft yet.** No WaterFrames code, assets or dependencies are used. The mod does not contact YouTube, download videos, request browser credentials or start an external process.

## Try the display

1. On a disposable test world, give yourself a display with `/give @s bloodmedia:display` or use the BloodMedia creative tab. The crafting recipe uses five iron ingots, two glass panes, a comparator and redstone dust.
2. Aim at the placed display and run `/bloodmedia youtube https://youtu.be/M7lc1UVf-VE`. A plain video ID or an HTTPS watch, Shorts, live or embed link also works. The mod discards timestamps, playlist IDs and other parameters.
3. Right-click to inspect the saved ID. The first editor or a level 2+ operator can change it or use `/bloodmedia clear`. A replacement assignment identifies the new editor. Clearing releases the claim.

The server checks the selected block by raycast, interaction range, dimension, loaded chunk, player state and world protection. Records are scoped to the save, numeric dimension and block position. Committed breaks clear the assignment. Check explosion removal, dimension ID remapping, duplicate placements, real server raycasts and save/reload before using this in a persistent world.

## Build

Use Marrow 0.3.22 and Blood 0.0.25 on PATH, with MARROW_SDK pointing to the extracted SDK. Run `./Build.ps1` from PowerShell for tests, strict wiring, release compilation and inspection of `build/BloodMedia.clot`. The initial build passed four Blood tests. Simulator tests do not establish in-world compatibility.

## Standalone player experiment

This is a separate development fixture, not a Minecraft playback implementation. Run `node tests/url.mjs` to check URL construction. Serve only the player directory with `python -m http.server 8765 --bind 127.0.0.1 --directory player`, then visit http://127.0.0.1:8765/ in a browser. Paste an 11-character ID and choose Load player. This connects to YouTube's privacy-enhanced embed and leaves playback under viewer control. Unload removes the iframe. Embedding depends on the video's permissions and the browser environment. No live playback has been verified.

See [the SDK assessment and draft request](SDK.md). No distribution license has been selected yet.
