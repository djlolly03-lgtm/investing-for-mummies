# IFM intro reel (kinetic-type profile reel) — 9 Dec 2026

**v2 (current):** original reel audio (music/bed2.wav = the reference's own track, loudnorm -14), every scene timed in
SECONDS to the reference's hits (T table in index.html), one dot sprite (SVG ellipse + anisotropic blur) that drips into
the 0, bursts to flood the frame, shrinks onto the i of Hi with a squash, hops, leaps to the cursor, sits as the period of
every line, jumps/falls/bounces at centre, drops into navy, becomes the face-wall counter, and ends as the flood under the
IFM logo (held 1.3 s; no longer a seamless loop). Face wall fills the frame edge to edge (wall() in index.html).
v1 page kept as index_v1.html (Suno track, beat grid, looped).

## v1 notes

Reference: reel_DgroJ0dMmy2.mp4 (Hamza Jilani portfolio reel): 31 s, music only, one travelling dot, beat-locked.
Work folder: ~/Developer/ifm-intro-reel (assets/faces = student face crops, NOT in the repo).

Build: `index.html` exposes `seek(t)`; `node render.js all 30` screenshots 937 frames with puppeteer-core
(NODE_PATH=~/.claude/skills/gstack/node_modules, Chrome at /Applications). Compose:
`ffmpeg -framerate 30 -i frames/f%05d.jpg -i music/bed.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out.mp4`.
Music: IFM's own Suno track (ifm-promo-nov26/music/suno.mp3), 122 BPM, cut from 15.085 s so the beat grid starts at 0,
loudnorm -14 LUFS, 1.1 s fade. Scenes are timed in beats (B = 60/122 s); see the comments in index.html.
Faces: YuNet crops from 8 straight-to-camera group photos (IFM-337/338/370/501/516/518/519/520) + class candids,
blurry and non-photo crops removed (160 kept). Consent for student faces still to be confirmed before posting.
Rules applied: no EO anywhere; "corporate workshops" only. The book is "Investing for Mummies".
Loop: last frame == first frame (verified pixel-identical).
