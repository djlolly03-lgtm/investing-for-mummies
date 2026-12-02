#!/usr/bin/env /usr/bin/python3
"""Compose the reel: her framing per shot (split / punch / hook cut-out) + rendered overlays + audio.
  compose.py stills 39,146,...   -> chk/fNNNNN.jpg (random access, for checking)
  compose.py video out.mp4       -> full render with audio
Picture and sound of a segment come from the same continuous range of one take, so sync is inherent and no sentence is cut."""
import cv2, json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FF = "/opt/homebrew/bin/ffmpeg"
TL = json.load(open(os.path.join(HERE, "tl.json"))); FACES = json.load(open(os.path.join(HERE, "faces.json")))
W, H, PANEL = 1080, 1920, 753
# layout -> (face-box height on canvas, face-centre y on canvas, region top)
LAY = {"split": (255, 1045, PANEL), "punch": (410, 985, 0), "punch2": (385, 965, 0), "hook": (370, 1120, 0)}
PUSH = {"split": 0.03, "punch": 0.05, "punch2": 0.04, "hook": 0.06}
SEG = {s["k"]: s for s in TL["segs"]}

# Flow clips (24 fps, 720x1280): shot id -> (file, rotate, crop x0,y0,x1,y1, dest x0,y0,x1,y1, shot-seconds -> clip-seconds)
STRIP = (0, 0, 1280, 720), (0, 146, 1080, 753)      # 16:9 clip, full panel width, bottom on the gold rule
FLOW = {"timeline": ("coins", False, *STRIP, lambda t: t * 1.2 if t < 3 else 3.6 + (t - 3) * 1.1),
        "pot":      ("pot",   False, *STRIP, lambda t: t - 0.1),
        "decades":  ("tree",  False, *STRIP, lambda t: t + 2.2)}
_clips = {}
def clip_frame(name, tc, rot=False):
    if name not in _clips:
        cap = cv2.VideoCapture(os.path.join(HERE, "flow2", name + ".mp4")); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.rotate(f, cv2.ROTATE_90_COUNTERCLOCKWISE) if rot else f)
        _clips[name] = fr
    fr = _clips[name]; return fr[int(max(0, min(len(fr) - 1, round(tc * 24))))]
_feather = {}
def feather(w, h, e=64):
    if (w, h) not in _feather:
        y = np.clip(np.arange(h) / e, 0, 1)
        _feather[(w, h)] = np.repeat(y[:, None], w, 1).astype(np.float32)[..., None]
    return _feather[(w, h)]
def flow_panel(canvas, sh, F):
    name, rot, (cx0, cy0, cx1, cy1), (dx0, dy0, dx1, dy1), tmap = FLOW[sh["id"]]
    src = clip_frame(name, tmap((F - sh["f0"]) / 30), rot)[cy0:cy1, cx0:cx1]
    top = cv2.GaussianBlur(cv2.resize(src[:20], (W, dy0 + 70), interpolation=cv2.INTER_LINEAR), (0, 0), 25)   # the clip's own top rows carry on upwards
    canvas[:dy0 + 70] = top
    img = cv2.resize(src, (dx1 - dx0, dy1 - dy0), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = feather(dx1 - dx0, dy1 - dy0)
    canvas[dy0:dy1, dx0:dx1] = (img * a + canvas[dy0:dy1, dx0:dx1] * (1 - a)).astype(np.uint8)

def shot_at(F): return next(s for s in TL["shots"] if s["f0"] <= F < s["f1"])
_med = {}
def median_face(sh):
    if sh["id"] not in _med:
        s = SEG[sh["seg"]]; a = np.array(FACES[sh["seg"]][sh["f0"] - s["f0"]: sh["f1"] - s["f0"]])
        _med[sh["id"]] = np.median(a, 0)
    return _med[sh["id"]]

def affine(sh, F):
    """4K source px -> region px. Static framing on the shot's median face, with a slow eased push."""
    cx, cy, fw, fh = median_face(sh) * 2
    ht, ty, top = LAY[sh["layout"]]; rh = H - top
    u = (F - sh["f0"]) / max(1, sh["f1"] - sh["f0"] - 1)
    s = ht / fh * (1 + PUSH[sh["layout"]] * u)
    tx = W / 2 - s * cx; tyy = (ty - top) - s * cy
    tx = min(0, max(W - s * 2160, tx)); tyy = min(0, max(rh - s * 3840, tyy))      # never show past the frame edge
    return np.float32([[s, 0, tx], [0, s, tyy]]), top, rh

def grade(img):
    """The room is very warm: pull the yellow back a little and add gentle contrast."""
    f = img.astype(np.float32)
    f[..., 0] *= 1.16; f[..., 1] *= 1.01; f[..., 2] *= 0.965    # BGR: cool the yellow cast
    g = f.mean(2, keepdims=True); f = g + (f - g) * 0.90         # a little less saturation
    f = (f - 128) * 1.06 + 129
    return np.clip(f, 0, 255).astype(np.uint8)

def frame(F, src, mattes=None):
    """src = 4K BGR frame of global frame F (None on the end card)."""
    canvas = np.zeros((H, W, 3), np.uint8)
    if F < TL["end"]["f0"]:
        sh = shot_at(F); M, top, rh = affine(sh, F)
        reg = cv2.warpAffine(src, M, (W, rh), flags=cv2.INTER_AREA if M[0, 0] < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        reg = grade(reg)
        if sh["layout"] == "hook":
            desk = cv2.resize(clip_frame("desk", (F - sh["f0"]) / 30 + 1.0), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            desk = cv2.GaussianBlur(desk, (0, 0), 3) * 0.42 + np.float32([52, 30, 14])       # moody, navy-tinted, behind everything
            card = cv2.imread(os.path.join(HERE, "un", f"f{F:05d}.png"), cv2.IMREAD_UNCHANGED); ca = card[..., 3:].astype(np.float32) / 255
            bg = desk * (1 - ca) + card[..., :3] * ca
            m = cv2.imread(os.path.join(HERE, "matte", f"{F - sh['f0']:05d}.png"), 0)
            Mm = M.copy(); Mm[:, :2] *= 2                                                 # matte is at proxy (1080) scale
            a = cv2.warpAffine(m, Mm, (W, rh), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
            reg = (reg * a + bg * (1 - a)).astype(np.uint8)
        canvas[top:] = reg
        if sh["id"] in FLOW: flow_panel(canvas, sh, F)
    ov = cv2.imread(os.path.join(HERE, "ov", f"f{F:05d}.png"), cv2.IMREAD_UNCHANGED)
    if ov.shape[2] == 3: return ov                                              # opaque card (end)
    a = ov[..., 3:].astype(np.float32) / 255
    return (canvas * (1 - a) + ov[..., :3] * a).astype(np.uint8)

def read_at(F):
    s = next(s for s in TL["segs"] if s["f0"] <= F < s["f0"] + s["n"])
    cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + ".mp4")); cap.set(cv2.CAP_PROP_POS_FRAMES, F - s["f0"]); ok, fr = cap.read(); cap.release()
    return fr

def audio(out):
    """Voice: the six ranges end to end (8 ms fades at the joins), cleaned and levelled; a quiet steady music bed; -14 LUFS."""
    parts = []
    for i, s in enumerate(TL["segs"]):
        d = s["n"] / 30
        parts.append(f"[{i}:a]atrim=0:{d:.4f},asetpts=N/SR/TB,apad=whole_dur={d:.4f},afade=t=in:d=0.008,afade=t=out:st={d - 0.008:.4f}:d=0.008[a{i}]")
    n = len(TL["segs"]); total = TL["total"] / 30; vend = TL["end"]["f0"] / 30
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=4200:t=q:w=1.2:g=2.5," \
         f"acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=3,alimiter=limit=0.89,apad=whole_dur={total:.4f}[v];" \
         f"[{n}:a]atrim=4:{4 + total + 1:.3f},asetpts=N/SR/TB,volume=0.0,afade=t=in:d=1.2,volume='if(gt(t,{vend - 0.3:.2f}),2.2,1)':eval=frame,afade=t=out:st={total - 0.9:.3f}:d=0.9[m];" \
         f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]"
    cmd = [FF, "-y", "-v", "error"]
    for s in TL["segs"]: cmd += ["-i", os.path.join(HERE, "seg", s["k"] + ".wav")]
    cmd += ["-i", os.path.expanduser("~/Developer/reel-factory/music/mk1167.mp3"), "-filter_complex", fc, "-map", "[o]", "-t", f"{total:.4f}", "-c:a", "pcm_s16le", out]
    subprocess.run(cmd, check=True)

if sys.argv[1] == "stills":
    os.makedirs(os.path.join(HERE, "chk"), exist_ok=True)
    for F in map(int, sys.argv[2].split(",")):
        src = read_at(F) if F < TL["end"]["f0"] else None
        cv2.imwrite(os.path.join(HERE, "chk", f"f{F:05d}.jpg"), frame(F, src), [cv2.IMWRITE_JPEG_QUALITY, 90])
else:
    out = sys.argv[2]; tmpv = os.path.join(HERE, "v_noaudio.mp4"); wav = os.path.join(HERE, "mix.wav")
    enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17",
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
