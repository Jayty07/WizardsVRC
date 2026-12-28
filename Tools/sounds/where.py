"""Where everything is: the recordings (fetched by get.sh, not in the repo), what's worked out along the way, and the game's own sounds."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
AUDIO = os.path.join(REPO, 'Assets', 'WizardsVRC', 'Audio')
LIBS = os.environ.get('SOUND_LIBS', os.path.join(os.path.expanduser('~'), '.cache', 'wizardsvrc_sounds'))
WORK = os.path.join(LIBS, 'work')               # the index, and the old sounds whose strokes the recordings are laid along
OLD = os.path.join(WORK, 'old')
STROKES = 'a945c0f'                             # the last commit that had them (they were made from nothing, by hand)


def ready():
    return os.path.exists(os.path.join(WORK, 'lib.tsv'))
