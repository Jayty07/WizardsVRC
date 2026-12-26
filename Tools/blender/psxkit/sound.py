"""The desk the spells' sounds are made at: noise, tones, bells, voices, how they swell and die, a room to put them in. Tools only: what each spell sounds
like is in its own file (Tools/blender/spells), as sounds(desk).

    def sounds(desk):
        desk.put('Clang', bell(620, 1.4, (1, 2.76, 5.4, 8.9)) + hiss(1.4, 2000, 9000) * fall(1.4, .04))"""
import os
import wave

import numpy as np

SR = 22050
_rng = np.random.default_rng(7)


def span(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return _rng.standard_normal(int(d * SR))


def band(x, lo, hi, steep=4):
    """What lies between two pitches."""
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); f[0] = 1e-3; return np.fft.irfft(F / (1 + (lo / f) ** steep) / (1 + (f / hi) ** steep), len(x))


def hiss(d, lo, hi):
    x = band(noise(d), lo, hi); return x / (np.abs(x).max() + 1e-9)


def moving(d, los, his, parts=24):
    """Noise whose band moves: los, his: [(time 0-1, hertz), ...]."""
    n = int(d * SR); x = noise(d); hop = max(1, n // parts); out = np.zeros(n + hop); w = np.hanning(hop * 2); t = lambda kv, u: np.exp(np.interp(u, [k[0] for k in kv], np.log([k[1] for k in kv])))
    for i in range(-hop, n, hop):
        a, b = max(0, i), min(n, i + hop * 2); u = (a + b) / 2 / n; out[a:b] += band(x[a:b], t(los, u), t(his, u)) * w[a - i:b - i]
    out = out[:n]; return out / (np.abs(out).max() + 1e-9)


def env(d, *kv):
    """How loud, by keys (seconds, how much)."""
    t = span(d); return np.interp(t, [k[0] for k in kv], [k[1] for k in kv])


def fall(d, half, rise=.002):
    """Struck: up at once, and half as loud every so many seconds."""
    t = span(d); return np.minimum(1, t / rise) * .5 ** (t / half)


def tone(d, *hz, shape='sine', shake=0.0, rate=6.0):
    """A pitch that moves: hz: one, or keys (time 0-1, hertz)."""
    t = span(d); u = t / d; f = np.full(len(t), float(hz[0])) if len(hz) == 1 and np.ndim(hz[0]) == 0 else np.exp(np.interp(u, [k[0] for k in hz], np.log([k[1] for k in hz]))); f = f * (1 + shake * np.sin(t * rate * 2 * np.pi)); p = 2 * np.pi * np.cumsum(f) / SR
    if shape == 'sine':
        return np.sin(p)
    if shape == 'saw':
        return sum(np.sin(k * p) / k * (f * k < SR * .45) for k in range(1, 24)) * .55
    if shape == 'square':
        return sum(np.sin(k * p) / k * (f * k < SR * .45) for k in range(1, 24, 2)) * .8
    return np.arcsin(np.sin(p)) * 2 / np.pi          # triangle


def bell(hz, d, parts=(1, 2.0, 2.76, 5.4, 8.9), half=.35, damp=.75):
    """Struck metal, glass, wood: the higher the part the sooner it's gone."""
    t = span(d); x = np.zeros(len(t))
    for i, k in enumerate(parts):
        if hz * k < SR * .45:
            x += np.sin(2 * np.pi * hz * k * t + i) * .5 ** (t / (half * damp ** i)) / (1 + .45 * i)
    return x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / .0015)


def thump(d, hz, half=.09, drop=2.2):
    """A drum, a footfall, something heavy landing."""
    t = span(d); f = hz * (1 + (drop - 1) * np.exp(-t * 28)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 ** (t / half) * np.minimum(1, t / .002)


VOWELS = dict(ah=((750, 130, 1), (1200, 160, .6), (2500, 220, .25)), oh=((480, 100, 1), (880, 130, .5), (2400, 200, .15)), ee=((300, 90, 1), (2200, 220, .6), (3000, 260, .3)), oo=((320, 90, 1), (760, 120, .4), (2300, 200, .1)), eh=((540, 110, 1), (1750, 200, .55), (2500, 220, .3)), mm=((240, 80, 1), (1000, 150, .15), (2200, 200, .05)))


def throat(d, hz, vowel='ah', to=None, breath=.12, growl=0.0, size=1.0, rate=27.0):
    """A voice: hz: keys (time 0-1, pitch); vowel, or from one 'to' another; growl: how rough; size: how big what's singing is (its throat, not its pitch)."""
    t = span(d); u = t / d; f = np.exp(np.interp(u, [k[0] for k in hz], np.log([k[1] for k in hz]))); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * p) / k for k in range(1, 34)) + _rng.standard_normal(len(t)) * breath
    if growl:
        x = x * (1 - growl * .5 + growl * .5 * np.sin(2 * np.pi * rate * t + 3 * np.sin(2 * np.pi * rate * .37 * t)))
    say = lambda v: sum(band(x, (a - w) / size, (a + w) / size) * g for a, w, g in VOWELS[v]); y = say(vowel)
    if to:
        k = u * u * (3 - 2 * u); y = y * (1 - k) + say(to) * k
    return y / (np.abs(y).max() + 1e-9)


def lay(*bits):
    """Laid over each other: (when in seconds, what, how loud)."""
    n = max(int(a * SR) + len(x) for a, x, g in bits); out = np.zeros(n)
    for a, x, g in bits:
        i = int(a * SR); out[i:i + len(x)] += x * g
    return out


def room(x, d=.8, wet=.25, lo=200, hi=5000):
    """Put in a room (its echo dies in d seconds)."""
    ir = band(noise(d), lo, hi) * np.exp(-span(d) * 6.9 / d); ir /= np.sqrt((ir ** 2).sum()) + 1e-9; n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n); return np.concatenate([x, np.zeros(len(ir))]) * (1 - wet * .4) + y * wet


def dirt(x, k=2.0):
    """Driven hard."""
    return np.tanh(x * k) / np.tanh(k)


class Desk:
    """Where a spell's finished sounds go: Audio/Spells/<Spell>_<what>.wav, all of them about as loud as each other."""

    def __init__(self, spell, folder):
        global _rng
        self.spell, self.folder, self.made = spell, folder, {}; _rng = np.random.default_rng(sum(ord(c) * (i + 1) for i, c in enumerate(spell)))

    def put(self, what, x, loud=.17):
        """loud: how loud its loudest quarter of a second is (0.17 for most; more for what should shake the floor)."""
        x = np.asarray(x, float); x = x - x.mean(); k = max(1, int(.25 * SR)); p = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same').max()); x = x / (p + 1e-9) * loud; top = np.abs(x).max()
        x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .38 * np.tanh((np.abs(x) - .6) / .38)), x) if top > .9 else x; f = min(len(x), int(.02 * SR)); x[-f:] *= np.linspace(1, 0, f); self.made[what] = len(x) / SR
        if self.folder:
            os.makedirs(self.folder, exist_ok=True)
            with wave.open(os.path.join(self.folder, '%s_%s.wav' % (self.spell, what)), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
