"""Sponsors: the "Supported by" block near the bottom of the home page.

To add, remove or reorder one, edit SPONSORS and run build.py. `main` ones get the two big logos on top, the rest the small
row underneath. Logos are the groups' own files in assets/sponsors/, straight on the background (no boxes). `wordmark` = the
file already contains the name; otherwise the name is set in text beside the mark. Dark mode: `dark` = the group's own light
version; EAA and CEA have none, so site.css turns their black text white.
"""

SPONSORS = [
    dict(id='eaa', name='Effective Altruism Australia', url='https://effectivealtruism.org.au/', logo=('eaa.png', 800, 193), wordmark=True, main=True, dark='eaa-dark.png'),
    dict(id='cea', name='Centre for Effective Altruism', url='https://www.centreforeffectivealtruism.org/', logo=('cea.png', 1200, 263), wordmark=True, main=True),
    dict(id='pathfinder', name='Pathfinder', url='https://pathfinder.kairos-project.org/', logo=('pathfinder.svg', 23, 25), wordmark=False, main=False),
    dict(id='gigascale', name='Gigascale Laboratories', url='https://www.gigascale-labs.org/', logo=('gigascale.png', 320, 320), wordmark=False, main=False),
    dict(id='sydney-ai-safety-space', name='Sydney AI Safety Space', url='https://sydneyaisafetyspace.org/', logo=('sydney-ai-safety-space.png', 94, 111), wordmark=False, main=False),
    dict(id='aisanz', name='AI Safety Australia &amp; New Zealand', url='https://www.aisafetyanz.com.au/', logo=('aisanz.svg', 778, 200), wordmark=True, main=False, dark='aisanz-dark.svg'),
]


def _tile(s, i):
    f, w, h = s['logo']
    alt = s['name'] if s['wordmark'] else ''
    name = '' if s['wordmark'] else f'<span>{s["name"]}</span>'
    img = f'<img src="assets/sponsors/{f}" width="{w}" height="{h}" alt="{alt}" decoding="sync">'
    if s.get('dark'):
        img = img.replace('<img', '<img class="on-light"') + img.replace('<img', '<img class="on-dark-bg"').replace(f, s['dark'])
    return (f'<li data-reveal style="--i:{i}"><a class="sp-logo sp-{s["id"]}" href="{s["url"]}" rel="sponsored">'
            f'{img}{name}</a></li>')


def strip():
    def row(cls, main):
        return f'<ul class="{cls}">' + ''.join(_tile(s, i) for i, s in enumerate(x for x in SPONSORS if x['main'] == main)) + '</ul>'
    return row('sp-big', True) + '\n    ' + row('sp-small', False)


def fill(body):
    return body.replace('<!--build:sponsors-->', strip())
