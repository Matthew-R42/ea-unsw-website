"""Term 1 2027 events: one table that builds the events timeline, the week strip, the home-page carousel
and one page per club event (event-*.html). Fellowship sessions are not listed here: they come from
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
    1: "Poster: The Intro Program, part 1, book 1 of 7: The effectiveness mindset. Why does how you help matter so much? Week 1, Term 1 2027. Free book if you finish.",
    2: "Poster: The Intro Program, part 1, book 2 of 7: Differences in impact. How much better is the best option? Week 2, Term 1 2027. Free book if you finish.",
    3: "Poster: The Intro Program, part 1, book 3 of 7: Radical empathy. Who counts? Week 3, Term 1 2027. Free book if you finish.",
    4: "Poster: The Intro Program, part 1, book 4 of 7: What’s the deal with AI? Could our most powerful technology be our most dangerous? Week 4, Term 1 2027. Free book if you finish.",
    5: "Poster: The Intro Program, part 1, book 5 of 7: The long view. What do we owe people who don't exist yet? Week 5, Term 1 2027. Free book if you finish.",
    6: "Poster: The Intro Program, part 2, book 6 of 7: What might we be missing? What if we're wrong? Week 7, Term 1 2027. Free book if you finish.",
    7: "Poster: The Intro Program, part 2, book 7 of 7: Putting it into practice. What will you do with your 80,000 hours? Week 8, Term 1 2027. Free book if you finish.",
}

# (id, label, dates, [club events in display order]); events=None marks a flex week with no events.
# Fellowship sessions are added after the club events of their week automatically.
WEEKS = [
    ('ow', 'O-Week', 'Mon 8 to Fri 12 Feb', [
        tb('e1-o-week', 'Find Us at O-Week', 'Poster: Find us at O-Week. Free food. Come say hi, tell us what you would fix first. Look for the lightbulb.')]),
    ('w1', 'Week 1', '15 to 21 Feb', [
        ev('e2-welcome-night', 'Welcome Night', 'Poster: Welcome Night, Week 1. Pizza, new faces, icebreakers with stakes. Free for members.'),
        tb('t6-moral-dilemmas-in-real-life', 'Moral Dilemmas in Real Life', 'Poster: Moral Dilemmas in Real Life. The trolley problem and friends, built for real. Come and pull the lever. Free snacks.')]),
    ('w2', 'Week 2', '22 to 28 Feb', [
        ev('e3-extinction-level-event', 'Extinction Level Event', 'Poster: Extinction Level Event, Week 2. A discussion night on how the world might end, and how to stop it.'),
        tb('t7-creative-writing-session', 'Creative Writing Session', 'Poster: Creative Writing Session. Write a letter to someone very special. First place wins a book, second and third win prizes too. Free snacks.')]),
    ('w3', 'Week 3', '1 to 7 Mar', [
        tb('t5-see-the-difference', 'See the Difference', 'Poster: See the Difference. Try simple tasks blindfolded, then find out what sight costs. Free snacks.')]),
    ('w4', 'Week 4', '8 to 14 Mar', [
        tb('t1-ballpark', 'Ballpark', 'Poster: Ballpark. Three big questions, one sticker each. How close can you get? Free snacks.')]),
    ('w5', 'Week 5', '15 to 21 Mar', [
        ev('e4-mid-term-night-out', 'Mid-term Night Out', 'Poster: Mid-term Night Out, Week 5. Midterms are rough, come outside. Non-drinkers very welcome.'),
        tb('t2-charity-and-chill', 'Charity and Chill', 'Poster: Charity and Chill. Free snacks, good chat, no pressure. Hang out and talk about charities that actually work.')]),
    ('w6', 'Week 6', '22 to 28 Mar', [
        on('i1-inkweek', 'Inkweek', 'Poster: Inkweek. Blog every day for a week. Seven days, seven posts, any topic, no AI. Finish all 7 and win a prize. Your blog gets featured on eaunsw.com. Week 6, flex week.',
           when='Mon 22 to Sun 28 Mar, online')]),
    ('w7', 'Week 7', '29 Mar to 4 Apr', [
        ev('e5-guest-speaker-night', 'Guest Speaker Night', 'Poster: Guest speaker night, Week 7. Speaker to be announced. Bring awkward questions.'),
        tb('t8-change-my-mind', 'Change My Mind: AI Will Kill Us All', 'Poster: Change my mind: AI will kill us all. Pull up a chair and argue with us. Snacks either way.', card='Change My Mind: AI Doom')]),
    ('w8', 'Week 8', '5 to 11 Apr', [
        tb('e6-shrimp-social', 'Shrimp Social', 'Poster: Shrimp Social. Good people, great food, real shrimp. A relaxed get-together with the guests of honour. All are welcome.')]),
    ('w9', 'Week 9', '12 to 18 Apr', [
        tb('t3-what-5-dollars-buys', 'What $5 Buys', 'Poster: What $5 Buys. The food is free. Every price tag shows what that money could do instead.')]),
    ('w10', 'Week 10', '19 to 25 Apr', [
        ev('e7-end-of-term-send-off', 'End of Term Send-off', 'Poster: End of Term Send-off, Week 10. One last hurrah before exams.'),
        tb('t4-how-will-we-die', 'How Will We Die?', 'Poster: How Will We Die? Six ways the world could end. Vote with a sticker. Free snacks.')]),
]

# Words on each club event's own page (keyed by poster name)
COPY = {
 'e1-o-week': dict(
   hook="Free food, a quick vote, and a chat if you've got time. Look for the lightbulb.",
   steps=[("Grab some food", "It's free. You don't have to sign up to eat it."),
          ("Cast your vote", "Drop a token in the cup for the problem you'd fix first: global health, animals, AI or something else. We count them every evening."),
          ("Find out how rich you are", 'Guess where you sit on the world\'s income ladder, then check. Most people guess low. <a href="https://www.givingwhatwecan.org/how-rich-am-i">Try it now</a>.'),
          ("Stay for a chat", "Tell us what you're studying and what you care about. Good chats might end with a free book.")],
   good=["Sign up at the stall: 100% of the money we get from sign-ups goes to effective charities.",
         "Drop by for a minute or stay for half an hour.",
         "No EA knowledge needed. Most people haven't heard of it."]),
 'e2-welcome-night': dict(
   hook="Pizza, new faces, and icebreakers with stakes.",
   steps=[("Grab a slice", "Pizza and drinks are on us. Come by yourself: everyone else is new too."),
          ("Icebreakers with stakes", "Quick questions with no right answer and strong opinions on both sides. Pick a side and defend it."),
          ("Meet the club", "Hear what's on this term, and what the EA Intro Program actually is."),
          ("Hang around", "Stay as long as you like. Nobody gets quizzed.")],
   good=[f'Free for members. <a href="{RUBRIC}">Joining</a> takes a minute.',
         "No EA knowledge needed.",
         "Bring a friend, or come and make one."]),
 'e3-extinction-level-event': dict(
   hook="How might the world end? And what could anyone actually do to stop it?",
   steps=[("Grab a snack and a seat", "You'll join a small group, so it's a conversation, not a lecture."),
          ("Take on a catastrophe", "Each group gets a different way things could go badly wrong. How likely is it? What would it look like?"),
          ("Find the off switch", "Then the better question: who's working on stopping it, and what would help most?"),
          ("Report back", "Every group shares its scariest thought and its most hopeful one.")],
   good=["Snacks provided.",
         "No reading needed beforehand.",
         "You don't need to be an expert, or an optimist."]),
 'e4-mid-term-night-out': dict(
   hook="Midterms are rough. Come outside.",
   steps=[("Meet on campus", "We head off together, so you won't walk in anywhere alone."),
          ("Hop between a few spots", "A handful of places nearby for food and drinks. Where exactly is a surprise for now."),
          ("Switch off", "No talks, no agenda. Just a break from study with good people.")],
   good=["Non-drinkers very welcome.",
         "Come for one stop or all of them.",
         "Venues announced closer to the date."]),
 'e5-guest-speaker-night': dict(
   hook="Someone working on one of the world's biggest problems, in conversation with us. Bring awkward questions.",
   steps=[("Settle in", "Grab a seat and a snack."),
          ("The conversation", "We sit down with our guest and ask what their work is actually like, and why they chose it."),
          ("Your turn", "Then it's over to the room. The more awkward the question, the better."),
          ("Stick around", "Chat with the speaker afterwards.")],
   good=["Speaker announced soon.",
         "Free entry.",
         "No background needed."]),
 'e6-shrimp-social': dict(
   hook="Good people, great food, real shrimp. A relaxed get-together with the guests of honour.",
   steps=[("Meet the guests of honour", "Real, live shrimp. Say hello. They're very small and very busy."),
          ("Eat", "Food provided. (Not the shrimp.)"),
          ("Ask the big small question", "Why would anyone care how shrimp are treated? Stay for the chat and you might be surprised.")],
   good=["All are welcome.",
         "Food provided.",
         "No shrimp are harmed. That's the point."]),
 'e7-end-of-term-send-off': dict(
   hook="One last hurrah before exams.",
   steps=[("Celebrate", "Food, music and everyone you've met this term."),
          ("Look back", "What we did, who came, and what we learned along the way."),
          ("Look ahead", "What's coming next term, and how to get more involved if you want to.")],
   good=["Everyone welcome, even if this is your first event.",
         "Food provided.",
         "Then go and smash your exams."]),
 'i1-inkweek': dict(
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
 't6-moral-dilemmas-in-real-life': dict(
   hook="The trolley problem and friends, built for real. Come and pull the lever.",
   steps=[("Pick a dilemma", "The trolley problem and a few other famous ones, built as models on our stall."),
          ("Make the call", "Pull the lever, or don't. Then stick your answer on the board."),
          ("See where campus landed", "Check how everyone else voted, and argue about it with us if you like.")],
   good=["Free snacks.", "Takes a minute, or stay for ten.", "No one gets hurt. Promise."]),
 't7-creative-writing-session': dict(
   hook="Write a letter to someone very special... Who? You'll find out on the day.",
   steps=[("Short on time? Write a postcard", "We'll also have a board of postcards at the stall. Write one, pin it up, and you're part of it."),
          ("Sit down and write", "Sit down with us for 40 minutes and write a letter. Who it's to stays a secret until you arrive."),
          ("Read aloud, then judge", "We spend an hour reading the letters out and picking our favourites together."),
          ("Win something", "First place wins a book. Second and third win prizes too.")],
   good=["Free snacks.", "No writing experience needed.", "Pens and paper provided."]),
 't5-see-the-difference': dict(
   hook="Try simple tasks without your sight. Then find out what sight costs.",
   steps=[("Cover your eyes", "Put on a blindfold or vision-impairment goggles."),
          ("Try something easy", "Sort lollies by colour. Pour a drink. It's harder than it sounds."),
          ("Find out what it costs", "Some blindness can be fixed with a short operation. We'll show you how little that can cost.")],
   good=["Free snacks.", "Takes about a minute.", "Someone will be right next to you the whole time."]),
 't1-ballpark': dict(
   hook="Three big questions. One sticker each. How close can you get?",
   steps=[("Read the question", "Big questions about the world, like what it costs to save a life."),
          ("Stick your dot", "Put a sticker where you think the answer is. No calculator, just your gut."),
          ("See the spread", "Your dot joins everyone else's. Then we show you the real answer.")],
   good=["Free snacks.", "No maths needed. Just a guess.", "Come back later to see how the board looks."]),
 't2-charity-and-chill': dict(
   hook="Free snacks. Good chat. No pressure.",
   steps=[("Pull up a spot", "Somewhere comfy to sit outside. Midterms can wait ten minutes."),
          ("Grab a snack", "Help yourself."),
          ("Talk charities", "Which ones actually work? How could anyone tell? What would you fund with a million dollars?")],
   good=["Free snacks.", "Stay as long as you like.", "Nobody's asking you for money."]),
 't8-change-my-mind': dict(
   hook="The sign says AI will kill us all. Pull up a chair and argue with us.",
   steps=[("Read the sign", "One claim: AI will kill us all."),
          ("Pull up a chair", "Two minutes. Argue for it or against it, your choice."),
          ("Get the last word", "You always do. Snacks either way.")],
   good=["Free snacks.", "You don't need to know anything about AI.", "Changing your mind is allowed too."]),
 't3-what-5-dollars-buys': dict(
   hook="The food is free. Every price tag shows what that money could do instead.",
   steps=[("Pick a snack", "Everything on our menu is free."),
          ("Read the price tag", "Each one shows what the same money does through an effective charity."),
          ("Think about your next $5", "Then decide what it's for. No wrong answers.")],
   good=["Free snacks.", "Takes about a minute.", "Nobody's asking you for money."]),
 't4-how-will-we-die': dict(
   hook="Six ways the world could end. Vote with a sticker.",
   steps=[("Meet the contenders", "Asteroid, supervolcano, nuclear war, climate change, engineered pandemic, AI."),
          ("Vote with a sticker", "Put yours on the one you think is most likely to get us this century."),
          ("See the results", "Watch the board fill up through the day, then see how campus compares with researchers' estimates.")],
   good=["Free snacks.", "Takes about a minute.", "Grim topic, cheerful stall."]),
}

KIND = {'ev': 'indoor event', 'tb': 'outdoor event', 'on': 'online challenge'}
HOME_WEEKS = 2  # without JS, or before term, the home carousel shows the first two weeks (site.js then shows this week + next)
MONTHS = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
EDGE = '<svg class="edge" viewBox="0 0 1440 48" preserveAspectRatio="none" aria-hidden="true"><path d="M0 48 V22 C240 2 480 40 720 24 C960 8 1200 40 1440 16 V48 Z"/></svg>'
CAR_NAV = '<button type="button" class="ev-car-btn prev" aria-label="Previous events">&larr;</button><button type="button" class="ev-car-btn next" aria-label="Next events">&rarr;</button>'



def week_items(wid, events):
    """Club events of the week, then its fellowship session (if any)."""
    week_no = 0 if wid == 'ow' else int(wid[1:])
    out = [dict(x, href=f'event-{x["img"].split("-", 1)[1]}.html') for x in events]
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
    """{filename: (meta, body)} for every club event, linked before/next in term order."""
    order = [(x, wid, label, dates) for wid, label, dates, events in WEEKS if events for x in week_items(wid, events) if x['k'] != 'fe']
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
    ('f7-putting-it-into-practice', 61.2, 26, 9.6, -6, 'pin'), ('e8-intro-fellowship', 8, 13.4, 10.6, -4, 'pin', 20, 37, 32), ('f4-whats-the-deal-with-ai', 92, 14.8, 10.2, 5, 'pin', 80, 38, 31),
    ('e6-shrimp-social', 18.2, 1.6, 10, 4, 'tape'), ('t3-what-5-dollars-buys', 38.6, 1.2, 10.2, 4, 'pin'), ('i1-inkweek', 81.6, 1.4, 10, 5, 'pin'),
    ('t5-see-the-difference', 17.8, 26.6, 10, 7, 'tape'), ('t2-charity-and-chill', 39.6, 25.2, 10.6, 5, 'pin'), ('e4-mid-term-night-out', 82.2, 25.4, 11, -6, 'pin'),
    ('t4-how-will-we-die', 7.4, 1.3, 10.8, -6, 'pin', 19, 4, 33), ('t1-ballpark', 28, 1.9, 11.2, -4, 'pin'), ('e2-welcome-night', 49.4, 1.5, 11.6, -3, 'tape', 50, 6, 32),
    ('t6-moral-dilemmas-in-real-life', 70.2, 1.5, 11, -4, 'pin'), ('t8-change-my-mind', 92.2, 1.4, 11, -3, 'none', 80, 3.5, 31.5),
    ('e3-extinction-level-event', 7.6, 25.6, 11, -5, 'pin', 19.5, 73, 32), ('e7-end-of-term-send-off', 28.4, 25, 11.4, -4, 'tape'), ('e5-guest-speaker-night', 71.6, 24.8, 11.4, 4, 'tape'),
    ('t7-creative-writing-session', 92.4, 25.8, 10.8, 5, 'pin', 80.5, 74, 32), ('e1-o-week', 50.6, 25.3, 11.4, -2, 'pin', 50, 71, 33),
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


def fill(events_src, index_src):
    """Put the generated parts into the events and home page sources (at their <!--build:...--> markers)."""
    events_src = events_src.replace('<!--build:strip-->', strip()).replace('<!--build:weeks-->', timeline()).replace('<!--build:board-->', board())
    index_src = index_src.replace('<!--build:home-events-->', home_carousel())
    return events_src, index_src
