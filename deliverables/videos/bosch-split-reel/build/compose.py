#!/usr/bin/env /usr/bin/python3
"""Compose the Bosch 'one share becomes 20' reel (style: Gold Toybox).
  compose.py stills 39,146,...   -> chk/fNNNNN.jpg
  compose.py audio mix.wav
  compose.py video out.mp4       -> full render with audio
A segment is one continuous range of one take, so picture and voice stay in sync by construction."""
import cv2, json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FF = "/opt/homebrew/bin/ffmpeg"
TL = json.load(open(os.path.join(HERE, "tl.json"))); FACES = json.load(open(os.path.join(HERE, "faces.json")))
W, H, BAND = 1080, 1920, 860
# layout -> (face-box height on canvas, face-centre y on canvas, push over the shot)
LAY = {"wide": (400, 660, 0.03), "tight": (520, 680, 0.045), "split": (330, BAND + 350, 0.03)}
SEG = {s["k"]: s for s in TL["segs"]}; SHOT = {s["id"]: s for s in TL["shots"]}
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def pw(pts):
    xs, ys = zip(*pts); return lambda t: float(np.interp(t, xs, ys))
def cue(sid, c): return SHOT[sid]["cues"][c] / 30
def dur(sid): return (SHOT[sid]["f1"] - SHOT[sid]["f0"]) / 30
# Flow clips (24 fps, 4 s): shot id -> (file, shot seconds -> clip seconds, band centre y in the clip for split shots)
FLOW = {"burst":  ("cube2", pw([(0, 0.55), (cue("burst", "n20"), 1.80), (dur("burst"), 3.7)]), None),
        "cake":   ("cake",  pw([(0, 0.3), (dur("cake"), 3.6)]), 900),
        "price":  ("tag",   pw([(0, 0.0), (dur("price"), 3.9)]), 960),
        "slice":  ("slice", pw([(0, 0.2), (cue("slice", "five"), 2.7), (dur("slice"), 3.9)]), None),
        "gift":   ("gift",  pw([(0, 0.2), (cue("gift", "every"), 0.9), (cue("gift", "three") + 0.2, 2.7), (dur("gift"), 3.9)]), None),
        "adjust": ("scale", pw([(0, 0.1), (cue("adjust", "p"), 2.5), (dur("adjust"), 3.95)]), 860),
        "belt":   ("belt",  pw([(0, 0.2), (dur("belt"), 3.9)]), None)}
_clips = {}
def clip_frame(name, tc):
    if name not in _clips:
        cap = cv2.VideoCapture(os.path.join(HERE, "..", "flow", name + ".mp4")); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            if f.shape[0] != H:
                f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
                f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.6), -0.35, 0)
            fr.append(f)
        _clips[name] = fr
    fr = _clips[name]; x = max(0.0, min(len(fr) - 1.001, tc * 24)); i = int(x); a = x - i
    return fr[i] if a < 0.02 else cv2.addWeighted(fr[i], 1 - a, fr[i + 1], a, 0)

def shot_at(F): return next(s for s in TL["shots"] if s["f0"] <= F < s["f1"])
_med = {}
def median_face(sh):
    if sh["id"] not in _med:
        s = SEG[sh["seg"]]; a = np.array(FACES[sh["seg"]][sh["f0"] - s["f0"]: sh["f1"] - s["f0"]])
        _med[sh["id"]] = np.median(a, 0)
    return _med[sh["id"]]
def affine(sh, F):
    """4K source px -> canvas px: static framing on the shot's median face with a slow push."""
    cx, cy, fw, fh = median_face(sh) * 2
    ht, ty, push = LAY.get(sh["layout"], LAY["wide"])
    u = (F - sh["f0"]) / max(1, sh["f1"] - sh["f0"] - 1)
    s = max(0.5, ht / fh) * (1 + push * u)
    if sh["id"] == "hook": s *= 1.25 - 0.25 * eo((F - sh["f0"]) / 6)          # the opening snaps in with the claim
    tx = W / 2 - s * cx; tyy = ty - s * cy
    top = BAND if sh["layout"] == "split" else 0
    tx = min(0, max(W - s * 2160, tx)); tyy = min(top, max(H - s * 3840, tyy))
    return np.float32([[s, 0, tx], [0, s, tyy]])
def grade(img):
    f = img.astype(np.float32); f = (f - 128) * 1.05 + 130
    g = f.mean(2, keepdims=True); f = g + (f - g) * 1.04
    return np.clip(f, 0, 255).astype(np.uint8)
def rgba(dirn, F):
    p = os.path.join(HERE, dirn, f"f{F:05d}.png")
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
def halftone(img, amt):
    """halftone (97): navy dots on cream, dot size from darkness; amt blends it in"""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.12) / 0.76, 0, 1); cell = 14.0
    ang = np.deg2rad(22); u = _xx * np.cos(ang) + _yy * np.sin(ang); v = -_xx * np.sin(ang) + _yy * np.cos(ang)
    du = (u % cell) - cell / 2; dv = (v % cell) - cell / 2; r = np.sqrt(du * du + dv * dv)
    gs = cv2.GaussianBlur(g, (0, 0), 4)
    dot = np.clip(((1 - gs) * cell * 0.74 - r) * 1.6 + 0.5, 0, 1)[..., None]
    out = np.float32([220, 232, 234]) * (1 - dot) + np.float32([99, 58, 28]) * dot
    return (img * (1 - amt) + out * amt).astype(np.uint8)

def base(F, src):
    """the picture before overlays"""
    sh = shot_at(F); k = F - sh["f0"]; n = sh["f1"] - sh["f0"]
    if sh["layout"] == "flow":
        name, tmap, _ = FLOW[sh["id"]]; im = clip_frame(name, tmap(k / 30))
        z = 1.02 + 0.04 * k / max(1, n)
        return cv2.warpAffine(im, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    M = affine(sh, F)
    reg = grade(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE))
    un = rgba("un", F)
    if un is not None:                                           # backdrop words sit behind her (matte)
        mt = cv2.imread(os.path.join(HERE, "matte", f"f{F:05d}.png"), 0)
        if mt is not None:
            Mm = M.copy(); Mm[:, :2] *= 2
            pa = cv2.warpAffine(mt, Mm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
            ua = un[..., 3:].astype(np.float32) / 255
            dim = 1 - 0.28 * (ua.max() > 0.02) * (1 - pa)        # the room drops back a little so the word reads
            bg = reg.astype(np.float32) * dim; bg = bg * (1 - ua) + un[..., :3] * ua
            reg = (bg * (1 - pa) + reg * pa).astype(np.uint8)
    if sh["layout"] == "split":
        name, tmap, cy = FLOW[sh["id"]]; im = clip_frame(name, tmap(k / 30))
        z = 1.0 + 0.03 * k / max(1, n); y0 = int(cy - BAND / 2 / z)
        band = cv2.resize(im[max(0, y0): max(0, y0) + int(BAND / z), int(W * (1 - 1 / z) / 2): int(W * (1 - 1 / z) / 2) + int(W / z)], (W, BAND), interpolation=cv2.INTER_LINEAR)
        slide = eo(k / 7)                                         # the band drops in from the top
        off = int((1 - slide) * -BAND)
        if off > -BAND:
            reg[max(0, off): off + BAND] = band[max(0, -off):]
            y = off + BAND
            cv2.rectangle(reg, (0, y - 3), (W, y + 4), (60, 198, 246), -1)
            shd = np.linspace(0.45, 0, 46, dtype=np.float32)[:, None, None]
            if y + 4 + 46 < H: reg[y + 4: y + 50] = (reg[y + 4: y + 50] * (1 - shd)).astype(np.uint8)
    if sh["id"] == "wont":
        j = k - sh["cues"]["nope"]
        if 0 <= j < 16: reg = halftone(reg, min(1.0, (j + 1) / 2.0) * min(1.0, (16 - j) / 4.0))
    return reg

# words that land with a jolt: shot -> ((cue, amplitude), ...)
JOLT = {"burst": (("n20", 22),), "why": (("w", 16),), "pricey": (("w", 14),), "surprise": (("d", 10), ("s", 16)), "wont": (("nope", 24),), "twenty": (("n20", 16),), "ontop": (("t", 12),), "adjust": (("p", 12),)}
def frame(F, src):
    if F >= TL["end"]["f0"]:
        return rgba("ov", F)[..., :3]
    canvas = base(F, src); sh = shot_at(F)
    ov = rgba("ov", F)
    if ov is not None:
        if ov.shape[2] == 3: return ov
        a = ov[..., 3:].astype(np.float32) / 255
        canvas = (canvas * (1 - a) + ov[..., :3] * a).astype(np.uint8)
    if F < 4: canvas = np.clip(canvas.astype(np.float32) + (255 - canvas) * (0.75 * (1 - F / 4)), 0, 255).astype(np.uint8)      # opening flash
    for c, amp in JOLT.get(sh["id"], ()):
        j = F - sh["f0"] - sh["cues"][c] - 2
        if 0 <= j < 5:
            a_ = amp * (1 - j / 5); dx, dy = a_ * np.cos(j * 2.4), a_ * np.sin(j * 3.1 + 1)
            canvas = cv2.warpAffine(canvas, np.float32([[1.02, 0, dx - 0.01 * W], [0, 1.02, dy - 0.01 * H]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return canvas

def read_at(F):
    s = next(s for s in TL["segs"] if s["f0"] <= F < s["f0"] + s["n"])
    cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); f0 = max(0, F - s["f0"] - 12); cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    for _ in range(F - s["f0"] - f0 + 1): ok, fr = cap.read()      # decode forward from a little earlier so the still is clean
    cap.release(); return fr

MUSIC = os.path.join(HERE, "..", "music.mp3")
def audio(out):
    """Voice: the six ranges end to end (8 ms fades at the joins), cleaned and levelled; music ducked under her; sound effects on the hits; -14 LUFS."""
    parts = []
    for i, s in enumerate(TL["segs"]):
        d = s["n"] / 30
        parts.append(f"[{i}:a]atrim=0:{d:.4f},asetpts=N/SR/TB,apad=whole_dur={d:.4f},afade=t=in:d=0.008,afade=t=out:st={d - 0.008:.4f}:d=0.008[a{i}]")
    n = len(TL["segs"]); total = TL["total"] / 30
    SFXD = os.path.expanduser("~/.claude/skills/ghost-editor/library/sfx/")
    at = lambda sid, c=None, off=0: (SHOT[sid]["f0"] + (SHOT[sid]["cues"][c] if c else 0) + off) / 30
    sfx = [("whoosh-1.wav", 0.0, 0.30), ("impact-1.wav", 0.05, 0.30), ("impact-2.wav", at("burst", "n20", 2), 0.40), ("cc0-tada.wav", at("cake", "c75", 2), 0.16),
           ("impact-1.wav", at("why", "w", 2), 0.30), ("kaching-1.wav", at("price", "p", 2), 0.26), ("impact-1.wav", at("pricey", "w", 2), 0.26),
           ("impact-1.wav", at("surprise", "d", 1), 0.26), ("impact-2.wav", at("surprise", "s", 1), 0.34), ("whoosh-1.wav", at("first", "t"), 0.22),
           ("ding-1.wav", at("slice", "five"), 0.20), ("impact-1.wav", at("ontop", "t", 2), 0.26), ("ding-1.wav", at("gift", "three", 6), 0.20),
           ("impact-2.wav", at("twenty", "n20", 2), 0.34), ("cc0-tada.wav", at("twenty", "n20", 3), 0.14), ("buzzer-1.wav", at("wont", "nope", 1), 0.16), ("impact-2.wav", at("wont", "nope", 2), 0.40),
           ("kaching-1.wav", at("adjust", "p", 2), 0.24), ("whoosh-1.wav", at("belt"), 0.2), ("ding-1.wav", at("see", "a"), 0.16), ("ding-1.wav", at("see", "b"), 0.16), ("ding-1.wav", at("see", "c"), 0.18),
           ("click-1.wav", at("follow", "tag"), 0.3)]
    sfx = [x for x in sfx if os.path.exists(SFXD + x[0])]
    sp = "".join(f"[{n + 1 + i}:a]aformat=channel_layouts=mono,aresample=48000,volume={v},adelay={int(t * 1000)}:all=1[x{i}];" for i, (f_, t, v) in enumerate(sfx))
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=4200:t=q:w=1.2:g=2.5," \
         f"acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=3,alimiter=limit=0.89,apad=whole_dur={total:.4f}[v];" \
         f"[{n}:a]aformat=channel_layouts=mono,aresample=48000,atrim=0:{total + 1:.3f},asetpts=N/SR/TB,volume={os.environ.get('MUSICVOL', '0.42')},afade=t=in:d=0.03,afade=t=out:st={total - 1.1:.3f}:d=1.1[m0];" \
         "[v]asplit[v1][vk];[m0][vk]sidechaincompress=threshold=0.012:ratio=6:attack=12:release=380:makeup=1[m];" + sp + \
         "[v1][m]" + "".join(f"[x{i}]" for i in range(len(sfx))) + f"amix=inputs={2 + len(sfx)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]"
    cmd = [FF, "-y", "-v", "error"]
    for s in TL["segs"]: cmd += ["-i", os.path.join(HERE, "seg", s["k"] + ".wav")]
    cmd += ["-stream_loop", "2", "-i", MUSIC]
    for f_, t, v in sfx: cmd += ["-i", SFXD + f_]
    cmd += ["-filter_complex", fc, "-map", "[o]", "-t", f"{total:.4f}", "-c:a", "pcm_s16le", out]
    subprocess.run(cmd, check=True)

if sys.argv[1] == "stills":
    os.makedirs(os.path.join(HERE, "chk"), exist_ok=True)
    for F in map(int, sys.argv[2].split(",")):
        src = read_at(F) if F < TL["end"]["f0"] else None
        cv2.imwrite(os.path.join(HERE, "chk", f"f{F:05d}.jpg"), frame(F, src), [cv2.IMWRITE_JPEG_QUALITY, 90])
elif sys.argv[1] == "audio":
    audio(sys.argv[2])
else:
    out = sys.argv[2]; tmpv = os.path.join(HERE, "v_noaudio.mp4"); wav = os.path.join(HERE, "mix.wav")
    enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
                            "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmpv], stdin=subprocess.PIPE)
    F = 0
    for s in TL["segs"]:
        cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); last = None
        for k in range(s["n"]):
            ok, fr = cap.read(); fr = fr if ok else last; last = fr
            enc.stdin.write(frame(F, fr).tobytes()); F += 1
        cap.release()
    while F < TL["total"]:
        enc.stdin.write(frame(F, None).tobytes()); F += 1
    enc.stdin.close(); enc.wait(); assert F == TL["total"]
    audio(wav)
    subprocess.run([FF, "-y", "-v", "error", "-i", tmpv, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], check=True)
    print("wrote", out, F, "frames")
