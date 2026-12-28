#!/usr/bin/env python3
"""Reads every recording of the fetched libraries once: 22,050 Hz mono, cut to what's heard, with what can be measured about it.
-> <libs>/work/lib.tsv: its number, library, path, seconds, loudness, how soon it's loud, brightness, pitch, how much of a pitch, noisiness, events, tail

    python3 Tools/sounds/index.py          (after get.sh; a minute or so)"""
import os, sys, csv, json, math, re
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from multiprocessing import Pool
from where import LIBS as R, WORK; SR = 22050
def files():
    out = []
    g = R + '/gse/package/public/sounds'
    for d in sorted(os.listdir(g)):
        for f in sorted(os.listdir(g + '/' + d)): out.append(('gse', d + '/' + f, g + '/' + d + '/' + f))
    c = R + '/cc0pd/repo'
    for d, _, fs in sorted(os.walk(c)):
        if '/.git' in d or '__MACOSX' in d or 'kenney_' in d and any(x in d for x in ('casino', 'digital', 'impact', 'interface', 'musicj', 'rpgaudio', 'uiaudio')): continue          # (Kenney's are in the other one)
        for f in sorted(fs):
            if f.lower().rsplit('.', 1)[-1] in ('wav', 'ogg', 'flac', 'mp3') and not f.startswith('._'): out.append(('cc0', d[len(c) + 1:] + '/' + f, d + '/' + f))
    lic = {}
    for m in re.finditer(r'- \[([^\]]+)\.ogg\]: clip derived from (.*?) \((http[^)]*)\) by (.*?) \[(.*?)\]', open(R + '/esc/repo/LICENSE', errors='replace').read()): lic[m[1]] = (m[2], m[3], m[4], m[5])
    for r in csv.DictReader(open(R + '/esc/repo/meta/esc50.csv')):
        k = '%s-%s-%s' % (r['fold'], r['src_file'], r['take'])
        if lic.get(k, ('', '', '', ''))[3] == 'CC0': out.append(('esc', r['category'] + '/' + r['filename'], R + '/esc/repo/audio/' + r['filename']))
    return out
def one(a):
    i, (lib, name, path) = a
    try: x, sr = sf.read(path, dtype='float32', always_2d=True)
    except Exception as e: return None
    x = x.mean(1)
    if len(x) < 64 or not np.isfinite(x).all(): return None
    if sr != SR:
        g = math.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g).astype(np.float32)
    pk = float(np.abs(x).max())
    if pk < 1e-3: return None
    n = 221; m = len(x) // n + 1; e = np.sqrt(np.add.reduceat(np.pad(x, (0, m * n - len(x))) ** 2, np.arange(0, m * n, n)) / n); on = np.nonzero(e > max(.004 * 1, e.max() * .012))[0]
    a0, a1 = on[0] * n, min(len(x), (on[-1] + 1) * n); x = x[max(0, a0 - 60):a1]; e = e[on[0]:on[-1] + 1]; pk = float(np.abs(x).max())
    dur = len(x) / SR; w = e[e > e.max() * .1]; loud = 20 * math.log10(math.sqrt(float((w ** 2).mean())) + 1e-9); att = int(np.argmax(e > .5 * e.max())) * .01
    # brightness, noisiness and pitch at the loudest place
    p = int(np.argmax(np.convolve(e, np.ones(10), 'same'))) * n; s = x[max(0, p - 2048):p + 2048 * 2]; s = np.pad(s, (0, max(0, 4096 - len(s))))[:6144]
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8192)) + 1e-9; f = np.fft.rfftfreq(8192, 1 / SR); P = S * S; cen = float((P * f).sum() / P.sum()); b = (f > 80) & (f < 9000); flat = float(np.exp(np.log(P[b]).mean()) / P[b].mean())
    ac = np.fft.irfft(np.abs(np.fft.rfft(s - s.mean(), 16384)) ** 2)[:2048]; ac = ac / (ac[0] + 1e-9); lo, hi = SR // 1600, min(2047, SR // 55); d = np.nonzero(ac[:hi] < .3)[0]; k0 = max(lo, d[0] if len(d) else lo); k = k0 + int(np.argmax(ac[k0:hi])) if k0 < hi else lo; pit, pits = SR / k, float(ac[k])
    q = e > .25 * e.max(); ev = int(((q[1:] & ~q[:-1]).sum()) + q[0]); half = int(np.argmax(e)); tail = float((len(e) - half) * .01)
    return [i, lib, name, '%.2f' % dur, '%.1f' % (loud - 20 * math.log10(pk)), '%.2f' % att, '%d' % cen, '%d' % pit, '%.2f' % pits, '%.3f' % flat, ev, '%.2f' % tail]
if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True); F = files(); print(len(F), 'files')
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 1) as p: rows = [r for r in p.imap(one, list(enumerate(F)), 32) if r]
    with open(os.path.join(WORK, 'lib.tsv'), 'w') as o:
        o.write('id\tlib\tname\tdur\tloud\tatt\tcen\tpitch\tpits\tflat\tevents\ttail\n'); [o.write('\t'.join(map(str, r)) + '\n') for r in rows]
    print(len(rows), 'read')
