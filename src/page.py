"""Shared page layout: head, header, "Come say hi" band and footer.

render(meta, body) -> full HTML page. Every page on the site goes through it, so the
head, navbar and footer are written once (src/layout.html, src/join.html).

meta keys (all strings; values are inserted as-is, so write them already HTML-escaped):
  title        <title> text, e.g. "About us | EA UNSW"
  description  meta / og / twitter description
  url          path after https://eaunsw.com/ ("" for home, "team" for team.html)
  og_title     optional, defaults to title (home uses its own)
  fonts        key of FONTS below (the pages load different Google Fonts sets)
  nav          which navbar item is current: what-is-ea.html, events.html, fellowship.html, team.html or "" for none
  body_class   optional class on <body>
  join_btn     optional extra class on the navbar "Join us!" button (home: " join-late")
  join         "no" to leave out the shared "Come say hi" band (home has its own in its body)
  legal        "short" for the footer line without the Code of Conduct link (unused since 14 Dec 2026)
  still_footer "yes": the "Come say hi" band and footer don't rise up as they scroll in (Code of Conduct page, user 14 Dec 2026)
  not_found    "yes" (404.html only): hidden from search engines, and every link starts with / because it is shown at any address
  pre_main     optional text between </header> and <main> (image-credit comments); default is a blank line
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = open(os.path.join(HERE, 'layout.html'), encoding='utf-8').read()
JOIN = open(os.path.join(HERE, 'join.html'), encoding='utf-8').read()

NAV = [('what-is-ea.html', 'What is EA?'), ('events.html', 'Events'), ('fellowship.html', 'Intro Program'), ('team.html', 'About us')]

FONTS = {
    'base': 'family=Merriweather:opsz,wght@18..144,400..900&amp;family=Figtree:wght@400;500;600;700;800&amp;family=Montserrat:wght@600&amp;family=Roboto:wght@400&amp;family=Shantell+Sans:wght@500..700&amp;family=Source+Serif+4:ital,opsz,wght@1,8..60,500&amp;display=swap',
    'italic': 'family=Merriweather:ital,opsz,wght@0,18..144,400..900;1,18..144,400..900&amp;family=Figtree:wght@400;500;600;700;800&amp;family=Shantell+Sans:wght@500..700&amp;family=Source+Serif+4:ital,opsz,wght@0,8..60,500;1,8..60,500&amp;display=swap',
    'home': 'family=Bricolage+Grotesque:opsz,wght@12..96,500..800&amp;family=Merriweather:opsz,wght@18..144,400..900&amp;family=Figtree:wght@400;500;600;700;800&amp;family=Montserrat:wght@600&amp;family=Roboto:wght@400&amp;family=Shantell+Sans:wght@500..700&amp;family=Source+Serif+4:ital,opsz,wght@0,8..60,500;1,8..60,500&amp;display=swap',
    'team': 'family=Merriweather:opsz,wght@18..144,400..900&amp;family=Inter:wght@400;600&amp;family=Figtree:wght@400;500;600;700;800&amp;family=Newsreader:ital,opsz,wght@1,6..72,400&amp;family=Shantell+Sans:wght@500..700&amp;family=Source+Serif+4:ital,opsz,wght@1,8..60,500&amp;display=swap',
    'forms': 'family=Merriweather:opsz,wght@18..144,400..900&amp;family=Figtree:wght@400;500;600;700;800&amp;family=Shantell+Sans:wght@500..700&amp;family=Source+Serif+4:ital,opsz,wght@1,8..60,500&amp;display=swap',
}

LEGAL = {
    'full': '<div class="foot-legal"><p>&copy; 2026 Effective Altruism UNSW. All rights reserved.<span class="foot-coc"> See our <a href="code-of-conduct.html">Code of Conduct</a>.</span></p><p>Proudly part of the global <a href="https://www.effectivealtruism.org/">Effective Altruism</a> movement.</p></div>',
    'short': '<div class="foot-legal"><p>&copy; 2026 Effective Altruism UNSW. All rights reserved.</p><p>Proudly part of the global <a href="https://www.effectivealtruism.org/">Effective Altruism</a> movement.</p></div>',
}


# Home page only: who we are, for search engines (schema.org). Invisible to visitors.
# The first line proves to Google Search Console that the club owns the site: keep it, or the access is lost.
SCHEMA = '<meta name="google-site-verification" content="Uhn2obQYwwN0Kk0DOmdrUAMDJzi4tylVCmcdA1XcwIs">\n<script type="application/ld+json">' + json.dumps({
    '@context': 'https://schema.org',
    '@graph': [
        {'@type': 'WebSite', '@id': 'https://eaunsw.com/#website', 'url': 'https://eaunsw.com/', 'name': 'Effective Altruism UNSW',
         'alternateName': ['EA UNSW', 'eaunsw.com'], 'inLanguage': 'en-AU', 'publisher': {'@id': 'https://eaunsw.com/#club'}},
        {'@type': 'Organization', '@id': 'https://eaunsw.com/#club', 'url': 'https://eaunsw.com/', 'name': 'Effective Altruism UNSW',
         'alternateName': 'EA UNSW', 'description': 'A UNSW community dedicated to helping others as effectively as possible.',
         'logo': 'https://eaunsw.com/assets/favicon.svg', 'email': 'info@eaunsw.com',
         'sameAs': ['https://www.instagram.com/effectivealtruism_unsw', 'https://www.facebook.com/eaunsw',
                    'https://linktr.ee/effectivealtruism_unsw', 'https://discord.gg/EmkWTpc3vR']},
    ],
}, ensure_ascii=False) + '</script>\n'


def nav(current):
    return ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>' for h, t in NAV)


def render(meta, body):
    m = dict(meta)
    vals = {
        'title': m['title'],
        'description': m['description'],
        'og_title': m.get('og_title', m['title']),
        'url': m['url'],
        'schema': SCHEMA if m['url'] == '' else '',
        'fonts': FONTS[m.get('fonts', 'base')],
        'body_attr': f' class="{m["body_class"]}"' if m.get('body_class') else '',
        'nav': nav(m.get('nav', '')),
        'join_btn_class': m.get('join_btn', ''),
        'pre_main': m.get('pre_main', '\n\n'),
        'body': body,
        'join': '' if m.get('join') == 'no' else (JOIN.replace(' data-reveal', '') if m.get('still_footer') == 'yes' else JOIN),
        'legal': LEGAL[m.get('legal', 'full')],
    }
    out = re.sub(r'\{\{(\w+)\}\}', lambda x: vals[x.group(1)], LAYOUT)
    if m.get('still_footer') == 'yes':
        out = out.replace('<div class="wrap foot-row" data-reveal>', '<div class="wrap foot-row">')
    if m.get('not_found') == 'yes':
        out = re.sub(r'<link rel="canonical"[^>]*>\n<', '<meta name="robots" content="noindex">\n<', out)
        out = re.sub(r'<meta property="og:url"[^>]*>\n', '', out)
        out = re.sub(r' (href|src)="(?!https?:|mailto:|tel:|data:|[#/])([^"]*)"', lambda x: f' {x[1]}="/{"" if x[2] == "index.html" else x[2]}"', out)
    return out


# Hand-written pages: src/pages/NAME.html = a metadata comment, then the <main> content.
def read_page(path):
    s = open(path, encoding='utf-8').read()
    m = re.match(r'<!--meta\n(.*?)\n-->\n', s, re.S)
    meta = {}
    for line in m.group(1).split('\n'):
        k, v = line.split(': ', 1) if ': ' in line else (line.rstrip(':'), '')
        meta[k] = v.encode().decode('unicode_escape').encode('latin-1').decode('utf-8') if k == 'pre_main' else v
    return meta, s[m.end():]


def write_page_source(path, meta, body):
    lines = []
    for k, v in meta.items():
        if k == 'pre_main':
            v = v.encode('unicode_escape').decode('ascii')
        lines.append(f'{k}: {v}')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('<!--meta\n' + '\n'.join(lines) + '\n-->\n' + body)
