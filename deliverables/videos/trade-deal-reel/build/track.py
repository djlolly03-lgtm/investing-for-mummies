#!/usr/bin/env /usr/bin/python3
"""Face box per frame per segment (YuNet on the 1080 proxy) -> faces.json; person matte for the 'thennow' shot -> matte/NNNNN.png"""
import cv2, json, os, numpy as np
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
    print(s["k"], len(rows), "frames  median face", np.median(a, 0).round(0).tolist(), flush=True)
json.dump(faces, open(os.path.join(HERE, "faces.json"), "w"))

import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
sh = next(s for s in TL["shots"] if s["id"] == "thennow"); sg = next(s for s in TL["segs"] if s["k"] == sh["seg"])
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),
    output_confidence_masks=True, output_category_mask=False))
os.makedirs(os.path.join(HERE, "matte"), exist_ok=True)
cap = cv2.VideoCapture(os.path.join(HERE, "seg", sh["seg"] + "_1080.mp4")); cap.set(cv2.CAP_PROP_POS_FRAMES, sh["f0"] - sg["f0"]); prev = None
for F in range(sh["f0"], sh["f1"]):
    ok, fr = cap.read()
    if not ok: break
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    a = 1 - res.confidence_masks[0].numpy_view().astype(np.float32).squeeze(); a = np.clip((a - 0.3) / 0.4, 0, 1)
    if prev is not None: a = np.where(np.abs(a - prev) < 0.25, 0.5 * a + 0.5 * prev, a)
    prev = a
    a = cv2.GaussianBlur(a, (0, 0), 1.4)
    cv2.imwrite(os.path.join(HERE, "matte", f"f{F:05d}.png"), (a * 255).astype(np.uint8))
print("matte done")
