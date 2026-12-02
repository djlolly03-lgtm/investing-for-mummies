#!/usr/bin/env /usr/bin/python3
"""Face box per frame for each segment (YuNet on the 1080 proxy), plus the hook matte (MediaPipe selfie multiclass).
Writes faces.json {seg: [[cx,cy,w,h] per frame, proxy pixels]} and matte/00000.png for the hook frames of s1."""
import cv2, json, os, numpy as np, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "tl.json")))
yn = cv2.FaceDetectorYN.create(os.path.expanduser("~/.claude/skills/effects/models/yunet.onnx"), "", (540, 960), 0.6, 0.3, 20)
faces = {}
for s in TL["segs"]:
    cap = cv2.VideoCapture(os.path.join(HERE, "seg", s["k"] + "_1080.mp4")); rows = []; last = None
    while True:
        ok, fr = cap.read()
        if not ok: break
        _, det = yn.detect(cv2.resize(fr, (540, 960)))
        if det is not None and len(det):
            d = max(det, key=lambda r: r[2] * r[3]); x, y, w, h = [float(v) * 2 for v in d[:4]]; last = [x + w / 2, y + h / 2, w, h]
        rows.append(last)
    first = next(r for r in rows if r); rows = [r or first for r in rows]
    faces[s["k"]] = rows; a = np.array(rows)
    print(s["k"], len(rows), "frames  median face", np.median(a, 0).round(0).tolist())
json.dump(faces, open(os.path.join(HERE, "faces.json"), "w"))

# hook matte
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
hook = next(s for s in TL["shots"] if s["id"] == "hook"); n = hook["f1"] - hook["f0"] + 2
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),
    output_confidence_masks=True, output_category_mask=False))
os.makedirs(os.path.join(HERE, "matte"), exist_ok=True)
cap = cv2.VideoCapture(os.path.join(HERE, "seg", "s1_1080.mp4")); prev = None
for i in range(n):
    ok, fr = cap.read()
    if not ok: break
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    bg = res.confidence_masks[0].numpy_view().astype(np.float32).squeeze()          # class 0 = background
    a = 1 - bg; a = np.clip((a - 0.3) / 0.4, 0, 1)
    if prev is not None: a = np.where(np.abs(a - prev) < 0.25, 0.5 * a + 0.5 * prev, a)
    prev = a
    # the striped dress punches holes in the mask: close it, then fill every enclosed hole of the body
    solid = cv2.morphologyEx((a > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    fy = int(faces["s1"][i][1] + 0.9 * faces["s1"][i][3])               # below the chin the body is one solid span per row
    for yy in range(fy, solid.shape[0]):
        xs = np.flatnonzero(solid[yy])
        if len(xs): solid[yy, xs[0]:xs[-1] + 1] = 1
    cnts, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cnts:
        big = max(cnts, key=cv2.contourArea); fill = np.zeros_like(solid); cv2.drawContours(fill, [big], -1, 1, -1)
        fill = cv2.erode(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        a = np.maximum(a, fill.astype(np.float32)) * cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 1.6)
    cv2.imwrite(os.path.join(HERE, "matte", f"{i:05d}.png"), (a * 255).astype(np.uint8))
print("matte frames", i + 1)
