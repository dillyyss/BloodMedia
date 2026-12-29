# BloodMedia

BloodMedia is an original Minecraft 26.4.1 mod for Marrow. Version 0.0.3 adds a pure-Blood Motion JPEG decoder to the fullscreen client prototype. The placeable display still saves assignments only.

**Live YouTube streaming is unavailable.** A YouTube link selects a prepared clip by its ID. The mod never contacts YouTube or executes a helper process. It uses no WaterMedia or WaterFrames code or assets.

## Fullscreen test

Install the same build on server and viewer. Use a test world with a visible HUD and sound enabled. The command requires permission level 2 and a single online player. Playback starts automatically with no prompt. Escape stops locally. The HUD overlay does not pause the world or capture movement.

- Run `/playvideo demo @s` for a five-second audiovisual test with moving color bars and a tone each second. No files needed.
- Run `/playvideo demo Alex` to test targeting by name. Use vanilla selectors such as `@p` for the nearest player.
- Run `/playvideo "https://youtu.be/M7lc1UVf-VE" @s` to play the local clip stored under that ID. Quote URLs. The example ID is illustrative and no matching clip ships with the mod.

The server sends only a bounded identifier. A send confirmation does not establish that the client started playback. A missing or damaged clip produces a local message. The client needs Marrow's Files permission for prepared clips.

### Preparing your own short video

Use Python 3 and FFmpeg on the preparation machine. Supply a trusted local file you have rights to use. The last argument points to the target client's clips directory under its Minecraft game directory.

```powershell
python tools/prepare.py "my-video.mp4" M7lc1UVf-VE "C:/path/to/.minecraft/config/bloodmedia/clips"
```

Choose the matching 11-character ID. Existing output directories are never overwritten. Output size depends on the video. The one-second 320 x 180 FFmpeg test pattern produced 329,721 bytes including PCM, down from 4,704,240 bytes in the previous format. Allow space for temporary files during conversion. The converter accepts up to 60 seconds. No runtime FFmpeg installation is needed.

### Playback format

The exporter writes one numbered BMF2 file per 50 ms. Each file contains a 12-byte header (ASCII BMF2, little-endian unsigned 32-bit frame index and frame count), 2,400 signed little-endian 16-bit mono samples at 48 kHz, then a 320 x 180 baseline 4:4:4 JPEG. The decoder accepts one interleaved YCbCr scan with matching 1x1 or 1x2 component sampling. Progressive, subsampled and restart-marker streams are unsupported. The old raw BMF1 files still play.

Only compressed frames go through Marrow background jobs. A four-slot buffer orders worker results before submitting audio. The HUD advances at 20 fps using the remaining queued audio samples. The client cancels outstanding jobs on stop and abandons a stalled queue after 100 client ticks. File reads still run on client ticks. Disk latency, actual decoding throughput, HUD suppression and audio-device failure need live testing.

## Try the display

1. On a disposable test world, give yourself a display with `/give @s bloodmedia:display` or use the BloodMedia creative tab. The crafting recipe uses five iron ingots, two glass panes, a comparator and redstone dust.
2. Aim at the placed display and run `/bloodmedia youtube https://youtu.be/M7lc1UVf-VE`. A plain video ID or an HTTPS watch, Shorts, live or embed link also works. The mod discards timestamps, playlist IDs and other parameters.
3. Right-click to inspect the saved ID. The first editor or a level 2+ operator can change it or use `/bloodmedia clear`. A replacement assignment identifies the new editor. Clearing releases the claim.

The server checks the selected block by raycast, interaction range, dimension, loaded chunk, player state and world protection. Records are scoped to the save, numeric dimension and block position. Committed breaks clear the assignment. Check explosion removal, dimension ID remapping, duplicate placements, real server raycasts and save/reload before using this in a persistent world.

## Build

Use Marrow 0.3.22 and Blood 0.0.25 on PATH, with MARROW_SDK pointing to the extracted SDK. Run `./Build.ps1` from PowerShell for tests, strict wiring, release compilation and inspection of `build/BloodMedia.clot`. The 0.0.3 build passed eleven Blood tests including simulated frame updates, audio, automatic completion and Escape cleanup. Run `python tests/prepare.py` with FFmpeg on PATH to test silent and audio MP4 conversion. With Pillow also installed, run `python tests/jpeg_reference.py` to generate an independent RGB comparison in a disposable checkout copy. The test checks every color channel against Pillow with a maximum absolute error of four and a mean absolute error below 0.1 on a 0–255 scale. Simulator tests do not establish in-world compatibility.

## Standalone player experiment

This is a separate development fixture, not a Minecraft playback implementation. Run `node tests/url.mjs` to check URL construction. Serve only the player directory with `python -m http.server 8765 --bind 127.0.0.1 --directory player`, then visit http://127.0.0.1:8765/ in a browser. Paste an 11-character ID and choose Load player. This connects to YouTube's privacy-enhanced embed and leaves playback under viewer control. Unload removes the iframe. Embedding depends on the video's permissions and the browser environment. No live playback has been verified.

See [the SDK assessment and request history](SDK.md). No distribution license has been selected yet.
