#!/usr/bin/env /usr/bin/python3
"""Timeline for the Bosch 'one share becomes 20' reel (style: Gold Toybox).
Segments = one continuous range of one take each, so no sentence is cut. Shots = picture-only changes inside a segment.
Cues and captions come from word times (words2.json: each spoken stretch transcribed on its own). Writes tl.json + tl.js."""
import json, re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
W2 = json.load(open(os.path.join(HERE, "..", "words2.json")))
FPS = 30
# seg: take, in, out, word keys, shots [(take_time, id, layout, {cue: take_time})]
# layouts: wide / tight = her framing; flow = full-screen animation; split = animation band on top, her below
SEGS = [
 dict(k="s1", take="IMG_9663", a=2.12, b=11.20, keys=["IMG_9663@2.26", "IMG_9663@5.82", "IMG_9663@9.39", "IMG_9663@10.33"], shots=[
   (2.12, "hook", "tight", {"one": 3.03}),
   (4.22, "burst", "flow", {"n20": 4.97}),
   (5.50, "bosch", "wide", {"w": 5.80}),
   (7.18, "cake", "split", {"c75": 7.63, "india": 8.45}),
   (9.06, "why", "wide", {"w": 9.30}),
   (10.02, "sip", "tight", {"w": 10.30})]),
 dict(k="s2", take="IMG_9666", a=11.50, b=20.25, keys=["IMG_9666@11.66"], shots=[
   (11.50, "price", "split", {"card": 12.39, "p": 13.85}),
   (15.32, "pricey", "tight", {"w": 15.47, "one": 16.61}),
   (17.45, "surprise", "wide", {"d": 19.31, "s": 19.59})]),
 dict(k="s3", take="IMG_9669", a=3.05, b=16.35, keys=["IMG_9669@3.20", "IMG_9669@8.02", "IMG_9669@13.55"], shots=[
   (3.05, "first", "wide", {"t": 3.71}),
   (4.92, "slice", "flow", {"one": 5.35, "five": 7.07}),
   (7.86, "ontop", "tight", {"t": 9.17}),
   (10.62, "gift", "flow", {"every": 11.11, "three": 12.59}),
   (13.40, "twenty", "wide", {"sheet": 13.70, "n20": 15.56})]),
 dict(k="s4", take="IMG_9672", a=1.30, b=11.00, keys=["IMG_9672@1.45"], shots=[
   (1.30, "excited", "wide", {}),
   (3.12, "wont", "wide", {"p": 4.14, "nope": 5.82}),
   (6.28, "adjust", "split", {"auto": 6.78, "p": 8.36, "eq": 9.50})]),
 dict(k="s5", take="IMG_9675", a=3.98, b=10.55, keys=["IMG_9675@4.13"], shots=[
   (3.98, "heavy", "tight", {"w": 5.44}),
   (6.26, "belt", "flow", {"w": 7.22}),
   (8.62, "see", "wide", {"a": 8.76, "b": 9.36, "c": 9.94})]),
 dict(k="s6", take="IMG_9676", a=4.90, b=10.40, keys=["IMG_9676@5.04"], shots=[
   (4.90, "signoff", "wide", {"card": 5.05}),
   (7.46, "follow", "tight", {"tag": 7.61, "more": 8.35})]),
]
END_SEC = 2.6
KEY = set("""share 20 bosch 75 india why? ₹57,000 pricey double surprise first split 5 parts bonus 3 more
excited nope! automatically ₹2,850 affordable companies hiral goel mummies lessons""".split())
FIX = {"Posh": "Bosch", "Heeral": "Hiral", "Sip": "Sit", "Learn.": "learn.", "2850": "₹2,850"}

def clean(ws):
    out = []
    for w, s, e in ws:
        w = FIX.get(w, w)
        if w in (",000,", ",000") and out: out[-1][0] = "₹57,000" + ("," if w.endswith(",") else ""); out[-1][2] = e; continue
        if w in ("Rs", "rupees."):
            if w == "rupees." and out: out[-1][0] = out[-1][0].rstrip(",") + "."; out[-1][2] = e
            continue
        out.append([w, s, e])
    return out

def chunks(ws):
    cards, cur = [], []
    weak = {"a", "the", "of", "to", "in", "on", "at", "his", "her", "your", "and", "is", "are", "that", "as", "for", "i", "i'm", "it's", "an", "its", "like", "with", "this", "we", "what",
            "one", "too", "just", "so", "has", "be", "you", "each", "every", "more", "much", "why", "do", "am", "me", "new", "heavy", "price", "double", "single", "costs", "around", "top"}
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        punct = w[0][-1] in ",.?!"
        long_gap = nxt and nxt[1] - w[2] > 0.35
        full = len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 12
        if nxt is None or punct or long_gap or (full and w[0].lower().strip(",.") not in weak) or len(cur) >= 4:
            cards.append(cur); cur = []
    return cards

def nframes(path):
    r = subprocess.run(["/opt/homebrew/bin/ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)

tl = dict(fps=FPS, segs=[], shots=[], caps=[])
f = 0
for S in SEGS:
    k, a, b = S["k"], S["a"], S["b"]
    p = os.path.join(HERE, "seg", k + ".mp4")
    n = (nframes(p) if os.path.exists(p) else 0) or round((b - a) * FPS)
    tl["segs"].append(dict(k=k, f0=f, n=n, a=a, take=S["take"]))
    fr = lambda t: f + max(0, min(n, round((t - a) * FPS)))
    sh = S["shots"]
    for i, (t, sid, layout, cues) in enumerate(sh):
        t1 = sh[i + 1][0] if i + 1 < len(sh) else b + 9
        tl["shots"].append(dict(id=sid, layout=layout, seg=k, f0=fr(t), f1=fr(t1), cues={c: fr(v) - fr(t) for c, v in cues.items()}))
    ws = clean([list(w) for key in S["keys"] for w in W2[key]])
    for i in range(1, len(ws)): ws[i][1] = min(max(ws[i][1], ws[i - 1][2] - 0.02), ws[i][2] - 0.06)
    cs = chunks(ws); merged = []
    for c in cs:
        if merged and len(c) == 1 and c[0][1] - merged[-1][-1][2] < 0.35 and len(" ".join(w[0] for w in merged[-1] + c)) <= 17:
            merged[-1] = merged[-1] + c
        else: merged.append(c)
    cs = merged
    for j, c in enumerate(cs):
        c0 = fr(c[0][1] - 0.04)
        c1 = fr(cs[j + 1][0][1] - 0.04) if j + 1 < len(cs) else fr(c[-1][2] + 0.30)
        if j + 1 < len(cs) and cs[j + 1][0][1] - c[-1][2] > 0.6: c1 = fr(c[-1][2] + 0.30)
        html = " ".join(f"<b>{w[0]}</b>" if w[0].lower().rstrip(",.") in KEY else w[0] for w in c)
        if c1 > c0: tl["caps"].append(dict(f0=c0, f1=c1, html=html, text=" ".join(w[0] for w in c)))
    f += n
MORPH = bool(os.environ.get("MORPH"))
tl["morph"] = MORPH
tl["end"] = dict(f0=f, f1=f + round((END_SEC + (1.6 if MORPH else 0)) * FPS))
tl["total"] = tl["end"]["f1"]
json.dump(tl, open(os.path.join(HERE, "tl.json"), "w"), indent=1)
open(os.path.join(HERE, "tl.js"), "w").write("window.TL=" + json.dumps(tl) + ";")
print("total", tl["total"], "frames", round(tl["total"] / FPS, 2), "s")
for s in tl["shots"]: print(f'{s["f0"]:5d} {s["f0"]/30:6.2f}-{s["f1"]/30:6.2f} {s["layout"]:6s} {s["id"]:10s} {s["cues"]}')
print(" | ".join(c["text"] for c in tl["caps"]))
