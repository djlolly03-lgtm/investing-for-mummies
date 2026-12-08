#!/usr/bin/env /usr/bin/python3
"""IFM 2026 year-recap reel, 1080x1920, ~34 s, cut to Compañero (121.95 BPM).

  /usr/bin/python3 build.py <photo_dir> <clipframes_dir> <out.mp4>

After the reference "2026" recap reel: the year draws itself on black, stroke by stroke, with a
collage of the year's photos inside the digits; then fast full-bleed cuts of photos and class
clips on the beat; the end card (logo, thanks, see you in 2027) lands on the song's drop.

photo_dir: <catalogue id>.jpg files (reuses class-hype-reel/photos).
clipframes_dir: one folder per clip (c12, c13, ...) of 1080x1920 jpg frames at 30 fps.
"""
import os, random, subprocess, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS = 1080, 1920, 30
BPM = float(os.environ.get("BPM", "121.95"))
BEAT = 60.0 / BPM
NAVY, MINT, WHITE, GOLD, BLACK = (26, 58, 92), (189, 233, 228), (255, 255, 255), (201, 168, 76), (0, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "flagship-course", "next-batch-flash", "fonts", "Anton-Regular.ttf")
LOGO = os.path.join(HERE, "..", "flagship-course", "next-batch-flash", "logo.png")
PH, CF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(26)

# ---------------------------------------------------------------- media
# One list per setting: the edit never puts two from the same setting side by side.
# Adults only (no teen classes). Hiral on her own kept to a few frames.
LOOKS = {   # curated 8 Dec: one of each near-duplicate, dull wide-room shots dropped
    "hiral": [69, 759], "teaching": [1030, 1041, 643],
    "certA": [363, 1155, 1153, 362], "certB": [365, 494, 1161, 1158],
    "group": [80, 102, 113, 106, 359, 501], "goa": [253, 252, 251], "eo": [502, 503, 506],
    "stage": [868, 335, 869], "game": [507, 508, 1043, 1038, 1100, 511, 385], "phone": [1019, 384],
    "huddle": [791, 115, 795, 1017], "detail": [63, 395],
}
CLIPS = ["c12", "c13", "c14", "c19", "c21", "c22", "c24", "c28", "c30", "c31"]
HAVE = {int(f[:-4]) for f in os.listdir(PH) if f.endswith(".jpg")}
LOOKS = {k: [i for i in L if i in HAVE] for k, L in LOOKS.items()}
LOOKS["clip"] = [c for c in CLIPS if os.path.isdir(os.path.join(CF, c))]

def font(sz):
    return ImageFont.truetype(FONT, sz)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def grade(im):
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.18)

def zoom(img, s):
    if abs(s - 1) < 1e-3: return img
    w, h = img.size; nw, nh = int(w * s), int(h * s)
    big = img.resize((nw, nh), Image.BILINEAR); l, t = (nw - w) // 2, (nh - h) // 2
    return big.crop((l, t, l + w, t + h))

def flash(img, a, col=WHITE):
    return Image.blend(img, Image.new("RGB", img.size, col), a) if a > 0 else img

_ph = {}
def photo_full(i):
    if i not in _ph:
        p = ImageOps.exif_transpose(Image.open(os.path.join(PH, f"{i}.jpg"))).convert("RGB")
        _ph[i] = grade(ImageOps.fit(p, (W, H), centering=(0.5, 0.33)))
    return _ph[i]

_cl = {}
def clip_frames(c):
    if c not in _cl:
        d = os.path.join(CF, c); fs = sorted(os.listdir(d))
        _cl[c] = [os.path.join(d, f) for f in fs]
    return _cl[c]

def clip_frame(c, k):
    fs = clip_frames(c)
    return grade(Image.open(fs[min(k, len(fs) - 1)]).convert("RGB"))

# ---------------------------------------------------------------- timeline helpers
frames = []
cursor = 0.0
def nframes(b0, b1):
    return round(b1 * BEAT * FPS) - round(b0 * BEAT * FPS)
def emit(beats, render):
    global cursor
    n = nframes(cursor, cursor + beats)
    for k in range(n):
        frames.append(render(k, n))
    cursor += beats

# ---------------------------------------------------------------- part A: "2026" draws itself
# Two rows ("20" over "26") so the year fills a vertical frame. Each digit is revealed along its
# own stroke: a geodesic flood from the digit's top, so it reads as being drawn, not wiped.
CELL_W, CELL_H, GAP = 500, 860, 30          # each digit gets its own cell: no overlaps
SIZE = 400
while True:                                  # largest size at which every digit fits its cell
    bb = [font(SIZE + 20).getbbox(c) for c in "2026"]
    if max(b[2] - b[0] for b in bb) > CELL_W or max(b[3] - b[1] for b in bb) > CELL_H: break
    SIZE += 20
f = font(SIZE)
digits = [("2", 0, 0), ("0", 1, 0), ("2", 0, 1), ("6", 1, 1)]
glyph_masks, geo = [], []
for ch, col, row in digits:
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    cx = W // 2 + (-1 if col == 0 else 1) * (CELL_W + GAP) // 2
    cy = H // 2 + (-1 if row == 0 else 1) * (CELL_H + GAP) // 2
    d.text((cx, cy), ch, font=f, fill=255, anchor="mm")
    glyph_masks.append(m)
    # geodesic distance from the stroke's start, on a 1/6-scale grid
    sc = 6; sm = np.array(m.resize((W // sc, H // sc), Image.BILINEAR)) > 100
    ys, xs = np.nonzero(sm)
    if ch == "6":   # a 6 is written from its top-right tail
        start = max(zip(ys, xs), key=lambda p: (-p[0] * 2 + p[1]))
    else:           # 2 and 0 start at the top, left of centre
        start = min(zip(ys, xs), key=lambda p: (p[0] * 2 + p[1] * 0.6))
    dist = np.full(sm.shape, -1, np.int32); dist[start] = 0; q = deque([start])
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < sm.shape[0] and 0 <= nx < sm.shape[1] and sm[ny, nx] and dist[ny, nx] < 0:
                dist[ny, nx] = dist[y, x] + 1; q.append((ny, nx))
    dist = dist.astype(np.float32); mx = dist.max(); dist[dist < 0] = mx + 1
    dmap = Image.fromarray((dist / (mx + 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    geo.append(np.array(dmap).astype(np.float32) / 255.0)
glyph_np = [np.array(m).astype(np.float32) / 255.0 for m in glyph_masks]

# the collage that shows through the digits: a grid of the year's photos, drifting up
allphotos = [i for L in LOOKS.values() for i in L if isinstance(i, int)]
TILE = 270
def make_collage(seed):
    rnd = random.Random(seed); im = Image.new("RGB", (W, H + TILE * 2), BLACK)
    for r in range((H + TILE * 2) // TILE + 1):
        for c in range(W // TILE):
            p = ImageOps.exif_transpose(Image.open(os.path.join(PH, f"{rnd.choice(allphotos)}.jpg"))).convert("RGB")
            im.paste(grade(ImageOps.fit(p, (TILE - 6, TILE - 6), centering=(0.5, 0.35))), (c * TILE + 3, r * TILE + 3))
    return im
collages = [make_collage(s) for s in range(4)]

def year_frame(t_beats, coll_idx, extra_zoom=1.0):
    """Digits revealed up to the schedule at t_beats, filled with collage coll_idx."""
    sched = [(0.0, 2.6), (3.0, 5.6), (6.0, 8.6), (9.0, 11.6)]
    alpha = np.zeros((H, W), np.float32)
    for (a, b), g, gm in zip(sched, geo, glyph_np):
        p = (t_beats - a) / (b - a)
        if p <= 0: continue
        p = min(1.0, ease(p) * 1.02)
        reveal = np.clip((p - g) / 0.025, 0, 1)          # soft leading edge of the stroke
        alpha = np.maximum(alpha, gm * reveal)
    drift = int((t_beats * BEAT) * 22) % TILE
    coll = collages[coll_idx].crop((0, drift, W, drift + H))
    if extra_zoom != 1.0: coll = zoom(coll, extra_zoom)
    a8 = Image.fromarray((alpha * 255).astype(np.uint8))
    out = Image.new("RGB", (W, H), BLACK); out.paste(coll, (0, 0), a8)
    return out

# beats 0-12: digits draw one by one; 12-16: the full year holds, collage swaps on every beat
emit(12, lambda k, n: year_frame(k / (BEAT * FPS), 0))
for b in range(4):
    emit(1, lambda k, n, b=b: flash(year_frame(12 + b + k / (BEAT * FPS), b % 4, 1 + 0.015 * (b + k / n)),
                                   0.35 * max(0, 1 - k / 4) if b else 0))

# ---------------------------------------------------------------- part B: the year, on the beat
# Every cut is chosen to CONTRAST with the one before it (user, 8 Dec 2026: "photos with proper
# contrast between them, so they pop during the transitions"): light after dark, cool after warm,
# colourful after plain, and never two from the same setting in a row. Each photo is used once
# in the main run; only the quarter-beat rush and the strobe may reuse.
SKIP = {72, 75, 66, 573, 574, 521, 576, 1105, 1108, 1113, 1116, 1056, 61, 526, 1128, 515, 370, 865, 866}
LOOK_OF = {i: k for k, L in LOOKS.items() for i in L}
POOL = [i for k, L in LOOKS.items() for i in L]

def first_frame(it):
    return clip_frame(it, 15) if isinstance(it, str) else photo_full(it)
_feat = {}
def feat(it):
    """(brightness, warmth, colourfulness) of the frame as it will be seen."""
    if it not in _feat:
        a = np.asarray(first_frame(it).resize((90, 160))).astype(np.float32)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        luma = (0.299 * r + 0.587 * g + 0.114 * b).mean() / 2.55          # 0-100
        warm = (r - b).mean() / 2.0                                         # + warm, - cool
        rg, yb = r - g, 0.5 * (r + g) - b
        colour = (np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)) / 1.5
        _feat[it] = np.array([luma, warm, colour])
    return _feat[it]
def contrast(a, b):
    fa, fb = feat(a), feat(b)
    return 1.0 * abs(fa[0] - fb[0]) + 1.3 * abs(fa[1] - fb[1]) + 0.8 * abs(fa[2] - fb[2])

used, prev = set(), [None]
def nxt(want_clip=None, allow_reuse=False):
    cands = [it for it in POOL if (allow_reuse or it not in used)
             and (want_clip is None or isinstance(it, str) == want_clip)
             and (prev[0] is None or LOOK_OF.get(it, it) != LOOK_OF.get(prev[0], prev[0]))]
    if not cands:
        cands = [it for it in POOL if want_clip is None or isinstance(it, str) == want_clip]
    if prev[0] is None:
        pick = random.choice(cands)
    else:
        cands.sort(key=lambda it: -contrast(prev[0], it))
        pick = random.choice(cands[:3])      # among the three most contrasting, for variety
    used.add(pick); prev[0] = pick
    return pick

def shot(item, k, n, punch=0.07, fl=0.25):
    if isinstance(item, str):
        base = clip_frame(item, k)
        s = 1 + punch * (1 - ease(k / 4))
    else:
        base = photo_full(item)
        s = 1 + punch * (1 - ease(k / 4)) + 0.05 * (k / max(n, 1))   # slow push through the hold
    return flash(zoom(base, s), fl * max(0, 1 - k / 3))

# bars 4-13: alternate bars of (1,1,1,1/2,1/2) and (1,1,1,1) beats; a class clip once a bar
for bar in range(10):
    for j, dur in enumerate((1, 1, 1, .5, .5) if bar % 2 == 0 else (1, 1, 1, 1)):
        it = nxt(want_clip=True) if (dur == 1 and (bar * 3 + j) % 3 == 1) else nxt(want_clip=False)
        emit(dur, lambda k, n, it=it: shot(it, k, n))
# bar 14: halves; bar 15: quarters, then a strobe to white on the pause before the drop
for _ in range(8):
    it = nxt(want_clip=False); emit(.5, lambda k, n, it=it: shot(it, k, n, 0.10, 0.3))
for _ in range(8):
    it = nxt(want_clip=False, allow_reuse=True); emit(.25, lambda k, n, it=it: shot(it, k, n, 0.12, 0.2))
sn = nframes(cursor, cursor + 2); strobe = [photo_full(nxt(want_clip=False, allow_reuse=True)) for _ in range(sn // 2 + 2)]
emit(2, lambda k, n: flash(zoom(strobe[k // 2], 1 + 0.4 * (k / n) ** 2), (k / n) ** 3))

# ---------------------------------------------------------------- part C: end card on the drop
logo = Image.open(LOGO).convert("RGBA"); logo = logo.resize((620, round(logo.height * 620 / logo.width)), Image.LANCZOS)
def end(k, n):
    img = Image.new("RGB", (W, H), MINT); d = ImageDraw.Draw(img)
    b = k / (BEAT * FPS)
    s = 1 + 0.25 * (1 - ease(k / 6)); lg = logo.resize((int(620 * s), int(logo.height * s)), Image.BILINEAR)
    img.paste(lg, (W // 2 - lg.width // 2, 660 - lg.height // 2), lg)
    if b >= 0.5: d.text((W // 2, 1110), "THANK YOU, 2026", font=font(130), fill=NAVY, anchor="mm")
    if b >= 1.0:
        d.rounded_rectangle((250, 1230, 830, 1350), 22, fill=NAVY)
        d.text((W // 2, 1290), "SEE YOU IN 2027", font=font(74), fill=MINT, anchor="mm")
    if b >= 1.5: d.text((W // 2, 1430), "INVESTINGFORMUMMIES.COM", font=font(46), fill=NAVY, anchor="mm")
    return flash(img, max(0, 1 - k / 6))
emit(4.5, end)

# frame 0 = the finished year, so the WhatsApp / Instagram thumbnail is "2026", not black
frames[0] = year_frame(16, 0)

# ---------------------------------------------------------------- encode
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "pipe:0", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
                      "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)
for fr in frames:
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
print(f"wrote {OUT}  {len(frames)} frames  {len(frames) / FPS:.2f}s  {cursor:g} beats  rc={p.returncode}")
