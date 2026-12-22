#!/usr/bin/env /usr/bin/python3
"""Timeline for the IFM Santa Claus rally reel (style: animated Santa film + Hiral).
Segments = one continuous range of one take. Shots = picture-only changes inside a segment. Times are take seconds.
Cues and captions come from words2.json. Writes tl.json + tl.js."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
W2 = json.load(open(os.path.join(HERE, "..", "words2.json")))
FPS = 30
SP = 1.10                                                          # her speech runs 10% quicker (pitch kept)
CONV = dict(s1=3.3, s2=20.7, s3=48.6, s4=1.3, s5=3.0, s6=1.4)      # where each converted file starts in its take
TAKE = dict(s1="IMG_9383", s2="IMG_9384", s3="IMG_9389", s4="IMG_9391", s5="IMG_9394", s6="IMG_9397")
# every piece starts and stops right at her voice; cont = the picture of the piece before runs on over the cut
SEGS = [
 dict(k="s1", a=4.08, b=5.20, pre=8, post=10, shots=[(4.08, "milk", "flow", {"m": 4.34, "x": 5.02})]),
 dict(k="s1b", a=5.57, b=9.05, shots=[
   (5.57, "apparently", "wide", {"santa": 6.05}), (6.98, "market", "flow", {"w": 7.36})]),
 dict(k="s1c", a=9.39, b=11.32, shots=[(9.39, "real", "tight", {"hat": 9.75, "w": 10.62})]),
 dict(k="s2", a=23.22, b=27.80, shots=[
   (23.22, "rally", "wide", {"a": 24.10, "b": 24.57}), (26.40, "climb", "flow", {})]),
 dict(k="s2b", a=28.03, b=31.12, cont={"climb": {"w": 28.32}}, shots=[(29.30, "cal", "split", {"dec": 29.50})]),
 dict(k="s2c", a=31.29, b=32.86, cont={"cal": {"jan": 31.61}}, shots=[]),
 dict(k="s3", a=48.62, b=49.53, shots=[(48.62, "why", "tight", {"w": 48.66})]),
 dict(k="s3b", a=52.31, b=55.07, shots=[(52.31, "managers", "flow", {"n": 52.36})]),
 dict(k="s3c", a=55.45, b=57.22, shots=[(55.45, "bonus", "flow", {"n": 55.50})]),
 dict(k="s3d", a=57.47, b=58.88, post=5, shots=[(57.47, "traders", "flow", {"n": 57.52})]),
 dict(k="s3e", a=59.38, b=61.70, post=8, cont={"traders": {}}, shots=[(60.26, "push", "flow", {})]),
 dict(k="s4", a=3.35, b=5.22, shots=[(3.35, "noshow", "tight", {"w": 3.95})]),
 dict(k="s4b", a=5.54, b=8.66, post=2, shots=[(5.54, "guess", "flow", {"w": 7.75})]),
 dict(k="s5", a=4.38, b=6.68, shots=[(4.38, "wealth", "tight", {"magic": 5.86})]),
 dict(k="s5b", a=7.02, b=9.58, post=3, shots=[(7.02, "tree", "flow", {})]),
 dict(k="s6", a=2.16, b=4.42, shots=[(2.16, "send", "wide", {"dm": 2.20})]),
 dict(k="s6b", a=4.70, b=8.66, shots=[(4.70, "join", "split", {"p1": 4.72, "p2": 5.88, "p3": 7.05, "tag": 7.60})]),
 dict(k="s6c", a=9.16, b=11.44, shots=[(9.16, "signoff", "wide", {"card": 9.20})]),
]
DANCE_SEC, END_SEC = 1.6, 2.0
KEY = set("""milk cookies santa claus stock market december real thing rally nickname climb two weeks january happen festive mall
fund managers tidying bonuses fewer traders buying up important doesn't every year guessing wealth magic consistent round 
money trivia workshops finance investing regular person hiral goel mummies""".split())
FIX = {"Hiraal": "Hiral", "Mom.": "Mummies."}

def clean(ws):
    out = []
    for w, s, e in ws:
        w = FIX.get(w, w)
        if out and out[-1][0] == "year" and w == "and":            # she says "year-end mood"
            out[-1][0] = "year-end"; out[-1][2] = e; continue
        if w == "managers" and out and out[-1][0] == "fun": out[-1][0] = "fund"
        out.append([w, s, e])
    return out

WEAK = set("a the of to in on at his her your and is are that as for i i'm it's its like with this we what one so be you why do does it where can even their".split())
def chunks(ws):
    cards, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w); nxt = ws[i + 1] if i + 1 < len(ws) else None
        punct = w[0][-1] in ",.?!"; gap = nxt and nxt[1] - w[2] > 0.35
        full = len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 12
        if nxt is None or punct or gap or (full and w[0].lower().strip(",.?") not in WEAK) or len(cur) >= 4:
            cards.append(cur); cur = []
    out = []
    for c in cards:
        if out and len(c) == 1 and c[0][1] - out[-1][-1][2] < 0.35 and out[-1][-1][0][-1] not in ".?!" and len(" ".join(w[0] for w in out[-1] + c)) <= 21: out[-1] += c
        else: out.append(c)
    return out

tl = dict(fps=FPS, sp=SP, segs=[], shots=[], caps=[]); f = 0
for S in SEGS:
    k, a, b = S["k"], S["a"], S["b"]; src = k[:2]; take = TAKE[src]; n = round((b - a) * FPS / SP); pre, post = S.get("pre", 0), S.get("post", 0); g0 = f; f += pre
    tl["segs"].append(dict(k=k, src=src, f0=f, n=n, a=a, off=round((a - CONV[src]) * FPS), take=take))
    fr = lambda t: f + max(0, min(n, round((t - a) * FPS / SP)))
    for sid, cues in S.get("cont", {}).items():
        p = tl["shots"][-1]; assert p["id"] == sid; p["cues"].update({c: fr(v) - p["f0"] for c, v in cues.items()})
        p["f1"] = fr(S["shots"][0][0]) if S["shots"] else f + n
    sh = S["shots"]
    for i, (t, sid, layout, cues) in enumerate(sh):
        t1 = sh[i + 1][0] if i + 1 < len(sh) else b + 9
        tl["shots"].append(dict(id=sid, layout=layout, seg=k, f0=fr(t), f1=fr(t1), cues={c: fr(v) - fr(t) for c, v in cues.items()}))
    ws = clean([list(w) for key in W2 if key.startswith(take + "@") for w in W2[key] if a - .16 < (w[1] + w[2]) / 2 < b])
    cs = chunks(ws)
    for j, c in enumerate(cs):
        c0 = fr(c[0][1] - 0.04); c1 = fr(c[-1][2] + 0.30)
        if j + 1 < len(cs) and cs[j + 1][0][1] - c[-1][2] <= 0.6: c1 = fr(cs[j + 1][0][1] - 0.04)
        html = " ".join(f"<b>{w[0]}</b>" if w[0].lower().strip(",.?") in KEY else w[0] for w in c)
        if c1 > c0: tl["caps"].append(dict(f0=c0, f1=c1, html=html, text=" ".join(w[0] for w in c)))
    if pre:                                                       # stretch the first shot over the padding, cues move with it
        s0 = next(s for s in tl["shots"] if s["f0"] == f); s0["f0"] = g0; s0["cues"] = {c: v + pre for c, v in s0["cues"].items()}
    f += n + post; tl["shots"][-1]["f1"] = f
tl["speech"] = f
tl["shots"].append(dict(id="dance", layout="flow", seg=None, f0=f, f1=f + round(DANCE_SEC * FPS), cues={"w": 3})); f += round(DANCE_SEC * FPS)
tl["end"] = dict(f0=f, f1=f + round(END_SEC * FPS)); tl["total"] = tl["end"]["f1"]
json.dump(tl, open(os.path.join(HERE, "tl.json"), "w"), indent=1)
open(os.path.join(HERE, "tl.js"), "w").write("window.TL=" + json.dumps(tl) + ";")
print("total", tl["total"], "frames", round(tl["total"] / FPS, 2), "s")
for s in tl["shots"]: print(f'{s["f0"]:5d} {s["f0"]/30:6.2f}-{s["f1"]/30:6.2f} {s["layout"]:6s} {s["id"]:10s} {s["cues"]}')
print(" | ".join(c["text"] for c in tl["caps"]))
