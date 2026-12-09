# IFM intro reel (kinetic-type profile reel), v1 — 9 Dec 2026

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
