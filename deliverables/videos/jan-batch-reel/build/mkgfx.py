"""v4 physical props -> gfx/  (run: /usr/bin/python3 -I mkgfx.py)
  dice_1..8.png   real dice photographed in Flow on green, keyed out (flow/props/dice.jpg)
  shade.jpg       the desk's own light: the January plate's paper luminance with the print removed (leaf shadows, window streaks);
                  multiplied over anything that lies on the page so it sits in the same light. shade.js = coarse grid for small items.
  polaroid.png    matte print paper, tape_*.png washi tape, grain.png paper grain."""
import sys, os, json
sys.path.append('/Users/lollyg/Library/Python/3.9/lib/python/site-packages')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('gfx', exist_ok=True)
rng = np.random.default_rng(27)

# ---------- dice
im = cv2.imread('flow/props/dice.jpg').astype(np.float32)
b, g, r = im[..., 0], im[..., 1], im[..., 2]
d = g - np.maximum(r, b)
a = 1 - np.clip((d - 28) / 70, 0, 1)
a = cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2); a = cv2.GaussianBlur(a, (0, 0), 1.2)
g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2)                    # despill
rgb = np.dstack([r, g2, b])
n, lab, st, cen = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8), 8)
comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 20000]
comps.sort(key=lambda i: (round(cen[i][1] / 400), cen[i][0]))
print('dice found', len(comps))
for k, i in enumerate(comps):
    x, y, w, h = st[i, :4]; p = 14
    x0, y0, x1, y1 = max(0, x - p), max(0, y - p), x + w + p, y + h + p
    al = (a[y0:y1, x0:x1] * (lab[y0:y1, x0:x1] == i).astype(np.float32))
    al = np.maximum(al, cv2.GaussianBlur(al, (0, 0), 1) * (a[y0:y1, x0:x1] > 0))
    out = np.dstack([rgb[y0:y1, x0:x1], al * 255]).clip(0, 255).astype(np.uint8)
    S = 240 / max(out.shape[:2]); out = cv2.resize(out, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    Image.fromarray(out).save(f'gfx/dice_{k + 1}.png'); print(' dice', k + 1, out.shape)

# ---------- shade map
pl = cv2.imread('flow/plateB_2k.jpg').astype(np.float32); mk = cv2.imread('flow/paper_mask.png', 0).astype(np.float32) / 255
lum = pl.max(axis=2)                                               # max channel: ignores the gold rules and navy numerals best
lum = cv2.resize(lum, (765, 1360), interpolation=cv2.INTER_AREA); m = cv2.resize(mk, (765, 1360), interpolation=cv2.INTER_AREA)
m = (m > .98).astype(np.float32); m = cv2.erode(m, np.ones((9, 9), np.uint8))
med = float(np.median(lum[m > .5])); lum = np.where(m > .5, lum, med)             # keep the dark desk out of the filters
lum = cv2.dilate(lum, np.ones((7, 7), np.uint8))                   # grow the paper over the thin print
lum = cv2.medianBlur(lum.clip(0, 255).astype(np.uint8), 15).astype(np.float32)
m = cv2.erode(m, np.ones((21, 21), np.uint8))
num = cv2.GaussianBlur(lum * m, (0, 0), 12); den = cv2.GaussianBlur(m, (0, 0), 12)
far_n = cv2.GaussianBlur(lum * m, (0, 0), 90); far_d = cv2.GaussianBlur(m, (0, 0), 90)
w = np.clip(den / .5, 0, 1)
sh = w * num / np.maximum(den, 1e-3) + (1 - w) * np.where(far_d > 1e-3, far_n / np.maximum(far_d, 1e-3), med)
sh = cv2.GaussianBlur(sh, (0, 0), 5)
ref = np.percentile(sh[m > .5], 92); sh = np.clip(sh / ref, .55, 1.0)
sh = 1 - (1 - sh) * 1.0
cv2.imwrite('gfx/shade.jpg', (sh * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
grid = cv2.resize(sh, (51, 91), interpolation=cv2.INTER_AREA)
open('gfx/shade.js', 'w').write('window.SHADE=' + json.dumps(dict(w=51, h=91, v=[round(float(v), 3) for v in grid.flatten()])) + ';')
print('shade', sh.min(), sh.mean())

# ---------- grain tile
gr = rng.normal(0, 1, (256, 256)); gr = cv2.GaussianBlur(gr, (0, 0), .7); gr = gr / np.abs(gr).max()
Image.fromarray((232 + gr * 23).clip(0, 255).astype(np.uint8)).save('gfx/grain.png')

# ---------- polaroid paper (2x of 680x830)
W, H = 1360, 1660
base = np.ones((H, W, 3), np.float32) * np.array([250, 247, 240], np.float32)
low = cv2.resize(rng.normal(0, 1, (H // 40, W // 40)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
fine = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)
base += (low * 1.6 + fine * 3.2)[..., None]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
edge = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy])
base -= (np.clip(1 - edge / 7, 0, 1) * 16)[..., None]            # the cut edge of the card
base += (np.clip(1 - (xx + yy) / 2200, 0, 1) * 4)[..., None]     # light from the top left
cd = np.hypot(W - xx, H - yy)                                      # bottom right corner lifts a little: catches light, then a soft fold shadow
base += (np.clip(1 - cd / 190, 0, 1) * 7)[..., None]
base -= (np.exp(-((cd - 230) / 34) ** 2) * 9)[..., None]
al = np.ones((H, W), np.float32) * 255
pim = Image.fromarray(np.dstack([base.clip(0, 255), al]).astype(np.uint8))
msk = Image.new('L', (W, H), 0); ImageDraw.Draw(msk).rounded_rectangle([0, 0, W - 1, H - 1], 12, fill=255); pim.putalpha(msk)
pim.save('gfx/polaroid.png')

# ---------- washi tape (2x of 230x60), torn ends, soft stripes, slightly see-through
def tape(name, col, stripe):
    w, h = 460, 120
    t = np.ones((h, w, 3), np.float32) * np.array(col, np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = ((xx + yy * .9) % 44 < 15).astype(np.float32); s = cv2.GaussianBlur(s, (0, 0), 1.2)
    t = t * (1 - s[..., None] * .55) + np.array(stripe, np.float32) * s[..., None] * .55
    t += cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1)[..., None] * 3.5
    t += (np.exp(-((yy - h * .28) / 9) ** 2) * 9)[..., None]       # a sheen line
    a = np.ones((h, w), np.float32) * .86
    xp = np.arange(0, h + 12, 12); lz = np.interp(np.arange(h), xp, rng.uniform(4, 16, len(xp))); rz = np.interp(np.arange(h), xp, rng.uniform(4, 16, len(xp)))
    a[xx < lz[:, None]] = 0; a[xx > w - 1 - rz[:, None]] = 0
    a = cv2.GaussianBlur(a, (0, 0), .7)
    Image.fromarray(np.dstack([t.clip(0, 255), a * 255]).astype(np.uint8)).save(f'gfx/tape_{name}.png')
tape('gold', (226, 190, 96), (250, 232, 170)); tape('sage', (150, 190, 176), (214, 234, 224)); tape('rose', (226, 160, 148), (246, 214, 204))
print('done')
