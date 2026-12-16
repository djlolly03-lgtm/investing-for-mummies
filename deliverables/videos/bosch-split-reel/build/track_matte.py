#!/usr/bin/env /usr/bin/python3
"""Person matte (MediaPipe) for the shots whose words sit behind her -> matte/fNNNNN.png at proxy scale. usage: track_matte.py why,wont"""
import cv2, json, os, sys, numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(HERE, "tl.json")))
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),
    output_confidence_masks=True, output_category_mask=False))
os.makedirs(os.path.join(HERE, "matte"), exist_ok=True)
for sid in sys.argv[1].split(","):
    sh = next(s for s in TL["shots"] if s["id"] == sid); sg = next(s for s in TL["segs"] if s["k"] == sh["seg"])
    cap = cv2.VideoCapture(os.path.join(HERE, "seg", sh["seg"] + "_1080.mp4")); prev = None
    for _ in range(sh["f0"] - sg["f0"]): cap.read()
    for F in range(sh["f0"], sh["f1"]):
        ok, fr = cap.read()
        if not ok: break
        res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
        a = 1 - res.confidence_masks[0].numpy_view().astype(np.float32).squeeze(); a = np.clip((a - 0.3) / 0.4, 0, 1)
        if prev is not None: a = np.where(np.abs(a - prev) < 0.25, 0.5 * a + 0.5 * prev, a)
        prev = a
        solid = cv2.morphologyEx((a > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
        cnts, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if cnts:
            fill = np.zeros_like(solid); cv2.drawContours(fill, [max(cnts, key=cv2.contourArea)], -1, 1, -1)
            fill = cv2.erode(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
            a = np.maximum(a, fill.astype(np.float32)) * cv2.dilate(fill, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), 1.4)
        cv2.imwrite(os.path.join(HERE, "matte", f"f{F:05d}.png"), (a * 255).astype(np.uint8))
    print(sid, "matte", sh["f1"] - sh["f0"], "frames", flush=True)
