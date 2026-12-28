"""Retime a Flow clip onto reel frames (30 fps). Default blends frames where it is sped up; BLEND=0 picks the nearest real frame instead.
usage: python3 -I flowclip.py <clip.mp4> <outdir> <knots>   knots = "reelFrame:clipFrame,reelFrame:clipFrame,..."
Writes outdir/0001.jpg ... one per reel frame from the first knot to the last, 1080x1920."""
import sys, os
sys.path.append('/Users/lollyg/Library/Python/3.9/lib/python/site-packages')
import cv2, numpy as np
clip, out, knots = sys.argv[1:4]
K = [tuple(float(v) for v in k.split(':')) for k in knots.split(',')]
cap = cv2.VideoCapture(clip); src = []
while True:
    ok, f = cap.read()
    if not ok: break
    src.append(f)
N = len(src)
def cmap(r):
    if r <= K[0][0]: return K[0][1]
    for (r0, c0), (r1, c1) in zip(K, K[1:]):
        if r <= r1: return c0 + (c1 - c0) * (r - r0) / (r1 - r0)
    return K[-1][1]
os.makedirs(out, exist_ok=True)
for old in os.listdir(out):
    if old.endswith('.jpg'): os.remove(os.path.join(out, old))
r0, r1 = int(K[0][0]), int(K[-1][0])
for i, r in enumerate(range(r0, r1 + 1)):
    a, b = cmap(r), cmap(r + 1)
    if b - a <= 1.2 or os.environ.get('BLEND', '1') == '0':   # BLEND=0: always the nearest real frame (crisp, stop-motion feel; no double images)
        img = src[min(N - 1, int(round(a)))]
    else:  # box filter over the clip frames this reel frame spans
        acc = np.zeros(src[0].shape, np.float32); wsum = 0.0
        j = int(np.floor(a))
        while j < b and j < N:
            w = min(j + 1, b) - max(j, a)
            if w > 0: acc += src[j].astype(np.float32) * w; wsum += w
            j += 1
        img = np.clip(acc / max(wsum, 1e-6), 0, 255).astype(np.uint8)
    if img.shape[1] != 1080: img = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(os.path.join(out, f'{i + 1:04d}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
print(out, r1 - r0 + 1, 'frames from', N, 'clip frames')
