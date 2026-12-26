#!/usr/bin/env python3
"""How loud every track, ambient loop and short sound of the hub's and the interface's is (LUFS, as broadcasters measure it), written to
Assets/WizardsVRC/Audio/Loudness.txt. The builder reads it to set each one's volume, so that quiet recordings and loud
ones end up equally loud and the ambience stays under the music (WizardsVRCSceneBuilder.Audio.cs). Of the short ones
(a bell, a knock, a click), it's their loudest moment.

    python3 Tools/measure_loudness.py          after adding or swapping a file in Audio/Music, Ambient, Hub or UI (needs ffmpeg)
    python3 Tools/measure_loudness.py --raise  the same, and first makes every track in Audio/Music that's too quiet to be heard like the rest louder

The builder can turn a recording down but not up, so a quiet one (an old master at -26) stays quieter than the others at full
volume. --raise fixes the file itself: an .mp3 keeps its volume in every frame, as a number, and only that number is changed,
in steps of 1.5 dB and never past what the recording's loudest moment has room for. Nothing is decoded or encoded again, so it
costs no quality, and git has the old file.

A track that isn't in the list, or has changed since (its size, after the bar, is another), still plays: the builder takes it for an ordinary, loud recording
(-16) and says so, until this is run."""
import concurrent.futures as cf
import glob
import math
import os
import re
import subprocess
import sys

AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Audio')


QUIET, LOUD_ENOUGH = -19.5, -18.5      # a track under the first is raised to the second: the builder plays the music at -20, a duel's at -19 (WizardsVRCSceneBuilder.Audio.cs)
ROOM = 1.0               # dB left over the loudest moment
STEP = 6.0206 / 4        # dB: what one of an mp3's volume steps is


def lufs(path):
    short = os.path.basename(os.path.dirname(path)) in ('Hub', 'UI')
    said = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'apad=pad_dur=0.5,ebur128' if short else 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if short:
        found = [float(v) for v in re.findall(r'\bM:\s*(-?[\d.]+)', said)]
        return max(found) if found else None
    found = re.findall(r'\bI:\s+(-?[\d.]+) LUFS', said)
    return float(found[-1]) if found else None


def peak(path):
    said = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'max_volume: (-?[\d.]+) dB', said).group(1))


RATES = {3: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320], 0: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]}
HERTZ = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x8005) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def louder(path, steps):
    """Adds 'steps' to the volume (global_gain) of every frame of an mp3. Returns how many frames there were."""
    d = bytearray(open(path, 'rb').read())
    i, frames = 0, 0
    if d[:3] == b'ID3':
        i = 10 + ((d[6] & 127) << 21 | (d[7] & 127) << 14 | (d[8] & 127) << 7 | (d[9] & 127)) + (10 if d[5] & 16 else 0)
    while i + 4 <= len(d):
        ver, layer, rate, hz = d[i + 1] >> 3 & 3, d[i + 1] >> 1 & 3, d[i + 2] >> 4, d[i + 2] >> 2 & 3
        if d[i] != 0xFF or d[i + 1] & 0xE0 != 0xE0 or ver == 1 or layer != 1 or rate in (0, 15) or hz == 3:
            i += 1
            continue
        one, mono, bare = ver == 3, d[i + 3] >> 6 == 3, d[i + 1] & 1
        size = (144000 if one else 72000) * RATES[3 if one else 0][rate] // HERTZ[ver][hz] + (d[i + 2] >> 1 & 1)
        side = i + 4 + (0 if bare else 2)
        length = (17 if mono else 32) if one else (9 if mono else 17)
        if i + size > len(d):
            break
        if frames or not any(t in d[i:i + 200] for t in (b'Xing', b'Info', b'VBRI')):      # (the first may be a label, not sound)
            bit = (18 if mono else 20) if one else (9 if mono else 10)
            for _ in range((2 if one else 1) * (1 if mono else 2)):
                at = bit + 21                                                             # past part2_3_length and big_values
                k, shift = side + (at >> 3), 8 - (at & 7)
                word = d[k] << 8 | d[k + 1]
                gain = word >> shift & 255
                word = word & ~(255 << shift) | min(255, gain + steps) << shift
                d[k], d[k + 1] = word >> 8, word & 255
                bit += 59 if one else 63
            if not bare:
                c = crc16(d[i + 2:i + 4] + d[side:side + length])
                d[i + 4], d[i + 5] = c >> 8, c & 255
        frames += 1
        i += size
    open(path, 'wb').write(d)
    return frames


def raise_quiet():
    for path in sorted(glob.glob(os.path.join(AUDIO, 'Music', '*.mp3'))):
        now = lufs(path)
        if now is None or now >= QUIET:
            continue
        steps = min(math.ceil((LOUD_ENOUGH - now) / STEP), int((-ROOM - peak(path)) / STEP))
        if steps > 0:
            louder(path, steps)
            print('%-34s %6.1f LUFS, raised by %.1f dB' % (os.path.splitext(os.path.basename(path))[0], now, steps * STEP))


def main():
    if '--raise' in sys.argv:
        raise_quiet()
    files = sorted(f for d in ('Music', 'Ambient', 'Hub', 'UI') for f in glob.glob(os.path.join(AUDIO, d, '*')) if f.lower().endswith(('.mp3', '.ogg', '.wav')))
    with cf.ThreadPoolExecutor() as pool:
        heard = list(pool.map(lufs, files))
    lines = ['# How loud each track, ambient loop and short sound is, in LUFS, and the size of the file that was measured (Tools/measure_loudness.py writes this). The builder sets their volumes by it.']
    for path, v in zip(files, heard):
        name = os.path.splitext(os.path.basename(path))[0]
        if v is None:
            print('could not measure', name); continue
        lines.append('%s = %.1f | %d' % (name, v, os.path.getsize(path))); print('%-34s %6.1f LUFS' % (name, v))
    with open(os.path.join(AUDIO, 'Loudness.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
