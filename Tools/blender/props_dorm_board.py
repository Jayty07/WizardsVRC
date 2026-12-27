"""The stylist's board inside a dorm's door (family Dorm): a painter's easel, its palette for a crest, and a tray with three cups for the pens (which are the
game's own, and draw: WizardsVRCSceneBuilder.HubDorms.cs)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from props_dorm_seats import dressed

CUPS = (-.32, 0.0, .32)         # where the pens stand, along the tray (its top's at -1.10, and it's .14 out from the wall)


@prop('Dorm', 64, fix='wall')
def DormBoard(s):
    """1.9 x 1.6 with its back to z 0, its middle at y 0: the game draws its buttons on it. Slot Timber."""
    dressed(s, 0); s.paint('slateb', 'plain', C('#241c30'), brush=.25); block(s, (0, 0, .040), (1.88, 1.64, .06), 'slateb', .006)
    for q in (-1, 1): block(s, (q * .965, 0, .055), (.10, 1.84, .11), 'woody', .022); block(s, (0, q * .845, .055), (2.03, .10, .11), 'woodx', .022); [s.blob((q * .965, e * .845, .112), (.034, .034, .010), 'gold', n=12, k=4) for e in (-1, 1)]
    for q in (-1, 1): s.tube([(q * .52, -.84, .05), (q * .60, -1.58, .06)], [.040, .030], 'woodt', n=10, crease=60); ball(s, (q * .60, -1.575, .06), (.040, .028, .040), 'gold', n=11, k=5)                    # its legs, down to the floor
    O = loop([(-.27, .02), (-.18, .16), (.06, .20), (.27, .10), (.26, -.06), (.10, -.10), (.05, -.16), (-.16, -.13)], 3); board(s, O, .035, 'woodx', (0, 1.02, .055), bevel=.010); s.tube([(0, .88, .045), (0, .96, .045)], .05, 'woody', n=8)
    for x, y, m in ((-.17, .05, '#e8483a'), (-.07, .11, '#ffb52a'), (.05, .115, '#5ac04a'), (.15, .06, '#3a9ae0'), (.17, -.03, '#a85ad8')): s.paint('p' + m[1:], 'glaze', C(m)); s.blob((x, 1.02 + y, .074), (.036, .031, .012), 'p' + m[1:], n=11, k=4)
    block(s, (0, -1.125, .135), (1.16, .045, .20), 'woodx', .014); block(s, (0, -1.09, .232), (1.16, .05, .018), 'darkx', .006); [s.tube(bend([(q * .46, -1.10, .02), (q * .46, -1.24, .05), (q * .46, -1.13, .19)], 7), .018, 'gold', n=7) for q in (-1, 1)]; s.tube([(-.56, -1.11, .035), (.56, -1.11, .035)], .022, 'darkt', n=8)
    for x in CUPS: turned(s, [(.044, 0), (.050, .012), (.040, .04), (.044, .095), (.050, .105), (.036, .105), (.030, .03), (0, .03)], 'brass', at=(x, -1.105, .140), n=16)
