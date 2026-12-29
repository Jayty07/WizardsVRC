"""Lays recordings where the game's made-up sounds had their strokes, at their pitch and as loud as they were."""
import math, os, re, sys, wave, zlib
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, lfilter, butter, sosfilt

import kinds
from where import LIBS as ROOT

SR = 22050
R = kinds.load(); BY = {r['id']: r for r in R}
def path(r):
    lib, n = r['lib'], r['name']; return {'gse': ROOT + '/gse/package/public/sounds/', 'cc0': ROOT + '/cc0pd/repo/', 'esc': ROOT + '/esc/repo/audio/'}[lib] + (n if lib != 'esc' else n.split('/')[1])
_raw = {}
def raw(i):
    """A recording at its own rate, cut to what's heard."""
    if i not in _raw:
        x, sr = sf.read(path(BY[i]), dtype='float32', always_2d=True); x = x.mean(1); pk = np.abs(x).max(); n = max(1, sr // 100); m = len(x) // n + 1
        e = np.sqrt(np.add.reduceat(np.pad(x, (0, m * n - len(x))) ** 2, np.arange(0, m * n, n)) / n); on = np.nonzero(e > max(.004, e.max() * .012))[0]; a, b = max(0, on[0] * n - sr // 400), min(len(x), (on[-1] + 1) * n)
        if len(_raw) > 60: _raw.pop(next(iter(_raw)))
        _raw[i] = (x[a:b] / (pk + 1e-9), sr)
    return _raw[i]
def low(x, hz, sr=SR): return sosfilt(butter(4, min(hz, sr * .48), 'low', fs=sr, output='sos'), x)
def high(x, hz, sr=SR): return sosfilt(butter(4, hz, 'high', fs=sr, output='sos'), x)
def take(i, speed=1.0, a=0.0, b=None):
    """So much of a recording (seconds of its own), at a speed."""
    x, sr = raw(i); x = x[int(a * sr):None if b is None else int(b * sr)]; step = sr * speed / SR
    if step > 1.02 and len(x) > 60: x = low(x, .45 * sr / step, sr)
    n = int(len(x) / step); return np.interp(np.arange(n) * step, np.arange(len(x)), x) if n > 8 else np.zeros(8)
HOP = 110
def env(x, hop=HOP):
    m = len(x) // hop + 1; return np.sqrt(np.add.reduceat(np.pad(x, (0, m * hop - len(x))) ** 2, np.arange(0, m * hop, hop)) / hop)
def smooth(e, n): k = np.hanning(n + 2)[1:-1]; return np.convolve(np.pad(e, n, 'edge'), k / k.sum(), 'same')[n:-n]
def strokes(x, most=16, gap=.05):
    """When something's struck: (second, how loud)."""
    e = env(x); s = smooth(e, 3); d = 20 * np.log10(s + 1e-5 + s.max() * 1e-3); w = 9; prev = np.array([d[max(0, i - w):max(1, i - 1)].min() for i in range(len(d))]); prev[:2] = -80; rise = d - prev; out = []
    for i in np.argsort(-rise):
        if rise[i] < 5.5: break
        if s[min(len(s) - 1, i + 1)] < s.max() * .05: continue
        t = i * HOP / SR
        if all(abs(t - u) > gap for u, _ in out): out.append((t, float(s[i:i + 9].max())))
        if len(out) >= most * 2: break
    if not out: i = int(np.argmax(s)); out = [(max(0, i * HOP / SR - .01), float(s[i]))]
    out.sort(); 
    k = []                    # (from where it starts to climb)
    for t, v in out:
        i = int(t * SR / HOP)
        while i > 0 and s[i - 1] < s[i] * .92 and i * HOP / SR > t - .04: i -= 1
        k.append((i * HOP / SR, v))
    m = max(v for _, v in k); k = [(t, v / m) for t, v in k]
    return sorted(sorted(k, key=lambda q: -q[1])[:most])
def pitch(x, lo=60, hi=3200):
    """(hertz, how sure) of a stretch of sound."""
    n = len(x)
    if n < 200: x = np.pad(x, (0, 400 - n))
    x = x[:4096]; x = (x - x.mean()) * np.hanning(len(x)); f = np.abs(np.fft.rfft(x, 16384)); ac = np.fft.irfft(f ** 2)[:1200]; ac = ac / (ac[0] + 1e-12); a, b = int(SR / hi), min(1199, int(SR / lo)); z = np.nonzero(ac[:b] < .35)[0]; a = max(a, z[0] if len(z) else a)
    if a >= b: return 440.0, 0.0
    m = ac[a:b].max(); p = [k for k in range(a + 1, b - 1) if ac[k] > .88 * m and ac[k] >= ac[k - 1] and ac[k] >= ac[k + 1]]; k = p[0] if p else a + int(np.argmax(ac[a:b])); d = ac[k - 1] - 2 * ac[k] + ac[k + 1] if 0 < k < 1199 else 0; k2 = k + (.5 * (ac[k - 1] - ac[k + 1]) / d if d else 0); return SR / k2, float(ac[k])
def peak_hz(x):
    f = np.abs(np.fft.rfft(x[:8192] * np.hanning(min(len(x), 8192)), 16384)); q = np.fft.rfftfreq(16384, 1 / SR); f[q < 90] = 0; return float(q[int(np.argmax(f))])
def track(x):
    """How a voice's pitch goes: hertz at every 10 ms (0 where it has none)."""
    n = SR // 100; out = []; e = env(x, n); m = e.max()
    for k in range(len(e)):
        s = x[max(0, k * n - 300):k * n + 500]
        if e[k] < .08 * m or len(s) < 400: out.append(0.0); continue
        h, c = pitch(s, 60, 1200); out.append(h if c > .45 else 0.0)
    return np.array(out)
def fade(x, a=.002, b=.02):
    x = np.array(x, float); n = min(len(x), int(a * SR) + 1); x[:n] *= np.linspace(0, 1, n); n = min(len(x), int(b * SR) + 1); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; return x
_K = (butter(2, 90, 'high', fs=SR, output='sos'), )
def loud(x, win=.10):
    """How loud its loudest tenth of a second is to an ear, about (dB)."""
    y = sosfilt(_K[0], np.pad(x, (0, 2205))); y = y + .8 * sosfilt(butter(1, 1800, 'high', fs=SR, output='sos'), y); n = int(win * SR); c = np.cumsum(np.concatenate([[0], y * y])); return 10 * math.log10(max(1e-12, float((c[n:] - c[:-n]).max()) / n)) if len(c) > n else -120
def room(x, wet=.25, d=.9, seed=5):
    r = np.random.default_rng(seed); n = int(d * SR); h = r.normal(size=n) * np.exp(-np.arange(n) / SR * 6.9 / d); h[:int(.012 * SR)] = 0; h = low(high(h, 180), 5200); h /= math.sqrt((h ** 2).sum()) + 1e-9; m = len(x) + n; N = 1 << int(math.ceil(math.log2(m))); y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N))[:m]; out = np.zeros(m); out[:len(x)] = x; return out + wet * y * 1.6
LAYER = re.compile(r'([*~=%]?)([a-z0-9]+?)((?:[\^!@<>&][\d.]+)*)$')
def recipe(text):
    out = []
    for q in text.split('+'):
        m = LAYER.match(q.strip()); mods = dict((a, float(b)) for a, b in re.findall(r'([\^!@<>&])([\d.]+)', m[3])); out.append((m[1], m[2], mods))
    return out
used = {}
SWELLS = {'whoosh', 'swish', 'cloth', 'airwhistle', 'flap', 'flame', 'portal', 'breath', 'wind', 'creak', 'scrape', 'slidedown', 'slideup', 'tear', 'steam', 'sizzle', 'power', 'electric', 'laser'}
def cost(r, mode, x, L, speed, hz, spell, layer):
    d = r['dur'] / speed; c = 0.0
    if mode == '~': c += max(0, math.log2(max(.3, L * .6) / d)) * .8 + (.6 if r['events'] > 6 and L > 1 else 0)
    elif mode in '*=': c += max(0, .06 - d) * 20 + (.5 * abs(math.log2(max(.05, d) / .35)) if d > .8 or d < .06 else 0) + (.4 if r['events'] > 2 else 0)
    else: a = max(.08, L * .8); c += 1.1 * max(0, math.log2(a / d)) + .45 * max(0, math.log2(d / (L * 1.6))) + (.5 if r['att'] > .4 * L else 0)
    if mode == '=': c += (0 if r['pits'] > .8 else 1.2) + .35 * abs(math.log2(max(50, hz) / r['pitch']))
    elif mode == '%': c += (0 if r['pits'] > .7 else 1.0) + .8 * abs(math.log2(max(50, hz) / r['pitch'] / speed ** .0)) + (.5 if r['events'] > 2 else 0)
    else: c += .28 * abs(math.log2(max(120, brightness(x)) / (r['cen'] * speed)))
    c += .3 if r['lib'] == 'esc' else 0
    u = used.get(r['id'], {}); c += .75 * len([s for s in u if s != spell]) + (.35 * u.get(spell, 0)); return c + .30 * ((zlib.crc32(('%s|%s' % (spell, r['id'])).encode()) % 1000) / 1000)
_b = {}
def brightness(x):
    k = id(x)
    if k not in _b:
        p = np.abs(np.fft.rfft(x, 65536)) ** 2; f = np.fft.rfftfreq(65536, 1 / SR); _b.clear(); _b[k] = float((p * f).sum() / (p.sum() + 1e-12))
    return _b[k]
def family(r): return re.sub(r'[\s_\-]*\(?\d+\)?\.\w+$|\.\w+$', '', r['name'])
def suited(kind, mode, x, L, speed, hz, spell, n=1, tries=7):
    """The recordings of a kind that suit, best first: (how badly, [the recording and, for strokes, its brothers from the same session])."""
    p = kinds.C[kind]; q = sorted(((cost(r, mode, x, L, speed, hz, spell, kind), r['id'], r) for r in R if p.search(r['key'])), key=lambda c: c[:2]); out = []; seen = set()
    for c, _i, best in q:
        if mode in ('*', '=') and family(best) in seen:
            continue
        seen.add(family(best)); own = [best]
        if n > 1 and mode != '=':
            own += [r for _c, _i, r in q if family(r) == family(best) and r is not best and r['dur'] < 1.5][:max(0, min(n, 6) - 1)]
            if len(own) == 1 and mode == '*' and len(q) > 3: own += [r for _c, _i, r in q if r is not best and r['dur'] < 1.2][:2]
        out.append((c, own))
        if len(out) >= tries:
            break
    return out
def alike(x, y):
    """How like the old sound a new one is in when it's loud, and whether there's as much of it (about 0 to 1.6)."""
    a, b = smooth(env(x), 9), smooth(env(y), 9); c = float(np.corrcoef(a, b)[0, 1]) if len(a) > 4 and b.max() > 0 else 0.0; f = lambda e: float((e > .05 * e.max()).mean()); return c + .6 * min(1.0, f(b) / (f(a) + 1e-6))
def first(i):
    """Where a recording's first stroke starts (seconds of its own)."""
    x, sr = raw(i); e = env(x, sr // 200 or 1); return float(max(0, int(np.argmax(e > .35 * e.max())) - 1) * (sr // 200) / sr)
def layer(x, mode, kind, mods, spell, seed, log):
    """One layer, as long as the old sound x, beside it in time: the few likeliest recordings are all tried, and the one that goes best with it kept."""
    n = len(x); L = n / SR; v = mods.get('^', 1.0); S = strokes(x); e = env(x); on = np.nonzero(e > e.max() * .06)[0]; t0, t1 = on[0] * HOP / SR, min(L, (on[-1] + 1) * HOP / SR); act = max(.05, t1 - t0)
    if mode in ('*', '='):
        hz = [pitch(x[int(t * SR) + 60:int((t + .16) * SR)]) if mode == '=' else (440, 1) for t, _ in S]; hz = [h if c > .55 else peak_hz(np.pad(x[int(t * SR):int((t + .2) * SR)], (0, 600))) for (h, c), (t, _) in zip(hz, S)]; Q = suited(kind, mode, x, act, v, float(np.median(hz)), spell, len(S), 5)
        def lay_it(P, rng): return struck(x, mode, P, v, S, hz, rng)
    elif mode == '~':
        Q = suited(kind, mode, x, L, v, 0, spell, 1, 4)
        def lay_it(P, rng): return spread(x, P[0], v, rng)
    elif mode == '%':
        T = track(x); s_ = np.convolve(e > .10 * e.max(), np.ones(9), 'same') > 0; i = np.nonzero(np.diff(np.concatenate([[0], s_.astype(int), [0]])))[0].reshape(-1, 2); seg = [(a * HOP / SR, b * HOP / SR) for a, b in i if (b - a) * HOP / SR > .04] or [(0, L)]; h = float(np.median(T[T > 0])) if (T > 0).any() else 220.0; Q = suited(kind, mode, x, float(np.median([b - a for a, b in seg])), v, h, spell, len(seg), 4)
        def lay_it(P, rng): return spoken(x, P, v, T, seg, h)
    else:
        Q = suited(kind, '', x, act, v, 0, spell, 1, 8)
        def lay_it(P, rng): return once(x, P[0], v, S, kind, spell, t0, act)
    best = None
    for c, P in Q:
        y, went = lay_it(P, np.random.default_rng(seed)); s = .45 * c - alike(x, y)
        if best is None or s < best[0]: best = (s, y, went)
    _s, out, went = best; log += went
    for i in {i for i, _v in went}: used.setdefault(i, {})[spell] = used.get(i, {}).get(spell, 0) + 1
    if '<' in mods: out = low(out, mods['<'])
    if '>' in mods: out = high(out, mods['>'])
    return out
def add(out, y, t):
    i = int(t * SR)
    if i < len(out) and len(y): m = min(len(y), len(out) - i); out[i:i + m] += y[:m]
def struck(x, mode, P, v, S, hz, rng):
    """A take for every stroke."""
    n = len(x); L = n / SR; out = np.zeros(n); went = []
    for k, (t, a) in enumerate(S):
        r = P[k % len(P)]; s = v * rng.uniform(.96, 1.05)
        if mode == '=':
            s = hz[k] / r['pitch']
            while s > 2.6: s /= 2
            while s < .42: s *= 2
        nxt = S[k + 1][0] - t if k + 1 < len(S) else L - t; f = first(r['id']); d = min(r['dur'], f + (max(nxt * 1.6, .25) if mode == '*' else max(nxt * 2.5, .8)) * s + .05); y = fade(take(r['id'], s, max(0, f - .01), d), .001, min(.08, .3 * (d - f)) if d < r['dur'] else .01); add(out, y / (env(y).max() + 1e-6) * a ** 1.1, t); went.append((r['id'], round(s, 3)))
    return out, went
def spread(x, r, v, rng):
    """A bed as long as the old sound, as loud as it was from moment to moment."""
    n = len(x); y = take(r['id'], v)
    if len(y) > n: i = rng.integers(0, max(1, len(y) - n)); y = y[i:i + n]
    m = min(len(y) // 3, int(.35 * SR)); w = np.sin(np.linspace(0, np.pi / 2, m)) if m else None
    while len(y) < n: z = take(r['id'], v); y = np.concatenate([y[:-m], y[-m:] * w[::-1] + z[:m] * w, z[m:]]) if m > 8 else np.concatenate([y, z])
    y = y[:n]; a, b = smooth(env(x), 13), smooth(env(y), 41); g = a / (b + .04 * b.max() + 1e-6); return y * np.interp(np.arange(n), np.arange(len(g)) * HOP, g), [(r['id'], v)]
def spoken(x, P, v, T, seg, hz):
    """A voice for each phrase, that goes up and down as the old one did."""
    n = len(x); e = env(x); out = np.zeros(n); went = []
    for k, (a, b) in enumerate(seg[:14]):
        r = P[k % len(P)]; y0, sr = raw(r['id']); q = T[int(a * 100):max(int(a * 100) + 1, int(b * 100))]; q = np.where(q > 0, q, hz); base = r['pitch'] if r['pits'] > .5 else hz; m = float(np.median(q)) / base
        while m > 1.75: m /= 2
        while m < .57: m *= 2
        rate = np.clip(m * (q / np.median(q)) ** .85, .4, 2.4) * (v if .57 <= m * v <= 2 else 1); d = b - a; N = int(d * SR); ra = np.interp(np.arange(N) / SR * 100, np.arange(len(q)), rate); f = first(r['id']); have = r['dur'] - f; need = float(ra.sum() / SR); u = np.cumsum(ra) / SR
        if need > have * 1.08:           # (longer than it has breath for: it goes over its middle again, there and back)
            B = .70 * have; k_ = max(1, int(math.ceil((need - have) / (2 * .42 * have)))); W = (need - have) / (2 * k_); u = np.where(u < B, u, np.where(u < need - (have - B), B - W + np.abs((u - B) % (2 * W) - W), have - (need - u)))
        pos = (f + u) * sr; ok = pos < len(y0) - 2; y = np.interp(pos[ok], np.arange(len(y0)), y0)
        if len(y) < 50: continue
        y = y[:n - int(a * SR)]; y = fade(y, .006, min(.05, len(y) / SR * .3)); A = smooth(env(x[int(a * SR):int(a * SR) + len(y)]), 9); B = smooth(env(y), 21); z = min(len(A), len(B)); A, B = A[:z], B[:z]; g = (A / (A.max() + 1e-9) + .15) / (B / (B.max() + 1e-9) + .25); y = y * np.interp(np.arange(len(y)), np.arange(len(g)) * HOP, g); add(out, y / (env(y).max() + 1e-9) * A.max() / e.max(), a); went.append((r['id'], round(m, 3)))
    return out, went
def once(x, r, v, S, kind, spell, t0, act):
    """One recording, its stroke where the old sound's was; one that swells, its height where the old one's was, forwards or backwards."""
    n = len(x); e = env(x); v *= 2 ** (((zlib.crc32((spell + str(r['id'])).encode()) % 7) - 3) / 26); se = smooth(e, 9); top = int(np.argmax(se)) * HOP / SR; f = first(r['id'])
    s0 = max(S, key=lambda q: q[1] - .25 * q[0])[0] if len(S) > 1 and S[0][1] < .3 else S[0][0]; tries = []
    def at_(y, at):
        y = y[max(0, int(-at * SR)):]; at = max(0.0, at); m = max(int(.05 * SR), n - int(at * SR)); long_ = len(y) >= m; y = y[:m]; y = fade(y, .004 if at == 0 else .001, min(.35 * len(y) / SR, .30) if long_ else .02); o = np.zeros(n); add(o, y, at); return o
    lead = min(f, s0 * v + .004); tries.append((at_(take(r['id'], v, max(0, f - lead)), s0 - lead / v), v))
    if top - t0 > .3 * act and top - t0 > .15 and kind in SWELLS:
        for back in (0, 1):
            z = take(r['id'], v); z = z[::-1] if back else z; k = int(np.argmax(smooth(env(z), 13))) * HOP / SR; q = min(1.35, max(.55, k / (top - t0 + 1e-6))); w = np.interp(np.arange(int(len(z) / q)) * q, np.arange(len(z)), z); tries.append((at_(w, top - k / q), round(v * q * (-1 if back else 1), 3)))
    like = [alike(x, o) + (.15 if i == 0 else 0) for i, (o, _) in enumerate(tries)]; out, v = tries[int(np.argmax(like))]
    if act > .2 and out.any():            # (and half-way to how the old one swelled and died)
        A, B = smooth(e, 13), smooth(env(out), 13); g = ((A / A.max() + .12) / (B / (B.max() + 1e-9) + .12)) ** .5; out = out * np.interp(np.arange(n), np.arange(len(g)) * HOP, g)
    return out, [(r['id'], round(v, 3))]
def as_loud(mix, x):
    """As loud as the old sound was; what sticks out too far on the way is pressed down, not cut off."""
    k = lambda y: 10 ** ((loud(x) - loud(y)) / 20) if len(x) > .12 * SR else (x ** 2).sum() ** .5 / ((y ** 2).sum() ** .5 + 1e-9)
    for _ in range(6):
        mix = mix * k(mix); pk = np.abs(mix).max()
        if pk <= .97: return mix
        mix = np.tanh(mix / pk * min(3.0, 1.0 + pk)) * .97 / math.tanh(min(3.0, 1.0 + pk))
    return mix * min(1.0, .97 / np.abs(mix).max())
def make(name, text, x):
    """A new sound for the old one: (sound, what went into it)."""
    spell = name.split('_')[0]; seed = zlib.crc32(name.encode()); mix = None; parts = []
    for mode, kind, mods in recipe(text):
        log = []; y = x.copy() if kind == 'orig' else layer(x, mode, kind, mods, spell, seed, log)
        if '@' in mods: k = int(mods['@'] * SR); y = np.concatenate([np.zeros(k), y])[:len(x)] if k < len(x) else y
        if '&' in mods: y = room(y, mods['&'], min(2.2, max(.7, len(x) / SR * .5)))[:len(x)]; y = fade(y, .001, .12)
        l = loud(y); g = 10 ** ((loud(x) - l) / 20) * mods.get('!', 1.0) if l > -100 else 0; y = y * g; mix = y if mix is None else mix + y; parts.append((mode, kind, mods, log))
    mix = as_loud(mix, x)
    return fade(mix, .001, .015), parts
def read(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768; x = x.reshape(-1, w.getnchannels()).mean(1); s = w.getframerate()
    if s != SR: g = math.gcd(s, SR); x = resample_poly(x, SR // g, s // g)
    return x
def write(p, x, sr=SR):
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
