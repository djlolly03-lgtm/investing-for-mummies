#!/usr/bin/env /usr/bin/python3
"""Timeline for the Buffett reel: segments (one continuous range of one take each, so no sentence is ever cut),
shots (picture-only layout changes inside a segment), word cues for graphics, and captions. Writes tl.json + tl.js."""
import json, re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
W2 = json.load(open(os.path.join(HERE, "words2.json")))
FPS = 30

# seg: take, in, out (take seconds), word keys, shots [(take_time, id, layout, {cue: take_time})]
SEGS = [
 dict(k="s1", take="IMG_9322", a=28.95, b=41.85, keys=["IMG_9322@29.09"], shots=[
   (28.95, "hook", "hook", {}),
   (31.30, "feed", "split", {"p1": 31.50, "p2": 32.30, "p3": 33.14, "hi": 34.04}),
   (35.90, "onenumber", "punch", {"l2": 38.50})]),
 dict(k="s2", take="IMG_9324", a=13.35, b=26.25, keys=["IMG_9324@13.48", "IMG_9324@24.83"], shots=[
   (13.35, "timeline", "split", {"age11": 14.51, "c99": 16.39, "c50": 18.99, "c95": 21.25, "c65": 23.39}),
   (24.50, "sink", "punch", {})]),
 dict(k="s3", take="IMG_9325", a=4.65, b=18.90, keys=["IMG_9325@4.8"], shots=[
   (4.65, "secret", "split", {"x": 6.03, "ok": 8.55}),
   (10.30, "pot", "split", {"nothing": 13.19, "until": 15.49, "bubbles": 16.39, "over": 17.25})]),
 dict(k="s4", take="IMG_9327", a=1.78, b=10.08, keys=["IMG_9327@1.92"], shots=[
   (1.78, "familiar", "split", {"c1": 2.65, "c2": 3.49, "c3": 5.31}),
   (8.66, "notbehind", "punch", {"l2": 9.17})]),
 dict(k="s5", take="IMG_9332", a=12.27, b=21.48, keys=["IMG_9332@12.4", "IMG_9332@15.36"], shots=[
   (12.27, "lesson", "punch", {"l2": 13.43}),
   (15.20, "decades", "split", {"best": 16.13, "ahead": 17.63, "pot": 19.83, "today": 20.97})]),
 dict(k="s6", take="IMG_9336", a=2.10, b=9.85, keys=["IMG_9336@2.24", "IMG_9336@4.74", "IMG_9336@7.63"], shots=[
   (2.10, "send", "punch", {"l2": 3.41}),
   (4.55, "signoff", "punch2", {"name0": 4.70, "name1": 7.30})]),
]
END_SEC = 2.6

GOLD = set("96 $160 billion number woman 30s 40s 11 99% 50th 95% 65 sink secret stock compounding boiling water nothing "
           "bubbles pot career break family investing not behind lesson billionaire best decades ahead stove today "
           "woman late Hiral Goel simplify finance".lower().split())

def clean(ws):
    out = []
    for w, s, e in ws:
        if w == "%" and out: out[-1][0] += "%"; out[-1][2] = e; continue
        if w.lower().startswith("dollars"):                       # "$160 billion," reads better than "160 billion dollars,"
            out[-1][0] += "," if w.endswith(",") else ""; out[-1][2] = e; continue
        if w == "160": w = "$160"
        if w == "11.": w = "11."
        out.append([w, s, e])
    return out

def chunks(ws):
    """2-3 words a card; break after punctuation; never end a card on a function word when it can be avoided."""
    cards, cur = [], []
    weak = {"a", "the", "of", "to", "in", "on", "at", "his", "her", "your", "and", "is", "are", "that", "as", "for", "i", "i'm", "it's", "he"}
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        punct = w[0][-1] in ",.?!"
        long_gap = nxt and nxt[1] - w[2] > 0.35
        full = len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 15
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
    p = os.path.join(HERE, "seg", S["k"] + ".mp4")
    n = (nframes(p) if os.path.exists(p) else 0) or round((S["b"] - S["a"]) * FPS)
    tl["segs"].append(dict(k=S["k"], f0=f, n=n, a=S["a"]))
    fr = lambda t: f + max(0, min(n, round((t - S["a"]) * FPS)))
    for i, (t, sid, layout, cues) in enumerate(S["shots"]):
        t1 = S["shots"][i + 1][0] if i + 1 < len(S["shots"]) else S["b"] + 9
        tl["shots"].append(dict(id=sid, layout=layout, seg=S["k"], f0=fr(t), f1=fr(t1), cues={c: fr(v) - fr(t) for c, v in cues.items()}))
    ws = clean([w for key in S["keys"] for w in W2[key]])
    cs = chunks(ws)
    merged = []
    for c in cs:                                                   # a lone last word joins the card before it ("…sink" + "in.")
        if merged and len(c) == 1 and c[0][1] - merged[-1][-1][2] < 0.35 and len(" ".join(w[0] for w in merged[-1] + c)) <= 28:
            merged[-1] = merged[-1] + c
        else: merged.append(c)
    cs = merged
    for j, c in enumerate(cs):
        c0 = fr(c[0][1] - 0.04)
        c1 = fr(cs[j + 1][0][1] - 0.04) if j + 1 < len(cs) else fr(c[-1][2] + 0.30)
        if j + 1 < len(cs) and cs[j + 1][0][1] - c[-1][2] > 0.6: c1 = fr(c[-1][2] + 0.30)   # do not hold a card across a pause
        html = " ".join(f"<b>{w[0]}</b>" if re.sub(r"[^\w$%]", "", w[0]).lower() in GOLD else w[0] for w in c)
        tl["caps"].append(dict(f0=c0, f1=c1, html=html, text=" ".join(w[0] for w in c)))
    f += n
tl["end"] = dict(f0=f, f1=f + round(END_SEC * FPS))
tl["total"] = tl["end"]["f1"]
# captions hide under the name bar
sg = next(s for s in tl["shots"] if s["id"] == "signoff")
n0, n1 = sg["f0"] + sg["cues"]["name0"], sg["f0"] + sg["cues"]["name1"]
tl["caps"] = [c for c in tl["caps"] if not (c["f0"] < n1 and c["f1"] > n0)]
json.dump(tl, open(os.path.join(HERE, "tl.json"), "w"), indent=1)
open(os.path.join(HERE, "tl.js"), "w").write("window.TL=" + json.dumps(tl) + ";")
print("total", tl["total"], "frames", round(tl["total"] / FPS, 2), "s")
for s in tl["shots"]: print(f'{s["f0"]/30:6.2f}-{s["f1"]/30:6.2f} {s["layout"]:6s} {s["id"]}')
print(" | ".join(c["text"] for c in tl["caps"]))
