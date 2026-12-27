"""Jan batch reel timeline -> tl.json (audio.py) + tl.js (index.html). Times in seconds, 30 fps.
Voice pieces come from the 21 Dec takes (same cut points as the New Year reel's pieces.py).
usage: tl.py            (uses beats.json if present to snap the graphic hits to the music)"""
import json, os
FPS = 30
f = lambda t: round(t * FPS) / FPS          # snap to a frame

# voice pieces: video range starts `lead` seconds before the first word
Q = [dict(id='q1', n=50, lead=0.26, sp=1.22, cap=["Do I have time", "for this?"], rot=-3.0),
     dict(id='q2', n=59, lead=0.20, sp=1.59, cap=["What if I'm", "terrible at it?"], rot=2.5),
     dict(id='q3', n=71, lead=0.20, sp=1.86, cap=["Is it even worth", "the time commitment?"], rot=-2.0)]
CL = dict(id='cl', n=201, lead=0.25, sp=5.85,
          words=[["We", 0.0, 0.6], ["don't", 0.6, 0.94], ["have", 0.94, 1.1], ["to", 1.1, 1.28], ["commit", 1.28, 1.46], ["for", 1.46, 1.74], ["life.", 1.74, 2.04],
                 ["We", 2.48, 2.6], ["don't", 2.6, 2.86], ["even", 2.86, 3.0], ["have", 3.0, 3.18], ["to", 3.18, 3.28], ["be", 3.28, 3.44], ["good", 3.44, 3.64], ["at", 3.64, 3.82], ["it.", 3.82, 4.06],
                 ["We", 4.32, 4.46], ["just", 4.46, 4.82], ["have", 4.82, 5.12], ["to", 5.12, 5.36], ["start.", 5.36, 5.68]],
          caps=[["We don't have to", 0.00, 1.28, ""], ["commit for life.", 1.28, 2.44, "it's 8 mornings"],
                ["We don't even have to", 2.48, 3.28, ""], ["be good at it.", 3.28, 4.28, "we start from zero"],
                ["We just have to", 4.32, 5.36, ""]])

# Music: Mixkit "Happy Times", 120 BPM. Reel beat grid = 0.80 + 0.5k (bars every 2 s from the rip).
T = {}
T['rip'] = 0.80                                     # bar 1: December tears off, music opens up
T['hook'] = 1.30
T['q1'] = 2.80                                      # bar 2
T['a1'] = T['q1'] + Q[0]['n'] / FPS + 0.03
T['circ'] = [4.80 + i * 0.25 for i in range(8)]     # bar 3: one circle per eighth note
T['note1'] = 6.80                                   # bar 4
T['q2'] = 8.30
T['a2'] = T['q2'] + Q[1]['n'] / FPS + 0.03
T['h1'] = [10.80, 11.80]                            # bar 6: three prints, one a beat pair
T['h2'] = [11.80, 12.80]
T['h3'] = [12.80, 13.64]
T['q3'] = 13.80
T['a3'] = T['q3'] + Q[2]['n'] / FPS + 0.03
T['st'] = 24.80 - 0.13                              # stamp lands on bar 13
T['cl'] = T['st'] - CL['lead'] - 5.36 - 0.30        # she says "start" (0.32 s) just BEFORE the stamp lands, so the thud does not bury the word (whisper lost it when they overlapped)
T['pull'] = 25.30
T['open'] = 25.85                                   # note: "January batch is now open!"
T['push'] = 26.55                                   # camera settles on the ending frame (stamped 7 + room for the phone)
T['ph'] = 27.20                                     # a hand puts the phone down ...
T['land'] = 27.80                                   # ... on the beat
T['wake'] = 28.30                                   # screen lights up: the real registration page
T['scroll'] = [28.80, 29.45]                        # bar 15: scroll to the January batch card
T['tap'] = 29.80                                    # tap Register
T['cta'] = 30.30
T['seats'] = 30.80                                  # bar 16
T['total'] = 32.8667
DATES = [7, 11, 13, 18, 20, 25, 27, 28]
for k, v in list(T.items()):
    T[k] = [f(x) for x in v] if isinstance(v, list) else f(v)
MUSIC = dict(file='audio/music.mp3', bpm=120.0, body_off=3.69, tail_off=63.69, splice=28.80, stop=32.36)

# Flow clips, already retimed onto reel frames by flowclip.py (fr/tear, fr/stamp): t0 = first reel time, n = frames, fade = cross-over into the coded scene
TEAR = dict(t0=0.0, n=47, t1=T['hook'], fade=0.2)          # hand tears December off; detach lands on the rip beat
STAMP = dict(t0=T['st'], n=23, t1=T['pull'] - 0.03, fade=0.1, hit=T['st'] + 4 / FPS)   # rubber stamp slams START; lands on bar 13
PHONE = dict(t0=T['ph'], n=34, t1=T['wake'] - 0.05, fade=0.08)            # hand lays the phone on the page; lands on T['land']
HEROES = [dict(dir='hero', d=11, t=T['h1'], rot=-1.6), dict(dir='hero2', d=20, t=T['h2'], rot=1.4), dict(dir='hero3', d=27, t=T['h3'], rot=-1.2)]
out = dict(fps=FPS, T=T, Q=Q, CL=CL, DATES=DATES, MUSIC=MUSIC, tear=TEAR, stamp=STAMP, phone=PHONE, heroes=HEROES,
           cells=dict(c7='c07', c11='hero', c13='c13', c18='c18', c20='hero2', c25='c25', c27='hero3', c28='c28'))
json.dump(out, open('tl.json', 'w'), indent=1)
open('tl.js', 'w').write('window.TL=' + json.dumps(out) + ';')
print(json.dumps(T))
