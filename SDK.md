# YouTube playback on Marrow

## Verified surface

Inspected the [0.3.22 release SDK](https://github.com/MarrowMC/marrow/releases/tag/v0.3.22), especially packages/sdk/services_v2.blood, packages/agent/video and packages/core/image.

- Gpu.texture_upload_rgba8, texture_write_rgba8, mesh_upload_v32 and mesh_draw_instanced support rendering supplied pixels on geometry. Ui.draw_mesh can render meshes in menus.
- Audio.stream_open, stream_write and stream_place accept PCM for positional audio. They do not supply a YouTube source.
- Files.read works inside the mod config directory with a 1 MiB per-file limit. Net provides mod peer messaging. Neither supplies a web player.
- The video package handles recording and Marrow MVID streams. Its FFmpeg helpers construct command arguments. They do not provide an embedded web runtime.
- Ui.confirm_open_url opens a vanilla external link prompt while a Marrow screen is active. I found no service to instantiate or interact with a YouTube iframe in Minecraft.

## Historical proposal for MarrowMC/marrow

**Expose an opt-in, host-managed YouTube embed surface for client mods**

Reproduction: create an in-world block with a validated YouTube video ID. The SDK can render a texture and show an external link prompt. There is no documented way to bind an interactive official embedded player to that surface.

Requested behavior:

1. A local viewer explicitly requests a player for a validated video ID. Require host consent before any web connection. Never let an incoming server packet alone start a web session.
2. Provide a restricted, isolated, host-managed browser surface with a compliant app identity and HTTP Referer. Start with a fixed YouTube embed provider. No arbitrary JavaScript bridge, browser profile access, raw media extraction or remote URLs from the server.
3. Keep the official player intact including controls, branding, ads, captions and audio. Offer a focused interactive view with at least a 200 by 200 pixel viewport and preferably 480 by 270 or larger. Review whether perspective projection, distance, visibility and occlusion can meet YouTube requirements before enabling in-world presentation.
4. Provide input focus and release, resize, visibility, playback errors, external navigation confirmation, and deterministic surface teardown on unload or disconnect. Bound concurrent player count and memory. Return an explicit unsupported result where no compatible browser exists.
5. Verify an embeddable video, disabled embedding, missing client identity, denied consent, a world switch and multiple nearby screens. Keep audio and video together inside the official player.

References: [YouTube embedded player requirements](https://developers.google.com/youtube/terms/required-minimum-functionality) and [IFrame API](https://developers.google.com/youtube/iframe_api_reference).

## Remaining mod work

Client display discovery, server-to-client assignment synchronization, local viewer consent, interactive controls and lifecycle handling are still needed. The [upstream request](https://github.com/MarrowMC/marrow/issues/2257) was closed as not planned. No new requests have been filed.

## Fullscreen prototype findings

An ordinary release compilation probe with Marrow 0.3.22 and Blood 0.0.25, without the optional strict sandbox, rejected each of std.sys.Process, std.sys.Net, std.sys.Fs and std.sys.TlsRoots as requirements of on_client_tick. The compiler reports that Marrow does not provide them to mod hooks. Native compilation alone does not grant those services.

The working prototype uses Net.send_player for an ID, Files.read for viewer-local frames, Audio.stream_write for PCM, Gpu.texture_write_rgba8 for frame updates and Ui.draw_mesh for presentation. This addresses presentation independently of the unresolved live YouTube source. It neither embeds a browser nor resolves video streams. The demo does not depend on any external media. Live in-game playback has not been verified.

## Pure Blood decoding in 0.0.3

[Marrow #2268](https://github.com/MarrowMC/marrow/issues/2268) declined bundled native libraries. BloodMedia implements a limited [ITU T.81](https://www.w3.org/Graphics/JPEG/itu-t81.pdf) decoder directly in Blood. The client uses `has_jobs`, `Core.job_submit`, `Core.job_poll` and `Core.job_take` to decode a bounded number of JPEG frames without native dependencies. The exporter uses FFmpeg only during local preparation.

[Marrow #2267](https://github.com/MarrowMC/marrow/issues/2267) remains open for outbound networking. Even with HTTPS, YouTube playback would require a permitted source and compatible container, video and audio handling. This JPEG decoder cannot consume a YouTube watch page or decode H.264, VP9, AV1, AAC or Opus.
