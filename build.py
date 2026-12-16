#!/usr/bin/env python3
"""Build every HTML page of eaunsw.com, and sitemap.xml. The *.html files in the repo root are OUTPUT: never edit them by hand.

  python3 build.py           write all pages
  python3 build.py --check   exit 1 (and list files) if any page is out of date with src/

Sources (see CLAUDE.md):
  src/layout.html, src/join.html   head + navbar + footer, and the shared "Come say hi" band
  src/page.py                      render(meta, body): wraps a page body in the layout
  src/pages/*.html                 hand-written pages: metadata comment + <main> content
  src/events.py                    term events table -> events timeline, home carousel, event-*.html
  src/sponsors.py                  sponsor list -> "Supported by" block on the home page
  src/fellowship.py + syllabus.py  fellowship.html and fellowship-session-N.html
  REDIRECTS below                  old URLs that forward to a renamed page
  HOLD below                       pages kept exactly as committed (not rebuilt) until they are released
"""
import glob, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'src'))
import page, events, fellowship, sponsors, hyphen  # noqa: E402

# old page -> (new page, its title)
REDIRECTS = {
    'event-creative-writing-contest.html': ('event-creative-writing-session.html', 'Creative Writing Session'),
}

# Built pages that are NOT rebuilt: the committed file stays as it is (the live version), so the new one can
# go live later. 9 Dec 2026: the user pushed everything except the new fellowship overview page; to release
# it, empty this set and run build.py.
HOLD = set()

# Pages whose body text is justified on phones: long words get invisible soft hyphens (src/hyphen.py)
HYPHENATE = {'index.html', 'what-is-ea.html', 'fellowship.html', 'team.html', 'code-of-conduct.html'}


def redirect(to, title):
    return f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8">
<title>{title} | EA UNSW</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://eaunsw.com/{to[:-5]}">
<meta http-equiv="refresh" content="0; url={to}">
</head><body><p>This page has moved to <a href="{to}">{title}</a>.</p></body></html>
'''


# Pages left out of sitemap.xml: the "page not found" page
UNLISTED = {'404.html'}
LIST_EVENTS = False   # the event-*.html pages: switch on once the program is final and the event cards are links


def sitemap(out):
    names = sorted((n for n in out if n not in REDIRECTS and n not in UNLISTED and (LIST_EVENTS or not n.startswith('event-'))), key=lambda n: (n != 'index.html', n.startswith('event-'), n))
    urls = ''.join(f'  <url><loc>https://eaunsw.com/{"" if n == "index.html" else n[:-5]}</loc></url>\n' for n in names)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def build():
    out = {}
    srcs = {os.path.basename(p): page.read_page(p) for p in sorted(glob.glob(os.path.join(ROOT, 'src/pages/*.html')))}
    (em, eb), (im, ib) = srcs['events.html'], srcs['index.html']
    eb, ib = events.fill(eb, ib)
    srcs['events.html'], srcs['index.html'] = (em, eb), (im, ib)
    for name, (meta, body) in srcs.items():
        out[name] = page.render(meta, sponsors.fill(body))
    for name, (meta, body) in {**events.event_pages(), **fellowship.pages()}.items():
        assert name not in out, name
        out[name] = page.render(meta, body)
    for name in HYPHENATE:
        head, rest = out[name].split('<main', 1)
        main_, foot = rest.split('</main>', 1)
        out[name] = head + '<main' + hyphen.soften(main_) + '</main>' + foot
    for name, (to, title) in REDIRECTS.items():
        out[name] = redirect(to, title)
    out['sitemap.xml'] = sitemap(out)
    return out


def main():
    check = '--check' in sys.argv
    out = build()
    stale = []
    for name, html in sorted(out.items()):
        if name in HOLD:
            continue
        path = os.path.join(ROOT, name)
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old != html:
            stale.append(name)
            if not check:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(html)
    extra = sorted(set(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, '*.html'))) - set(out))
    if extra:
        print('HTML files in the root that no source builds (delete them or add a source):', ' '.join(extra))
    if check:
        if HOLD:
            print('held at the committed version:', ' '.join(sorted(HOLD)))
        print('out of date:', ' '.join(stale) if stale else 'nothing')
        sys.exit(1 if stale or extra else 0)
    print(f'built {len(out)} pages, {len(stale)} changed' + (': ' + ' '.join(stale) if stale else ''))


if __name__ == '__main__':
    main()
