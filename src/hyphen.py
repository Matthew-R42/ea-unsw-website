"""Soft hyphens (&shy;) in body text, so phones can break long words in justified paragraphs.

CSS `hyphens: auto` needs a dictionary that many Chromium browsers don't have, so the break points are put in
here, at build time, and every browser uses the same ones. They are invisible unless a word breaks there.
assets/site.css switches them on for phones only (`hyphens: manual`); everywhere else they do nothing.

Patterns: src/hyph-en-gb.tex (British English, MIT licence, from the TeX hyph-utf8 package), Liang's algorithm.
"""
import os, re

MIN_WORD, LEFT, RIGHT = 7, 3, 3   # shortest word to break; fewest letters before / after the break
INLINE = {'a', 'b', 'i', 'em', 'strong', 'span', 'mark', 'br', 'wbr', 'small'}
VOID = {'br', 'wbr', 'img', 'input', 'source', 'hr', 'meta', 'link'}
SKIP = {'svg', 'script', 'style'}

_tex = re.sub(r'%.*', '', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hyph-en-gb.tex'), encoding='utf-8').read())
_PAT = {}
for _p in re.search(r'\\patterns\{(.*?)\}', _tex, re.S).group(1).split():
    _PAT[re.sub(r'\d', '', _p)] = [int(d or 0) for d in re.split(r'[^\d]', _p)]
_EXC = {w.replace('-', ''): w.split('-') for w in re.search(r'\\hyphenation\{(.*?)\}', _tex, re.S).group(1).split()}


def split(word):
    """'individual' -> ['indi', 'vidual'] (the pieces it may be broken into)."""
    low = word.lower()
    if len(word) < MIN_WORD or word[1:] != low[1:]:   # short words, and acronyms / names like EAGx
        return [word]
    if low in _EXC:
        cuts, n = set(), 0
        for part in _EXC[low]:
            n += len(part)
            cuts.add(n)
    else:
        w = '.' + low + '.'
        v = [0] * (len(w) + 1)
        for i in range(len(w)):
            for j in range(i + 1, len(w) + 1):
                for k, d in enumerate(_PAT.get(w[i:j], ())):
                    v[i + k] = max(v[i + k], d)
        cuts = {i - 1 for i, d in enumerate(v) if d % 2}
    cuts = [0] + sorted(c for c in cuts if LEFT <= c <= len(word) - RIGHT) + [len(word)]
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]


def _text(s):
    # leave alone: &entities;, words that already have a hyphen, and web / email addresses
    return re.sub(r'&#?\w+;|[^\s<>&]*(?:[@/]|\w[-.]\w)[^\s<>&]*|[A-Za-z]+',
                  lambda m: '&shy;'.join(split(m.group())) if m.group().isalpha() else m.group(), s)


def soften(html):
    """Add &shy; to the text directly inside <p> and <li> (not headings, buttons, drawings, mail or phone links,
    nor the home page's class="kind" word, which site.js animates letter by letter)."""
    out, stack = [], []
    for tok in re.split(r'(<!--.*?-->|<[^>]+>)', html, flags=re.S):
        tag = re.match(r'<(/?)([a-zA-Z][\w-]*)', tok)
        if tag:
            close, name = tag.group(1), tag.group(2).lower()
            if close:
                while stack and stack.pop()[0] != name:
                    pass
            elif name not in VOID and not tok.endswith('/>'):
                stack.append((name, name in SKIP or bool(re.search(r'href="(?:mailto|tel):|class="kind"', tok))))
        elif not tok.startswith('<') and tok.strip() and not any(skip for _, skip in stack):
            block = next((t for t, _ in reversed(stack) if t not in INLINE), None)
            if block in ('p', 'li'):
                tok = _text(tok)
        out.append(tok)
    return ''.join(out)
