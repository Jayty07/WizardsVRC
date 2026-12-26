#!/usr/bin/env python3
"""How loud every track and every ambient loop is (LUFS, as broadcasters measure it), written to
Assets/WizardsVRC/Audio/Loudness.txt. The builder reads it to set each one's volume, so that quiet recordings and loud
ones end up equally loud and the ambience stays under the music (WizardsVRCSceneBuilder.Audio.cs).

    python3 Tools/measure_loudness.py          after adding or swapping a file in Audio/Music or Audio/Ambient (needs ffmpeg)

A track that isn't in the list still plays: the builder takes it for an ordinary, loud recording (-16) until this is run."""
import concurrent.futures as cf
import glob
import os
import re
import subprocess

AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Audio')


def lufs(path):
    said = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    found = re.findall(r'\bI:\s+(-?[\d.]+) LUFS', said)
    return float(found[-1]) if found else None


def main():
    files = sorted(f for d in ('Music', 'Ambient') for f in glob.glob(os.path.join(AUDIO, d, '*')) if f.lower().endswith(('.mp3', '.ogg', '.wav')))
    with cf.ThreadPoolExecutor() as pool:
        heard = list(pool.map(lufs, files))
    lines = ['# How loud each track and ambient loop is, in LUFS (Tools/measure_loudness.py writes this). The builder sets their volumes by it.']
    for path, v in zip(files, heard):
        name = os.path.splitext(os.path.basename(path))[0]
        if v is None:
            print('could not measure', name); continue
        lines.append('%s = %.1f' % (name, v)); print('%-34s %6.1f LUFS' % (name, v))
    with open(os.path.join(AUDIO, 'Loudness.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
