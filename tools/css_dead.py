#!/usr/bin/env python3
"""Find (and with --fix, delete) CSS rules in assets/site.css whose selectors can never match.

A selector is dead if it names a class, id or data-attribute that appears in no page (*.html in the
repo root) and in no string in assets/site.js (which adds classes at runtime). A rule is deleted only
if every selector in its list is dead. @keyframes are deleted when no rule or script uses their name.
Run python3 build.py first so the pages are current. Check the result with tools/tests/styles.html.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = os.path.join(ROOT, 'assets/site.css')


def vocab():
    html = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(ROOT, '*.html')))
    js = open(os.path.join(ROOT, 'assets/site.js'), encoding='utf-8').read()
    words = set(re.findall(r'[\w-]+', ' '.join(re.findall(r'class="([^"]*)"', html))))
    words |= set(re.findall(r'\bid="([^"]+)"', html))
    words |= set(re.findall(r'\s(data-[\w-]+|aria-[\w-]+|[\w-]+)=', html))
    # anything that looks like a word inside a JS string literal (classList.add('x'), className = 'a b', ...)
    for lit in re.findall(r"'([^'\n]*)'|\"([^\"\n]*)\"", js):
        words |= set(re.findall(r'[\w-]+', lit[0] or lit[1]))
    words |= set(re.findall(r'[\w-]+', js))  # be generous: any identifier in the script
    return words, html + js


def parse(s, i=0, depth=0):
    """Yield (start, end, prelude, kind) for top-level items between i and the closing brace."""
    out = []
    while i < len(s):
        m = re.compile(r'\s*(/\*.*?\*/)?').match(s, i)
        if m.group(1):
            i = m.end(); continue
        i = m.end()
        if i >= len(s) or s[i] == '}':
            return out, i
        j = i
        while s[j] not in '{;':
            if s.startswith('/*', j):
                j = s.index('*/', j) + 2
            else:
                j += 1
        prelude = s[i:j].strip()
        if s[j] == ';':
            out.append((i, j + 1, prelude, 'stmt', None)); i = j + 1; continue
        if prelude.startswith('@media') or prelude.startswith('@supports') or prelude.startswith('@layer') or prelude.startswith('@container'):
            inner, k = parse(s, j + 1, depth + 1)
            out.append((i, k + 1, prelude, 'group', inner)); i = k + 1; continue
        d, k = 1, j + 1
        while d:
            if s.startswith('/*', k):
                k = s.index('*/', k) + 2; continue
            d += {'{': 1, '}': -1}.get(s[k], 0); k += 1
        out.append((i, k, prelude, 'rule', None)); i = k
    return out, i


def dead_selector(sel, words):
    sel = re.sub(r':(?:not|is|where|has)\((.*?)\)', ' ', sel)  # inside :not() etc. a missing class doesn't kill the selector
    for tok in re.findall(r'[.#]([\w-]+)|\[([\w-]+)', sel):
        name = tok[0] or tok[1]
        if name and name not in words:
            return True
    return False


def main():
    s = open(CSS, encoding='utf-8').read()
    words, alltext = vocab()
    items, _ = parse(s)
    kill = []

    def walk(items):
        for a, b, pre, kind, inner in items:
            if kind == 'rule' and not pre.startswith('@'):
                sels = [x.strip() for x in pre.split(',')]
                if all(dead_selector(x, words) for x in sels):
                    kill.append((a, b, pre))
            elif kind == 'group':
                walk(inner)
    walk(items)
    # empty groups after deletion, and unused keyframes
    gone = set((a, b) for a, b, _ in kill)
    for a, b, pre, kind, inner in items:
        if kind == 'group' and inner and all((x[0], x[1]) in gone for x in inner if x[3] == 'rule') and all(x[3] == 'rule' for x in inner):
            kill = [k for k in kill if not (a <= k[0] < b)] + [(a, b, pre)]
    rest = s
    for a, b, pre in sorted(kill, reverse=True):
        rest = rest[:a] + rest[b:]
    for a, b, pre, kind, inner in items:
        if pre.startswith('@keyframes'):
            name = pre.split()[1]
            if not re.search(r'(animation(-name)?\s*:[^;}]*\b%s\b)' % re.escape(name), rest) and name not in open(os.path.join(ROOT, 'assets/site.js')).read():
                kill.append((a, b, pre))
    print(f'{len(kill)} dead rules, {sum(b - a for a, b, _ in kill)} of {len(s)} bytes')
    if '--list' in sys.argv:
        for a, b, pre in sorted(kill):
            print('  ', pre[:110])
    if '--fix' in sys.argv:
        for a, b, pre in sorted(kill, reverse=True):
            s = s[:a] + s[b:]
        s = re.sub(r'\n{3,}', '\n\n', s)
        open(CSS, 'w', encoding='utf-8').write(s)
        print('written')


if __name__ == '__main__':
    main()
