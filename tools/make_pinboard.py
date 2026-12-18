"""The felt noticeboard behind the posters on the events page. Needs numpy and opencv.
python3 tools/make_pinboard.py  ->  assets/events/pinboard-yellow-light.webp, pinboard-yellow-dark.webp (in use since 18 Dec 2026)
                                    and the original blue pinboard-light.webp, pinboard-dark.webp (kept to go back to)."""
import numpy as np, cv2, os
W, H = 2400, 1130
rng = np.random.default_rng(7)
def noise(s, a=1.0):
    n = rng.standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), s) if np.isscalar(s) else cv2.GaussianBlur(n, (0, 0), s[0], sigmaY=s[1])
    return a * n / n.std()
def fibres(angle, length):
    """short hairs lying in one direction"""
    k = np.zeros((length, length), np.float32); c = length // 2
    d = np.array([np.cos(angle), np.sin(angle)]) * c
    cv2.line(k, tuple(np.int32(c - d)), tuple(np.int32(c + d)), 1, 1)
    n = cv2.filter2D(rng.standard_normal((H, W)).astype(np.float32), -1, k / k.sum())
    return n / n.std()
felt = sum(fibres(a, 13) for a in np.linspace(0, np.pi, 7)[:-1]) / 2.45
tex = .040 * felt + .022 * noise(.8) + .018 * noise(7) + .022 * noise(60) + .03 * noise(240)
# where old posters hung, the felt has not faded: slightly darker rectangles
for _ in range(16):
    w = int(rng.integers(170, 280)); h = int(w * rng.choice([1.414, .707])); x, y = int(rng.integers(0, W - 200)), int(rng.integers(-60, H - 150))
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32(cv2.boxPoints(((x + w / 2, y + h / 2), (w, h), rng.uniform(-4, 4))))], 1)
    tex -= cv2.GaussianBlur(m, (0, 0), 2.2) * rng.uniform(.025, .06)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
light = 1.07 - .20 * (((xx / W - .42) / .75) ** 2 + ((yy / H - .25) / .95) ** 2)   # the room light falls from the upper left
holes = np.zeros((H, W), np.float32); rims = np.zeros((H, W), np.float32)
for _ in range(620):
    x, y = int(rng.integers(0, W)), int(rng.integers(0, H)); cv2.circle(holes, (x, y), int(rng.integers(1, 3)), 1, -1, cv2.LINE_AA); cv2.circle(rims, (x + 1, y + 1), 3, 1, 1, cv2.LINE_AA)
holes = cv2.GaussianBlur(holes, (0, 0), .7); rims = cv2.GaussianBlur(rims, (0, 0), .8)
out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'events')
for name, rgb in (('light', (84, 130, 164)), ('dark', (24, 66, 80)),            # blue
                  ('yellow-light', (241, 209, 35)), ('yellow-dark', (181, 146, 24))):  # UNSW yellow; muted gold for dark mode
    im = np.array(rgb, np.float32)[None, None] * ((1 + tex) * light)[..., None]
    im *= (1 - .55 * holes + .10 * rims)[..., None]
    rng2 = np.random.default_rng(3)      # staples left behind
    for _ in range(26):
        x, y, a = rng2.integers(0, W), rng2.integers(0, H), rng2.uniform(-.5, .5); d = np.array([np.cos(a), np.sin(a)]) * 9
        g = 120 if name.endswith('dark') else 205   # the staples stay silver on every colour
        cv2.line(im, (int(x - d[0]), int(y - d[1] + 2)), (int(x + d[0]), int(y + d[1] + 2)), tuple(float(c) * .45 for c in rgb), 2, cv2.LINE_AA)
        cv2.line(im, (int(x - d[0]), int(y - d[1])), (int(x + d[0]), int(y + d[1])), (g, g, g), 2, cv2.LINE_AA)
    cv2.imwrite(os.path.join(out, f'pinboard-{name}.webp'), np.clip(im, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 72])
