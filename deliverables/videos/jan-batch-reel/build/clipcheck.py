# compare a Flow clip's first/last frame with the stills we gave it. usage: python3 -I clipcheck.py clip.mp4 start.png end.png
import sys
sys.path.append('/Users/lollyg/Library/Python/3.9/lib/python/site-packages')
import cv2, numpy as np
clip, a, b = sys.argv[1:4]
cap = cv2.VideoCapture(clip); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
print(len(fr), fr[0].shape)
for name, still, idx in (('start', a, 0), ('end', b, len(fr) - 1)):
    s = cv2.imread(still); f = cv2.resize(fr[idx], (s.shape[1], s.shape[0]), interpolation=cv2.INTER_CUBIC)
    g1 = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32); g2 = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    (dx, dy), resp = cv2.phaseCorrelate(g1, g2)
    print(name, 'shift px (1080 frame)', round(dx, 2), round(dy, 2), 'resp', round(resp, 3), 'mean BGR still', s.reshape(-1, 3).mean(0).round(1), 'clip', f.reshape(-1, 3).mean(0).round(1), 'MAD', np.abs(s.astype(np.float32) - f).mean().round(2))
    # per-channel linear fit clip->still on a coarse grid
    for c in range(3):
        x = cv2.resize(f[..., c], (108, 192), interpolation=cv2.INTER_AREA).ravel().astype(np.float32); y = cv2.resize(s[..., c], (108, 192), interpolation=cv2.INTER_AREA).ravel().astype(np.float32)
        A = np.polyfit(x, y, 1); print('   ch', c, 'gain', A[0].round(3), 'offset', A[1].round(1))
# when does the clip settle to its last frame?
last = fr[-1].astype(np.float32)
d = [np.abs(f.astype(np.float32) - last).mean() for f in fr]
print('diff-to-last by frame:', ' '.join(f'{i}:{v:.1f}' for i, v in enumerate(d) if i % 3 == 0))
