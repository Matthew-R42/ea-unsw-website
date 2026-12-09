#!/usr/bin/env python3
"""Compare two tools/tests/styles.html snapshots: python3 tools/tests/compare_styles.py before after
(property-level detail only when both were taken with ?full)"""
import json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
a, b = (json.load(open(os.path.join(D, n + '.json'))) for n in sys.argv[1:3])
bad = 0
for view in sorted(set(a) | set(b)):
    x, y = a.get(view, {}), b.get(view, {})
    diff = [k for k in set(x) | set(y) if x.get(k) != y.get(k)]
    if diff:
        bad += 1
        print(f'{view}: {len(diff)} elements differ')
        for k in sorted(diff)[:5]:
            px = dict(kv.split(':', 1) for kv in (x.get(k) or '').replace('|B|', ';').replace('|A|', ';').split(';') if ':' in kv)
            py = dict(kv.split(':', 1) for kv in (y.get(k) or '').replace('|B|', ';').replace('|A|', ';').split(';') if ':' in kv)
            props = [p for p in set(px) | set(py) if px.get(p) != py.get(p)]
            print('   ', k[-90:], {p: (px.get(p), py.get(p)) for p in props[:4]})
print(f'{len(set(a) | set(b))} views compared, {bad} differ')
sys.exit(1 if bad else 0)
