#!/bin/bash
# get.sh: fetches the recordings the game's sounds are laid together from (about 1.5 GB; CREDITS.md says whose they are), and the old sounds they follow.
#   bash Tools/sounds/get.sh && python3 Tools/sounds/index.py && python3 Tools/sounds/make.py
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; LIBS="${SOUND_LIBS:-$HOME/.cache/wizardsvrc_sounds}"; mkdir -p "$LIBS/gse" "$LIBS/cc0pd" "$LIBS/esc" "$LIBS/gsfx" "$LIBS/work/old"
[ -d "$LIBS/gse/package" ] || (cd "$LIBS/gse" && npm pack game-sound-effects@0.2.6 --silent && tar -xzf game-sound-effects-0.2.6.tgz)
[ -d "$LIBS/cc0pd/repo" ] || git clone --depth 1 https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds "$LIBS/cc0pd/repo"
[ -d "$LIBS/esc/repo" ] || git clone --depth 1 https://github.com/karolpiczak/ESC-50 "$LIBS/esc/repo"
[ -d "$LIBS/gsfx/repo" ] || git clone --depth 1 https://github.com/ChrisWu132/game-sfx "$LIBS/gsfx/repo"
git -C "$HERE/../.." archive a945c0f Assets/WizardsVRC/Audio/Spells Assets/WizardsVRC/Audio/Hub Assets/WizardsVRC/Audio/UI Assets/WizardsVRC/Audio/Cast Assets/WizardsVRC/Audio/Creatures Assets/WizardsVRC/Audio/Intro Assets/WizardsVRC/Audio/Ambient | tar -x -C "$LIBS/work/old" --strip-components=3
echo "Fetched into $LIBS"
