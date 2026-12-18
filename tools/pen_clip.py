#!/usr/bin/env python3
"""Prints the CSS that crops a .pen photo to the inside of its hand-drawn frame, so no photo peeks out past the lines.
   python3 tools/pen_clip.py   (then paste the output over the "pen clip" rules at the end of assets/site.css)

The frame (--pen1 / --pen2 in site.css) is a 300x200 SVG stretched over the photo plus 9px on every side, so a frame
point (x, y) lands at x/300 of the frame's width. The photo itself is drawn G px bigger than its box on every side (so it
still reaches a line that bulges outward), which puts the point at (x/3)% of the photo's width + (x*(18-2G)/300 - (9-G))px.
Each side is one wobbly line; the crop follows the middle of each line, from corner to corner where the lines cross
(the stroke, 3px wide, covers the last 1.5px)."""
import re, urllib.parse

G = 8
CSS = open(__file__.replace('tools/pen_clip.py', 'assets/site.css')).read()

def sides(name):
    url = re.search(r'--%s: url\("data:image/svg\+xml,([^"]+)"\)' % name, CSS).group(1)
    d = re.search(r"d='([^']+)'", urllib.parse.unquote(url)).group(1)
    out = []
    for part in [p for p in re.split(r'(?=M)', d.strip()) if p]:
        nums = [float(n) for n in re.findall(r'-?[\d.]+', part)]
        cmds = re.findall(r'[MQL]', part)
        pts, i, cur = [], 0, None
        for c in cmds:
            if c == 'M': cur = (nums[i], nums[i + 1]); i += 2; pts.append(cur)
            elif c == 'L': cur = (nums[i], nums[i + 1]); i += 2; pts.append(cur)
            else:
                (cx, cy), (ex, ey) = (nums[i], nums[i + 1]), (nums[i + 2], nums[i + 3]); i += 4
                for k in range(1, 9):
                    t = k / 8
                    pts.append(((1 - t) ** 2 * cur[0] + 2 * t * (1 - t) * cx + t * t * ex, (1 - t) ** 2 * cur[1] + 2 * t * (1 - t) * cy + t * t * ey))
                cur = (ex, ey)
        out.append(pts)
    return out   # top (left to right), right (down), bottom (right to left), left (up)

def cross(a, b):
    """first crossing of polylines a and b: (index in a, index in b, point)"""
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a[i], a[i + 1], b[j], b[j + 1]
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            if not den: continue
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            u = ((x1 - x3) * (y1 - y2) - (y1 - y3) * (x1 - x2)) / den
            if 0 <= t <= 1 and 0 <= u <= 1:
                return i, j, (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    raise SystemExit('frame lines do not cross')

def polygon(name):
    s = sides(name)
    corners = [cross(s[k], s[(k + 1) % 4]) for k in range(4)]   # corner k = end of side k, start of side k+1
    poly = []
    for k in range(4):
        _, j0, p0 = corners[k - 1]          # where side k starts (crossing with the side before)
        i1, _, p1 = corners[k]              # where side k ends
        poly += [p0] + s[k][j0 + 1:i1 + 1]
    def at(v, size):  # frame units -> CSS length on the photo
        return f'calc({v / size * 100:.2f}% + {v * (18 - 2 * G) / size - (9 - G):.2f}px)'
    return 'polygon(' + ', '.join(f'{at(x, 300)} {at(y, 200)}' for x, y in poly) + ')'

print('/* pen clip: made by tools/pen_clip.py from --pen1 / --pen2; the photo stops at the middle of its drawn lines */')
print(f'.pen img {{ width: calc(100% + {2 * G}px); max-width: none; margin: -{G}px; clip-path: {polygon("pen1")}; }}')
print('.charity-col:nth-child(2) .pen img { clip-path: %s; }' % polygon('pen2'))
