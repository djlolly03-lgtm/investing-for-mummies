#!/usr/bin/env /usr/bin/python3
"""IFM Santa reel compositor.   stills 10,50   |   part f0 f1 out.mp4   |   audio mix.wav"""
import cv2, json, os, subprocess, sys, numpy as np
cv2.setNumThreads(3)
FF = "/opt/homebrew/bin/ffmpeg"; W, H, BAND = 1080, 1920, 860
TL = json.load(open("tl.json")); SEG = {s["k"]: s for s in TL["segs"]}; SHOT = {s["id"]: s for s in TL["shots"]}
FACE = {k: np.array(json.load(open(f"face_{SEG[k]['src']}.json"))) for k in SEG}; SPD = TL["sp"]
LAY = {"wide": (420, 640, .03), "tight": (520, 770, .045), "split": (400, BAND + 370, .03)}
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def eb(x):
    x = min(1, max(0, x)); return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2
dur = lambda s: (SHOT[s]["f1"] - SHOT[s]["f0"]) / 30
def pw(*p):
    xs, ys = zip(*p); return lambda t: float(np.interp(t, xs, ys))
# shot -> (clip, shot seconds -> clip seconds). milk stops before the laptop shows a brand mark; sleigh starts after the reindeer swap sides
FLOW = {"milk": ("hook_box", pw((0, .16), (.30, .55), (dur("milk"), 2.3))), "market": ("market2", pw((0, .25), (dur("market"), 2.7))),
        "climb": ("sleigh", pw((0, 2.08), (dur("climb"), 3.95))), "managers": ("managers", pw((0, .4), (dur("managers"), 3.4))),
        "bonus": ("bonus2", pw((0, 1.55), (dur("bonus"), 3.5))), "traders": ("floor", pw((0, 0), (1.45, .95), (dur("traders"), 1.7))),
        "push": ("push2", pw((0, 1.0), (dur("push"), 2.75))), "guess": ("guess", pw((0, .8), (dur("guess"), 3.9))),
        "tree": ("tree", pw((0, .2), (dur("tree") - .4, 3.7), (dur("tree"), 3.95))), "dance": ("dance", pw((0, .5), (dur("dance"), 2.4)))}
_c = {}
def clip(name, tc):
    if name not in _c:
        _c.clear(); cap = cv2.VideoCapture(f"../flow/{name}.mp4"); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _c[name] = fr
    fr = _c[name]; x = max(0., min(len(fr) - 1.001, tc * 24)); i = int(x); a = x - i
    return fr[int(round(x))]                                     # nearest frame: blending ghosts fast cartoon motion
def shot_at(F): return next(s for s in TL["shots"] if s["f0"] <= F < s["f1"])
def seg_at(F): return max((s for s in TL["segs"] if s["f0"] <= F), key=lambda s: s["f0"])
def face(sh, F):
    s = seg_at(max(F, sh["f0"])); a = FACE[s["k"]]; return a[max(0, min(len(a) - 1, int(round((F - s["f0"]) * SPD)) + s["off"]))]
_m = {}
def affine(sh, F):
    if sh["id"] not in _m:
        _m[sh["id"]] = np.median([face(sh, x) for x in range(sh["f0"], sh["f1"])], 0)
    cx, cy, _, fh = _m[sh["id"]][:4] * 2; ht, ty, push = LAY[sh["layout"]]
    u = (F - sh["f0"]) / max(1, sh["f1"] - sh["f0"] - 1); s = max(.5, ht / fh) * (1 + push * u)
    k = F - sh["f0"]
    if k < 5: s *= 1 + .07 * (1 - eo(k / 5))                      # each return to her lands with a small bounce
    top = BAND if sh["layout"] == "split" else 0
    tx = min(0, max(W - s * 2160, W / 2 - s * cx)); t2 = min(top, max(H - s * 3840, ty - s * cy))
    return np.float32([[s, 0, tx], [0, s, t2]])
def grade(img):
    f = img.astype(np.float32); f = (f - 128) * 1.07 + 126; g = f.mean(2, keepdims=True); f = g + (f - g) * 1.06
    return np.clip(f, 0, 255).astype(np.uint8)
def over(dst, src, M):
    """alpha-composite an RGBA sprite through an affine"""
    h, w = src.shape[:2]; q = np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]) @ M.T
    x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), (W, H))
    if x1 <= x0 or y1 <= y0: return dst
    N = M.copy(); N[:, 2] -= (x0, y0); p = src.astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    s = cv2.warpAffine(p, N, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if abs(M[0, 0]) < .7 else cv2.INTER_LINEAR)
    r = dst[y0:y1, x0:x1].astype(np.float32); dst[y0:y1, x0:x1] = np.clip(r * (1 - s[..., 3:] / 255) + s[..., :3], 0, 255).astype(np.uint8)
    return dst
BX, BY, BW = 362., 610., 725.                                    # brim centre, brim lower edge, brim width in the hat picture
def load_hat():
    h = cv2.imread("hat.png", -1).astype(np.float32); H0, W0 = h.shape[:2]; pad = 90
    h = cv2.copyMakeBorder(h, 20, 20, pad, pad, cv2.BORDER_CONSTANT); h[..., :3] *= h[..., 3:] / 255
    yy, xx = np.mgrid[0:H0 + 40, 0:W0 + 2 * pad].astype(np.float32); y, x = yy - 20, xx - pad
    g = 1 + .16 * np.clip((500 - y) / 170, 0, 1)                 # fuller crown, so it holds her hair
    h = cv2.remap(h, (x - BX) / g + BX + pad, yy, cv2.INTER_LINEAR)
    al = cv2.erode(h[..., 3], np.ones((3, 3), np.uint8)); al = cv2.GaussianBlur(al, (0, 0), 1.1)
    end = np.clip((752 - y) / 95, 0, 1); al *= end   # brim ends melt into the hair instead of a straight cut
    rgb = h[..., :3] / np.maximum(h[..., 3:] / 255, .02)
    u = np.clip(np.abs(x - BX) / (BW / 2), 0, 1); lit = 1 - .27 * u ** 3.5                        # turns away round the head
    lit *= 1 - .12 * np.clip((y - 520) / 200, 0, 1)
    lit = np.where(x > BX + BW / 2, .93, lit)                    # pompom keeps its own light
    rgb = np.clip(rgb * lit[..., None] * np.float32([.89, .95, 1.]), 0, 255)                     # room light is warm
    return np.dstack([rgb, al]).astype(np.uint8), pad
HAT, HP = load_hat()
HEAD = {}
for k in SEG:
    R = json.load(open(f"head_{k}.json")) if os.path.exists(f"head_{k}.json") else {}; fs = sorted(map(int, R))
    if not fs: continue
    E = np.array([R[str(f)][3:] for f in fs]); g = np.exp(-np.arange(-8, 9) ** 2 / 32); g /= g.sum(); E2 = np.empty_like(E)
    cut = [0] + [i for i in range(1, len(fs)) if fs[i] != fs[i - 1] + 1] + [len(fs)]
    for a, b in zip(cut, cut[1:]):
        for c in (0, 1):
            v = np.pad(E[a:b, c], 8, "edge"); v = np.pad(v, 0); m = np.array([np.median(v[i:i + 17]) for i in range(b - a)]); E2[a:b, c] = np.convolve(np.pad(m, 8, "edge"), g, "valid")
    for i, f in enumerate(fs): HEAD[f] = (*R[str(f)][:3], *E2[i])
hat_on = SHOT["real"]["f0"] + SHOT["real"]["cues"]["hat"]; hat_off = SHOT["rally"]["f0"] + 5; hat_back = 10 ** 9   # hat is only the opening joke: gone before she starts explaining
def hat(img, sh, F, M):
    if not (hat_on <= F < hat_off + 9 or F >= hat_back): return img
    cx, cy, fw, fh, roll, ex, ey = face(sh, F); s = M[0, 0] * 2; hd = HEAD.get(F) or HEAD[max(f for f in HEAD if f <= F)]
    r = np.radians(roll); up = np.array([np.sin(r), -np.cos(r)]); rt = np.array([np.cos(r), np.sin(r)])
    L, Rr = max(-.70, min(-.44, hd[3])), min(.75, max(.46, hd[4]))
    eye = np.array([ex, ey]) * s + M[:, 2]; sc = FIT * (Rr - L) * fw * s / BW
    at = eye + up * (LIFT * fh * s) + rt * ((L + Rr) / 2 * fw * s); ang = -roll - TILT; dy = 0; k = F - hat_on; sq = 1
    if 0 <= k < 16:                                              # drops in, squashes, settles
        dy = -900 * (1 - k / 6) if k < 6 else 0; ang += 0 if k < 6 else 9 * np.exp(-(k - 6) / 4) * np.sin((k - 6) * 1.1); sq = 1 - (.16 * np.exp(-(k - 6) / 3) if k >= 6 else 0)
    gone = hat_off <= F < hat_back
    if gone:
        j = F - hat_off; dy = -70 * j - 6 * j * j; ang += 14 * j; sc *= 1 - j * .04   # whisked away
    a = np.radians(ang); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) * sc
    R = R @ np.diag([1 + (1 - sq) * .6, sq]); t = at + (0, dy) - R @ np.array([BX + HP, BY + 20]); N = np.float32(np.column_stack([R, t]))
    if not gone and (k >= 6):
        ha = cv2.warpAffine(HAT[..., 3], N, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
        hm = cv2.imread(f"head/f{F:05d}.png", 0); q = hd[2] / 512 * s
        hm = cv2.warpAffine(hm, np.float32([[q, 0, hd[0] * s + M[0, 2]], [0, q, hd[1] * s + M[1, 2]]]), (W, H)).astype(np.float32) / 255
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = (xx - at[0]) * up[0] + (yy - at[1]) * up[1]   # height above the brim line
        # hair that a real hat would be pressing down: fill with the wall behind it
        z = (hm > .12) & (d > .20 * fw * s); z = cv2.dilate(z.astype(np.uint8), np.ones((19, 19), np.uint8)); z[d <= .20 * fw * s] = 0
        if z.any():
            x0, x1 = max(0, int(at[0] - fw * s * 1.6)), min(W, int(at[0] + fw * s * 1.6)); y0, y1 = max(0, int(at[1] - fh * s * 1.7)), min(H, int(at[1] + 20))
            p = img[y0:y1, x0:x1]; hw = (max(8, (x1 - x0) // 4), max(8, (y1 - y0) // 4)); zz = z[y0:y1, x0:x1]
            f = cv2.inpaint(cv2.resize(p, hw, interpolation=cv2.INTER_AREA), (cv2.resize(zz.astype(np.float32), hw, interpolation=cv2.INTER_AREA) > .02).astype(np.uint8), 5, cv2.INPAINT_TELEA)
            f = cv2.GaussianBlur(cv2.resize(f, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC), (0, 0), 5)
            w = cv2.GaussianBlur(zz.astype(np.float32), (0, 0), 3)[..., None]; img = img.copy(); img[y0:y1, x0:x1] = (p * (1 - w) + f * w).astype(np.uint8)
        # soft shadow of the brim on her forehead and hair, never on the wall
        o = .075 * fw * s; T2 = np.float32([[1, 0, -up[0] * o], [0, 1, -up[1] * o]])
        lo = ha * (d < .32 * fw * s)
        sh1 = cv2.GaussianBlur(cv2.warpAffine(lo, T2, (W, H)), (0, 0), .05 * fw * s); sh2 = cv2.GaussianBlur(lo, (0, 0), .018 * fw * s)
        sd = np.clip(.42 * sh1 + .34 * sh2, 0, .62) * cv2.GaussianBlur(hm, (0, 0), 3)
        img = (img * (1 - sd[..., None] * np.float32([1., .93, .86]))).astype(np.uint8)
    return over(img, HAT, N)
FIT, LIFT, TILT = 1.12, .30, 0
def puff(img, sh, F, M):
    j = F - hat_off
    if not 0 <= j < 16: return img
    e = face(sh, F); s = M[0, 0] * 2; c = np.array([e[5], e[6] - .55 * e[3]]) * s + M[:, 2]; ov = img.copy(); rng = np.random.RandomState(4)
    lay = np.zeros((H, W), np.float32)
    for i in range(16):
        an, d, z = rng.rand() * 6.28, rng.rand(), rng.rand(); p = c + np.array([np.cos(an) * 1.5, np.sin(an) * .7]) * (40 + 190 * d) * eo(j / 9)
        cv2.circle(lay, tuple(int(v) for v in p), int((40 + 55 * z) * (.6 + .5 * eo(j / 8))), 1., -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 14)[..., None] * (1 - j / 16) * .9
    img = (img * (1 - lay) + 250 * lay).astype(np.uint8)
    for i in range(26):
        an, d = rng.rand() * 6.28, rng.rand(); p = c + np.array([np.cos(an), np.sin(an)]) * (60 + 380 * d) * eo(j / 12); r = int(9 * (1 - j / 16) * (.5 + rng.rand()))
        if r > 0: cv2.drawMarker(img, tuple(int(v) for v in p), (90, 214, 255), cv2.MARKER_STAR, r * 4, 3, cv2.LINE_AA)
    return img
# Santa behind her: shot -> (local start frame, sprite frame map, x of his centre, y of the top of the frame, scale)
PEEK = {"apparently": (SHOT["apparently"]["cues"]["santa"] - 5, pw((0, 3), (6, 14), (14, 34), (40, 60)), 905, 250, .60),
        "signoff": (14, pw((0, 3), (8, 16), (20, 34), (70, 80)), 905, 250, .60)}
def peek(img, sh, F, M):
    if sh["id"] not in PEEK: return img
    st, mp, x, y, sc = PEEK[sh["id"]]; k = F - sh["f0"] - st
    if k < 0: return img
    sp = cv2.imread(f"santa/{int(mp(k)):03d}.png", -1); mt = cv2.imread(f"matte/f{F:05d}.png", 0)
    rise = (1 - eb(k / 9)) * 700
    bg = over(img.copy(), sp, np.float32([[sc, 0, x - sc * 540], [0, sc, y + rise]]))
    Mm = M.copy(); Mm[:, :2] *= 2; pa = cv2.warpAffine(mt, Mm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    return (bg * (1 - pa) + img * pa).astype(np.uint8)
JOLT = {"milk": (("m", 16),), "market": (("w", 16),), "real": (("w", 18),), "rally": (("b", 18),), "why": (("w", 14),), "noshow": (("w", 18),), "guess": (("w", 16),), "join": (("tag", 12),), "dance": (("w", 14),)}
def frame(F, src):
    ov = cv2.imread(f"ov/f{F:05d}.png", -1)
    if F >= TL["end"]["f0"]: return ov[..., :3]
    sh = shot_at(F); k = F - sh["f0"]; n = sh["f1"] - sh["f0"]
    if sh["layout"] == "flow":
        nm, mp = FLOW[sh["id"]]; im = clip(nm, mp(k / 30)); z = 1.02 + .05 * k / n
        c = cv2.warpAffine(im, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    else:
        M = affine(sh, F); c = grade(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE))
        c = peek(c, sh, F, M); c = hat(c, sh, F, M); c = puff(c, sh, F, M)
    if ov is not None:
        a = ov[..., 3:].astype(np.float32) / 255; c = (c * (1 - a) + ov[..., :3] * a).astype(np.uint8)
    for q, amp in JOLT.get(sh["id"], ()):
        j = k - sh["cues"][q] - 2
        if 0 <= j < 5:
            a_ = amp * (1 - j / 5); c = cv2.warpAffine(c, np.float32([[1.02, 0, a_ * np.cos(j * 2.4) - .01 * W], [0, 1.02, a_ * np.sin(j * 3.1 + 1) - .01 * H]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return c
class Src:
    k = None
    def get(self, F):
        s = next((s for s in TL["segs"] if s["f0"] <= F < s["f0"] + s["n"]), None)
        if s is None: return None
        i = int(round((F - s["f0"]) * SPD)) + s["off"]
        if self.k != s["k"] or i < self.i or i > self.i + 60:
            self.k = s["k"]; self.cap = cv2.VideoCapture(f"seg/{s['src']}.mp4"); st = max(0, i - 10); self.cap.set(cv2.CAP_PROP_POS_FRAMES, st); self.i = st - 1; self.fr = None
        if shot_at(F)["layout"] == "flow": return None
        while self.i < i:
            if self.i < i - 1: self.cap.grab()
            else:
                ok, f = self.cap.read(); self.fr = f if ok else self.fr
            self.i += 1
        return self.fr

LIFTV = ''
def audio(out):
    n = len(TL["segs"]); total = TL["total"] / 30; sp = TL["speech"] / 30; X = os.path.expanduser("~/.claude/skills/ghost-editor/library/sfx/")
    at = lambda s, c=None, o=0: max(0, (SHOT[s]["f0"] + (SHOT[s]["cues"][c] if c else 0) + o) / 30)
    fx = [("impact-1", at("milk"), .16), ("whoosh-1", at("milk"), .30), ("reaction-cartoon-pop", at("milk", None, 24), .30), ("impact-2", at("milk", "m", -2), .16), ("whoosh-2", at("milk", "x", -1), .24), ("pop-2", at("apparently", "santa", -3), .42), ("reaction-boing", at("apparently", "santa", -4), .16),
          ("impact-2", at("market", "w", -1), .32), ("cc0-tada", at("market", "w"), .13), ("reaction-slide-whistle", at("real", "hat", -14), .14), ("reaction-cartoon-pop", at("real", "hat", 6), .40), ("impact-2", at("real", "w"), .34),
          ("pop-1", at("rally", "a"), .30), ("impact-2", at("rally", "b"), .36), ("whoosh-1", at("climb"), .32), ("impact-1", at("why", "w"), .34),
          ("cc0-paper-flip", at("managers"), .25), ("ding-1", at("managers", "n", 4), .24), ("ding-1", at("bonus", "n", 4), .24), ("ding-1", at("traders", "n", 4), .24), ("whoosh-2", at("traders"), .2), ("whoosh-2", at("bonus"), .2),
          ("tech-digital-whoosh", at("push", None, 18), .16), ("impact-1", at("noshow", "w"), .40), ("reaction-fail-trombone", at("noshow", "w", 6), .15),
          ("pop-2", at("guess", "w", -44), .3), ("pop-1", at("guess", "w", -26), .3), ("impact-2", at("guess", "w"), .05),
          ("cc0-whoosh-reverse", hat_off / 30 - .25, .25), ("reaction-cartoon-pop", hat_off / 30, .42), ("send-swoosh", at("send", "dm"), .30), ("tech-notification-2", at("send", "dm", 22), .20),
          ("pop-1", at("join", "p1"), .3), ("pop-2", at("join", "p2"), .3), ("pop-3", at("join", "p3"), .3), ("impact-1", at("join", "tag"), .32), ("pop-2", at("signoff", None, 15), .2),
          ("impact-2", at("dance", "w"), .34), ("impact-2", at("dance", "w", 8), .34), ("cc0-tada", at("dance", "w", 9), .16)]
    fx += [("cc0-paper-flip", at("cal"), .28), ("whoosh-3", at("cal", "dec"), .18), ("ding-1", at("cal", "jan", 5), .2)] + [("jingle", SHOT[s]["f0"] / 30 - .05, .11) for s in ("market", "climb", "tree", "dance")]
    fx = [(f, t, v * (.45 if t < sp else 1)) for f, t, v in fx]     # her words stay on top
    P = lambda f: "jingle.wav" if f == "jingle" else X + f + ".wav"
    fx = [x for x in fx if os.path.exists(P(x[0])) or print("missing sfx", x[0])]
    cmd = [FF, "-y", "-v", "error"]; fc = ""
    for i, s in enumerate(TL["segs"]):
        cmd += ["-i", f"../raw/{s['take']}.MOV"]; d = s["n"] / 30; nx = TL['segs'][i + 1]['f0'] if i + 1 < n else TL['speech']; lead = s['f0'] / 30 if i == 0 else 0; full = nx / 30 - s['f0'] / 30 + lead
        fc += f"[{i}:a:0]atrim={s['a']}:{s['a'] + d * SPD:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,atempo={SPD},atrim=0:{d:.4f},{LIFTV if s['k'] == 's4b' else ''}afade=t=in:d=0.01,afade=t=out:st={d - .012:.4f}:d=0.012,adelay={int(lead * 1000)}:all=1,apad=whole_dur={full:.4f}[a{i}];"
    cmd += ["-i", "bed.wav"]
    for f, t, v in fx: cmd += ["-i", P(f)]
    fc += "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=4200:t=q:w=1.2:g=2.5,acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=3,alimiter=limit=0.89,apad=whole_dur={total:.4f},asplit[v1][vk];"
    fc += f"[{n}:a]aresample=48000,aformat=channel_layouts=mono,equalizer=f=1800:t=q:w=0.7:g=-7,atrim=0:{total:.3f},volume='if(gt(t,{sp:.2f}),0.62,if(lt(t,{SHOT['apparently']['f0']/30:.2f}),1.1,if(between(t,{at('guess','w',-8):.2f},{at('tree'):.2f}),0.42,0.75)))':eval=frame,afade=t=out:st={total - 1.2:.3f}:d=1.2[m0];[m0][vk]sidechaincompress=threshold=0.010:ratio=6:attack=10:release=260[m];"
    fc += "".join(f"[{n + 1 + i}:a]aresample=48000,aformat=channel_layouts=mono,volume={v},adelay={int(t * 1000)}:all=1[x{i}];" for i, (f, t, v) in enumerate(fx))
    fc += "[v1][m]" + "".join(f"[x{i}]" for i in range(len(fx))) + f"amix=inputs={2 + len(fx)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "[o]", "-t", f"{total:.4f}", "-c:a", "pcm_s16le", out], check=True)

if __name__ == "__main__":
    S = Src()
    if sys.argv[1] == "stills":
        os.makedirs("chk", exist_ok=True)
        for F in map(int, sys.argv[2].split(",")): cv2.imwrite(f"chk/f{F:05d}.jpg", frame(F, S.get(F)), [1, 90])
    elif sys.argv[1] == "audio": audio(sys.argv[2])
    else:
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        e = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M", "-preset", "medium", "-threads", "4",
                              "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
        for F in range(f0, f1): e.stdin.write(frame(F, S.get(F)).tobytes())
        e.stdin.close(); assert e.wait() == 0; print("part", f0, f1)
