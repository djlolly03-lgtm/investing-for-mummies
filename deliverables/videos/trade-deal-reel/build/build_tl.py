#!/usr/bin/env /usr/bin/python3
"""Timeline for the 'Stitched' trade-deal reel. Segments = one continuous range of one take each (no sentence is cut).
Shots = picture-only changes inside a segment. Cues and captions come from word times. Writes tl.json + tl.js."""
import json, re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
WE = json.load(open(os.path.join(HERE, "..", "words_end.json")))
FPS = 30
SEGDEF = {k: (t, a, b) for k, t, a, b in json.load(open(os.path.join(HERE, "segs.json")))}

# seg -> shots [(take_time, id, layout, {cue: take_time})]
SHOTS = {
 "s1": [(2.69, "hook", "tight", {}),
        (4.19, "trolley", "flow", {"b": 4.40, "c": 4.95}),
        (5.50, "exactly", "wide", {}),
        (6.72, "knock", "knock", {"w1": 6.86, "w2": 7.40, "w3": 7.66}),
        (7.98, "tried", "wide", {}),
        (8.95, "tshirt", "wide", {"mag": 9.55}),],
 "s2": [(3.73, "simple", "wide", {"tag": 4.1}),
        (7.40, "wants", "tight", {"us": 7.85, "more": 8.98, "in": 10.75, "lower": 12.18}),
        (14.76, "negotiated", "wide", {}),
        (16.66, "ship", "flow", {"stamp": 17.62, "sub": 18.75}),
        (20.30, "fiveyears", "tight", {"tag": 20.55}),
        (22.26, "better", "wide", {"tag": 23.40}),
        (24.62, "clever", "tight", {"u": 25.26}),],
 "s3": [(14.11, "listintro", "wide", {"tag": 14.6}),
        (15.92, "list", "flow", {"oil": 16.15, "air": 16.72, "eng": 17.45, "chip": 18.75}),
        (20.05, "anyway", "tight", {"tag": 22.00}),
        (23.58, "power", "wide", {"tag": 24.45}),],
 "s4": [(6.94, "return", "tight", {"tag": 8.36}),
        (9.36, "wall", "flow", {"tag": 9.6}),
        (11.22, "thennow", "wide", {"n17": 11.30, "n25": 12.90}),],
 "s5": [(5.90, "competitors", "tight", {}),
        (7.02, "race", "flow", {"bd": 7.10, "vn": 9.50, "ind": 10.15}),
        (10.96, "edge", "wide", {"tag": 12.3}),
        (14.10, "sewing", "flow", {"o": 14.45, "b": 15.42, "j": 16.25}),],
 "s6": [(32.78, "twist", "tight", {"snip": 33.50}),
        (34.18, "remember", "wide", {"mag": 34.45}),
        (35.86, "dutyfree", "tight", {"stamp": 37.50}),
        (39.20, "cotton", "flow", {"tag": 40.60}),],
 "s7": [(26.55, "great1", "wide", {"t1": 27.50}),
        (29.30, "great2", "wide", {"t2": 30.25}),
        (31.70, "farmer", "flow", {"w1": 32.47, "w2": 32.90, "w3": 33.24}),],
 "s8": [(1.61, "interesting", "wide", {}),
        (4.10, "bothwin", "tight", {"tag": 4.58}),
        (6.02, "noteveryone", "wide", {"tag": 7.72}),],
 "s9": [(2.30, "investor", "tight", {"tag": 3.20}),
        (5.14, "headlines", "wide", {"q1": 7.94, "q2": 8.82, "q3": 9.74}),
        (11.90, "signoff", "wide", {"card": 12.05, "badge": 13.40}),
        (14.64, "follow", "tight", {"tag": 14.80}),],
}
END_SEC = 2.6

KEY = set("""shopping list bargaining chip india-us trade deal cotton t-shirt simple trump india america tariffs $500 billion
five years better clever oil aircraft engines chips growing economy purchasing power 17% 25% bangladesh 18% vietnam 20%
competitive edge orders business jobs twist duty-free american raw materials garment farmer farmer? win investor headlines
loses wins profits hiral goel mummies financial news""".split())

FIX = {"Hirad": "Hiral", "t-shirt": "T-shirt", "t-shirt?": "T-shirt?", "Trump": "Trump", "India-US": "India-US"}

def sil(take):
    r = subprocess.run(["/opt/homebrew/bin/ffmpeg", "-i", os.path.join(HERE, "..", "aud", take + ".wav"), "-af", "silencedetect=n=-34dB:d=0.28", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]

def words(take, a, b):
    """[(word, start, end)] inside a..b. whisper DTW gives word END times; start = previous end, or the end of a silence."""
    ends = sil(take); out = []; prev = None
    for w, e in WE[take]:
        if not (a - 0.05 < e <= b + 0.3):
            prev = e; continue
        s = prev if prev is not None else e - 0.3
        se = [x for x in ends if s - 0.05 <= x < e]
        if se: s = max(s, se[-1] - 0.03)
        s = max(s, e - 0.9, a); s = min(s, e - 0.08)
        out.append([FIX.get(w, w), s, e]); prev = e
    return out

PRE = {"s2": [["If", 3.86, 4.0]],
       "s3": [["Look", 14.25, 14.45], ["at", 14.45, 14.56], ["India's", 14.56, 14.86]],
       "s4": [["And", 7.08, 7.22], ["what", 7.22, 7.36], ["did", 7.36, 7.52], ["India", 7.52, 7.90], ["negotiate", 7.90, 8.42], ["in", 8.42, 8.56], ["return?", 8.56, 9.02]],
       "s5": [["With", 6.05, 6.26], ["competitors", 6.26, 6.86]],
       "s7": [["Great", 26.70, 26.95]]}
SWAP = {"s4": {"and": "An", "25%?": "25%."}, "s7": {"great": None, "manufacturer,": "manufacturer.", "news": "news"}, "s3": {"So,": "So"}}

def clean(ws):
    out = []
    for w, s, e in ws:
        if w.startswith("$500"): w = "$500"
        out.append([w, s, e])
    return out

def chunks(ws):
    cards, cur = [], []
    weak = {"a", "the", "of", "to", "in", "on", "at", "his", "her", "your", "and", "is", "are", "that", "as", "for", "i", "i'm", "it's", "an", "its", "like", "with", "this", "we", "what", "who", "whose", "purchasing", "competitive", "bargaining"}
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

tl = dict(fps=FPS, segs=[], shots=[], caps=[], words=[])
f = 0
for k, (take, a, b) in SEGDEF.items():
    p = os.path.join(HERE, "seg", k + ".mp4")
    n = (nframes(p) if os.path.exists(p) else 0) or round((b - a) * FPS)
    tl["segs"].append(dict(k=k, f0=f, n=n, a=a, take=take))
    fr = lambda t: f + max(0, min(n, round((t - a) * FPS)))
    sh = SHOTS[k]
    for i, (t, sid, layout, cues) in enumerate(sh):
        t1 = sh[i + 1][0] if i + 1 < len(sh) else b + 9
        tl["shots"].append(dict(id=sid, layout=layout, seg=k, f0=fr(t), f1=fr(t1), cues={c: fr(v) - fr(t) for c, v in cues.items()}))
    ws = clean(words(take, a, b))
    if k == "s7":                       # whisper dropped the second "Great" and pushed the last word past the cut
        ws = [w for w in ws if w[0].lower() != "great"]
        i2 = [i for i, w in enumerate(ws) if w[0] == "news"]
        if len(i2) > 1: ws.insert(i2[1], ["Great", 29.40, 29.62])
        if not ws[-1][0].startswith("farmer"): ws.append(["farmer?", 33.24, 33.62])
    ws = [[SWAP.get(k, {}).get(w[0], w[0]) or w[0], w[1], w[2]] for w in ws]
    ws = [list(x) for x in PRE.get(k, [])] + ws
    for i in range(1, len(ws)):
        ws[i][1] = min(max(ws[i][1], ws[i - 1][2]), ws[i][2] - 0.06)
    tl["words"] += [[w, fr(s), fr(e)] for w, s, e in ws]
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
        html = " ".join(f"<b>{w[0]}</b>" if re.sub(r"[^\w$%\-]", "", w[0]).lower() in KEY else w[0] for w in c)
        if c1 > c0: tl["caps"].append(dict(f0=c0, f1=c1, html=html, text=" ".join(w[0] for w in c)))
    f += n
tl["end"] = dict(f0=f, f1=f + round(END_SEC * FPS))
tl["total"] = tl["end"]["f1"]
# no captions under the knockout title or the credential card
def drop(sid, c0=None, c1=None):
    sg = next(s for s in tl["shots"] if s["id"] == sid)
    n0 = sg["f0"] + (sg["cues"][c0] if c0 else 0); n1 = sg["f0"] + sg["cues"][c1] if c1 else sg["f1"]
    tl["caps"] = [c for c in tl["caps"] if not (c["f0"] < n1 - 2 and c["f1"] > n0 + 2)]
drop("knock"); drop("signoff", "card")
fo = next(s for s in tl["shots"] if s["id"] == "follow")
tl["caps"] = [c for c in tl["caps"] if c["text"].strip() != "Mummies."]
json.dump(tl, open(os.path.join(HERE, "tl.json"), "w"), indent=1)
open(os.path.join(HERE, "tl.js"), "w").write("window.TL=" + json.dumps(tl) + ";")
print("total", tl["total"], "frames", round(tl["total"] / FPS, 2), "s")
for s in tl["shots"]: print(f'{s["f0"]/30:6.2f}-{s["f1"]/30:6.2f} {s["layout"]:6s} {s["id"]:12s} {s["cues"]}')
print(" | ".join(c["text"] for c in tl["caps"]))
fl = sum(s["f1"] - s["f0"] for s in tl["shots"] if s["layout"] == "flow") / 30
print("flow full-screen %.1fs = %.0f%%" % (fl, 100 * fl / (tl["end"]["f0"] / 30)))
