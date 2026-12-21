#!/usr/bin/env /usr/bin/python3
"""Rebuild every intermediate build_portrait.py needs, from the source files in this repo.

  /usr/bin/python3 prep_media.py [OUT_DIR]        default ~/Developer/ifm-2026-recap-build

Writes OUT/clipframes (full-screen shots), OUT/tiles (the "2026" video tiles, one loop per
video) and OUT/ref_audio.m4a. Then:

  /usr/bin/python3 build_portrait.py ../class-hype-reel/photos OUT/clipframes OUT/tiles OUT/silent.mp4

Written 9 Dec 2026 after the scratch copies were cleared at lock time; recovers the exact v10
choices. Built outside ~/Documents on purpose (iCloud + thousands of small jpgs, see CLAUDE.md).

Cartoons (user, 9 Dec): the AI animations are 16:9; a 9:16 fill-crop showed only their middle
third, so each is shown whole on a 9:16 page of its own white background (page()), never cropped.
"""
import json, os, re, shutil, subprocess, sys
import numpy as np

os.environ["PATH"] = "/opt/homebrew/bin:" + os.environ["PATH"]
R = "/Users/lollyg/Documents/investing for Mummies/"
V, A, HRA = R + "deliverables/videos/", R + "ai-generations-aug2026/", R + "highlight-reel-assets/"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Developer/ifm-2026-recap-build")
REF = "/Users/lollyg/Library/CloudStorage/Dropbox/My Mac (Adityas-MacBook-Pro.local)/Downloads/reel_Dgp-HW4BIrs.mp4"
CF, TD = f"{OUT}/clipframes", f"{OUT}/tiles"

def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def probe(p, k): return subprocess.run(["ffprobe", "-v", "error", "-show_entries", k, "-of", "csv=p=0", p],
                                       capture_output=True, text=True).stdout.strip()
def dur(p): return float(probe(p, "format=duration"))
def size(p): return tuple(map(int, probe(p, "stream=width,height").split("\n")[0].split(",")[:2]))
def fresh(d): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
FILL = "fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
def FIT(w, h, blur, pre="", dim=-0.08):
    """Whole frame visible, centred, over a blurred, dimmed cover of itself."""
    return (f"fps=30,{pre}split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"boxblur={blur},eq=brightness={dim}[bg];[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
def shot(name, src, st, t, flt):
    o = f"{CF}/{name}"; fresh(o)
    ff("-ss", f"{st:.2f}", "-i", src, "-t", str(t), "-filter_complex", flt, "-q:v", "3", f"{o}/%03d.jpg")
def tile(name, src, st, landscape=None):
    o = f"{TD}/{name}"; fresh(o)
    if landscape is None: w, h = size(src); landscape = w > h
    flt = FIT(240, 320, 12, "crop=iw*0.62:ih,") if landscape else FILL.format(w=240, h=320)
    ff("-ss", f"{st:.2f}", "-i", src, "-t", "4.2", "-filter_complex", flt, "-q:v", "4", f"{o}/%03d.jpg")

os.makedirs(OUT, exist_ok=True)
ff("-i", REF, "-vn", "-c:a", "copy", f"{OUT}/ref_audio.m4a")

# ---------------------------------------------------------------- full-screen shots
# animations: same moments as v10, now shown whole (FIT) instead of centre-cropped
ANIM = {"x_ai_tree": (A + "sapling growing into tree with coins.mp4", .75),
        "x_ai_piggy": (A + "Piggy Bank (seedance).mp4", .70),
        "x_nr_twinkle": (V + "nursery-rhymes/twinkle-twinkle-little-sip-v2.mp4", .45)}
KEEP_W = {"x_ai_tree": .62, "x_ai_piggy": .66, "x_ai_monster": 1.0, "x_ai_mother": .66}   # cartoon's width, by eye
def page(k, p, st, keep, t=1.6, speed=""):
    """Cartoon drawn on white: keep its full height and the given share of width, fill the rest of
    the 9:16 page with its own background colour, edges blended so no seam shows."""
    from PIL import Image
    o = f"{CF}/{k}"; fresh(o)
    ff("-ss", f"{st:.2f}", "-i", p, "-t", str(t), "-vf", f"{speed}fps=30,crop=iw*{keep}:ih,scale=1080:-2:flags=lanczos", "-q:v", "2", f"{o}/%03d.jpg")
    fs = sorted(os.listdir(o)); first = np.asarray(Image.open(f"{o}/{fs[0]}").convert("RGB")).astype(float)
    hh = first.shape[0]; y0 = (1920 - hh) // 2; fe = 160
    top = np.median(first[:8], axis=0); bot = np.median(first[-8:], axis=0)        # per-column edge colour
    for e in (top, bot):                          # where the drawing itself touches the edge, use plain background
        m = np.median(e, axis=0); e[np.abs(e - m).max(axis=1) > 6] = m
    t = np.linspace(0, 1, 1920)[:, None, None]
    bgc = np.where(t < 0.5, top[None], bot[None]) * 1.0                            # top half = top edge, bottom = bottom edge
    ramp = np.ones(hh); ramp[:fe] = np.linspace(0, 1, fe) ** 1.5; ramp[-fe:] = np.linspace(1, 0, fe) ** 1.5
    for f in fs:
        fr = np.asarray(Image.open(f"{o}/{f}").convert("RGB")).astype(float)
        canvas = bgc.copy(); band = canvas[y0:y0 + hh]
        canvas[y0:y0 + hh] = fr * ramp[:, None, None] + band * (1 - ramp[:, None, None])
        Image.fromarray(canvas.clip(0, 255).astype(np.uint8)).save(f"{o}/{f}", quality=92)
# monster: the stuffed-cheeks chewing at 6.8-7.8 s, real speed, so the chewing reads (user, 21 Dec)
page("x_ai_monster", A + "Inflation Monster - IFM branded.mp4", 6.8, 1.0, 1.0)
for k, (p, fr) in ANIM.items():
    d = dur(p); w, h = size(p); st = min(d * fr, max(0, d - 1.7))
    if w > h: page(k, p, st, KEEP_W[k])
    else: shot(k, p, st, 1.6, FILL.format(w=1080, h=1920))
# the animated part only, sped up to play out inside its slot (user, 9 Dec): (start, end, frames on screen)
def sp(st, en, n): return f"setpts=(PTS-STARTPTS)*{n / 30 / (en - st):.4f},"
D = os.path.expanduser("~/Desktop/HG presentation/")
# Supermom as a 3x3 grid (user, 21 Dec: "split the women animation into 9 separate tiles, each showing
# some movement of the lady holding child and hands doing diff tasks"). Each tile is a 9:16 crop of one
# part, playing the 2.6 s around the moment that part appears, at 1.5x, over the 52-frame slot.
SM = D + "Supermom-icon-Flow-12s-v2.mp4"
SM_TILES = [  # (src x, y, w) in the 1280x720 source, tile h = w*16/9; source start second
    (340, 40, 170, 4.3),  (535, 40, 170, 5.6),  (770, 30, 170, 0.6),    # plant, face + spatula, books
    (350, 260, 170, 3.4), (520, 150, 250, 0.0), (780, 200, 170, 0.8),   # spatulas, groceries + baby, laptop
    (330, 380, 160, 8.6), (470, 325, 220, 0.2), (780, 380, 170, 2.4)]   # coins, dancing dress, broom
SM_N = 52
def supermom_grid():
    from PIL import Image
    o = f"{CF}/x_supermom"; fresh(o); tw, th, g = 354, 629, 9
    tiles = []
    for j, (x, y, w, st) in enumerate(SM_TILES):
        h = round(w * 16 / 9); y = min(y, 720 - h); d = f"{OUT}/_sm{j}"; fresh(d)
        ff("-ss", f"{st:.2f}", "-i", SM, "-t", "2.7", "-vf", f"crop={w}:{h}:{x}:{y},setpts=(PTS-STARTPTS)/1.5,fps=30,"
           f"scale={tw}:{th}:flags=lanczos", "-frames:v", str(SM_N), "-q:v", "2", f"{d}/%03d.jpg")
        fs = sorted(os.listdir(d)); tiles.append([f"{d}/{f}" for f in fs] + [f"{d}/{fs[-1]}"] * (SM_N - len(fs)))
    for k in range(SM_N):
        cv = Image.new("RGB", (1080, 1920), (255, 255, 255))
        for j in range(9):
            if k < j * 2: continue                                   # tiles land one by one, 2 frames apart
            cv.paste(Image.open(tiles[j][k]), (g + (j % 3) * (tw + g), g + (j // 3) * (th + g) - 1))
        cv.save(f"{o}/{k + 1:03d}.jpg", quality=92)
    for j in range(9): shutil.rmtree(f"{OUT}/_sm{j}")
supermom_grid()
page("x_jar_needs", D + "50pct needs jar.mp4", 0.4, 1.0, 5.8, sp(0.4, 6.2, 28))          # empty -> full
# emergency bucket removed (user, 21 Dec)
p = A + "Snowball 20 years.mp4"                                                          # 5 -> 20 years
shot("x_snowball", p, 4.5, 5.0, sp(4.5, 9.5, 40) + FIT(1080, 1920, 40, "crop=iw*0.46:ih:iw*0.3:0,", -0.05))
# Hidden Fortunes as a still of the game screen + title (user, 9 Dec: "could be a static photo")
o = f"{CF}/x_gr_hidden"; fresh(o); ff("-ss", "6.5", "-i", V + "game-reels/hidden-15s.mp4", "-frames:v", "1", "-q:v", "2", f"{o}/001.jpg")
# game teasers: landscape screen recordings, middle 62% kept so the UI is readable, centred
GAME = "crop=iw*0.62:ih,"
shot("x_te_kbc", V + "game-teasers/kbc-teaser.mp4", 3.4, 1.6, FIT(1080, 1920, 40, GAME, -0.1))
p = V + "game-teasers/stockrush-teaser.mp4"; shot("x_te_stock", p, dur(p) * 0.6, 1.6, FIT(1080, 1920, 40, GAME, -0.1))
# Hiral + orbiting logos opens the slideshow; crop drops the sample label baked into the bottom
shot("x_orbit", V + "effects-samples/43-orbit.mp4", 0.5, 1.75, "fps=30,crop=561:998:(iw-561)/2:0,scale=1080:1920:flags=lanczos")
HERE_SRC = os.path.dirname(os.path.abspath(__file__)) + "/src/"
# effect 102 floor-type words around Hiral (user, 21 Dec), built by fx-build/pipeline with src/e102w.py;
# 0.3-2.9 s played over the 60-frame slot at 10.1-12.1 s
shot("x_floor_words", HERE_SRC + "floor-words-fx102.mp4", 0.3, 2.0, sp(0.3, 2.9, 60) + "fps=30")
# class clips
for k, p, fr, t in [("c12", "v8209.mov", .4, 1.2), ("c19", "mummies/clips/m06.mov", .4, 1.2),
                    ("c22", "mummies/clips/m09.mov", .4, 1.2), ("c28", "mummies/clips/m15.mov", .4, 1.2),
                    ("c31", "mummies/clips/m18.mp4", .4, 1.2), ("c17", "mummies/clips/m04.mov", .4, 1.5)]:
    p = HRA + p; d = dur(p); st = max(0, d * fr - (0.3 if t == 1.2 else 0))
    shot(k, p, st, t, FILL.format(w=1080, h=1920))

# ---------------------------------------------------------------- "2026" tiles: one loop per video
# Hiral's IG reels (catalogue previews) + effect samples: the liveliest cut-free 4 s of each
H_REELS = "1144 1146 1149 1150 1152 1185 1187 216 271 325 327 330 332 334 367 374 630 634 648 649 650 651 653 655 657 690 741 742 743 750".split()
FX = {"fx05": "05-spotlight", "fx18": "18-cover-star", "fx21": "21-pastel-word", "fx38": "38-led-sign", "fx45": "45-backdrop-word"}
def liveliest(p):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", "fps=6,scale=48:64", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 64, 48, 3).astype(float)
    mot = np.r_[0, np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3))]
    rg = a[..., 0] - a[..., 1]; yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    col = np.sqrt(rg.std(axis=(1, 2)) ** 2 + yb.std(axis=(1, 2)) ** 2); cut = mot > 40
    best, bi = -1, 0
    for i in range(0, len(a) - 25):
        if cut[i + 1:i + 25].any(): continue
        sc = mot[i:i + 25].mean() * 2 + col[i:i + 25].mean() * 0.3
        if sc > best: best, bi = sc, i
    return bi / 6
srcs = {f"r{n}": R + f"CLAUDE/content/clips/IFM-{n}.mp4" for n in H_REELS}
srcs.update({k: V + f"effects-samples/{f}.mp4" for k, f in FX.items()})
for k, p in srcs.items(): tile(k, p, liveliest(p))
# four colourful IFM animations / game reels (as cut for v5-v10)
def frac(p, j, n):
    d = dur(p); st = d * (0.15 + 0.7 * j / max(n - 1, 1)) if n > 1 else max(0, d * 0.3)
    return min(st, max(0, d - 4.3))
for k, p, j in [("ai_hmv1_1", A + "HiralMV_01-A_202608261929.mp4", 1), ("banner_1", V + "banner-unfurl/IFM-banner-unfurl-nov-batch-v4.mp4", 1),
                ("gr_bbf_0", V + "game-reels/bbf-15s.mp4", 0)]:
    d = dur(p); tile(k, p, frac(p, j, 3 if d > 20 else 2 if d > 9 else 1))
p = V + "explainers/IFM-compounding-coins-v2.mp4"; tile("ex_coins_0", p, min(dur(p) * 0.15, max(0, dur(p) - 4.3)))

# full animations inside "2026" (user, 9 Dec): each plays start to finish from the moment its digit draws
# on, so a tile holds the whole animated window; build_portrait.py stretches it to fit (an_ = play once)
def anim_tile(name, src, st, en, keep, scene=False):
    from PIL import Image
    o = f"{TD}/{name}"; fresh(o)
    vf = (f"fps=30,crop=iw*{keep}:ih,scale=240:320:force_original_aspect_ratio=increase,crop=240:320" if scene
          else f"fps=30,crop=iw*{keep}:ih,scale=240:-2:flags=lanczos")
    ff("-ss", f"{st:.2f}", "-i", src, "-t", f"{en - st:.2f}", "-vf", vf, "-q:v", "3", f"{o}/%03d.jpg")
    if scene: return
    fs = sorted(os.listdir(o)); last = np.asarray(Image.open(f"{o}/{fs[-1]}").convert("RGB")).astype(float)
    bg = np.median(np.concatenate([last[:4].reshape(-1, 3), last[-4:].reshape(-1, 3)]), axis=0)
    hh = last.shape[0]; y0 = (320 - hh) // 2
    for f in fs:
        c = np.empty((320, 240, 3)); c[:] = bg
        c[y0:y0 + hh] = np.asarray(Image.open(f"{o}/{f}").convert("RGB"))
        Image.fromarray(c.astype(np.uint8)).save(f"{o}/{f}", quality=92)
HG = os.path.expanduser("~/Desktop/HG presentation/")
anim_tile("an_jar_wants", HG + "30pct wants jar.mp4", 0.5, 6.0, 1.0)
anim_tile("an_jar_savings", HG + "20pct savings jar.mp4", 0.5, 6.0, 1.0)
anim_tile("an_bucket_stab", HG + "stability bucket animation.mp4", 0.2, 3.0, 1.0)
anim_tile("an_bucket_growth", HG + "growth bucket animation.mp4", 0.2, 3.0, 1.0)
anim_tile("an_stock_overload", HG + "stock-overload-animation.mp4", 0.0, 5.5, 0.6, scene=True)
anim_tile("an_compound", A + "compounding .mp4", 1.5, 8.0, 0.5)

bad = [d for d in os.listdir(TD) if len(os.listdir(f"{TD}/{d}")) < 60] + [d for d in os.listdir(CF) if len(os.listdir(f"{CF}/{d}")) < 30]
print(f"{len(os.listdir(CF))} shots, {len(os.listdir(TD))} tiles -> {OUT}", "SHORT: " + " ".join(bad) if bad else "")
