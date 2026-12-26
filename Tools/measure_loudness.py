#!/usr/bin/env python3
"""How loud every track, ambient loop and short sound of the hub's and the interface's is (LUFS, as broadcasters measure it), written to
Assets/WizardsVRC/Audio/Loudness.txt. The builder reads it to set each one's volume, so that quiet recordings and loud
ones end up equally loud and the ambience stays under the music (WizardsVRCSceneBuilder.Audio.cs). Of the short ones
(a bell, a knock, a click), it's their loudest moment.

    python3 Tools/measure_loudness.py          after adding or swapping a file in Audio/Music, Ambient, Hub or UI (needs ffmpeg)

A track that isn't in the list, or has changed since (its size, after the bar, is another), still plays: the builder takes it for an ordinary, loud recording
(-16) and says so, until this is run."""
import concurrent.futures as cf
import glob
import os
import re
import subprocess

AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Audio')


def lufs(path):
    short = os.path.basename(os.path.dirname(path)) in ('Hub', 'UI')
    said = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'apad=pad_dur=0.5,ebur128' if short else 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if short:
        found = [float(v) for v in re.findall(r'\bM:\s*(-?[\d.]+)', said)]
        return max(found) if found else None
    found = re.findall(r'\bI:\s+(-?[\d.]+) LUFS', said)
    return float(found[-1]) if found else None


def main():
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
