"""Jan batch reel v4 timeline -> tl.json (audio.py) + tl.js (index.html). Times in seconds, 30 fps.
v4 = "everything lives on the desk": Hiral full-frame for each doubt, hard cut back to the top-down calendar for each answer.
Voice pieces come from the 21 Dec takes (same cut points as the New Year reel's pieces.py)."""
import json
FPS = 30
f = lambda t: round(t * FPS) / FPS          # snap to a frame

# voice pieces: video range starts `lead` seconds before the first word. cap = caption lines [html, seconds after the first word]
Q = [dict(id='q1', n=50, lead=0.26, sp=1.22, cap=[["Do I have <b>time</b>", 0.0], ["for this?", 0.62]]),
     dict(id='q2', n=59, lead=0.20, sp=1.59, cap=[["What if I'm", 0.0], ["<b>terrible</b> at it?", 0.62]]),
     dict(id='q3', n=71, lead=0.20, sp=1.86, cap=[["Is it even <b>worth</b>", 0.0], ["the time commitment?", 0.80]])]
CL = dict(id='cl', n=201, lead=0.25, sp=5.85,
          blocks=[dict(end=2.44, lines=[["We don't have to", 0.00], ["<b>commit for life.</b>", 1.28]]),
                  dict(end=4.28, lines=[["We don't even have to", 2.48], ["<b>be good at it.</b>", 3.28]]),
                  dict(end=9.99, lines=[["We just have to&hellip;", 4.32]])])

# Music: Mixkit "Happy Times", 120 BPM. Reel beat grid = 0.80 + 0.5k (bars every 2 s from the rip).
T = {}
T['rip'] = 0.80                                     # bar 1: December tears off, music opens up
T['hook'] = 1.30
T['q1'] = 2.80                                      # bar 2: "Do I have time for this?"
T['a1'] = T['q1'] + Q[0]['n'] / FPS + 0.03          # macro: a hand circles the 7th (Flow clip)
T['c7'] = 5.30                                      # cut to the whole month; the other seven circles land one per sixteenth
T['circ'] = [T['a1'] + 0.50] + [5.30 + i * 0.125 for i in range(7)]
T['card1'] = 5.80                                   # "8 mornings" card lands on the beat, holds 2 s
T['q2'] = 7.80                                      # "What if I'm terrible at it?"
T['a2'] = T['q2'] + Q[1]['n'] / FPS + 0.03
T['pol'] = [T['a2'] + 0.17, 10.80, 11.80]           # three class Polaroids drop, one at a time
T['card2a'] = 10.30                                 # "Starts from zero"
T['card2b'] = 12.30                                 # "Taught through games" ...
T['dice'] = 12.36                                   # ... and two dice tumble in beside it
T['q3'] = 13.80                                     # bar: "Is it even worth the time commitment?"
T['a3'] = T['q3'] + Q[2]['n'] / FPS + 0.03          # face stickers fill the month
T['card3'] = 16.80                                  # bar: "200+ women"
T['st'] = 24.80 - 0.13                              # stamp lands on bar 13
T['cl'] = T['st'] - CL['lead'] - 5.36 - 0.30        # she says "start" just BEFORE the stamp lands, so the thud does not bury the word
T['pull'] = 25.80                                    # the START mark holds in close-up for half a second before the camera lifts
T['open'] = 26.30                                   # the desk drops out of focus: "January batch is now open"
T['card'] = 26.80                                   # the registration page rises on a warm card
T['scroll'] = [27.45, 28.10]                        # the real page scrolls to the January batch
T['pill'] = 28.30                                   # Register now
T['link'] = 28.80
T['seats'] = 29.30                                  # bar 15 (the music turns into its ending here)
T['total'] = 32.8667
DATES = [7, 11, 13, 18, 20, 25, 27, 28]
for k, v in list(T.items()):
    T[k] = [f(x) for x in v] if isinstance(v, list) else f(v)
MUSIC = dict(file='audio/music.mp3', bpm=120.0, body_off=3.69, tail_off=63.69, splice=28.80, stop=32.36)

# Flow clips, retimed onto reel frames by flowclip.py: t0 = first reel time, n = frames, fade = cross-over into the coded scene
TEAR = dict(t0=0.0, n=47, t1=T['hook'], fade=0.2)                         # hand tears December off; detach lands on the rip beat
CIRC = dict(t0=T['a1'], n=round((T['c7'] - T['a1']) * FPS), t1=T['c7'])   # hand circles the 7th in red marker (macro)
STAMP = dict(t0=T['st'], n=33, t1=T['pull'] - 0.03, fade=0.1, hit=T['st'] + 4 / FPS)   # rubber stamp slams START; lands on bar 13
POLS = [dict(dir='hero', rot=-5.0, x=500, y=795, tape='gold'), dict(dir='hero2', rot=4.0, x=590, y=818, tape='sage'), dict(dir='hero3', rot=-1.5, x=528, y=792, tape='rose')]
out = dict(fps=FPS, T=T, Q=Q, CL=CL, DATES=DATES, MUSIC=MUSIC, tear=TEAR, circ=CIRC, stamp=STAMP, pols=POLS)
json.dump(out, open('tl.json', 'w'), indent=1)
open('tl.js', 'w').write('window.TL=' + json.dumps(out) + ';')
print(json.dumps(T))
