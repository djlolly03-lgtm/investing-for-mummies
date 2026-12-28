"""Jan batch reel v4 sound mix -> out/mix.wav (48 kHz stereo). Reads tl.json.
Voice = Hiral's 21 Dec takes at natural speed. Music = Mixkit "Happy Times": body from bar 3, spliced on the stamp
into the track's own last bars so the real ending lands half a second before the last frame.
Rule kept from the flagship promo: a steady bed under the voice, never ducked to near silence."""
import json, subprocess, numpy as np, os, sys
TL = json.load(open('tl.json')); T = TL['T']; M = TL['MUSIC']; R = 48000; FF = '/opt/homebrew/bin/ffmpeg'
SFX = os.path.expanduser('~/.claude/skills/ghost-editor/library/sfx/')
N = int(round(T['total'] * R))

def rd(f, af=None, ss=None, t=None, ch=2):
    a = [FF, '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t is not None else []) + ['-i', f]
    if af: a += ['-af', af]
    a += ['-ac', str(ch), '-ar', str(R), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32)
    return x.reshape(-1, ch).copy()

def put(bus, x, t, g=1.0):
    i = int(round(t * R))
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(bus) - i)
    if n > 0: bus[i:i + n] += x[:n] * g

def fade(x, a=0.008, b=0.012):
    na, nb = int(a * R), int(b * R); x = x.copy()
    x[:na] *= np.linspace(0, 1, na)[:, None]; x[-nb:] *= np.linspace(1, 0, nb)[:, None]; return x

def env(points):
    """piecewise-linear gain envelope from [(t, gain), ...]"""
    t = np.arange(N) / R; return np.interp(t, [p[0] for p in points], [p[1] for p in points]).astype(np.float32)[:, None]

# ---------------- voice
WB = 10 ** (float(os.environ.get('WB', 3.0)) / 20)
voice = np.zeros((N, 2), np.float32); spans = []
pieces = [(q['id'], T['q%d' % (i + 1)] + q['lead']) for i, q in enumerate(TL['Q'])] + [('cl', T['cl'] + TL['CL']['lead'])]
for k, t0 in pieces:
    x = rd(f'audio/{k}.wav', af='highpass=f=90,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=1,equalizer=f=3200:t=q:w=1.2:g=2')
    act = x[np.abs(x[:, 0]) > 0.01]
    x *= 10 ** (-16 / 20) / (np.sqrt(np.mean(act ** 2)) + 1e-9)       # every line at the same level
    if k == 'cl':   # the punch word "start" gets a small lift so it reads over the bed
        tt = np.arange(len(x)) / R; x *= np.interp(tt, [5.28, 5.36], [1.0, WB]).astype(np.float32)[:, None]
        TB = 10 ** (float(os.environ.get('TB', 10.0)) / 20)      # her closing 't' is very soft (-44 dB): lift just that consonant so the word cannot be heard as "stop"
        x *= np.interp(tt, [5.56, 5.60, 5.70, 5.74], [1.0, TB, TB, 1.0]).astype(np.float32)[:, None]
    put(voice, fade(x), t0); spans.append((t0, t0 + len(x) / R))

# ---------------- music
def track(off, a, b, af=None):
    return rd(M['file'], af=af, ss=max(0, a + off), t=b - a + 0.5)
music = np.zeros((N, 2), np.float32)
sp = M['splice']; xf = 0.045
body = track(M['body_off'], 0, sp + xf); body_lp = track(M['body_off'], 0, T['rip'] + 0.2, af='lowpass=f=420,lowpass=f=420')
nb = int((sp + xf) * R); body = body[:nb]
# opening: muffled until the page tears, then full band
no = int((T['rip'] - 0.02) * R); k = int(0.05 * R)
w = np.ones(nb, np.float32); w[:no] = 0; w[no:no + k] = np.linspace(0, 1, k)
open_ = np.zeros_like(body); open_[:len(body_lp)] = body_lp[:nb][:len(body_lp)]
body = body * w[:, None] + open_ * (1 - w)[:, None] * 0.9
tail = track(M['tail_off'], sp - xf, T['total'])
nx = int(2 * xf * R); ramp = np.sin(np.linspace(0, np.pi / 2, nx))[:, None]
body[-nx:] *= ramp[::-1]; tail[:nx] *= ramp
put(music, body, 0); put(music, tail, sp - xf)
# steady bed under the voice, up between lines, full on the end card
# the track is mastered hot (-9 dB RMS): 0.26 between lines, 0.075 under the voice (voice clears it by ~14 dB), 0.42 on the end card
HI, LO, END = .26, .075, .42; DIP = float(os.environ.get('DIP', .04))
BACK = float(os.environ.get('BACK', .10))   # the bed stays down this long after the stamp lands: the last 't' of "start" overlaps the hit, and with the music already back whisper heard "stop"
pts = [(0, .30), (T['rip'] - .05, .30), (T['rip'] + .05, .34), (spans[0][0] - .5, .34)]
for i, (a, b) in enumerate(spans):
    last = i == len(spans) - 1
    if last:   # the bed takes a short breath under the last word ("start"), then comes up on the stamp hit. With the bed flat, whisper heard "stop".
        ws = T['cl'] + TL['CL']['lead'] + 5.36; hit = TL['stamp']['hit']
        pts += [(a - .25, pts[-1][1]), (a - .04, LO), (ws - .22, LO), (ws - .04, DIP), (hit + BACK, DIP), (hit + BACK + .12, .30), (hit + .50, END)]
    else:
        pts += [(a - .25, pts[-1][1]), (a - .04, LO), (b + .05, LO), (b + .30, HI)]
pts += [(T['total'] - .3, END), (T['total'] - .02, 0)]
music *= env(pts)

# ---------------- sound effects
sfx = np.zeros((N, 2), np.float32)
def fx(name, t, g=1.0, rate=1.0, cut=None, lp=None):
    af = [] if rate == 1.0 else [f'asetrate={int(R * rate)}', f'aresample={R}']
    if lp: af.append(f'lowpass=f={lp}')
    x = rd(SFX + name + '.wav', af=','.join(af) if af else None)
    if cut: x = x[:int(cut * R)]
    put(sfx, fade(x, 0.002, min(0.03, len(x) / R / 3)), t, g)
def rip(t, d=0.34, g=0.6):
    rng = np.random.default_rng(7); n = int(d * R); x = rng.standard_normal(n).astype(np.float32)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / R); X[(f < 1400) | (f > 9000)] = 0; x = np.fft.irfft(X, n).astype(np.float32)
    cr = np.repeat(rng.random(n // 220 + 1), 220)[:n] ** 2                      # crackle: the tear is not smooth
    e = np.linspace(0.25, 1, n) ** 1.5 * np.minimum(1, np.linspace(6, 0, n))
    x = x * e * (0.35 + 0.65 * cr); x /= np.abs(x).max()
    put(sfx, fade(np.stack([x, x], 1), 0.004, 0.02), t, g)

def slap(t, g=1.0):                                   # a card or print dropped onto the page
    fx('send-swoosh', t - .18, .18 * g, cut=.25); fx('wood-hit', t, .34 * g, rate=1.5, lp=3500)
# opening is a Flow clip: a hand takes the December page (0.3), peels it (0.47 -> 0.80) and it flies off on the rip beat
fx('cc0-paper-riffle', 0.26, .22, cut=.35)
rip(T['rip'] - .34, d=.40); fx('cc0-paper-flip', T['rip'] + .03, .7); fx('whoosh-2', T['rip'] - .04, .30, cut=.6)
fx('marker-scribble', T['hook'], .5); fx('marker-scribble', T['hook'] + .22, .42, rate=1.12)
# nothing under Hiral's voice; a soft move of air into each desk shot
for k in ('a1', 'a2', 'a3'): fx('whoosh-2', T[k] - .10, .14, cut=.3, rate=1.25)
# answer 1: a hand circles the 7th, then seven more in a run; the card lands
fx('marker-scribble', T['a1'] + .05, .5, rate=1.0, cut=.48)
for i, c in enumerate(T['circ'][1:]):
    fx('marker-scribble', c, .24, rate=1.5, cut=.12); fx('pop-3', c + .07, .36, rate=1.0 + i * .07)
slap(T['card1'])
# answer 2: three prints land and get taped, two cards, dice
for i, a in enumerate(T['pol']):
    fx('send-swoosh', a - .2, .16, cut=.25); fx('cc0-paper-flip', a - .03, .5, rate=1 + .08 * i); fx('wood-hit', a, .30, rate=1.3, lp=2500); fx('tick-1', a + .12, .3, rate=.8)
slap(T['card2a'], .8); slap(T['card2b'], .8)
for j in range(5): fx('tick-1', T['dice'] + j * .066, .3, rate=1.5 + .1 * j)
fx('wood-hit', T['dice'] + .34, .26, rate=2.2, lp=5000); fx('wood-hit', T['dice'] + .40, .2, rate=2.5, lp=5000)
# answer 3: stickers pop on in three waves; the card lands on the bar
for L in range(3):
    for j in range(12): fx(['pop-1', 'pop-2', 'pop-3'][j % 3], T['a3'] + .07 + L * .72 + j * .06, .15, rate=1.1 + .05 * (j % 5) + L * .08)
slap(T['card3']); fx('ding-1', T['card3'] + .12, .26)
HIT = TL['stamp']['hit'] - .012                                                                    # the rubber stamp lands (Flow clip)
fx('wood-hit', HIT, .62, rate=.62); fx('cc0-deep-boom', HIT, .30, cut=1.2)       # the stamp: short, so "start" stays clear
fx('cc0-whoosh-reverse', T['pull'] - .1, .24)
# ending: desk drops out of focus, card rises, page scrolls, call to action
fx('whoosh-cine', T['card'] - .08, .24, rate=1.1)
fx('whoosh-2', T['scroll'][0], .13, cut=.4, rate=1.3)
fx('pop-2', T['pill'], .45); fx('ding-1', T['pill'] + .1, .26)
fx('tick-1', T['link'], .3); fx('tick-1', T['seats'], .3, rate=.85)

MUTE = os.environ.get('MUTE', '')            # test mixes: MUTE=m (no music), s (no sfx), ms (voice only) -> out/mix_test.wav
mix = voice + (0 if 'm' in MUTE else music) + (0 if 's' in MUTE else sfx)
pk = np.abs(mix).max(); print('peak before trim', round(float(pk), 3))
if pk > 0.98: mix *= 0.98 / pk
os.makedirs('out', exist_ok=True)
p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', 'out/mix_test.wav' if MUTE else 'out/mix.wav'], stdin=subprocess.PIPE)
p.stdin.write(mix.astype(np.float32).tobytes()); p.stdin.close(); p.wait()
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
for (a, b), (k, _) in zip(spans, pieces):
    i, j = int(a * R), int(b * R); print(f'{k}: voice {db(voice[i:j]):.1f} dB  music {db(music[i:j]):.1f} dB  sfx {db(sfx[i:j]):.1f} dB  -> voice clears bed by {db(voice[i:j]) - db(music[i:j] + sfx[i:j]):.1f} dB')
print('spans', [(round(a, 2), round(b, 2)) for a, b in spans], 'len', N / R)
