"""Term 1 2027 events: one table that builds the events timeline, the week strip, the home-page carousel
and a page (event-*.html) for each club event that has words in COPY. Fellowship sessions are not listed here: they come from
src/syllabus.py (their week, title, poster, date), so a session moved there moves everywhere.

To change an event: edit WEEKS (name, poster, alt text, when) or COPY (the event page's hook, steps,
"good to know"). To announce a time or place, set 'when' on the event, e.g. when='Tue 16 Feb, 6pm, Quad lawn'.
Then run: python3 build.py
"""
import html, re
import os
from syllabus import SESSIONS, DATES, TIME, SESSION_PAGES

E = lambda s: html.escape(s, quote=True)
RUBRIC = 'https://campus.hellorubric.com/?s=15954&amp;mid=23499'


def ev(img, name, alt, card=None, when='Details TBD'):
    """Indoor event (yellow dot)."""
    return dict(k='ev', img=img, name=name, alt=alt, card=card, when=when)


def tb(img, name, alt, card=None, when='Details TBD'):
    """Outdoor event / stall (white dot)."""
    return dict(k='tb', img=img, name=name, alt=alt, card=card, when=when)


def on(img, name, alt, card=None, when='Details TBD'):
    """Online challenge (no venue), e.g. Inkweek."""
    return dict(k='on', img=img, name=name, alt=alt, card=card, when=when)


# Poster alt text for each fellowship session's landscape poster (assets/events/fN-*.webp)
FELLOW_ALT = {
    1: "Poster: The Intro Program, part 1, session 1 of 6: The effectiveness mindset. Why does how you help matter so much? Week 3, Term 1 2027.",
    2: "Poster: The Intro Program, part 1, session 2 of 6: Differences in impact. How much better is the best option? Week 4, Term 1 2027.",
    3: "Poster: The Intro Program, part 1, session 3 of 6: Radical empathy. Who counts? Week 5, Term 1 2027.",
    4: "Poster: The Intro Program, part 2, session 4 of 6: What’s the deal with AI? Could our most powerful technology be our most dangerous? Week 7, Term 1 2027.",
    5: "Poster: The Intro Program, part 2, session 5 of 6: The long view. What do we owe people who don't exist yet? Week 8, Term 1 2027.",
    6: "Poster: The Intro Program, part 2, session 6 of 6: Doubts and next steps. What if we're wrong? And what will you do next? Week 9, Term 1 2027.",
}

# (id, label, dates, [club events in display order]); events=None marks a flex week with no events.
# Fellowship sessions are added after the club events of their week automatically.
# 23 Dec 2026: the program from the 23 December exec meeting. No speakers or partner clubs are named
# until everything is confirmed.
def ai():
    """The AI safety course, on one poster. Weeks 4, 5, 7 and 8 for now, until Matthew has the details (user, 23 Dec 2026)."""
    return ev('c1-ai-safety-course', 'AI Safety Course', 'Poster: Someone has to build the off switch. The AI Safety Course: alignment, evaluations, interpretability and control. Based on BlueDot Impact\u2019s curriculum.')


WEEKS = [
    ('ow', 'O-Week', 'Mon 8 to Fri 12 Feb', [
        tb('o1-o-week', 'Find Us at O-Week', 'Poster: You are here. Free food is there. A campus map with a dotted line from you to our stall. Find us at O-Week and look for the lightbulb.')]),
    ('w1', 'Week 1', '15 to 21 Feb', [
        ev('w01-launch-talk', 'So You Want to Change the World?', 'Poster: So you want to change the world? Our launch talk: guest speaker and free pizza.')]),
    ('w2', 'Week 2', '22 to 28 Feb', [
        ev('w02-is-ai-safe', 'Is AI Safe?', 'Poster: Is AI safe? An intro to AI safety with a guest speaker. No coding needed. In a chat, someone asks an AI if it will be good for humanity. It answers: Great question!')]),
    ('w3', 'Week 3', '1 to 7 Mar', [
        ev('w03-dear-mp', 'Write to Your MP for Animals', 'Poster: Dear MP, we don\u2019t get a vote, so we\u2019ve asked some students to write to you for us. Please make our lives better. Love, the chickens. Write to your MP for animals, with a guest speaker.')]),
    ('w4', 'Week 4', '8 to 14 Mar', [
        ev('w04-ai-tabletop-game', 'The AI Tabletop Game', 'Poster: The AI Tabletop Game. You run a government, an AI lab, or the AI itself. Try not to end the world.'), ai()]),
    ('w5', 'Week 5', '15 to 21 Mar', [
        ev('w05-trivia-night', 'Trivia Night', 'Poster: Trivia Night, drawn as an exam paper. Bring a team or find one there. No prior learning assumed.'), ai()]),
    ('w6', 'Week 6', '22 to 28 Mar', [
        ev('w06-roti-workshop', 'Roti Workshop', 'Poster: Let\u2019s roll! A hands-on vegan roti workshop.'),
        on('i2-inkweek', 'Inkweek', 'Poster: Inkweek. One blog post a day for a week. Any topic. No AI. Monday 22 to Sunday 28 March, online.',
           when='Mon 22 to Sun 28 Mar, online')]),
    ('w7', 'Week 7', '29 Mar to 4 Apr', [
        ev('w07-ai-debate', 'The Big AI Safety Debate', 'Poster: How will AI kill us all? Rogue AI versus bad humans. The big AI safety debate. Which one should scare you more?'), ai()]),
    ('w8', 'Week 8', '5 to 11 Apr', [
        tb('w08-shrimp-social', 'Shrimp Social', 'Poster: Shrimp Social. Come meet a shrimp. Snacks, games and a surprisingly good chat about them.'), ai()]),
    ('w9', 'Week 9', '12 to 18 Apr', [
        ev('w09-global-health-panel', 'Can We Fix Global Health?', 'Poster: Can we fix global health? A panel of people who work on it. Bring questions, eat free pizza.')]),
    ('w10', 'Week 10', '19 to 25 Apr', [
        ev('w10-blood-donation', 'Give Blood With Us', 'Poster: All types welcome. We\u2019re giving blood together. Come along, bring a friend, and stay for the free snacks.')]),
]

# "Also coming up", under the week-by-week list on the events page: (poster, heading, text, alt text)
ALSO = [
    ('t0-tabling', 'Find us on campus', 'We&rsquo;ll also have a table on campus <b>every Tuesday of term except Week 6</b>. Grab a free cold drink, ask us anything, or just have a chat. Times and places announced soon.',
     'Poster: Cold drinks. Warm people. Find our table on campus every Tuesday, except in Week 6. Grab a drink, have a chat. Look for the lightbulb.'),
    ('v1-ea-video-competition', 'The EA Video Competition', 'Film a video about effective altruism and post it. We&rsquo;ll pick the best one, and it wins a prize. Dates and rules announced soon.',
     'Poster: I did some good (gone right). Make a video about effective altruism, win a prize.'),
]

# Words on each club event's own page (keyed by poster name). An event without an entry here has no page of its own: its box
# points at its week on the events page (23 Dec 2026: most events have no details yet).
COPY = {
 'o1-o-week': dict(
   hook="Free food, a quick vote, and a chat if you've got time. Look for the lightbulb.",
   steps=[("Grab some food", "It's free. You don't have to sign up to eat it."),
          ("Cast your vote", "Drop a token in the cup for the problem you'd fix first: global health, animals, AI or something else. We count them every evening."),
          ("Find out how rich you are", 'Guess where you sit on the world\'s income ladder, then check. Most people guess low. <a href="https://www.givingwhatwecan.org/how-rich-am-i">Try it now</a>.'),
          ("Stay for a chat", "Tell us what you're studying and what you care about. Good chats might end with a free book.")],
   good=["Sign up at the stall: 100% of the money we get from sign-ups goes to effective charities.",
         "Drop by for a minute or stay for half an hour.",
         "No EA knowledge needed. Most people haven't heard of it."]),
 'w08-shrimp-social': dict(
   hook="Good people, great food, real shrimp. A relaxed get-together with the guests of honour.",
   steps=[("Meet the guests of honour", "Real, live shrimp. Say hello. They're very small and very busy."),
          ("Eat", "Food provided. (Not the shrimp.)"),
          ("Ask the big small question", "Why would anyone care how shrimp are treated? Stay for the chat and you might be surprised.")],
   good=["All are welcome.",
         "Food provided.",
         "No shrimp are harmed. That's the point."]),
 'i2-inkweek': dict(
   hook="Blog every day for a week. Seven days, seven posts, any topic. Finish all seven and win a prize.",
   date="Mon 22 to Sun 28 Mar", time="Post by midnight each day", where="Online, plus our group chat",
   steps=[("Sign up and join the group chat", "Before the week starts we add you to the Inkweek group chat, where everyone shares their posts and cheers each other on."),
          ("Publish a post every day", "One post a day, Monday to Sunday, up by midnight (Sydney time). At least 500 words and a title, somewhere anyone can read it without logging in: Substack, Medium, your own site, anywhere."),
          ("Write about anything", "Fiction, non-fiction, essays, stories, reviews, a rant about your commute. Stuck, or never blogged before? We'll have prompts to get you going."),
          ("Drop your link in the chat", "Share each post when it's up. Then go and read someone else's."),
          ("Finish 7/7, win a prize", "Everyone who posts all seven days wins a prize, and every blog gets featured here on eaunsw.com.")],
   good=["<b>No AI.</b> Every word you publish has to be yours. Using AI to research or brainstorm is fine.",
         "Writing ahead is fine, as long as you publish one post each day.",
         "Miss a day and you're out of the 7/7 run, but keep writing with us.",
         "Don't want your blog featured on our site? Just tell us.",
         "No writing experience needed.",
         'Inspired by <a href="https://www.inkhaven.blog/">Inkhaven</a>, a month-long blogging residency in Berkeley.']),
}

KIND = {'ev': 'indoor event', 'tb': 'outdoor event', 'on': 'online challenge'}
HOME_WEEKS = 2  # without JS, or before term, the home carousel shows the first two weeks (site.js then shows this week + next)
MONTHS = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
EDGE = '<svg class="edge" viewBox="0 0 1440 48" preserveAspectRatio="none" aria-hidden="true"><path d="M0 48 V22 C240 2 480 40 720 24 C960 8 1200 40 1440 16 V48 Z"/></svg>'
CAR_NAV = '<button type="button" class="ev-car-btn prev" aria-label="Previous events">&larr;</button><button type="button" class="ev-car-btn next" aria-label="Next events">&rarr;</button>'



def week_items(wid, events):
    """Club events of the week, then its fellowship session (if any)."""
    week_no = 0 if wid == 'ow' else int(wid[1:])
    out = [dict(x, href=f'event-{x["img"].split("-", 1)[1]}.html' if x['img'] in COPY else f'events.html#{wid}') for x in events]
    for s in SESSIONS:
        if s['week'] == week_no:
            out.append(dict(k='fe', n=s['n'], img=s['poster'], name=s['title'], alt=FELLOW_ALT[s['n']], card=None,
                            when='Details TBD', href=s['slug'] if SESSION_PAGES else 'fellowship.html'))
    return out


def box(x, date, lazy=True, attrs='', when_cls='', phone='64vw'):
    """phone: how wide the portrait poster is on a phone, so it can pick the small copy."""
    small = f'assets/events/a4/small/{x["img"]}.webp'
    has = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', small))
    a4 = f'{small} 480w, assets/events/a4/{x["img"]}.webp 840w" sizes="{phone}' if has else f'assets/events/a4/{x["img"]}.webp'
    img = (f'<picture><source media="(max-width: 640px)" srcset="{a4}" width="840" height="1188">'
           f'<img class="ev-poster" src="assets/events/{x["img"]}.webp" width="800" height="400"{" loading=\"lazy\"" if lazy else ""} decoding="async" alt="{E(x["alt"])}"></picture>')
    # a shorter title on the box when 'card' is set; the full name shows on hover and on the event's page
    h3 = f'<h3 title="{E(x["name"])}">{E(x["card"])}</h3>' if x.get('card') else f'<h3>{E(x["name"])}</h3>'
    return (f'<div {attrs}class="ev-box ev-{x["k"]}" data-href="{x["href"]}"><div class="ev-media">{img}</div>'
            f'<div class="ev-info">{h3}<span class="ev-date{when_cls}">{E(date)}</span></div></div>')


def week_start(label):
    """'Mon 8 to Fri 12 Feb' -> 2027-02-08, '29 Mar to 4 Apr' -> 2027-03-29 (the Monday the week starts)."""
    words = label.replace('Mon ', '').split()
    mon = words[1] if words[1] in MONTHS else words[-1]
    return '2027-%02d-%02d' % (MONTHS[mon], int(words[0]))


# the pen circle round the week you are on (one per week, shown by .is-now)
LOOP = '<svg class="loop" viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path pathLength="1" d="M62 5C30 1 6 12 5 31C4 50 30 57 55 55C82 53 97 42 95 27C93 12 70 3 38 8"/></svg>'


def strip():
    lis = []
    for wid, label, dates, events in WEEKS:
        n = len(week_items(wid, events)) if events is not None else 0
        aria = 'No events' if not n else f'{n} event{"s" if n > 1 else ""}'
        name = 'O-Week' if wid == 'ow' else 'Week ' + wid[1:]
        text = '<span class="wk-l">O-Week</span><span class="wk-s">OW</span>' if wid == 'ow' else wid[1:]
        lis.append(f'<li data-wk="{wid}"><a href="#{wid}" aria-label="{name}, {aria[0].lower() + aria[1:]}">{text}</a>{LOOP}</li>')
    return '<ol class="strip" aria-label="Term 1 2027, week by week">' + ''.join(lis) + '</ol>'


def timeline():
    secs = []
    for wid, label, dates, events in WEEKS:
        if events is None:
            secs.append(f'''      <section class="wk pg-wk wk-rest" id="{wid}" data-reveal>
        <header class="pg-head"><h2>{label}</h2></header>
        <div class="pg-body">
          <p class="rest-line"><span class="emo-inline" aria-hidden="true">🛋️</span> <b>Flex week.</b> No events this week.</p>
        </div>
      </section>''')
            continue
        boxes = '\n            '.join(box(x, x['when'], when_cls=' pg-when') for x in week_items(wid, events))
        secs.append(f'''      <section class="wk pg-wk" id="{wid}" data-reveal>
        <header class="pg-head"><h2>{label}</h2></header>
        <div class="pg-body">
          <div class="ev-car" aria-roledescription="carousel" aria-label="Events this week"><div class="ev-car-track" tabindex="0">{boxes}
          </div>{CAR_NAV}</div>
        </div>
      </section>''')
    return '\n'.join(secs)


def home_carousel():
    """Home page: every event of the term in date order; site.js shows only this week and the next (by data-start)."""
    cards = []
    for wi, (wid, label, dates, events) in enumerate(WEEKS):
        if events is None:
            continue
        for x in week_items(wid, events):
            attrs = 'data-start="%s"%s ' % (week_start(dates), '' if wi < HOME_WEEKS else ' hidden')
            cards.append(box(x, label, lazy=len(cards) >= 3, attrs=attrs))
    return ('<div class="ev-car" data-reveal aria-roledescription="carousel" aria-label="Upcoming events, Term 1 2027">'
            '<div class="ev-car-track" tabindex="0">' + ''.join(cards) + '</div>'
            '<div class="ev-car-nav">' + CAR_NAV + '</div></div>')


def _hero(back_href, back_text, label, title, hook=None):
    lede = f'\n      <p class="lede rise" style="--i:2">{hook}</p>' if hook else ''
    return f'''<section class="page-hero band-night grid-paper on-dark evp-hero">
  <div class="wrap">
    <div>
      <a class="evp-back rise" href="{back_href}"><span aria-hidden="true">&larr;</span> {back_text}</a>
      <p class="label rise">{label}</p>
      <h1 class="rise" style="--i:1">{E(title)}</h1>{lede}
    </div>
  </div>
</section>
'''


def _event_page(x, wid, label, dates, prev, nxt):
    c = COPY[x['img']]
    week = label if wid == 'ow' else f'{label}, {KIND[x["k"]]}'
    meta = dict(title=E(f'{x["name"]} | EA UNSW'), description=E(f'{x["name"]}: {re.sub("<[^>]+>", "", c["hook"])} EA UNSW, Term 1 2027.'),
                url=x['href'][:-5], fonts='base', nav='events.html')
    steps = ''.join(f'<li data-reveal style="--i:{i - 1}"><span class="evp-n" aria-hidden="true">{i}</span><div><h3>{E(t)}</h3><p>{d}</p></div></li>'
                    for i, (t, d) in enumerate(c['steps'], 1))
    good = ''.join(f'<li>{g}</li>' for g in c['good'])
    when = (f'<dl class="evp-when"><div><dt>When</dt><dd>{label}, {dates}</dd></div><div><dt>Date</dt><dd>{c.get("date", "TBA")}</dd></div>'
            f'<div><dt>Time</dt><dd>{c.get("time", "TBA")}</dd></div><div><dt>Where</dt><dd>{c.get("where", "TBA")}</dd></div></dl>')
    pn = ''
    if prev:
        pn += f'<a class="evp-step-link prev" href="{prev["href"]}"><span class="hand">Before this</span><b><span aria-hidden="true">&larr;</span> {E(prev["name"])}</b></a>'
    if nxt:
        pn += f'<a class="evp-step-link next" href="{nxt["href"]}"><span class="hand">Next up</span><b>{E(nxt["name"])} <span aria-hidden="true">&rarr;</span></b></a>'
    body = f'''<section class="band tb evp">
  <div class="wrap evp-grid">
    <figure class="evp-poster" data-reveal><img src="assets/events/a4/{x["img"]}.webp" width="840" height="1188" alt="{E(x["alt"])}"></figure>
    <div class="evp-main">
      <div data-reveal style="--i:1">{when}</div>
      <h2 data-reveal style="--i:2">What it'll be like</h2>
      <ol class="evp-steps">{steps}</ol>
      <h2 data-reveal>Good to know</h2>
      <ul class="evp-good" data-reveal>{good}</ul>
      <!-- AFTER THE EVENT: add photos and a short write-up of how it went here
           (vault note "Event pages on the website"). Faces need a photo release. -->
      <nav class="evp-pn" aria-label="Other events" data-reveal>{pn}</nav>
    </div>
  </div>
</section>
'''
    return meta, _hero(f'events.html#{wid}', 'All events', week, x['name'], c['hook']) + body


def event_pages():
    """{filename: (meta, body)} for every club event with words in COPY, linked before/next in term order."""
    order = [(x, wid, label, dates) for wid, label, dates, events in WEEKS if events for x in week_items(wid, events) if x['img'] in COPY]
    out = {}
    for i, (x, wid, label, dates) in enumerate(order):
        prev = order[i - 1][0] if i else None
        nxt = order[i + 1][0] if i + 1 < len(order) else None
        out[x['href']] = _event_page(x, wid, label, dates, prev, nxt)
    return out


# The poster board at the top of the events page (22 Dec: overlapping like a real campus noticeboard, it was three straight rows). Bottom of the pile first.
# Each poster: (poster, centre x %, top in vw, width in vw, tilt, how it is put up, and for the ones phones show: centre x %, top in vw, width in vw).
BOARD = [
    ('f5-long-view', 79.6, 13.6, 9.6, -7, 'pin'), ('f3-radical-empathy', 20.4, 14.2, 9.8, 6, 'pin'), ('f1-effectiveness-mindset', 60.4, 1.3, 9.4, 5, 'pin'),
    ('f6-doubts-and-next-steps', 61.2, 26, 9.6, -6, 'pin'), ('e8-intro-fellowship', 8, 13.4, 10.6, -4, 'pin', 20, 37, 32), ('f4-whats-the-deal-with-ai', 92, 14.8, 10.2, 5, 'pin'),
    ('w08-shrimp-social', 18.2, 1.6, 10, 4, 'tape'), ('f2-differences-in-impact', 38.6, 1.2, 10.2, 4, 'pin'), ('i2-inkweek', 81.6, 1.4, 10, 5, 'pin'),
    ('t0-tabling', 17.8, 26.6, 10, 7, 'tape'), ('w03-dear-mp', 39.6, 25.2, 10.6, 5, 'pin', 80, 38, 31), ('v1-ea-video-competition', 82.2, 25.4, 11, -6, 'pin'),
    ('w09-global-health-panel', 7.4, 1.3, 10.8, -6, 'pin', 19, 4, 33), ('w04-ai-tabletop-game', 28, 1.9, 11.2, -4, 'pin'), ('w01-launch-talk', 49.4, 1.5, 11.6, -3, 'tape', 50, 6, 32),
    ('w05-trivia-night', 70.2, 1.5, 11, -4, 'pin'), ('w07-ai-debate', 92.2, 1.4, 11, -3, 'none', 80, 3.5, 31.5),
    ('w06-roti-workshop', 7.6, 25.6, 11, -5, 'pin', 19.5, 73, 32), ('w02-is-ai-safe', 28.4, 25, 11.4, -4, 'tape'), ('c1-ai-safety-course', 71.6, 24.8, 11.4, 4, 'tape'),
    ('w10-blood-donation', 92.4, 25.8, 10.8, 5, 'pin', 80.5, 74, 32), ('o1-o-week', 50.6, 25.3, 11.4, -2, 'pin', 50, 71, 33),
]


def poster_set(img, sizes):
    """srcset with the phone-sized copy (tools/small_posters.sh makes them); nothing if there isn't one."""
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/events/a4/small', img + '.webp')):
        return ''
    return f' srcset="assets/events/a4/small/{img}.webp 480w, assets/events/a4/{img}.webp 840w" sizes="{sizes}"'


def board():
    """Decoration with hover only: the posters are not links (user, 17 Dec)."""
    out = []
    for n, (img, x, top, w, tilt, up, *phone) in enumerate(BOARD):
        name = img.split('-', 1)[1].replace('-', ' ').capitalize()
        cls = ' '.join([up] + (['low'] if top > 20 else []) + (['ph'] if phone else []))
        at = f'--x:{x}%;--y:{top}vw;--w:{w}vw;--r:{tilt}deg;--n:{n}' + (f';--px:{phone[0]}%;--py:{phone[1]}vw;--pw:{phone[2]}vw' if phone else '')
        out.append(f'<li class="{cls}" style="{at}">'
                   f'<img{"" if phone else " loading=\"lazy\""} src="assets/events/a4/{img}.webp"{poster_set(img, "(max-width: 800px) 33vw, 14vw")} width="840" height="1188" alt="{name}"></li>')
    return '<ul class="board-posters" aria-label="Posters for this term\u2019s events">' + ''.join(out) + '</ul>'


def also():
    """What isn't tied to one week: tabling and the video competition (ALSO)."""
    return ''.join(f'''
      <article class="also-item">
        <img src="assets/events/{img}.webp" width="800" height="400" loading="lazy" decoding="async" alt="{E(alt)}">
        <h3>{E(head)}</h3>
        <p>{text}</p>
      </article>''' for img, head, text, alt in ALSO)


def fill(events_src, index_src):
    """Put the generated parts into the events and home page sources (at their <!--build:...--> markers)."""
    events_src = events_src.replace('<!--build:strip-->', strip()).replace('<!--build:weeks-->', timeline()).replace('<!--build:board-->', board()).replace('<!--build:also-->', also())
    index_src = index_src.replace('<!--build:home-events-->', home_carousel())
    return events_src, index_src
