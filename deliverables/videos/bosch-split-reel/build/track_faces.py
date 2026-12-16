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

