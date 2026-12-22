"""102 floor-type-3d = @johnbucog x Manychat opener (ref-johnbucog-Dc3mgNJO73W.mp4, 0.0-2.9 s).
Overhead (top-down) shot: a person stands small on a pale studio floor, looking UP at the lens; giant red heavy
condensed type is printed on the floor around/under them at ~43 deg (baseline running up-right). Words slam in
along their baseline with heavy directional blur (pale flash -> red); at ~0.62-0.90 s the camera pulls back hard
(face 0.11 -> ~0.06 of frame height) with a ~9 deg rotation pulse, the big numeral + next word slam in and huge
screen-pixelated background words appear; then a slow drift out while the last lines land; small last line types on.

No IFM clip is shot from overhead (blue). Closest honest plate: C095 (Aakara IMG_5966) - standing, camera held a
little ABOVE her eye line so she looks up into the lens, plain bright curtain (clean matte), soft daylight.
She is cut out with the engine matte, scaled down (LANCZOS) so her face matches the orig face size, her torso is
foreshortened below the chin (face rows untouched) and fades out at the waist, and she stands on a rendered pale
floor with a soft contact shadow falling left like the orig's. The plate background is fully covered.
Words: I HAVE OVER 10 LAKH RUPEES OF SAVINGS SITTING IN MY BANK. (orig: I HAVE OVER 10 TERABYTES OF FOOTAGE
SITTING ON MY DRIVE.) - red kept: the line is a warning (idle savings), and red on off-white IS the look.
Type: drawn at 2x in text space, affine-warped (LANCZOS4) into a 2x output canvas (mip level picked so the warp
never minifies), LANCZOS down. Ghost words are pixelated in SCREEN space (blocks fixed to the frame) like the orig.
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw
from engine import core as C

V = os.environ.get('E102_VER', 'v03')
W, H = C.W, C.H
F = np.array([0.443 * W, 0.486 * H], np.float64)    # face centre in output px (orig hold, YuNet x3: 0.443/0.486)
FACE0 = 66.0                                         # plate-YuNet face h at camera scale 1; YuNet reads small faces ~1.4x
                                                     # larger, so 66 lands ours on the orig's measured 0.019 hold (v04: 89 -> 0.027)
ANG = 43.0                                           # type baseline angle, deg up from horizontal (measured 42-44)
RED = np.array([42, 157, 143], np.float32)   # IFM teal (recap, user 21 Dec: not navy)
GOLD = np.array([212, 150, 22], np.float32)
COL = {'ten': GOLD, 'of': GOLD, 'lakh': GOLD, 'sit': np.array([22, 96, 88], np.float32), 'bank': GOLD}
GHOST = np.array([188, 228, 221], np.float32)  # light mint: background rows recede, heroes read
BOOST = 3.4                                      # Hiral 2.6x bigger than the orig's tiny figure (user: 'cant really see hiral')            # orig p50 (166,23,19) / lit (192,27,23)
PALE = np.array([246, 244, 236], np.float32)         # entry flash
FLOOR = np.array([206, 206, 194], np.float32)        # lit floor; shadowed top band ~ (139,138,130)
FONT = 'HelveticaNeue-CondensedBlack'
ORIG_FACE = np.array([420.0, 345.0])                 # face centre in the orig 2.7 s frame

# Layout measured on the orig 2.7 s frame rotated -43 deg about the face (work/102/orig/rot_grid.png): text space,
# orig px, face at (0,0), a = along the baseline, b = down the lines.
# (key, text, left a, baseline b, cap px, width px or None (natural), t_in, kind)
WORDS = [   # IFM 2026 recap (user, 21 Dec): "Learn - Invest - Grow" set; Montserrat Black + Playfair italic
    ('have1', 'LEARN', -480, -105, 72, None, -1.0, 'word'),      # row 1, above her head
    ('over', 'INVEST', -55, -105, 72, None, 0.38, 'word'),
    ('ten', '\u20b9', -440, 215, 150, None, 0.72, 'word'),        # row 2, below her
    ('lakh', 'GROW', -250, 215, 150, None, 0.76, 'word'),
    ('of', 'TOGETHER', -440, 360, 104, None, 1.14, 'word'),       # row 3
    ('sit', 'knowledge is', -436, 440, 46, None, 2.40, 'small'),  # row 4, Playfair italic
    ('bank', 'power.', -165, 440, 46, None, 2.62, 'small'),
    ('g1', 'KNOWLEDGE IS POWER', ('R', 150), -210, 230, None, 0.74, 'ghost'),
    ('g2', 'CONFIDENCE', 130, -20, 260, None, 0.74, 'ghost'),
    ('g3', 'FREEDOM WEALTH COMMUNITY', -2300, -470, 230, None, 0.74, 'ghost'),
    ('g4', 'COMPOUNDING', -1500, -730, 230, None, 0.74, 'ghost'),
    ('g5', 'LEARN INVEST GROW', -2600, -990, 230, None, 0.74, 'ghost'),
    ('g5b', 'CONFIDENCE', -1300, -1250, 230, None, 0.74, 'ghost'),
    ('g6', 'WEALTH', ('R', -440), 80, 230, None, 0.78, 'ghost'),
    ('g6b', 'FREEDOM', ('R', -430), 335, 230, None, 0.8, 'ghost'),
    ('g7', 'GROW', 480, 335, 230, None, 0.74, 'ghost'),
    ('g8', 'COMMUNITY', -2000, 680, 230, None, 0.74, 'ghost'),
    ('g9', 'COMPOUNDING', -2500, 940, 230, None, 0.74, 'ghost'),
    ('g10', 'LEARN INVEST GROW', -1700, 1200, 230, None, 0.74, 'ghost'),
    ('g11', 'TOGETHER', -2200, 1460, 230, None, 0.74, 'ghost'),
    ('g12', 'FREEDOM', -1600, 1720, 230, None, 0.74, 'ghost'),
]
ENTRY = 0.14          # slam-in duration (s)
ENTRY_OFF = 900.0     # world px along the baseline the word travels in from (upper right)


def _fnt(kind, px):
    """Montserrat Black for the big words and ghosts, Playfair italic for the small closing line (user, 21 Dec)."""
    if kind == 'small': return C.font('PlayfairDisplay-Italic', px)
    f = C.font('Montserrat', px); f.set_variation_by_name('Black'); return f


def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


CAM_T = [0.0, 0.35, 0.62, 0.733, 0.767, 0.85, 0.883, 1.0, 2.7, 3.0]
CAM_S = [1.0, 1.0, 0.88, 0.80, 0.63, 0.56, 0.465, 0.432, 0.402, 0.397]


def cam_scale(t):
    """orig face (YuNet): 0.110 (0-0.3) -> 0.097 (0.6) -> 0.0476 (1.0) -> 0.0444 (2.7): 1 -> 0.88 -> 0.43 -> 0.40.
    The pull-back is two jolts, not one ease: orig frame-diff spikes at 0.75 (38) and 0.875 (49) with ~20 between."""
    if t < 0.62:
        return 1.0 - 0.12 * ease_io((t - 0.35) / 0.27) if t > 0.35 else 1.0
    return float(np.exp(np.interp(t, CAM_T, np.log(CAM_S))))


def cam_rot(t):
    if t < 0.60 or t > 1.0: return 0.0
    if t < 0.767: return 9.0 * ease_io((t - 0.60) / 0.167)
    return 9.0 * (1 - ease_io((t - 0.767) / 0.233))


S_HOLD = cam_scale(2.7)
ORIG_TO_WORLD = 1.125 / S_HOLD                       # orig hold px -> world px (x1.125 width map)
D0 = np.array([-130.0, -105.0])                      # world px type-field offset at camera scale 1 (head parallax)


def type_offset(t):
    s = cam_scale(t); s_end = cam_scale(2.9)
    return D0 * max(0.0, (s - s_end) / (1.0 - s_end))


def rot(deg):
    r = np.deg2rad(deg); return np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]])   # y-down screen: +deg = CCW


class Effect:
    look_match = False
    grade = {'gains': (1.0, 1.0, 1.0), 'sat': 1.0}

    def __init__(self, spec, eng):
        self.spec, self.eng = spec, eng
        self.dur = spec.get('build_dur', 2.9)
        self.words = [self._word(*w) for w in WORDS]
        self.k0 = None
        self.face_track = []
        self.boxes = {}
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = 1 - 0.16 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        self.vig = np.clip(self.vig, 0.72, 1.0)
        rng = np.random.default_rng(7)
        self.grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1) * 1.6

    # ---------- word masks (text space, 2x and 1x mips) ----------
    def _word(self, key, text, left, base, cap, width, t_in, kind):
        S = 0.5 if kind == 'ghost' else 2               # ghosts are pixelated in screen space: a coarse mask is enough
        k = ORIG_TO_WORLD * S                            # mask px per orig px
        tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
        f = _fnt(kind, 400)
        bb = tmp.textbbox((0, 0), text, font=f)
        px = 400 * cap * k / (bb[3] - bb[1])             # font px so the caps are `cap` orig px tall
        f2 = _fnt(kind, px)
        bb = tmp.textbbox((0, 0), text, font=f2)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        ww = int(round(width * k)) if width else tw      # anamorphic fit to the measured width (orig font differs)
        im = Image.new('L', (tw + 8, th + 8), 0)
        ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), text, font=f2, fill=255)
        im = im.crop((4, 4, 4 + tw, 4 + th))
        if ww != tw: im = im.resize((ww, th), Image.LANCZOS)
        pad = 24
        canvas = Image.new('L', (ww + 2 * pad, th + 2 * pad), 0); canvas.paste(im, (pad, pad))
        w, h = canvas.size
        if kind == 'ghost':
            mm = {0.5: np.asarray(canvas, np.uint8)}
        else:
            mm = {2: np.asarray(canvas, np.uint8),
                  1: np.asarray(canvas.resize((max(1, w // 2), max(1, h // 2)), Image.LANCZOS), np.uint8)}
        wid = ww / k
        if isinstance(left, tuple): left = left[1] - wid          # ('R', x): right-aligned at x
        c_text = np.array([left + wid / 2, base - cap / 2], np.float64)        # glyph-box centre, text space (orig px)
        centre = rot(ANG) @ c_text * ORIG_TO_WORLD                             # world px, face at origin
        return dict(key=key, text=text, m=mm, size2=(w, h), centre=centre, t_in=t_in, kind=kind)

    # world <- text-mask (mip px) affine; then output(2x) <- world
    def _affine(self, wd, mip, t, extra_u=0.0, o=2):
        mh, mw = wd['m'][mip].shape
        scale_mip = float(mip)                          # mask px per world px at this mip (mip 2 = 2x mask)
        cm = np.array([mw, mh], np.float64) / 2 / scale_mip   # mask centre in world px
        Rt = rot(ANG)
        u = Rt @ np.array([1.0, 0.0])
        s, r = cam_scale(t), cam_rot(t)
        Rc = rot(r)
        # output = F + s*Rc*(centre + extra_u*u + Rt*((m/scale_mip) - cm))   (all in 1x output px) ; we want 2x
        A = o * s * Rc @ Rt / scale_mip
        b = o * (F + s * Rc @ (wd['centre'] + type_offset(t) + extra_u * u - Rt @ cm))
        return np.hstack([A, b[:, None]]).astype(np.float64)

    def _warp_word(self, wd, t, extra_u=0.0, o=2):
        s = cam_scale(t)
        mip = (2 if s >= 0.75 else 1) if wd['kind'] != 'ghost' else 0.5
        M = self._affine(wd, mip, t, extra_u, o)
        return cv2.warpAffine(wd['m'][mip], M, (o * W, o * H), flags=cv2.INTER_LANCZOS4 if o == 2 else cv2.INTER_LINEAR,
                              borderValue=0)

    def _light(self, t):
        """world-space window light: soft shadow band across the top of the floor + a lit shaft"""
        s, r = cam_scale(t), cam_rot(t)
        Ri = rot(-r)
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float64)
        P = np.stack([xx - F[0], yy - F[1]], -1) / s @ Ri.T            # world coords (face origin)
        d = P[..., 0] * np.sin(np.deg2rad(-12)) + P[..., 1] * np.cos(np.deg2rad(-12))
        band = 1 - 0.34 * (1 - ease_vec((d + 1150) / 480))            # top shadow (orig rows 0-120: 139 vs 200)
        shaft = 1 + 0.05 * np.exp(-((d + 500) / 260) ** 2)
        expo = 1.0 - 0.07 * ease_io((t - 0.62) / 0.4)
        L = (band * shaft * expo).astype(np.float32)
        return cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)

    def _type_frame(self, t):
        """floor + ghost + crisp words at time t -> rgb (H,W,3) float"""
        acc = np.zeros((2 * H, 2 * W), np.float32)      # crisp red coverage (2x)
        cols = []                                       # (mask2x, colour) for words in their entry flash
        ghost = np.zeros((H, W), np.float32)
        for wd in self.words:
            if t < wd['t_in']: continue
            p = (t - wd['t_in']) / ENTRY
            if wd['kind'] == 'ghost':
                g = self._warp_word(wd, t, ENTRY_OFF * 0.25 * (1 - ease_out(p)), o=1).astype(np.float32) / 255
                ghost = np.maximum(ghost, g)
                continue
            if wd['kind'] == 'small':                    # small last line: pops on word by word, no slide
                m = self._warp_word(wd, t).astype(np.float32) / 255
                cols.append((m, COL.get(wd['key'], RED))); continue
            if p >= 1:
                m = self._warp_word(wd, t).astype(np.float32) / 255
                cols.append((m, COL.get(wd['key'], RED))); continue
            # slam-in: subframe average along the baseline (directional blur), colour pale -> red
            off = ENTRY_OFF * (1 - ease_out(p))
            m = self._warp_word(wd, t, off).astype(np.float32) / 255
            # directional blur along the (camera-rotated) baseline, length = distance travelled in one frame
            off_prev = ENTRY_OFF * (1 - ease_out(max(p - (1 / 30) / ENTRY, 0)))
            Lb = int(2 * cam_scale(t) * (off_prev - off) * 1.2)
            if Lb > 2:
                ang = ANG + cam_rot(t)
                m = cv2.filter2D(m, -1, line_kernel(Lb, ang))
            cols.append((m, PALE * (1 - ease_out(p / 0.7)) + COL.get(wd['key'], RED) * ease_out(p / 0.7)))
        blk_m = cv2.resize(acc, (W, H), interpolation=cv2.INTER_AREA)
        for m_, _c in cols: blk_m = np.maximum(blk_m, cv2.resize(m_, (W, H), interpolation=cv2.INTER_AREA))
        gap = max(6, int(40 * cam_scale(t)))
        ghost = ghost * (1 - cv2.dilate((blk_m > 0.2).astype(np.uint8), np.ones((gap, gap), np.uint8)).astype(np.float32))
        # pixelate the ghosts in screen space
        blk = int(round(26 - 13 * ease_io((t - 0.75) / 0.55)))
        gs = cv2.resize(ghost, (W // blk + 1, H // blk + 1), interpolation=cv2.INTER_AREA)
        gs = np.clip((gs - 0.5) * 2.2 + 0.5, 0, 1)
        ghost = cv2.resize(gs, ((W // blk + 1) * blk, (H // blk + 1) * blk), interpolation=cv2.INTER_NEAREST)[:H, :W]
        # 2x -> 1x LANCZOS
        def down(a2):
            return np.asarray(Image.fromarray(np.clip(a2 * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS),
                              np.float32) / 255
        img = np.broadcast_to(FLOOR, (H, W, 3)).astype(np.float32).copy()
        img = img * (1 - ghost[..., None]) + GHOST * ghost[..., None]
        a = np.clip((down(acc) - 0.5) * 1.5 + 0.5, 0, 1)      # per-layer crisping (e151 / poster.crisp k 1.5)
        img = img * (1 - a[..., None]) + RED * a[..., None]
        for m, col in cols:
            a = np.clip((down(m) - 0.5) * 1.5 + 0.5, 0, 1)
            img = img * (1 - a[..., None]) + col * a[..., None]
        self._last_type_alpha = a
        return img

    def plate_box(self, t, ctx):
        return (0, 0, self.eng.plate.w, self.eng.plate.h)

    # ---------- person cut-out ----------
    def _person(self, t, ctx):
        fb = ctx.face
        if fb is None: return None
        fx, fy, fw, fh = fb
        if self.k0 is None: self.k0 = FACE0 / fh
        s, r = cam_scale(t), cam_rot(t)
        # head parallax: the head is nearer the overhead camera than the floor, so on the pull-back it shrinks faster
        # than the type (head/floor scale = Z/(Z-h) falls toward 1). Start face 89 px-equivalent (orig 79 px x1.125),
        # hold lands on the measured 0.019.
        k = (1 + (BOOST - 1) * min(1.0, max(0.0, (1 - s) / (1 - S_HOLD)))) * self.k0 * s * (1 + (89.0 / FACE0 - 1) * max(0.0, (s - S_HOLD) / (1 - S_HOLD)))
        src, mt = ctx.src, ctx.matte
        ph, pw = mt.shape
        x0, x1 = int(max(0, fx - 2.6 * fw)), int(min(pw, fx + 3.6 * fw))
        y0, y1 = int(max(0, fy - 2.0 * fh)), int(min(ph, fy + 4.6 * fh))
        crop = src[y0:y1, x0:x1]; ma = mt[y0:y1, x0:x1].copy()
        # feather the crop border (a person cut by the plate edge must not print a straight line)
        fz = max(4, int(0.15 * fw))
        ry = np.clip(np.minimum(np.arange(y1 - y0), (y1 - y0 - 1) - np.arange(y1 - y0)) / fz, 0, 1)
        rx = np.clip(np.minimum(np.arange(x1 - x0), (x1 - x0 - 1) - np.arange(x1 - x0)) / fz, 0, 1)
        ma *= (ry[:, None] * rx[None, :]) ** 1.5
        cw, ch = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
        rgb = np.asarray(Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8)).resize((cw, ch), Image.LANCZOS), np.float32)
        al = np.asarray(Image.fromarray((ma * 255).astype(np.uint8)).resize((cw, ch), Image.LANCZOS), np.float32) / 255
        # face centre + chin in cut-out px
        fcx, fcy = (fx + fw / 2 - x0) * k, (fy + fh / 2 - y0) * k
        chin = (fy + fh * 1.02 - y0) * k
        # foreshorten below the chin (overhead view): rows below the chin compressed to FS, face rows untouched
        FS = 0.58
        oh = int(np.ceil(chin + (ch - chin) * FS))
        yy = np.arange(oh, dtype=np.float32)
        ys = np.where(yy <= chin, yy, chin + (yy - chin) / FS)
        mapy = np.repeat(ys[:, None], cw, 1).astype(np.float32)
        mapx = np.repeat(np.arange(cw, dtype=np.float32)[None, :], oh, 0)
        rgb = cv2.remap(rgb, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = cv2.remap(al, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        # waist fade (in compressed px): from chin + 1.15 face h to chin + 2.0 face h
        fhk = fh * k
        fade = 1 - np.clip((yy - (chin + 0.45 * fhk)) / (0.75 * fhk), 0, 1)   # earlier, softer: no table edge
        al = al * (fade * fade)[:, None]
        # rotation pulse (only during the whip): rotate about the face centre
        if abs(r) > 0.05:
            M = cv2.getRotationMatrix2D((fcx, fcy), r, 1.0)
            rgb = cv2.warpAffine(rgb, M, (cw, oh), flags=cv2.INTER_LANCZOS4)
            al = cv2.warpAffine(al, M, (cw, oh), flags=cv2.INTER_LANCZOS4)
        ox, oy = int(round(F[0] - fcx)), int(round(F[1] - fcy))
        RGB = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
        sx0, sy0 = max(0, -ox), max(0, -oy)
        dx0, dy0 = max(0, ox), max(0, oy)
        hh, ww = min(oh - sy0, H - dy0), min(cw - sx0, W - dx0)
        RGB[dy0:dy0 + hh, dx0:dx0 + ww] = rgb[sy0:sy0 + hh, sx0:sx0 + ww]
        A[dy0:dy0 + hh, dx0:dx0 + ww] = np.clip(al[sy0:sy0 + hh, sx0:sx0 + ww], 0, 1)
        fo = (F[0] - fw * k / 2, F[1] - fh * k / 2, fw * k, fh * k)
        self.face_track.append({'t': round(t, 4), 'box': [round(float(v), 1) for v in fo]})
        return RGB, A, fhk

    def render(self, t, ctx):
        whip = 0.60 <= t <= 1.0
        if whip:      # camera motion blur on floor + type (person stays sharp)
            subs = [t + d for d in np.linspace(-1 / 60, 1 / 60, 5)]
            img = sum(self._type_frame(tt) for tt in subs) / len(subs)
        else:
            img = self._type_frame(t)
        person = self._person(t, ctx)
        if person is not None:
            RGB, A, fhk = person
            # contact shadow falling left (light from the right, like the orig) + soft ambient occlusion
            sh = cv2.GaussianBlur(A, (0, 0), max(2.0, 0.40 * fhk))
            M = np.float32([[1, 0, -0.75 * fhk], [0, 1, -0.10 * fhk]])
            sh = cv2.warpAffine(sh, M, (W, H))
            ao = cv2.GaussianBlur(A, (0, 0), max(2.0, 0.9 * fhk))
            img = img * (1 - 0.42 * sh[..., None]) * (1 - 0.18 * ao[..., None])
        img = img * self._light(t)[..., None] * self.vig[..., None] + self.grain[..., None]
        layers = [dict(rgb=np.clip(img, 0, 255), a=np.ones((H, W), np.float32), name='floor')]
        if person is not None:
            layers.append(dict(rgb=RGB, a=A, name='person'))
        return layers

    def manifest(self):
        # text boxes for the gate: settled words on the hold, in output px (bbox of the warped mask)
        tb = []
        for key, tm in (('lakh', 2.0), ('of', 2.2), ('ten', 1.8)):
            wd = next(w for w in self.words if w['key'] == key)
            m = self._warp_word(wd, tm)
            m = np.asarray(Image.fromarray(m).resize((W, H), Image.LANCZOS))
            ys, xs = np.nonzero(m > 20)
            box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            tb.append({'name': key, 'box': box, 't_in': tm - 0.2, 't_out': tm + 0.2})
        wd = next(w for w in self.words if w['key'] == 'ten')
        m = np.asarray(Image.fromarray(self._warp_word(wd, 2.6)).resize((W, H), Image.LANCZOS))
        ys, xs = np.nonzero(m > 250)
        cy, cx = int(np.median(ys)), int(np.median(xs))
        pal = {'red': {'t': 2.6, 'box': [cx - 30, cy - 30, cx + 30, cy + 30]},
               'floor': {'t': 0.3, 'box': [760, 1250, 1000, 1500]}}
        return {'offset': 0.0, 'text_boxes': tb, 'palette_boxes': pal, 'face_out_track': self.face_track,
                'words': [w[:2] for w in WORDS], 'version': V}


def ease_vec(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def line_kernel(L, ang):
    """normalised line kernel of length L px along angle ang (deg, up from horizontal, y-down screen)"""
    L = max(int(L), 1); k = np.zeros((2 * L + 1, 2 * L + 1), np.float32)
    ca, sa = np.cos(np.deg2rad(ang)), -np.sin(np.deg2rad(ang))
    for i in range(-L, L + 1):
        k[int(round(L + i * sa)), int(round(L + i * ca))] = 1
    return k / k.sum()
