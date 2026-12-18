"""Draws the torn edges of the white paper sheets (assets/paper/torn-*.svg): a mask for the sheet, and the shadow + torn white fibres under it.
Tiles every 2400px. Run from the repo root: python3 tools/torn_paper.py"""
import math, random
W, H, STEP = 2400, 44, 3
def noise(rng, parts):
    """sum of whole-number waves, so the right end meets the left end"""
    waves = [(rng.randint(lo, hi), rng.random() * 6.283, amp * (.6 + .8 * rng.random())) for lo, hi, amp, n in parts for _ in range(n)]
    return lambda x: sum(a * math.sin(2 * math.pi * f * x / W + p) for f, p, a in waves)
def line(f, flip):
    return ' '.join(f'{x} {(H - f(x)) if flip else f(x):.1f}' for x in range(0, W + 1, STEP))
def save(name, body):
    open(f'assets/paper/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>\n')
for side, seed in (('top', 7), ('bottom', 19)):
    rng = random.Random(seed); flip = side == 'bottom'
    big = noise(rng, [(2, 9, 1.5, 4), (14, 40, .8, 6), (60, 140, .45, 8), (180, 380, .32, 10)])
    fib = noise(rng, [(5, 30, .9, 4), (50, 160, .55, 6), (200, 390, .4, 8)])
    edge = lambda x: 24 + big(x)
    rim = lambda x: edge(x) - max(.5, 2.6 + fib(x))
    end = 0 if flip else H
    shape = lambda f: f'M0 {end} L{line(f, flip)} L{W} {end} Z'
    save(f'torn-{side}', f'<path d="{shape(edge)}"/>')
    for mode, col, sh in (('', '#fff', '#3a2c12'), ('-dark', '#8ba3a3', '#000')):
        a = (.30, .34) if not mode else (.5, .6)
        dy = 2 if flip else -1
        save(f'torn-{side}-rim{mode}', f'<defs><filter id="b" x="-2%" y="-60%" width="104%" height="220%"><feGaussianBlur stdDeviation="4.5"/></filter><filter id="c" x="-2%" y="-60%" width="104%" height="220%"><feGaussianBlur stdDeviation="1"/></filter><path id="p" d="{shape(rim)}"/></defs>'
             f'<use href="#p" y="{dy * 1.5}" fill="{sh}" opacity="{a[0]}" filter="url(#b)"/><use href="#p" y="{dy * .5}" fill="{sh}" opacity="{a[1]}" filter="url(#c)"/><use href="#p" fill="{col}"/>')
