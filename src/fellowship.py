"""Intro Fellowship pages: fellowship.html and fellowship-session-1..7.html, built from src/syllabus.py.

Edit the data in syllabus.py, not the HTML, then run: python3 build.py
"""
import html
from syllabus import SESSIONS, DATES, TIME

E = lambda s: html.escape(s, quote=True)


EDGE = '<svg class="edge" viewBox="0 0 1440 48" preserveAspectRatio="none" aria-hidden="true"><path d="M0 48 V22 C240 2 480 40 720 24 C960 8 1200 40 1440 16 V48 Z"/></svg>'

POP = '''<div class="sub-later" id="fellow-later" popover>
        <p>We&rsquo;ll add a sign-up form later. For now, just DM one of us on <a href="https://discord.gg/EmkWTpc3vR">Discord</a>.</p>
        <button type="button" class="btn" popovertarget="fellow-later" popovertargetaction="hide">Close</button>
      </div>'''

ICON = {
    'read': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.5c3-1.3 6-1.3 9 .5 3-1.8 6-1.8 9-.5v13c-3-1.3-6-1.3-9 .5-3-1.8-6-1.8-9-.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 6v13" stroke="currentColor" stroke-width="2"/></svg>',
    'watch': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 8l6 4-6 4z" fill="currentColor"/></svg>',
    'try': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19l9-9m2-6l1 3 3 1-3 1-1 3-1-3-3-1 3-1z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'link': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}
# book cover colours (deep teal, burnt orange, sea green, navy); yellow text reads on all four
COVERS = ['#0f4c56', '#c8683f', '#4f9a8a', '#2c3e57']

def label(i):
    k = i['kind']
    if k == 'Video':
        ic, txt = 'watch', f"{i['mins']} min watch"
    elif k == 'Reading':
        ic, txt = 'read', (i['mins_text'] if i.get('mins_text') else f"{i['mins']} min read")
    elif k == 'Tool':
        ic, txt = 'try', f"{i['mins']} min to try"
    else:
        ic, txt = 'link', k
    info = ''
    tips = [x for x in (('How much: ' + i['extra']) if i.get('extra') else '', ('Content note: ' + i['cw']) if i.get('cw') else '') if x]
    if tips:
        info = (f' <button type="button" class="fs-info" data-tip="{E(" ".join(tips))}" data-tip-title="Good to know" '
                f'aria-label="Good to know: {E(" ".join(tips))}">i</button>')
    return f'<p class="fs-lbl">{ICON[ic]}<span>{E(txt)}</span>{info}</p>'

def media(i, cls):
    if i['kind'] == 'Video':
        return (f'<button class="yt {cls}" type="button" data-yt="{i["yt"]}" aria-label="Play video: {E(i["title"])}">'
                f'<img src="assets/fellowship/{i["img"]}.webp" alt="" loading="lazy" decoding="async" width="960" height="540"><span class="play"></span></button>')
    return (f'<a class="{cls}" href="{E(i["url"])}" tabindex="-1" aria-hidden="true">'
            f'<img src="assets/fellowship/{i["img"]}.webp" alt="" loading="lazy" decoding="async" width="960" height="540"></a>')

def book(i, n):
    return f"""      <div class="fs-bkw">
        <article class="fs-bk" style="--c:{COVERS[n % len(COVERS)]}">
          <span class="fs-spine" aria-hidden="true"><i></i><i></i><i></i></span>
          <div class="fs-cover">
            {media(i, 'fs-bk-img')}
            <div class="fs-plate">
              <h3><a href="{E(i['url'])}">{E(i['title'])}</a></h3>
              <p class="fs-bk-by">{E(i['by'])}</p>
              {label(i)}
            </div>
          </div>
        </article>
        <div class="fs-plank fs-plank-m" aria-hidden="true"></div>
      </div>"""

def shelf(items):
    rows = []
    for k in range(0, len(items), 2):
        rows.append('    <div class="fs-row" data-reveal>\n' + '\n'.join(book(i, k + j) for j, i in enumerate(items[k:k + 2]))
                    + '\n    </div>\n    <div class="fs-plank fs-plank-d" aria-hidden="true"></div>')
    return '\n'.join(rows)

def mini(i):
    return f"""      <article class="fs-mini">
        {media(i, 'fs-mini-img')}
        <div class="fs-mini-body">
          <h3><a href="{E(i['url'])}">{E(i['title'])}</a></h3>
          <p class="fs-bk-by">{E(i['by'])}</p>
          {label(i)}
        </div>
      </article>"""

def counts(s):
    v = sum(1 for i in s['must'] if i['kind'] == 'Video')
    r = len(s['must']) - v
    parts = []
    if r: parts.append(f'{r} reading' + ('s' if r > 1 else ''))
    if v: parts.append(f'{v} video' + ('s' if v > 1 else ''))
    return ' and '.join(parts)

# Tuesdays 6 to 7:30pm, chosen 9 Dec 2026. T1 2027 Week 1 starts Mon 15 Feb (UNSW/AGSM key dates).
N = len(SESSIONS)
NWORD = {6: 'six', 7: 'seven', 8: 'eight'}[N]
PARTS = {1: ('Part 1', 'The core ideas', 'Weeks 1 to 5'), 2: ('Part 2', 'Your own view', 'Weeks 7 and 8')}
WEEKS = 'Weeks 1 to 5, 7 and 8'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def week_label(s):
    return f"Week {s['week']}"

# ---------------------------------------------------------------- session pages
def session_page(s):
    i0 = SESSIONS.index(s)
    prev = SESSIONS[i0 - 1] if i0 > 0 else None
    nxt = SESSIONS[i0 + 1] if i0 < len(SESSIONS) - 1 else None
    desc = f"Intro Fellowship session {s['n']} of {N}: {s['title']}. Readings, videos and a short activity. EA UNSW, Term 1 2027."
    credits = '\n'.join(f"  assets/fellowship/{i['img']}.webp: " + ('YouTube thumbnail, ' + i['url'] if i['kind'] == 'Video' else 'image from or related to ' + i['url'] + ' (' + i['by'] + ')') for i in s['must'] + s['more'])
    meta = dict(title=E(s['title'] + ' | EA UNSW'), description=E(desc), url=s['slug'][:-5], fonts='italic', nav='fellowship.html',
                pre_main='\n\n\n<!-- Image credits (borrowed to illustrate each linked item; check with the owners before relying on them long-term):\n' + credits.replace('--', '-') + '\n-->\n')
    out = []
    # hero
    out.append(f'''<section class="page-hero band-night grid-paper on-dark fs-hero">
  <canvas class="dots" aria-hidden="true"></canvas>
  <div class="wrap">
    <div>
      <a class="evp-back rise" href="fellowship.html#syllabus"><span aria-hidden="true">&larr;</span> All {NWORD} sessions</a>
      <p class="fs-kicker rise">{PARTS[s['part']][0]} &middot; {week_label(s)} &middot; Session {s['n']} of {N}</p>
      <h1 class="rise" style="--i:1">{E(s['title'])}</h1>
      <p class="lede rise" style="--i:2">{E(s['q'])}</p>
      <ul class="fs-facts rise" style="--i:3">
        <li><span aria-hidden="true">&#128197;</span> {DATES[s['n']]}, {TIME}</li>
        <li><span aria-hidden="true">&#9201;&#65039;</span> About {s['must_min']} minutes of prep, plus a {s['try_'][2]}-minute activity</li>
        <li><span aria-hidden="true">&#128218;</span> {counts(s)}</li>
      </ul>
      <div class="actions rise" style="--i:4">
        <button type="button" class="btn btn-sun" popovertarget="fellow-later">Sign up for the fellowship</button>
      </div>
      {POP}
    </div>
    <div class="page-hero-art hero-poster"><img src="assets/events/a4/{s['poster']}.webp" width="840" height="1188" style="width:100%;height:auto" decoding="async" alt="Poster: {E(s['title'])}, book {s['n']} of {N} of the EA UNSW Intro Fellowship."></div>
  </div>
  {EDGE}
</section>''')
    # big idea + words
    words = '\n'.join(f'        <li><button type="button" class="fs-word" data-tip="{E(d)}" data-tip-title="{E(w)}">{E(w)}</button></li>' for w, d in s['words'])
    out.append(f'''<section class="band ea-band fs-idea" aria-labelledby="idea-h">
  <div class="wrap fs-idea-grid">
    <figure class="fs-quote" data-reveal>
      <blockquote><p>&ldquo;{E(s['quote'])}&rdquo;</p></blockquote>
      <figcaption>{E(s['quote_by'])}</figcaption>
    </figure>
    <div data-reveal style="--i:1">
      <h2 id="idea-h">This week</h2>
      <p class="fs-idea-text">{E(s['idea'])}</p>
      <p class="fs-hand">Words you&rsquo;ll learn <span class="fs-hint">(tap one)</span></p>
      <ul class="fs-words" aria-label="Words you'll learn">
{words}
      </ul>
    </div>
  </div>
</section>''')
    # compulsory: the required activity, the books, then the checklist
    checks = '\n'.join(f'        <li><label><input type="checkbox"><span class="fs-box" aria-hidden="true">{CHECK}</span><span>{E(c)}</span></label></li>' for c in s['check'])
    out.append(f'''<section class="band fs-must" aria-labelledby="must-h">
  <div class="wrap">
    <div class="upcoming-head fs-head" data-reveal>
      <h2 id="must-h">Before the session</h2>
      <p class="fs-sub">About <b class="hl">{s['must_min']} minutes</b> of reading and watching, in any order, plus one short activity.</p>
    </div>
    <aside class="fs-try fs-todo" data-reveal aria-labelledby="try-h">
      <p class="fs-todo-tag"><span>Do this before you come</span><span>{s['try_'][2]} min</span></p>
      <h3 id="try-h">{E(s['try_'][0])}</h3>
      <p>{E(s['try_'][1])}</p>
    </aside>
  </div>
  <div class="wrap fs-shelf">
{shelf(s['must'])}
  </div>
  <div class="wrap">
    <div class="fs-check" data-reveal>
      <h3 class="fs-hand" id="check-h">Before the session, you should be able to&hellip;</h3>
      <ul aria-labelledby="check-h">
{checks}
      </ul>
    </div>
  </div>
</section>''')
    # optional
    if s['more']:
        out.append(f'''<section class="band band-soft grid-paper fs-more" aria-labelledby="more-h">
  <div class="wrap">
    <div class="upcoming-head fs-head" data-reveal>
      <h2 id="more-h">Want more?</h2>
      <p class="fs-sub">Totally optional. Pick whatever grabs you.</p>
    </div>
    <div class="fs-minis" data-reveal>
{chr(10).join(mini(i) for i in s['more'])}
    </div>
  </div>
</section>''')
    # prev / next
    def pn(t, cls, arrow_l, arrow_r, label):
        if not t:
            return f'<span class="fs-pn {cls} fs-pn-empty"></span>'
        return (f'<a class="fs-pn {cls}" href="{t["slug"]}"><span class="fs-pn-label">{arrow_l}{label}{arrow_r}</span>'
                f'<b>{E(t["title"])}</b><span class="fs-pn-week">{PARTS[t["part"]][0]} &middot; {week_label(t)}</span></a>')
    out.append(f'''<nav class="band fs-pager" aria-label="Other sessions">
  <div class="wrap fs-pn-row">
    {pn(prev, 'prev', '<span aria-hidden="true">&larr;</span> ', '', 'Previous session')}
    {pn(nxt, 'next', '', ' <span aria-hidden="true">&rarr;</span>', 'Next session') if nxt else '<a class="fs-pn next" href="fellowship.html#syllabus"><span class="fs-pn-label">That&rsquo;s the last one <span aria-hidden="true">&rarr;</span></span><b>Back to the fellowship</b><span class="fs-pn-week">All {NWORD} sessions</span></a>'}
  </div>
</nav>''')
    return meta, '\n'.join(out) + '\n'

# ---------------------------------------------------------------- main fellowship page
EAA_LIST = 'https://docs.google.com/document/d/1KI7drmbPWVXXSkQDJnMKUAJCbEYz7Ny1zdxfg0nOs5E/edit'

HOW = [
    ('1f465', 'Small groups', 'You’ll meet the same small group each week, with a student facilitator.'),
    ('1f4d6', 'Under an hour of prep', 'Each week has up to four readings and videos (an hour at most), plus one short activity to bring. Extras are optional.'),
    ('1f4ac', 'One discussion a week', 'It’s a conversation, not a lecture. Nobody expects you to know the answers.'),
    ('1f4c5', 'Tuesdays, 6 to 7:30pm', 'Part 1 runs in Weeks 1 to 5 of Term 1. After the Week 6 break, Part 2 is Weeks 7 and 8.'),
    ('1f381', 'A certificate and a free book', 'Come to 6 of the 7 sessions and they’re yours.'),
]
APPROACH = [
    ('1f914', 'Take the ideas seriously', 'Ask yourself: how would I tell if this is true? And if it is, what would I do differently?'),
    ('1f5e3', 'Treat disagreement as useful', 'When thoughtful people reach different conclusions, that’s worth digging into, not smoothing over.'),
    ('1f504', 'Strong opinions, weakly held', 'Have a go and say what you think. Changing your mind means the discussion is working.'),
    ('2764', 'Remember what’s at stake', 'These topics are about real lives, and everyone comes from somewhere different. Be generous with each other.'),
    ('1f52d', 'Keep exploring', 'Seven sessions only scratch the surface. If something grabs you, follow the links and keep going.'),
]
FAQ = [
    ('Do I need any background?', 'No. If you’re curious and like talking ideas through, you’re qualified. Every degree is welcome.'),
    ('How much work is it?', 'Under an hour of readings and videos before each session, one short activity to bring, and one discussion a week. No essays, no marks.'),
    ('What if I miss a week?', 'You can miss one session and still get your certificate and book.'),
    ('Can I just do Part 1?', 'Please sign up for both. Part 2 is where you push back on the ideas and work out what you think, and it’s only two sessions.'),
    ('Can I come to events without doing the fellowship?', 'Yes. Events are separate, and you’re welcome at all of them.'),
]

def fellowship_page():
    desc = 'EA UNSW’s Intro Fellowship, Term 1 2027: seven small-group sessions in two parts on how to do the most good, with under an hour of readings and videos each week.'
    meta = dict(title='Intro Fellowship | EA UNSW', description=E(desc), url='fellowship', fonts='italic', nav='fellowship.html',
                pre_main='\n\n\n<!-- Icons in assets/fellowship/i-*.svg: Twemoji by Twitter, Inc and other contributors, CC BY 4.0 (https://github.com/jdecked/twemoji). Session images: EA UNSW posters. -->\n')
    out = []
    out.append(f'''<section class="page-hero band-night grid-paper on-dark fs-hero">
  <canvas class="dots" aria-hidden="true"></canvas>
  <div class="wrap">
    <div>
      <h1 class="rise">The Intro <span class="em">Fellowship</span>.</h1>
      <p class="lede rise" style="--i:1">Seven sessions in two parts. Big questions about how to do the most good. A free book at the end.</p>
      <ul class="fs-facts rise" style="--i:2">
        <li><span aria-hidden="true">&#128197;</span> Tuesdays, 6 to 7:30pm</li>
        <li><span aria-hidden="true">&#128467;&#65039;</span> Term 1 2027, {WEEKS}</li>
        <li><span aria-hidden="true">&#128101;</span> Small groups</li>
        <li><span aria-hidden="true">&#127881;</span> Free</li>
      </ul>
      <div class="actions rise" style="--i:3">
        <button type="button" class="btn btn-sun" popovertarget="fellow-later">Sign up</button>
        <a class="btn btn-ghost" href="#syllabus">See the syllabus <span class="arrow" aria-hidden="true">&darr;</span></a>
      </div>
      {POP}
    </div>
    <div class="page-hero-art hero-poster"><img src="assets/events/a4/e8-intro-fellowship.webp" width="840" height="1188" style="width:100%;height:auto" decoding="async" alt="Poster: The Intro Fellowship. Seven sessions on doing the most good. Free book if you finish. Term 1 2027, {WEEKS}."></div>
  </div>
  {EDGE}
</section>''')
    how = '\n'.join(f'''        <li><img src="assets/fellowship/i-{c}.svg" width="44" height="44" alt=""><div><h3>{E(t)}</h3><p>{E(d)}</p></div></li>''' for c, t, d in HOW)
    out.append(f'''<section class="band ea-band fs-about" id="about" aria-labelledby="about-h">
  <div class="wrap upcoming-head" data-reveal>
    <h2 id="about-h">What is the Intro Fellowship?</h2>
  </div>
  <div class="wrap fs-about-grid">
    <div class="fs-about-text" data-reveal>
      <p><b>Effective altruism</b> is the project of using evidence and reason to work out how to help others as much as possible, and then actually doing it.</p>
      <p>In Part 1 we&rsquo;ll dig into the core ideas: how to think clearly about doing good, why some ways of helping do far more than others, who we should care about, the risks from advanced AI, and what could derail humanity&rsquo;s future. In Part 2, after a week off, we&rsquo;ll push back on all of it and work out what it means for your own life.</p>
      <p>People in EA disagree a lot about which problems matter most. That&rsquo;s a feature, not a bug. We hope you&rsquo;ll take the ideas seriously and make up your own mind.</p>
    </div>
    <div class="fs-how" data-reveal style="--i:1">
      <p class="fs-hand">How it works</p>
      <ul>
{how}
      </ul>
    </div>
  </div>
</section>''')
    appr = '\n'.join(f'''    <li>
      <img src="assets/fellowship/i-{c}.svg" width="72" height="72" alt="">
      <div>
        <h3>{E(t)}</h3>
        <p>{E(d)}</p>
      </div>
    </li>''' for c, t, d in APPROACH)
    out.append(f'''<section class="band band-wash grid-paper fs-approach" id="approach" aria-labelledby="ap-h">
  <div class="wrap upcoming-head" data-reveal>
    <h2 id="ap-h">How we hope you&rsquo;ll approach it</h2>
  </div>
  <div class="wrap" data-reveal>
    <ul class="pr-grid">
{appr}
    </ul>
  </div>
</section>''')
    def card(s):
        return f'''      <a class="fs-sess" href="{s['slug']}" data-reveal style="--i:{(s['n'] - 1) % 3}">
        <span class="fs-sess-img"><img src="assets/events/{s['poster']}.webp" width="800" height="400" loading="lazy" decoding="async" alt=""></span>
        <span class="fs-sess-body">
          <span class="fs-hand">{week_label(s)} &middot; {DATES[s['n']]}</span>
          <b class="fs-sess-title">{E(s['title'])}</b>
          <span class="fs-sess-q">{E(s['q'])}</span>
          <span class="fs-sess-meta">{s['must_min']} min of prep &middot; {counts(s)}</span>
        </span>
      </a>'''
    parts = []
    for p, (pn_, pt, pw) in PARTS.items():
        cards = '\n'.join(card(s) for s in SESSIONS if s['part'] == p)
        parts.append(f'''    <div class="fs-part" data-reveal>
      <h3><span class="fs-part-n">{pn_}</span> {E(pt)}</h3>
      <p class="fs-part-w">{pw}</p>
    </div>
    <div class="fs-sess-grid">
{cards}
    </div>''')
    out.append(f'''<section class="band fs-syl" id="syllabus" aria-labelledby="syl-h">
  <div class="wrap upcoming-head" data-reveal>
    <h2 id="syl-h">The {NWORD} sessions</h2>
    <p class="fs-sub">Each one has its own page with the readings, videos and one short activity to do before you come. Week 6 is a break.</p>
  </div>
  <div class="wrap">
{chr(10).join(parts)}
  </div>
</section>''')
    faq = '\n'.join(f'      <details class="fs-faq" data-reveal><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
    # keep going: EA Australia's full public reading list (link verified public 9 Dec 2026)
    spines = ''.join(f'<span style="--c:{c};--h:{h}px"><i></i><i></i></span>' for c, h in
                     [('#0f4c56', 160), ('#c8683f', 160), ('#4f9a8a', 160), ('#2c3e57', 160), ('#8a5a8c', 160), ('#b8902c', 160), ('#0f4c56', 160)])
    out.append(f"""<section class="band ea-band fs-keep" id="keep-going" aria-labelledby="keep-h">
  <div class="wrap fs-keep-grid">
    <div data-reveal>
      <h2 id="keep-h">Keep going</h2>
      <p>Seven sessions only scratch the surface. EA Australia&rsquo;s full Intro Course reading list has every required and recommended reading for each topic, plus pages of &ldquo;more to explore&rdquo;.</p>
      <div class="actions"><a class="btn btn-line" href="{EAA_LIST}">EA Australia&rsquo;s reading list <span class="arrow" aria-hidden="true">&nearr;</span></a></div>
    </div>
    <div class="fs-keep-shelf" aria-hidden="true" data-reveal style="--i:1">
      <div class="fs-keep-books">{spines}</div>
      <div class="fs-plank"></div>
    </div>
  </div>
</section>""")
    out.append(f'''<section class="band band-soft grid-paper" id="faq" aria-labelledby="faq-h">
  <div class="wrap upcoming-head" data-reveal>
    <h2 id="faq-h">Quick answers</h2>
  </div>
  <div class="wrap fs-faq-wrap">
{faq}
    <div class="actions fs-faq-actions" data-reveal>
      <button type="button" class="btn btn-sun" popovertarget="fellow-later">Sign up for the fellowship</button>
      <a class="btn btn-line" href="events.html">See the rest of Term 1 <span class="arrow" aria-hidden="true">&rarr;</span></a>
    </div>
    <p class="small fs-credit" data-reveal>Our syllabus is adapted from the Centre for Effective Altruism&rsquo;s <a href="https://www.effectivealtruism.org/virtual-programs/introductory-program">Introductory EA Program</a>, by way of <a href="https://effectivealtruism.org.au/">EA Australia</a>&rsquo;s 2026 Intro Course, with ideas borrowed from the EA Monash and EA UWA programs. Thank you!</p>
  </div>
</section>''')
    return meta, '\n'.join(out) + '\n'



def pages():
    """{filename: (meta, body)} for the fellowship page and every session page."""
    out = {'fellowship.html': fellowship_page()}
    for s in SESSIONS:
        out[s['slug']] = session_page(s)
    return out
