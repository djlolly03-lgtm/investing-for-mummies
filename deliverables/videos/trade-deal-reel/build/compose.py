#!/usr/bin/env /usr/bin/python3
"""Compose the 'Stitched' trade-deal reel.
  compose.py stills 39,146,...   -> chk/fNNNNN.jpg
  compose.py video out.mp4       -> full render with audio
A segment is one continuous range of one take, so picture and voice stay in sync by construction."""
import cv2, json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FF = "/opt/homebrew/bin/ffmpeg"
TL = json.load(open(os.path.join(HERE, "tl.json"))); FACES = json.load(open(os.path.join(HERE, "faces.json")))
W, H = 1080, 1920
# layout -> (face-box height on canvas, face-centre y on canvas, push over the shot)
LAY = {"wide": (300, 690, 0.03), "tight": (590, 640, 0.04)}
SEG = {s["k"]: s for s in TL["segs"]}
SHOT = {s["id"]: s for s in TL["shots"]}
WEAVE = cv2.imread(os.path.join(HERE, "weave.png")).astype(np.float32) / 255
def fabric(col):   # BGR colour -> full-frame woven ground
    t = np.tile(cv2.resize(WEAVE, (256, 256)), (8, 5, 1))[:H, :W]
    return t * np.float32(col)
CREAM = fabric((214, 234, 244))

def pw(pts):       # piecewise-linear map from shot seconds to clip seconds
    xs, ys = zip(*pts); return lambda t: float(np.interp(t, xs, ys))
# Flow clips (24 fps): shot id -> (file, shot-seconds -> clip-seconds)
FLOW = {"trolley": ("F1", lambda t: 0.7 + t * 1.25),
        "ship":    ("F2", lambda t: 0.8 + t * 1.3),
        "list":    ("F3", None),                       # filled from the word cues below
        "wall":    ("F4", lambda t: 1.6 + t * 2.4),
        "race":    ("F5", lambda t: 0.3 + t * 1.85),
        "sewing":  ("F6", lambda t: 1.0 + t * 1.3),
        "cotton":  ("F7", lambda t: 0.3 + t * 2.0),
        "farmer":  ("F8", lambda t: 2.0 + t * 1.3)}
c = SHOT["list"]["cues"]; n = (SHOT["list"]["f1"] - SHOT["list"]["f0"]) / 30
FLOW["list"] = ("F3", pw([(0, 0.0), (c["oil"] / 30, 0.75), (c["air"] / 30, 2.75), (c["eng"] / 30, 4.55), (c["chip"] / 30, 6.55), (n, 7.9)]))
_clips = {}
def clip_frame(name, tc):
    if name not in _clips:
        p = os.path.join(HERE, "..", "flow", name + "_1080.mp4")
        if not os.path.exists(p): p = os.path.join(HERE, "..", "flow", name + ".mp4")
        cap = cv2.VideoCapture(p); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            if f.shape[0] != H:
                f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
                f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.6), -0.35, 0)
            fr.append(f)
        _clips.clear(); _clips[name] = fr          # keep one clip in memory at a time
    fr = _clips[name]; x = max(0.0, min(len(fr) - 1.001, tc * 24)); i = int(x); a = x - i
    return fr[i] if a < 0.02 else cv2.addWeighted(fr[i], 1 - a, fr[i + 1], a, 0)

def wfr(sid, word):
    sh = SHOT[sid]; import re
    for w, a, b in TL["words"]:
        if sh["f0"] <= a < sh["f1"] and re.sub(r"[^\w%$-]", "", w.lower()) == word: return a - sh["f0"]
    return 9999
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
    if sh["id"] == "clever": s *= 1 + 0.07 * eo((F - sh["f0"] - sh["cues"]["u"]) / 5)
    if sh["id"] == "hook": s *= 1.32 - 0.32 * eo((F - sh["f0"]) / 6)      # the opening snaps in with the stamp
    tx = W / 2 - s * cx; tyy = ty - s * cy
    tx = min(0, max(W - s * 2160, tx)); tyy = min(0, max(H - s * 3840, tyy))
    return np.float32([[s, 0, tx], [0, s, tyy]])
def grade(img):
    f = img.astype(np.float32); f = (f - 128) * 1.05 + 130
    g = f.mean(2, keepdims=True); f = g + (f - g) * 1.04
    return np.clip(f, 0, 255).astype(np.uint8)
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3

def rgba(dirn, F):
    p = os.path.join(HERE, dirn, f"f{F:05d}.png")
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

# ---------- effects from the library, rebuilt for fabric ----------
def hoop_lens(canvas, sh, F, M):
    """magnifier (143) as an embroidery hoop over her cotton top"""
    k = F - sh["f0"] - sh["cues"]["mag"]
    if k < 0: return canvas
    cx, cy, fw, fh = median_face(sh) * 2; s = M[0, 0]
    X = int(W / 2 + 10); Y = int(s * (cy + 1.55 * fh) + M[1, 2]); Y = min(Y, 1150)
    out_k = sh["f1"] - F
    R = int(175 * (eo(k / 7) + 0.08 * np.sin(min(k, 12) / 12 * np.pi)) * min(1, out_k / 4)); mag = 1.75
    if R < 12: return canvas
    Mz = np.float32([[mag, 0, X - mag * X], [0, mag, Y - mag * Y]])
    zoom = cv2.warpAffine(canvas, Mz, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((H, W), np.float32); cv2.circle(m, (X, Y), R, 1, -1, cv2.LINE_AA); m = m[..., None]
    sh_ = np.zeros((H, W), np.float32); cv2.circle(sh_, (X + 6, Y + 14), R + 20, 1, -1, cv2.LINE_AA); sh_ = cv2.GaussianBlur(sh_, (0, 0), 14)[..., None] * 0.45
    out = canvas.astype(np.float32) * (1 - sh_)
    out = out * (1 - m) + zoom * m
    out = out.astype(np.uint8)
    cv2.circle(out, (X, Y), R + 9, (86, 142, 196), 20, cv2.LINE_AA)         # wooden hoop
    cv2.circle(out, (X, Y), R + 17, (60, 104, 150), 3, cv2.LINE_AA)
    cv2.circle(out, (X, Y), R, (58, 98, 140), 3, cv2.LINE_AA)
    cv2.circle(out, (X, Y), R + 9, (150, 196, 232), 3, cv2.LINE_AA)
    sx, sy = X + int((R + 14) * 0.72), Y - int((R + 14) * 0.72)                # the brass screw
    cv2.rectangle(out, (sx - 16, sy - 30), (sx + 16, sy + 4), (70, 150, 200), -1, cv2.LINE_AA); cv2.rectangle(out, (sx - 22, sy - 40), (sx + 22, sy - 28), (60, 120, 170), -1, cv2.LINE_AA)
    return out

def seam_rip(canvas, sh, F):
    """blade-slice (49): a snip along a diagonal below the chin; the lower piece slips and settles"""
    k = F - sh["f0"] - sh["cues"]["snip"]
    if k < 0 or k > 13: return canvas
    cx, cy, fw, fh = median_face(sh) * 2; M = affine(sh, F); chin = M[0, 0] * (cy + 0.62 * fh) + M[1, 2]
    y0, y1 = chin + 190, chin + 70                                           # line from left edge to right edge
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); line = y0 + (y1 - y0) * xx / W
    low = (yy > line).astype(np.float32); low = cv2.GaussianBlur(low, (0, 0), 0.8)[..., None]
    d = 46 * np.exp(-k / 3.2) * np.cos(k * 0.9) if k > 1 else 46 * k / 1.0 * 0.5
    ux, uy = W / np.hypot(W, y1 - y0), (y1 - y0) / np.hypot(W, y1 - y0)
    shifted = cv2.warpAffine(canvas, np.float32([[1, 0, d * ux], [0, 1, d * uy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    out = (canvas * (1 - low) + shifted * low).astype(np.uint8)
    a = max(0.0, 1 - k / 9)
    p = min(1.0, (k + 1) / 2.0)
    ov = out.copy(); cv2.line(ov, (0, int(y0)), (int(W * p), int(y0 + (y1 - y0) * p)), (240, 250, 255), 5, cv2.LINE_AA)
    return cv2.addWeighted(ov, a, out, 1 - a, 0)

_tear = {}
def fabric_tear(new, old, k, n=11):
    """paper-tear (67) as torn cloth: the outgoing shot rips down a frayed seam and the halves pull apart"""
    if "x" not in _tear:
        rng = np.random.default_rng(3); ys = np.arange(H)
        j = np.cumsum(rng.normal(0, 5.0, H)); j -= np.linspace(0, j[-1], H); j += rng.normal(0, 3.5, H)
        _tear["x"] = (540 + 70 * np.sin(ys / 310.0) + j).astype(np.float32)
    u = min(1, (k + 1) / n); p = u * u * (3 - 2 * u); gap = p * 640
    xx = np.tile(np.arange(W, dtype=np.float32), (H, 1)); edge = _tear["x"][:, None]
    out = new.astype(np.float32)
    for sign in (-1, 1):
        shift = sign * gap; rot = sign * p * 2.5
        Mh = cv2.getRotationMatrix2D((540 + sign * 270, H), rot, 1.0); Mh[0, 2] += shift
        side = ((xx - edge) * sign > 0).astype(np.float32)
        fray = ((xx - edge) * sign > 14).astype(np.float32)                   # the cream frayed selvedge is 14 px
        half = cv2.warpAffine(old, Mh, (W, H)); a = cv2.warpAffine(side, Mh, (W, H)); b = cv2.warpAffine(fray, Mh, (W, H))
        shd = cv2.GaussianBlur(a, (0, 0), 16) * 0.5
        out = out * (1 - shd[..., None])
        out = out * (1 - a[..., None]) + CREAM * a[..., None]
        out = out * (1 - b[..., None]) + half * b[..., None]
    return out.astype(np.uint8)

def base(F, src):
    """the picture before overlays: her framing or a Flow clip, plus the in-picture effects"""
    sh = shot_at(F); k = F - sh["f0"]
    if sh["layout"] == "flow":
        name, tmap = FLOW[sh["id"]]; im = clip_frame(name, tmap(k / 30))
        z = 1 + 0.035 * k / max(1, sh["f1"] - sh["f0"])
        if sh["id"] == "farmer":                                 # the punchline: push in from the top so the words own the sky, then dim the world
            z = 1.10 + 0.08 * k / max(1, sh["f1"] - sh["f0"])
            im = cv2.warpAffine(im, np.float32([[z, 0, (1 - z) * W / 2], [0, z, 0]]), (W, H), flags=cv2.INTER_LINEAR)
            d = 1 - 0.30 * eo((k - sh["cues"]["w1"] + 2) / 5)
            return (im.astype(np.float32) * d).astype(np.uint8)
        return cv2.warpAffine(im, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    M = affine(sh, F)
    reg = grade(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE))
    if sh["id"] == "knock":                                  # knockout-type (157): she plays inside the letters
        mk = cv2.imread(os.path.join(HERE, "mk", f"f{F:05d}.png"))
        if mk is not None:
            m = mk[..., :1].astype(np.float32) / 255
            ground = fabric((99, 58, 28))                                # deep teal cloth
            m2 = m[..., 0]
            ring = np.clip(cv2.dilate(m2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) - m2, 0, 1)[..., None]      # a cream stitched rim so the words read at a glance
            shd = cv2.GaussianBlur(cv2.warpAffine(cv2.dilate(m2, np.ones((15, 15), np.uint8)), np.float32([[1, 0, 8], [0, 1, 12]]), (W, H)), (0, 0), 8)[..., None] * 0.45
            inner = np.clip(reg.astype(np.float32) * 1.12 + 14, 0, 255)
            ground = ground * (1 - shd)
            reg = (ground * (1 - m) * (1 - ring) + np.float32([214, 234, 244]) * ring + inner * m).astype(np.uint8)
    if sh["id"] == "thennow":                                # then-now-year (135): the numerals sit behind her head
        un = rgba("un", F); mt = cv2.imread(os.path.join(HERE, "matte", f"f{F:05d}.png"), 0)
        if un is not None and mt is not None:
            Mm = M.copy(); Mm[:, :2] *= 2
            pa = cv2.warpAffine(mt, Mm, (W, H), flags=cv2.INTER_LINEAR)
            z = 0.74; Mz = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H]])     # she steps back; the room behind goes soft and dark
            bg = cv2.GaussianBlur(reg, (0, 0), 20).astype(np.float32) * 0.5 + np.float32([40, 36, 12])
            ua = un[..., 3:].astype(np.float32) / 255
            bg = bg * (1 - ua) + un[..., :3] * ua
            per = cv2.warpAffine(reg, Mz, (W, H), flags=cv2.INTER_AREA); pa = cv2.warpAffine(pa, Mz, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
            reg = (bg * (1 - pa) + per * pa).astype(np.uint8)
    if False and sh["id"] == "noteveryone":                            # the colour drains as the catch lands
        g = 0.85 * eo((k - sh["cues"]["tag"]) / 8)
        if g > 0:
            gray = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32) * 0.9
            reg = (reg * (1 - g) + gray * g).astype(np.uint8)
    if "mag" in sh["cues"]: reg = hoop_lens(reg, sh, F, M)
    if "snip" in sh["cues"]: reg = seam_rip(reg, sh, F)
    return reg

_prev = {}
FXV = {k[:-7]: None for k in os.listdir(os.path.join(HERE, "fxp")) if k.endswith("_fx.mp4")} if os.path.isdir(os.path.join(HERE, "fxp")) else {}
def fxframe(sid, k):          # frame k of a shot as rendered by the effects library
    st = FXV[sid]
    if st is None or st[1] != k:
        if st: st[0].release()
        cap = cv2.VideoCapture(os.path.join(HERE, "fxp", sid + "_fx.mp4")); cap.set(cv2.CAP_PROP_POS_FRAMES, k); st = FXV[sid] = [cap, k]
    ok, fr = st[0].read(); st[1] += 1
    return fr if ok else None

def frame(F, src, prev_base=None):
    if F >= TL["end"]["f0"]:
        return rgba("ov", F)[..., :3]
    canvas = base(F, src); sh = shot_at(F)
    if sh["id"] in FXV:
        fr = fxframe(sh["id"], F - sh["f0"])
        if fr is not None: canvas = fr
    if sh["id"] == "farmer" and F - sh["f0"] < 11:
        if prev_base is None: prev_base = base(sh["f0"] - 1, read_at(sh["f0"] - 1))
        canvas = fabric_tear(canvas, prev_base, F - sh["f0"])
    ov = rgba("ov", F)
    if ov is None: return canvas
    if ov.shape[2] == 3: return ov
    a = ov[..., 3:].astype(np.float32) / 255
    out = (canvas * (1 - a) + ov[..., :3] * a).astype(np.uint8)
    if F < 4: out = np.clip(out.astype(np.float32) + (255 - out) * (0.75 * (1 - F / 4)), 0, 255).astype(np.uint8)      # opening flash
    JOLT = {"farmer": (("w1", 9), ("w2", 9), ("w3", 20)), "trolley": (("b", 10), ("c", 20))}
    if sh["id"] in JOLT:                                         # each word lands with a jolt
        for i, w in enumerate(JOLT[sh["id"]]):
            w, A_ = w
            j = F - sh["f0"] - sh["cues"][w] - 2
            if 0 <= j < 5:
                amp = A_ * (1 - j / 5); dx, dy = amp * np.cos(j * 2.4), amp * np.sin(j * 3.1 + 1)
                out = cv2.warpAffine(out, np.float32([[1.02, 0, dx - 0.01 * W], [0, 1.02, dy - 0.01 * H]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return out

def read_at(F):
    s = next(s for s in TL["segs"] if s["f0"] <= F < s["f0"] + s["n"])
    cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); cap.set(cv2.CAP_PROP_POS_FRAMES, F - s["f0"]); ok, fr = cap.read(); cap.release()
    return fr

def audio(out):
    """Voice: the nine ranges end to end (8 ms fades at the joins), cleaned and levelled; a quiet music bed; -14 LUFS."""
    parts = []
    for i, s in enumerate(TL["segs"]):
        d = s["n"] / 30
        parts.append(f"[{i}:a]atrim=0:{d:.4f},asetpts=N/SR/TB,apad=whole_dur={d:.4f},afade=t=in:d=0.008,afade=t=out:st={d - 0.008:.4f}:d=0.008[a{i}]")
    n = len(TL["segs"]); total = TL["total"] / 30; vend = TL["end"]["f0"] / 30
    SFXD = os.path.expanduser("~/.claude/skills/ghost-editor/library/sfx/")
    at = lambda sid, cue=None, off=0: (SHOT[sid]["f0"] + (SHOT[sid]["cues"][cue] if cue else 0) + off) / 30
    sfx = [("whoosh-1.wav", 0.0, 0.30), ("impact-1.wav", at("trolley", "b", 2), 0.26), ("impact-2.wav", at("trolley", "c", 2), 0.36), ("impact-1.wav", at("hook", None, 3), 0.34), ("impact-2.wav", at("ship", "stamp", 3), 0.26), ("impact-1.wav", at("dutyfree", "stamp", 3), 0.22),
           ("cc0-paper-riffle.wav", at("farmer"), 0.30), ("click-1.wav", at("twist", "snip"), 0.35),
           ("impact-1.wav", at("farmer", "w1", 2), 0.24), ("impact-1.wav", at("farmer", "w2", 2), 0.26), ("impact-2.wav", at("farmer", "w3", 2), 0.40), ("cinematic-deep-boom.wav", at("farmer", "w3", 2), 0.30),
           ("ding-1.wav", at("great1", "t1", 2), 0.16), ("ding-1.wav", at("great2", "t2", 2), 0.16),
           ("impact-1.wav", at("headlines", "q1", 2), 0.24), ("impact-1.wav", at("headlines", "q2", 2), 0.24), ("impact-2.wav", at("headlines", "q3", 2), 0.26),
           ("whoosh-2.wav", (SHOT["simple"]["f0"] + wfr("simple", "simple") - 2) / 30, 0.22), ("impact-1.wav", (SHOT["power"]["f0"] + wfr("power", "purchasing") + 1) / 30, 0.24), ("impact-1.wav", (SHOT["power"]["f0"] + wfr("power", "better") - 6) / 30, 0.22),
           ("pop-1.wav", (SHOT["edge"]["f0"] + wfr("edge", "competitive")) / 30, 0.25), ("whoosh-1.wav", (SHOT["headlines"]["f0"] + wfr("headlines", "headlines") - 10) / 30, 0.18), ("pop-2.wav", (SHOT["better"]["f0"] + wfr("better", "right")) / 30, 0.25),
           ("impact-1.wav", at("wants", "more", 2), 0.2), ("impact-1.wav", at("wants", "lower", 2), 0.2)]
    fa, fb = SHOT["farmer"]["f0"] / 30, SHOT["farmer"]["f1"] / 30
    sp = "".join(f"[{n + 1 + i}:a]aformat=channel_layouts=mono,aresample=48000,volume={v},adelay={int(t * 1000)}:all=1[x{i}];" for i, (f_, t, v) in enumerate(sfx))
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=4200:t=q:w=1.2:g=2.5," \
         f"acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=3,alimiter=limit=0.89,apad=whole_dur={total:.4f}[v];" \
         f"[{n}:a]aformat=channel_layouts=mono,aresample=48000,atrim=0:{total + 1:.3f},asetpts=N/SR/TB,volume=0.34,afade=t=in:d=0.03,volume='if(between(t,{fa:.2f},{fb + 0.3:.2f}),0.12,1)':eval=frame,afade=t=out:st={total - 1.1:.3f}:d=1.1[m0];" \
         "[v]asplit[v1][vk];[m0][vk]sidechaincompress=threshold=0.012:ratio=7:attack=12:release=380:makeup=1[m];" + sp + \
         "[v1][m]" + "".join(f"[x{i}]" for i in range(len(sfx))) + f"amix=inputs={2 + len(sfx)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]"
    cmd = [FF, "-y", "-v", "error"]
    for s in TL["segs"]: cmd += ["-i", os.path.join(HERE, "seg", s["k"] + ".wav")]
    cmd += ["-stream_loop", "2", "-i", os.path.expanduser("~/Developer/reel-factory/music/mk474.mp3")]
    for f_, t, v in sfx: cmd += ["-i", SFXD + f_]
    cmd += ["-filter_complex", fc, "-map", "[o]", "-t", f"{total:.4f}", "-c:a", "pcm_s16le", out]
    subprocess.run(cmd, check=True)

if sys.argv[1] == "stills":
    os.makedirs(os.path.join(HERE, "chk"), exist_ok=True)
    for F in map(int, sys.argv[2].split(",")):
        src = read_at(F) if F < TL["end"]["f0"] else None
        cv2.imwrite(os.path.join(HERE, "chk", f"f{F:05d}.jpg"), frame(F, src), [cv2.IMWRITE_JPEG_QUALITY, 90])
elif sys.argv[1] == "plate":                                  # clean (no overlay) plate of one shot, for the effects tool
    os.makedirs(os.path.join(HERE, "fxp"), exist_ok=True)
    for sid in sys.argv[2].split(","):
        sh = SHOT[sid]; out = os.path.join(HERE, "fxp", sid + "_plate.mp4")
        enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                                "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
        s = next(s for s in TL["segs"] if s["f0"] <= sh["f0"] < s["f0"] + s["n"])
        cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); cap.set(cv2.CAP_PROP_POS_FRAMES, sh["f0"] - s["f0"])
        for F in range(sh["f0"], sh["f1"]):
            ok, fr = cap.read(); enc.stdin.write(base(F, fr).tobytes())
        cap.release(); enc.stdin.close(); enc.wait(); print("plate", sid, sh["f1"] - sh["f0"])
elif sys.argv[1] == "audio":
    audio(sys.argv[2])
else:
    out = sys.argv[2]; tmpv = os.path.join(HERE, "v_noaudio.mp4"); wav = os.path.join(HERE, "mix.wav")
    enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                            "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmpv], stdin=subprocess.PIPE)
    F = 0; pb = None
    for s in TL["segs"]:
        cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); last = None
        for k in range(s["n"]):
            ok, fr = cap.read(); fr = fr if ok else last; last = fr
            sh = shot_at(F)
            if F + 1 == SHOT["farmer"]["f0"]: pb = base(F, fr)
            enc.stdin.write(frame(F, fr, pb).tobytes()); F += 1
        cap.release()
    while F < TL["total"]:
        enc.stdin.write(frame(F, None).tobytes()); F += 1
    enc.stdin.close(); enc.wait(); assert F == TL["total"]
    audio(wav)
    subprocess.run([FF, "-y", "-v", "error", "-i", tmpv, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], check=True)
    print("wrote", out, F, "frames")
