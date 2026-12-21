#!/usr/bin/env /usr/bin/python3
"""IFM 2026 recap — PORTRAIT (1080x1920) version of the exact remake (build_exact.py).

  /usr/bin/python3 build_portrait.py <photo_dir> <portrait_clipframes_dir> <tiles_dir> <out.mp4>

Same timing, cuts, pop-ins, glow and sticker as the reference. Changed on the user's note
(8 Dec 2026): inside the "2026" digits the fill is a grid of small class-video thumbnails that
PLAY in place, not photo cards jumping around. tiles_dir: one folder per loop of 240x320 jpgs.

Matched to the reference frame by frame (measured 8 Dec 2026): 1920x1080, 30 fps, 897 frames
(29.9 s); "2026" in one row on black, each digit drawn on at the reference's frames with a
collage of photo cards inside; then the reference's 53 hard cuts at the same frames, photo
cards popping in over two shots, one more over a third, a blurred glow dissolve at frame 453,
and a sticker moment at 819. The reference's own audio is laid on afterwards.

Media order: every cut contrasts with the one before (brightness, warmth, colour) and two
shots from the same setting never touch (user, 8 Dec 2026).
"""
import os, random, subprocess, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS, TOTAL = 1080, 1920, 30, 897
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "flagship-course", "next-batch-flash", "fonts", "Anton-Regular.ttf")
LOGO = os.path.join(HERE, "..", "flagship-course", "next-batch-flash", "logo.png")
PH, CF, TD, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
random.seed(2026)
BLACK, WHITE = (0, 0, 0), (255, 255, 255)

# ---------------------------------------------------------------- the reference, measured
DIGIT_FRAMES = [(8, 32), (65, 95), (119, 142), (175, 200)]          # draw-on start/end per digit
# The reference does NOT draw smoothly: each digit jumps forward on a hit in the music and holds
# between hits (user, 8 Dec: "the 2 is forming slowly with the sound"). Measured from the
# reference's per-digit fill: (frame, fraction of the digit drawn).
DIGIT_STEPS = [
    [(8, .20), (13, .39), (19, .63), (23, .73), (27, .96), (32, 1.0)],
    [(65, .21), (70, .32), (75, .47), (79, .64), (82, .75), (87, .95), (95, 1.0)],
    [(119, .23), (124, .34), (130, .44), (134, .66), (137, .85), (142, 1.0)],
    [(175, .09), (186, .31), (189, .46), (193, .65), (195, .80), (197, .91), (200, 1.0)],
]
def step_level(steps, f):
    """Hold the last step's level; snap to each new step over 2 frames."""
    prev = 0.0
    for t, lv in steps:
        if f < t: return prev
        if f < t + 2: return prev + (lv - prev) * (f - t + 1) / 2
        prev = lv
    return prev
DIGIT_CX = [300, 780, 300, 780]; DIGIT_CYS = [500, 500, 1320, 1320]; DIGIT_H = 760   # "20" over "26"
# opening cuts slowed (user, 8 Dec): the reference's 5-6 frame flurry is now ~one shot per beat
CUTS = [230, 279,   # 230-279: the orbit shot, held 1.6 s (user, 9 Dec)
         290, 304, 342, 353, 364, 401, 410, 419, 431, 438, 453, 462, 478, 492, 506, 518, 533, 548, 575, 589, 603, 616, 631, 645,
        660, 673, 686, 702, 714, 728, 740, 754, 769, 784, 798, 811, 825, 839, 851, 867, 881, TOTAL]
# the four animations the user picked (9 Dec) get fixed slots; snowball and jar get a doubled beat so
# their animation (5 -> 20 years, empty -> full) plays out
for c in (353, 492, 616): CUTS.remove(c)
# v15 (user, 21 Dec): Supermom becomes a 3x3 grid held 401-453 (the beats inside it land its tiles),
# snowball gets 40 frames, the monster 29 so it can chew, the emergency bucket is gone
for c in (342, 410, 419, 431, 438, 506, 686): CUTS.remove(c)
# 10.1-12.1 s: effect 102, class words slam onto the floor around Hiral (user, 21 Dec); the tree moves to 462
FORCE = {279: "x_te_stock", 290: "x_ai_piggy", 304: "x_floor_words", 364: 80, 462: "x_ai_tree",
         401: "x_supermom", 478: "x_snowball", 518: "x_te_kbc", 548: "x_gr_hidden", 603: "x_jar_needs",
         645: "x_nr_twinkle", 673: "x_ai_monster"}
# a group photo (80, the whole batch standing together), four flat cards cut in one by one on a diagonal from top right to bottom left, each
# overlapping the last: the reference's pattern and timing (cards at +9, +16, +23, +30 frames)
DIAG = [(790, 400), (630, 740), (450, 1080), (290, 1420)]; CW, CH = 500, 370
def _diag(a): return [(a + t, (x - CW // 2, y - CH // 2, x + CW // 2, y + CH // 2)) for t, (x, y) in zip((9, 16, 23, 30), DIAG)]
POPS = {364: _diag(364)}

GLOW_AT = 453            # Colmar -> bar: blurred, brightened dissolve over 9 frames
STICKER_AT = (811, 819)  # shot start, frame the sticker lands

# ---------------------------------------------------------------- media
LOOKS = {   # faces + Hiral with the group (user, 8 Dec); adults only; one of each near-duplicate
    "lounge": [80, 102, 106, 112, 517],   # 773 ~ 80, 1130 ~ 102: near-duplicates out (9 Dec)
    "cert": [363, 1155, 1153, 365, 865, 1158, 1161, 362, 1217],   # 1217 = Nov batch (9 Dec)
    "board": [3, 167, 192, 809, 855, 91],   # 834 ~ 167 out (9 Dec)
    "red": [1028, 1041, 1114, 1108],
    "green": [645],                       # 1116 / 1056 were near-duplicates of 645
    "goa": [253, 252, 1010],               # 1012 ~ 253 out (9 Dec)
    "eo": [337, 501, 503, 869],
    "huddle": [790, 110, 1017],
    "solo": [522, 576, 69],
}
HAVE = {int(f[:-4]) for f in os.listdir(PH) if f.endswith(".jpg")}
LOOKS = {k: [i for i in L if i in HAVE] for k, L in LOOKS.items()}
# colour from outside the classroom (user, 8 Dec): our own reels, game reels and animations
COLOUR = [c for c in sorted(os.listdir(CF)) if c.startswith("x_")]
CLASS = [c for c in ["c12", "c17", "c19", "c22", "c28", "c31"] if os.path.isdir(os.path.join(CF, c))]
CLIPS = COLOUR + CLASS
LOOKS["anim"] = COLOUR; LOOKS["classclip"] = CLASS; LOOKS["clip"] = CLIPS
LOOK_OF = {i: k for k, L in LOOKS.items() if k != "clip" for i in L}
# certificates close the reel (user, 9 Dec): the last 9 shots before the logo are all graduations,
# ending on the newest batch (1217, Nov) right before the tree logo
CERTS = [i for i in LOOKS["cert"] if i in HAVE]
CERT_LAST = 1217
CERT_WALL = []
PHOTOS = [i for k, L in LOOKS.items() if k not in ("clip", "anim", "classclip", "cert") for i in L]

def font(sz): return ImageFont.truetype(FONT, sz)
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def grade(im): return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.15)
def zoom(img, s):
    if abs(s - 1) < 1e-3: return img
    w, h = img.size; nw, nh = int(w * s), int(h * s)
    big = img.resize((nw, nh), Image.BILINEAR); l, t = (nw - w) // 2, (nh - h) // 2
    return big.crop((l, t, l + w, t + h))

_raw = {}
def raw(i):
    if i not in _raw:
        _raw[i] = ImageOps.exif_transpose(Image.open(os.path.join(PH, f"{i}.jpg"))).convert("RGB")
    return _raw[i]
_full = {}
def photo_full(i):
    if i not in _full: _full[i] = grade(ImageOps.fit(raw(i), (W, H), centering=(0.5, 0.36)))
    return _full[i]
def card(i, w, h):
    return grade(ImageOps.fit(raw(i), (w, h), centering=(0.5, 0.36)))
_cl = {}
def clip_frame(c, k):
    if c not in _cl: _cl[c] = sorted(os.listdir(os.path.join(CF, c)))
    fs = _cl[c]; return grade(Image.open(os.path.join(CF, c, fs[min(k, len(fs) - 1)])).convert("RGB"))

def first_frame(it): return clip_frame(it, 15) if isinstance(it, str) else photo_full(it)
_feat = {}
def feat(it):
    if it not in _feat:
        a = np.asarray(first_frame(it).resize((90, 160))).astype(np.float32)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        luma = (0.299 * r + 0.587 * g + 0.114 * b).mean() / 2.55
        warm = (r - b).mean() / 2.0
        rg, yb = r - g, 0.5 * (r + g) - b
        colour = (np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)) / 1.5
        _feat[it] = np.array([luma, warm, colour])
    return _feat[it]
def contrast(a, b):
    fa, fb = feat(a), feat(b)
    return abs(fa[0] - fb[0]) + 1.3 * abs(fa[1] - fb[1]) + 0.8 * abs(fa[2] - fb[2])

# ---------------------------------------------------------------- shot plan
shots = [(CUTS[i], CUTS[i + 1]) for i in range(len(CUTS) - 1)]
# the longest shots (and the ones carrying pop-ins) get the class clips: the reference's are video
by_len = sorted(range(len(shots)), key=lambda i: -(shots[i][1] - shots[i][0]))
CERT_SLOTS = [i for i, (a, b) in enumerate(shots) if a < 825][-len(CERTS):]
clip_slots = (set(by_len[:len(CLIPS) + len(CERTS)]) | {i for i, s in enumerate(shots) if s[0] in POPS}) - set(CERT_SLOTS)
used, prev, plan = set(), None, []
OPENER = "x_orbit" if "x_orbit" in CLIPS else None      # Hiral + orbiting logos opens the slideshow
for i, (a, b) in enumerate(shots):
    if i == 0 and OPENER:
        used.add(OPENER); prev = OPENER; plan.append(OPENER); continue
    if a in FORCE and (FORCE[a] in CLIPS or FORCE[a] in PHOTOS):
        used.add(FORCE[a]); prev = FORCE[a]; plan.append(FORCE[a]); continue
    if i in CERT_SLOTS:
        if i == CERT_SLOTS[-1] and CERT_LAST in CERTS: pick = CERT_LAST
        else:
            cands = [c for c in CERTS if c not in used and c != CERT_LAST]
            cands.sort(key=lambda it: -contrast(prev, it)); pick = cands[0]
        used.add(pick); prev = pick; plan.append(pick); continue
    open_left = len([j for j, s in enumerate(shots) if j >= i and s[0] < 825 and j not in CERT_SLOTS and s[0] not in FORCE])
    clips_left = len([c for c in CLIPS if c not in used and c not in FORCE.values()])
    want_clip = clips_left > 0 and (i in clip_slots or clips_left >= open_left)   # every clip lands before the logo
    cands = [it for it in (CLIPS if want_clip else PHOTOS) if it not in used and it not in FORCE.values()
             and (prev is None or LOOK_OF.get(it) != LOOK_OF.get(prev))]
    if not cands: cands = [it for it in PHOTOS if it not in used] or PHOTOS
    if FORCE.get(shots[i + 1][0] if i + 1 < len(shots) else -1) in LOOKS["anim"]:      # no two cartoons back to back
        cands = [it for it in cands if LOOK_OF.get(it) != "anim"] or \
                [it for it in PHOTOS if it not in used and LOOK_OF.get(it) != LOOK_OF.get(prev)]
        if prev is not None: cands.sort(key=lambda it: -contrast(prev, it))
    if prev is not None: cands.sort(key=lambda it: -contrast(prev, it))
    pick = random.choice(cands[:3]) if prev is not None else random.choice(cands)
    used.add(pick); prev = pick; plan.append(pick)
# pop-in cards and their base are group / classroom photos only, never Hiral alone (user, 21 Dec)
GROUP_LOOKS = ("lounge", "huddle", "goa", "green")   # board/red = Hiral teaching: out
_left = {k: [i for i in L if i not in used and i not in CERT_WALL] for k, L in LOOKS.items() if k in GROUP_LOOKS}
spare = []                                                       # pop-in cards: never a repeat, and
while any(_left.values()):                                       # round-robin so one shot's cards
    for k in list(_left):                                        # come from different rooms
        if _left[k]: spare.append(_left[k].pop(0))
assert sum(len(v) for v in POPS.values()) <= len(spare), "not enough unique photos"
assert len(set(plan)) == len(plan), "repeat in shot plan"
_all = [x for x in plan if not isinstance(x, str)] + spare[:sum(len(v) for v in POPS.values())]
assert all(c in plan for c in CERTS), "a certificate photo was left out"
assert len(set(_all)) == len(_all), "a photo would appear twice"

# ---------------------------------------------------------------- "2026": glyphs and stroke order
DIGIT_W = 410                                 # the reference's digits are tall and narrow (0.43:1)
F = font(1000)
glyph, geo = [], []
for ch, cx, cy in zip("2026", DIGIT_CX, DIGIT_CYS):
    g = Image.new("L", (900, 1300), 0); ImageDraw.Draw(g).text((450, 650), ch, font=F, fill=255, anchor="mm")
    g = g.crop(g.getbbox()).resize((DIGIT_W, DIGIT_H), Image.LANCZOS)
    m = Image.new("L", (W, H), 0); m.paste(g, (cx - DIGIT_W // 2, cy - DIGIT_H // 2))
    sc = 6; sm = np.array(m.resize((W // sc, H // sc), Image.BILINEAR)) > 100
    ys, xs = np.nonzero(sm)
    start = (max(zip(ys, xs), key=lambda p: (-p[0] * 2 + p[1])) if ch == "6"
             else min(zip(ys, xs), key=lambda p: (p[0] * 2 + p[1] * 0.6)))
    dist = np.full(sm.shape, -1, np.int32); dist[start] = 0; q = deque([start])
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < sm.shape[0] and 0 <= nx < sm.shape[1] and sm[ny, nx] and dist[ny, nx] < 0:
                dist[ny, nx] = dist[y, x] + 1; q.append((ny, nx))
    dist = dist.astype(np.float32); mx = dist.max(); dist[dist < 0] = mx + 1
    geo.append(np.array(Image.fromarray((dist / (mx + 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255.0)
    glyph.append(np.array(m).astype(np.float32) / 255.0)

# video thumbnails: a brick grid of small tiles, each one a class clip playing in place
TILES = sorted(d for d in os.listdir(TD) if os.path.isdir(os.path.join(TD, d)))
TW, TH, GAP = 172, 228, 8
_tf = {}
def tile_frames(d):
    if d not in _tf:
        fs = sorted(os.listdir(os.path.join(TD, d)))
        _tf[d] = [grade(Image.open(os.path.join(TD, d, x)).convert("RGB").resize((TW, TH), Image.BILINEAR)) for x in fs]
    return _tf[d]
# Every tile that shows inside a digit gets its OWN video (user, 9 Dec: "videos are repeating in
# the 2026"). Cells are ranked by how much digit they hold; the visible ones take distinct loops,
# and only slivers (<12% digit) borrow a loop, from the far side of the frame.
UNION = np.max(np.stack(glyph), axis=0)
y0 = DIGIT_CYS[0] - DIGIT_H // 2 - 20; y1 = DIGIT_CYS[2] + DIGIT_H // 2 + 20
cells, r = [], 0
for y in range(y0, y1, TH + GAP):
    off = -(TW // 2) * (r % 2)
    for x in range(off, W, TW + GAP):
        cov = UNION[max(y, 0):min(y + TH, H), max(x, 0):min(x + TW, W)].mean()
        if cov > 0.005: cells.append((cov, x, y))
    r += 1
cells.sort(reverse=True)
rnd = random.Random(7); pool = [t for t in TILES if not t.startswith("an_")]; rnd.shuffle(pool)
pool = [t for t in TILES if t.startswith("an_")] + pool        # full animations take the most visible cells
GRID, main = [], [c for c in cells if c[0] >= 0.12]
assert len(main) <= len(pool), f"{len(main)} visible tiles but only {len(pool)} distinct videos"
for (cov, x, y), d in zip(main, pool):
    GRID.append((x, y, d, rnd.randint(0, 90)))
def _near(g, h): return abs(g[0] - h[0]) < TW * 1.6 and abs(g[1] - h[1]) < TH * 1.6
for _ in range(400):                                   # same-shoot tiles (fx = one red-skirt shoot) apart
    bad = [i for i, g in enumerate(GRID) if g[2][:2] in ("fx", "an") and
           any(j != i and h[2][:2] == g[2][:2] and _near(g, h) for j, h in enumerate(GRID))]
    if not bad: break
    i = bad[0]; j = rnd.randrange(len(GRID))
    gi, gj = GRID[i], GRID[j]; GRID[i] = (gi[0], gi[1], gj[2], gi[3]); GRID[j] = (gj[0], gj[1], gi[2], gj[3])
for cov, x, y in cells[len(main):]:
    far = max(GRID, key=lambda g: (g[0] - x) ** 2 + (g[1] - y) ** 2)
    GRID.append((x, y, far[2], rnd.randint(0, 90)))
print(f"tiles: {len(main)} distinct + {len(cells) - len(main)} slivers, from {len(pool)} videos")
# an_ tiles play their whole animation ONCE, from the frame their digit starts drawing to just before
# the cut, then hold the finished state (user, 9 Dec: "so the full animation can be played")
def _digit_start(x, y):
    cov = [g[max(y, 0):min(y + TH, H), max(x, 0):min(x + TW, W)].mean() for g in glyph]
    return DIGIT_FRAMES[int(np.argmax(cov))][0]
AN_START = {(x, y): _digit_start(x, y) for x, y, d, o in GRID if d.startswith("an_")}
AN_END = CUTS[0] - 8
def tilewall(f):
    im = Image.new("RGB", (W, H), (12, 12, 12))
    for x, y, d, o in GRID:
        fr = tile_frames(d); n = len(fr)
        if d.startswith("an_"):
            s0 = AN_START[(x, y)]; im.paste(fr[int(np.clip((f - s0) / (AN_END - s0), 0, 1) * (n - 1))], (x, y)); continue
        k = (f + o) % (2 * n - 2)
        im.paste(fr[k if k < n else 2 * n - 2 - k], (x, y))          # ping-pong so loops never jump
    return im

def intro(f):
    alpha = np.zeros((H, W), np.float32)
    for steps, g, gm in zip(DIGIT_STEPS, geo, glyph):
        v = step_level(steps, f)
        if v <= 0: continue
        reveal = np.clip((min(1.0, v * 1.02) - g) / 0.025, 0, 1)
        alpha = np.maximum(alpha, gm * reveal)
    out = Image.new("RGB", (W, H), BLACK)
    out.paste(tilewall(f), (0, 0), Image.fromarray((alpha * 255).astype(np.uint8)))
    return out

# ---------------------------------------------------------------- render
logo = Image.open(LOGO).convert("RGBA"); logo = logo.resize((300, round(logo.height * 300 / logo.width)), Image.LANCZOS)
def base_frame(it, k, n, si=0):
    if isinstance(it, str): return clip_frame(it, k)
    t = ease(k / max(n - 1, 1))                                     # stills never sit dead: alternate
    return zoom(photo_full(it), 1.0 + 0.07 * (t if si % 2 == 0 else 1 - t))   # push-in / pull-out

def framed(i, w, h, tilt):
    """Pop-in card: photo in a white border with a soft shadow, slightly tilted."""
    bw = 12; ph = card(i, w - 2 * bw, h - 2 * bw)
    c = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("L", (w + 60, h + 60), 0); ImageDraw.Draw(sh).rectangle((34, 38, 34 + w, 38 + h), fill=120)
    c.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)))
    c.paste((255, 255, 255, 255), (30, 30, 30 + w, 30 + h)); c.paste(ph, (30 + bw, 30 + bw))
    return c.rotate(tilt, resample=Image.BICUBIC, expand=True)
POP_SCALE = [0.55, 0.88, 1.06, 1.0]                                 # quick overshoot, then settle

p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "pipe:0", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
                      "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)
for f in range(CUTS[0]):
    p.stdin.write(intro(f).tobytes())
pop_cards = {}
for si, ((a, b), it) in enumerate(zip(shots, plan)):
    n = b - a
    if a in POPS:
        src = spare
        pop_cards[a] = [(t, box, card(src.pop(0), box[2] - box[0], box[3] - box[1]).convert("RGBA"))
                        for j, (t, box) in enumerate(POPS[a])]
    for k in range(n):
        f = a + k
        img = base_frame(it, k, n, si)
        # zoom punch on the beat at 15 s (replaces the blurred glow dissolve, which read as mush)
        if b == GLOW_AT and k >= n - 4: img = zoom(img, 1.0 + 0.32 * ((k - (n - 4) + 1) / 4) ** 2)
        if a == GLOW_AT and k < 6: img = zoom(img, 1.0 + 0.32 * (1 - ease((k + 1) / 6)))
        for t, box, c in pop_cards.get(a, []):
            if f < t: continue
            sc = 1.0                                                # flat, instant: as the reference
            cc = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.BILINEAR)
            cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
            img.paste(cc, (cx - cc.width // 2, cy - cc.height // 2), cc)
        if a == STICKER_AT[0] and f >= STICKER_AT[1]:
            img.paste(logo, (60, 230), logo)
        p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
print(f"wrote {OUT}  {TOTAL} frames  {TOTAL / FPS:.2f}s  shots={len(shots)}  rc={p.returncode}")
print("plan:", " ".join(str(x) for x in plan))
