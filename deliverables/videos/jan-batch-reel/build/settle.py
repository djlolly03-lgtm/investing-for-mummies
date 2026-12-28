"""Ease Hiral's last frames of a line to a near-stop, so the line lands on her face before the camera moves.
In the raw take she goes straight from "Do I have time for this?" into another question ("What if I hate it?"), so at natural speed
her mouth is already forming the next word 0.1 s after the line ends. This re-times the tail of a frame set: frames up to `keep` play as shot,
then the source position advances by the given per-frame steps (each < 1 = slower). In-between frames are made by optical flow
(both neighbours warped toward the in-between moment, then mixed), not by a plain dissolve, so nothing ghosts.
usage: settle.py <frame dir> <keep> <step,step,...>      e.g. settle.py fr/hq1 40 0.9,0.8,0.7,...
Writes NNNN.jpg for frame keep+1 onward in place (originals are first copied to <dir>_src)."""
import sys, os, shutil
sys.path.append('/Users/lollyg/Library/Python/3.9/lib/python/site-packages')
import cv2, numpy as np
d, keep, steps = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3].split(',')]
src = d.rstrip('/') + '_src'
if not os.path.isdir(src): shutil.copytree(d, src)
n = len([f for f in os.listdir(src) if f.endswith('.jpg')])
rd = lambda i: cv2.imread(f'{src}/{i:04d}.jpg')
def between(A, B, a):
    gA, gB = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), cv2.cvtColor(B, cv2.COLOR_BGR2GRAY)
    fl = cv2.calcOpticalFlowFarneback(gA, gB, None, 0.5, 5, 41, 4, 7, 1.5, 0)
    h, w = gA.shape; x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    Aw = cv2.remap(A, x - a * fl[..., 0], y - a * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    Bw = cv2.remap(B, x + (1 - a) * fl[..., 0], y + (1 - a) * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(Aw, 1 - a, Bw, a, 0)
pos = float(keep); out = []
for k, st in enumerate(steps):
    pos += st; i = keep + 1 + k; lo = int(np.floor(pos + 1e-6)); a = pos - lo
    assert lo + (1 if a > 1e-3 else 0) <= n, (pos, n)
    im = rd(lo) if a < 1e-3 else between(rd(lo), rd(lo + 1), a)
    cv2.imwrite(f'{d}/{i:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 95]); out.append(f'{i}:{pos:.2f}')
for f in os.listdir(d):                      # drop any natural-speed frames beyond the re-timed tail
    if f.endswith('.jpg') and int(f[:4]) > keep + len(steps): os.remove(f'{d}/{f}')
print(d, 'frames', keep + len(steps), '| reel frame:source frame', ' '.join(out))
