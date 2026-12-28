"""Jan batch reel v5 timeline -> tl.json (audio.py) + tl.js (index.html). Times in seconds, 30 fps.
"Everything lives on the desk": Hiral full-frame for each doubt, then the camera whips DOWN to the top-down calendar for each answer.
v5: every line of hers is allowed to finish (about a quarter second on her face after the last word) before the camera moves,
and the stamp lands on the beat AFTER she has said "start", not on top of the word.
Voice pieces come from the 21 Dec takes (same cut points as the New Year reel's pieces.py)."""
import json
FPS = 30
f = lambda t: round(t * FPS) / FPS          # snap to a frame

# voice pieces: video range starts `lead` seconds before the first word; `se` = her last sound, seconds after the first video frame.
# cap = caption lines [html, seconds after the first word]
W = 0.2                                              # the whip from Hiral down to the desk: 6 frames, centred on each a1/a2/a3/st
# q1: in the take she runs straight on into another question, so its last 16 frames are eased to a near-stop by settle.py (see prep5.sh)
Q = [dict(id='q1', n=56, lead=0.26, se=1.44, cap=[["Do I have <b>time</b>", 0.0], ["for this?", 0.62]]),
     dict(id='q2', n=66, lead=0.20, se=1.77, cap=[["What if I'm", 0.0], ["<b>terrible</b> at it?", 0.62]]),
     dict(id='q3', n=81, lead=0.20, se=2.18, cap=[["Is it even <b>worth</b>", 0.0], ["the time commitment?", 0.80]])]
CL = dict(id='cl', n=201, lead=0.25, se=5.94,
          blocks=[dict(end=2.44, lines=[["We don't have to", 0.00], ["<b>commit for life.</b>", 1.28]]),
                  dict(end=4.28, lines=[["We don't even have to", 2.48], ["<b>be good at it.</b>", 3.28]]),
                  dict(end=9.99, lines=[["We just have to&hellip;", 4.32]])])

# Music: Mixkit "Happy Times", 120 BPM. Reel beat grid = 0.80 + 0.5k (bars every 2 s from the rip).
T = {}
T['rip'] = 0.80                                     # bar 1: December tears off, music opens up
T['hook'] = 1.30
T['q1'] = 2.80                                      # bar 2: "Do I have time for this?"
T['a1'] = 4.5667                                    # whip down to the macro: a hand circles the 7th (Flow clip). Her line ends 4.24
T['c7'] = 5.30                                      # cut to the whole month; the other seven circles land one per sixteenth
T['circ'] = [T['a1'] + 0.50] + [5.30 + i * 0.125 for i in range(7)]
T['card1'] = 5.80                                   # "8 mornings" card lands on the beat, holds 2 s
T['q2'] = 7.80                                      # "What if I'm terrible at it?"
T['a2'] = 9.9333                                    # her line ends 9.57
T['pol'] = [10.30, 11.05, 11.80]                    # three class Polaroids drop, one at a time
T['card2a'] = 10.55                                 # "Starts from zero"
T['card2b'] = 12.30                                 # "Taught through games" ...
T['dice'] = 12.36                                   # ... and two dice tumble in beside it
T['q3'] = 13.80                                     # bar: "Is it even worth the time commitment?"
T['a3'] = 16.3333                                   # her line ends 15.98; face stickers fill the month
T['card3'] = 16.80                                  # bar: "200+ women"
T['cl'] = 18.7667                                   # the close: "...We just have to start." Her last sound is at 24.71
T['st'] = 25.0333                                   # whip down to the macro once she has finished the word and held a beat
T['hit'] = 25.30                                    # the rubber stamp lands on the next beat
T['pull'] = 26.30                                   # the START mark holds in close-up for half a second before the camera lifts
T['open'] = 26.80                                   # bar 14: the desk drops out of focus: "January batch is now open"
T['card'] = 27.30                                   # the registration page rises on a warm card
T['scroll'] = [27.95, 28.60]                        # the real page scrolls to the January batch
T['pill'] = 28.80                                   # bar 15: Register now (the music turns into its ending here)
T['link'] = 29.30
T['seats'] = 29.55
T['logo'] = 30.80                                   # bar 16: the usual IFM end card (mint card, logo pops, handle, one gold line), as on the New Year and Money Awards reels
T['total'] = 32.8667
DATES = [7, 11, 13, 18, 20, 25, 27, 28]
for k, v in list(T.items()):
    T[k] = [f(x) for x in v] if isinstance(v, list) else f(v)
MUSIC = dict(file='audio/music.mp3', bpm=120.0, body_off=3.69, tail_off=63.69, splice=28.80, stop=32.36)

# Flow clips, retimed onto reel frames by flowclip.py: t0 = first reel time, n = frames, fade = cross-over into the coded scene
TEAR = dict(t0=0.0, n=47, t1=T['hook'], fade=0.2)                         # hand tears December off; detach lands on the rip beat
CIRC = dict(t0=T['a1'], n=round((T['c7'] - T['a1']) * FPS), t1=T['c7'])   # hand circles the 7th in red marker (macro)
STAMP = dict(t0=T['st'], n=37, t1=T['pull'] - 0.03, fade=0.1, hit=T['hit'])   # rubber stamp slams START on the beat after her word
POLS = [dict(dir='hero', rot=-5.0, x=500, y=795, tape='gold'), dict(dir='hero2', rot=4.0, x=590, y=818, tape='sage'), dict(dir='hero3', rot=-1.5, x=528, y=792, tape='rose')]
out = dict(fps=FPS, W=W, T=T, Q=Q, CL=CL, DATES=DATES, MUSIC=MUSIC, tear=TEAR, circ=CIRC, stamp=STAMP, pols=POLS)
json.dump(out, open('tl.json', 'w'), indent=1)
open('tl.js', 'w').write('window.TL=' + json.dumps(out) + ';')
print(json.dumps(T))
