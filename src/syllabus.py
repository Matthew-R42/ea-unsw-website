# EA UNSW: EA Intro Program syllabus, Term 1 2027 (drafted 9 Dec 2026).
# Adapted from CEA's Introduction to EA curriculum, via EA Australia's Intro Course (July 2026),
# with ideas from EA Monash (Scholars Program 2026) and EA UWA (Intro Program 2025).
# 9 Dec 2026 (later): split into Part 1 (Weeks 1 to 5, with a new AI safety session in Week 4) and
# Part 2 (Weeks 7 and 8). Each session has a checklist (check) and one required activity (try_ = title, text, minutes).
# 9 Dec 2026 (latest): reading times re-checked by word count at 238 words a minute (Brysbaert 2019, non-fiction average).
# EA Forum posts and GiveWell could not be fetched, so their times are unchanged estimates.
# Rules the user set: max 4 compulsory links and max 8 links in total per week, max 1 hour of
# compulsory material per week, 1-2 YouTube videos per week, every item has its own image.
# Images live in assets/fellowship/ (960x540 webp).

# Session dates (Tuesdays, see the vault note on event times) and time; used by fellowship.py and events.py
DATES = {1: 'Tue 16 Feb', 2: 'Tue 23 Feb', 3: 'Tue 2 Mar', 4: 'Tue 9 Mar', 5: 'Tue 16 Mar', 6: 'Tue 30 Mar', 7: 'Tue 6 Apr'}
TIME = '5 to 6:30pm'

FORUM = 'https://forum.effectivealtruism.org/posts/'

def V(yt, title, by, mins, note, cw=None):
    return dict(kind='Video', yt=yt, title=title, by=by, mins=mins, note=note, cw=cw,
                url='https://www.youtube.com/watch?v=' + yt, img='yt-' + yt)

def R(title, by, mins, url, img, note='', extra=None, cw=None, kind='Reading', mins_text=None):
    return dict(kind=kind, title=title, by=by, mins=mins, url=url, img=img, note=note,
                extra=extra, cw=cw, mins_text=mins_text)

SESSIONS = [
dict(
    n=1, week=1, part=1, slug='fellowship-session-1.html', poster='f1-effectiveness-mindset',
    title='The Effectiveness Mindset',
    q='If you want to help, how do you help the most?',
    quote='We are always in triage. I fervently hope that one day we will be able to save everyone. In the meantime, it is irresponsible to pretend that we aren’t making life and death decisions with the allocation of our resources.',
    quote_by='Holly Elmore',
    idea='Our time and money are limited, so choosing to help in one way means not helping in another. This week is about taking that seriously: noticing big numbers, making trade-offs on purpose, and trying to see the world as it really is.',
    words=[
        ('Scope sensitivity', 'Caring more when more is at stake: saving ten lives matters more than saving one, and a billion matters far more than ten.'),
        ('Trade-off', 'Because time and money are limited, helping in one way means not helping in another.'),
        ('Scout mindset', 'Trying to see things as they are, rather than defending what you already believe.'),
        ('Effective altruism', 'Using evidence and careful reasoning to work out how to help others as much as possible, and then doing it.'),
    ],
    must=[
        V('CGmdvdXoJ-8', 'The world is awful. The world is much better. The world can be much better.', 'Rational Animations', 8,
          'Three statements that sound like they contradict each other, and why all three are true.'),
        R('Introduction to effective altruism', 'Centre for Effective Altruism', 14,
          'https://www.effectivealtruism.org/articles/introduction-to-effective-altruism', 's1-intro',
          'The standard intro: what EA is, the principles behind it, and what people actually work on.'),
        R('On caring', 'Nate Soares', 12, 'https://mindingourway.com/on-caring/', 's1-caring',
          'Why your feelings can’t scale up to a billion people, and what you can do about that.'),
        V('w4RLfVxTGH4', 'Why you think you’re right, even if you’re wrong', 'Julia Galef, TED', 12,
          'Soldier mindset versus scout mindset: defending what you already believe, or trying to find out what’s true.'),
    ],
    check=['Explain in a sentence or two what effective altruism is, and what it isn’t.',
           'Give one reason why choosing between ways of helping can’t be avoided.',
           'Describe one way your brain can trick you into thinking you’re right.'],
    try_=('Stress-test one belief',
          'Write down one thing you believe about doing good, like which charity is best or whether donating even matters. Then write down what evidence would change your mind. If you can’t think of anything, that’s worth noticing too. Bring both lines.', 10),
    more=[
        R('We are in triage every second of every day', 'Holly Elmore, EA Forum', 6,
          FORUM + 'vQpk3cxdAe5RX9xzo/we-are-in-triage-every-second-of-every-day', 's1-triage'),
        R('Four ideas you already agree with', 'Giving What We Can', 7,
          'https://www.givingwhatwecan.org/blog/four-things-you-already-agree-with-effective-altruism', 's1-four'),
        R('Purchase fuzzies and utilons separately', 'Eliezer Yudkowsky, LessWrong', 6,
          'https://www.lesswrong.com/posts/3p3CYauiX8oLjmwRF/purchase-fuzzies-and-utilons-separately', 's1-fuzzies'),
    ],
),
dict(
    n=2, week=2, part=1, slug='fellowship-session-2.html', poster='f2-differences-in-impact',
    title='Differences in Impact',
    q='Some ways of helping do a hundred times more good than others.',
    quote='If we are to do the most good we can with our limited resources, we need to be concerned with cost-effectiveness. Indeed, failing to do so has a moral cost.',
    quote_by='Toby Ord',
    idea='Around 700 million people live in extreme poverty, and the best ways of helping them can be many times more effective than average ones. This week is about how big those gaps are, and the simple tools people use to find the best options.',
    words=[
        ('Cost-effectiveness', 'How much good you get for each dollar (or hour) you spend.'),
        ('ITN framework', 'A way to compare problems: how important is it, how tractable (solvable) is it, and how neglected is it?'),
        ('Expected value', 'Multiply each possible outcome by its chance of happening, then add them up. Handy when you don’t know what will happen.'),
        ('Fermi estimate', 'A rough, back-of-the-envelope calculation that tries to get the order of magnitude right.'),
    ],
    must=[
        V('2DUlYQTrsOs', 'How to eradicate global extreme poverty', 'Rational Animations, with GiveDirectly', 15,
          'A plan for ending extreme poverty by giving money directly to the people who need it.'),
        R('Comparing charities: how big is the difference?', 'Giving What We Can', 12,
          'https://www.givingwhatwecan.org/charity-comparisons', 's2-compare',
          'The best charities can do many times more good than a typical one. Here’s the evidence.'),
        R('How much does it cost to save a life?', 'GiveWell', 7,
          'https://www.givewell.org/how-much-does-it-cost-to-save-a-life', 's2-cost',
          'GiveWell’s answer, and why it’s a few thousand dollars, not a few dollars.'),
        R('The ITN framework', 'Probably Good', 4,
          'https://probablygood.org/core-concepts/itn-framework/', 's2-itn',
          'Three questions for comparing the world’s problems.'),
    ],
    check=['Say roughly how much it costs to save a life through a top charity, and why it isn’t $50.',
           'Explain why some charities can do 100 times more good than others.',
           'Name the three parts of the ITN framework.'],
    try_=('How rich are you, really?',
          'Put what you expect to earn after uni into the How Rich Am I? calculator (it’s in the extras below). Write down your global percentile, and a guess at what 10% of that salary could do each year at one of GiveWell’s top charities. Bring both numbers.', 10),
    more=[
        R('How rich am I?', 'Giving What We Can', 5, 'https://www.givingwhatwecan.org/how-rich-am-i', 's2-rich', kind='Tool'),
        R('The moral imperative toward cost-effectiveness in global health', 'Toby Ord', 11,
          'https://www.givingwhatwecan.org/research/the-moral-imperative-towards-cost-effectiveness', 's2-ord'),
        R('Introducing the Lead Exposure Elimination Project', 'LEEP, EA Forum', 7,
          FORUM + 'fd96FtLFACeAshqJP/introducing-leep-lead-exposure-elimination-project', 's2-leep'),
        R('Expected value', 'Probably Good', 3, 'https://probablygood.org/core-concepts/expected-value/', 's2-ev'),
    ],
),
dict(
    n=3, week=3, part=1, slug='fellowship-session-3.html', poster='f3-radical-empathy',
    title='Radical Empathy',
    q='Who counts?',
    quote='The question is not, Can they reason? nor, Can they talk? but, Can they suffer?',
    quote_by='Jeremy Bentham, 1789',
    idea='Over history, people have slowly widened the circle of who they care about. This week asks whether we’re done yet, with a close look at the tens of billions of animals on factory farms, and at what actually helps them.',
    words=[
        ('Moral circle', 'The group of beings whose interests you take into account.'),
        ('Impartiality', 'Not giving someone less weight because of where, when or what they are, unless that actually matters morally.'),
        ('Sentience', 'The capacity to have experiences, like pain or pleasure.'),
        ('Corporate campaign', 'Pressuring companies to change how they treat animals, for example by going cage-free.'),
    ],
    must=[
        R('Radical empathy', 'Holden Karnofsky', 9, 'https://coefficientgiving.org/research/radical-empathy/', 's3-radical',
          'Why it’s worth taking seriously the beings society tends to ignore.'),
        R('On “fringe” ideas', 'Kelsey Piper, EA Forum', 6, FORUM + 'hRJueS96CMLajeF57/on-fringe-ideas', 's3-fringe',
          'How to take weird ideas seriously without believing everything.'),
        R('Factory farming', '80,000 Hours', 20, 'https://80000hours.org/problem-profiles/factory-farming/', 's3-ff',
          'How many animals are farmed, and how they are treated.',
          extra='Read the summary and the first two sections. Stop at “To what extent do animals deserve our moral consideration?”',
          cw='The second section describes conditions on farms in detail.'),
        V('dvLnIecUNL8', 'How to end factory farming', 'Lewis Bollard, TED', 11,
          'What is working, from someone who has funded animal welfare work for years.',
          cw='Contains some graphic images.'),
    ],
    check=['Give an example of a group whose interests used to be ignored and now count.',
           'Say roughly how many land animals are farmed each year, and what life is like for most of them.',
           'Name one approach that has actually reduced animal suffering.'],
    try_=('A letter to the past',
          'Picture someone from a few hundred years ago who held views that were normal then but that we now see as deeply wrong. They’re a lot like you, and they think they’re a good person. Write them a few lines: what would it take to change their mind? Bring the letter. We’ll read some out if people want to.', 15),
    more=[
        R('Want to help animals? Focus on corporate decisions, not people’s plates', 'Kelsey Piper, Vox', 8,
          'https://www.vox.com/future-perfect/2018/10/31/18026418/vegan-vegetarian-animal-welfare-corporate-advocacy', 's3-vox'),
        V('9BYaVCc76bk', 'Is factory farming humanity’s biggest crime?', 'The Market Exit', 20, '',
          cw='Contains footage from farms.'),
        R('Compassion Calculator', 'FarmKind', 5, 'https://www.farmkind.giving/compassion-calculator', 's3-farmkind', kind='Tool'),
    ],
),
dict(
    n=4, week=4, part=1, slug='fellowship-session-4.html', poster='f4-whats-the-deal-with-ai',
    title='What\u2019s the Deal with AI?',
    q='Could the most powerful technology we build turn out to be the most dangerous?',
    quote='Mitigating the risk of extinction from AI should be a global priority alongside other societal-scale risks such as pandemics and nuclear war.',
    quote_by='Statement on AI Risk, signed by hundreds of AI researchers, 2023',
    idea='AI is getting better fast, and many of the people building it think it could go very badly. This week is about why getting AI to do what we actually want is hard, the difference between people misusing AI and AI pursuing the wrong goals, and the case that the worry is overblown.',
    words=[
        ('Alignment', 'Getting an AI system to do what we actually want, not just what we literally asked for.'),
        ('Artificial general intelligence', 'AI that can do most of the things a person can do, across many fields. Often shortened to AGI.'),
        ('Misuse', 'People deliberately using AI to cause harm, like building weapons or running scams.'),
        ('Misalignment', 'An AI system pursuing goals its makers didn’t intend, even when nobody is trying to misuse it.'),
    ],
    must=[
        V('5KVDDfAkRgc', 'We’re not ready for superintelligence', 'AI in Context (80,000 Hours)', 34,
          'A scenario of how the next few years of AI could play out, and what could go wrong.'),
        R('Statement on AI Risk', 'Center for AI Safety', 1, 'https://safe.ai/work/statement-on-ai-risk', 'ai-cais',
          'One sentence, and the long list of AI researchers and lab leaders who signed it.'),
        R('The risks of advanced AI', '80,000 Hours', 3,
          'https://80000hours.org/problem-profiles/artificial-intelligence/', 's4-ai',
          'Why some people think this could be the most important problem of our time.',
          extra='Just read the introduction and the summary at the top, down to the first big heading. The rest is long.',
          mins_text='3 min, just the summary'),
        R('AI as normal technology', 'Arvind Narayanan and Sayash Kapoor', 3,
          'https://knightcolumbia.org/content/ai-as-normal-technology', 'ai-normal',
          'The sceptical case: AI is powerful, but it will change the world slowly, like electricity did.',
          extra='Read the introduction, up to the heading “Part I: The Speed of Progress”.',
          mins_text='3 min, just the intro'),
    ],
    check=['Explain the difference between misuse and misalignment.',
           'Give one reason AI researchers think aligning AI is hard.',
           'State the strongest argument that the worry is overblown.'],
    try_=('Make a forecast',
          'Write down two things: your gut estimate of the chance that advanced AI goes very badly this century, as a percentage, and one piece of evidence that would change your mind. Keep it somewhere safe. We’ll come back to it in Week 7.', 5),
    more=[
        V('pYXy-A4siMw', 'Intro to AI safety, remastered', 'Rob Miles', 18, ''),
        R('Why AI alignment could be hard with modern deep learning', 'Ajeya Cotra, Cold Takes', 18,
          'https://www.cold-takes.com/why-ai-alignment-could-be-hard-with-modern-deep-learning/', 'ai-cotra'),
        R('AI 2027', 'Daniel Kokotajlo and others', 60, 'https://ai-2027.com/', 'ai-2027',
          mins_text='A long read'),
        R('BlueDot Impact', 'BlueDot Impact', None, 'https://bluedot.org/', 'ai-bluedot', kind='Website',
          note='Free online courses on AI safety, with discussion groups.'),
    ],
),
dict(
    n=5, week=5, part=1, slug='fellowship-session-5.html', poster='f5-long-view',
    title='The Long View',
    q='What do we owe people who haven’t been born yet?',
    quote='If we drop the baton, succumbing to an existential catastrophe, we would fail our ancestors in a multitude of ways.',
    quote_by='Toby Ord, The Precipice',
    idea='If humanity makes it, almost everyone who will ever live hasn’t been born yet. This week we look at the risks that could cut that future short, from engineered pandemics to nuclear war, building on last week, and at the case for and against putting the long-term future first.',
    words=[
        ('Existential risk', 'A risk that could wipe out humanity, or permanently ruin its future.'),
        ('Longtermism', 'The view that making the long-term future go well is one of the most important things we can do today.'),
        ('Anthropogenic risk', 'A risk caused by people, like nuclear war or an engineered pandemic, rather than by nature.'),
        ('Hinge of history', 'The idea that we might be living at an unusually important moment for how the future goes.'),
    ],
    must=[
        V('LEENEFaVUzU', 'The last human: a glimpse into the far future', 'Kurzgesagt', 13,
          'How many people could ever live? Probably far more than you think.'),
        R('Why, despite global progress, humanity is probably facing its most dangerous time ever', 'Benjamin Todd, 80,000 Hours', 18,
          'https://80000hours.org/articles/existential-risks/', 's4-xrisk',
          'From asteroids to AI: how big the risks are, and why reducing them might matter so much.',
          extra='Read from the start up to the heading “Why these risks are some of the most neglected global issues”.'),
        R('Why I am probably not a longtermist', 'Denise Melchin, EA Forum', 11,
          FORUM + 'Jxfq6xCP9ZoTBFewA/why-i-am-probably-not-a-longtermist', 's4-melchin',
          'A thoughtful case for focusing on people alive today.'),
    ],
    check=['Explain what an existential risk is, and give two examples other than AI.',
           'State the core argument of longtermism in one or two sentences.',
           'Give one reason someone might reject longtermism.'],
    try_=('Now or later?',
          'You can save 100 people today, but only by burying toxic waste that will leak and kill thousands of people in 200 years. Do you do it? Write your answer in two or three sentences. Then say whether it changes if the leak happens in 2,000 years instead, and why.', 10),
    more=[
        R('Preventing catastrophic pandemics', '80,000 Hours', 28,
          'https://80000hours.org/problem-profiles/preventing-catastrophic-pandemics/', 's4-pandemic',
          mins_text='Start with the summary'),
        R('The Precipice revisited', 'Toby Ord', 22, 'https://www.tobyord.com/writing/the-precipice-revisited', 's4-precipice'),
        R('This can’t go on', 'Holden Karnofsky, Cold Takes', 10, 'https://www.cold-takes.com/this-cant-go-on/', 's4-cantgoon'),
    ],
),
dict(
    n=6, week=7, part=2, slug='fellowship-session-6.html', poster='f6-what-might-we-be-missing',
    title='What Might We Be Missing?',
    q='What if effective altruism is wrong?',
    quote='Engaging with critics is hard. They tell us that we are wrong, and that we are behaving badly. […] Argumentative engagement with critics is essential to the effective altruist project.',
    quote_by='David Thorstad, Reflective Altruism',
    idea='Now that you’ve seen the core ideas, it’s time to push back. This week is about the strongest criticisms of effective altruism, forming your own views before deferring to anyone, and changing your mind by the right amount.',
    words=[
        ('Independent impression', 'What you’d believe from your own reasoning alone, before taking other people’s opinions into account.'),
        ('Deference', 'Going along with someone else’s view because you trust their judgement.'),
        ('Bayesian updating', 'Changing how confident you are by an amount that matches how strong the new evidence is.'),
        ('Maximisation', 'Trying to do the most good possible, not just some good. Powerful, and risky when taken too far.'),
    ],
    must=[
        R('Independent impressions', 'Michael Aird, EA Forum', 2, FORUM + '2WS3i7eY4CdLH99eg/independent-impressions', 's5-indep',
          'Why it helps to keep track of what you think, separately from what you’ve been told.'),
        R('EA is about maximization, and maximization is perilous', 'Holden Karnofsky, EA Forum', 8,
          FORUM + 'T975ydo3mx8onH3iS/ea-is-about-maximization-and-maximization-is-perilous', 's5-max',
          'A leading EA figure on what can go wrong when you try to do the most good.'),
        R('Notes on effective altruism', 'Michael Nielsen', 30, 'https://michaelnotebook.com/eanotes/', 's5-nielsen',
          'An outsider’s mix of admiration and serious criticism.'),
        V('HZGCoVF3YvM', 'Bayes’ theorem, the geometry of changing beliefs', '3Blue1Brown', 15,
          'How much should new evidence change your mind? A beautiful visual answer.'),
    ],
    check=['Explain the difference between an independent impression and deferring to someone.',
           'Describe why trying to maximise can be dangerous.',
           'Explain Bayesian updating in plain words: changing your mind by the right amount.'],
    try_=('An honest assessment',
          'Write down what you think effective altruism gets right, what it gets wrong, and the criticism you find most convincing. Then look back at your AI estimate from Week 4: would you change it now? Bring your notes.', 15),
    more=[
        R('The deaths of effective altruism', 'Leif Wenar, Wired', 33,
          'https://www.wired.com/story/deaths-of-effective-altruism/', 's5-wenar',
          'A harsh outside critique. Worth reading next to the defence beside it.'),
        R('In continued defense of effective altruism', 'Scott Alexander, Astral Codex Ten', 13,
          'https://www.astralcodexten.com/p/in-continued-defense-of-effective', 's5-scott',
          'What EA has achieved, written after its worst year.'),
        R('Big list of cause candidates', 'Nuño Sempere, EA Forum', 10,
          FORUM + 'SCqRu6shoa8ySvRAa/big-list-of-cause-candidates', 's5-biglist', mins_text='Skim it'),
    ],
),
dict(
    n=7, week=8, part=2, slug='fellowship-session-7.html', poster='f7-putting-it-into-practice',
    title='Putting It into Practice',
    q='You’ll spend around 80,000 hours working. What should they be for?',
    quote='When you make a decision, be clear with yourself about which goals you’re pursuing. You don’t have to argue that your choice is the best way of improving the world if that isn’t actually the goal.',
    quote_by='Julia Wise',
    idea='The last session is about what you might actually do with your degree, your career, your donations and your time. We’ll finish by going round the group with everyone’s next step. Nobody expects a full plan. One good next step is plenty.',
    words=[
        ('Personal fit', 'How good you’d be at something, which matters a lot for how much good you can do in it.'),
        ('Career capital', 'Skills, connections and credentials that help you do more good later on.'),
        ('Counterfactual impact', 'The difference you make compared with what would have happened anyway.'),
        ('Effective giving', 'Donating where the evidence says your money will do the most good.'),
    ],
    must=[
        R('The 80,000 Hours career guide in one minute', '80,000 Hours', 3, 'https://80000hours.org/career-guide/summary/', 's6-summary',
          'A whole book of career advice, boiled down.'),
        V('GOH0g_xJNHs', 'Can one person make a difference?', '80,000 Hours', 8,
          'How much good one career can do, in numbers.'),
        R('College advice', '80,000 Hours', 13, 'https://80000hours.org/articles/college-advice/', 's6-college',
          'What to focus on while you’re still at uni.'),
        R('You have more than one goal, and that’s fine', 'Julia Wise, EA Forum', 5,
          FORUM + 'zu28unKfTHoxRWpGn/you-have-more-than-one-goal-and-that-s-fine', 's6-goals',
          'You don’t have to optimise every part of your life for impact.'),
    ],
    check=['Explain what personal fit and career capital mean.',
           'Explain why your impact is the difference you make compared with what would have happened anyway.',
           'Name one option for your career, your giving and your time that you could actually try.'],
    try_=('Your next step',
          'Pick one: your career, your giving or your time. Write down one concrete thing you could do in the next month, like booking a careers chat, trying the student pledge or coming to another event. “Not yet” is fine too, but write one line on why. We’ll go round the group with these.', 10),
    more=[
        R('The 10% Pledge', 'Giving What We Can', None, 'https://www.givingwhatwecan.org/pledge', 's6-pledge', kind='Website',
          note='Students usually give 1% of their spending money while they study.'),
        R('Effective Thesis', 'Effective Thesis', None, 'https://effectivethesis.org/', 's6-thesis', kind='Website',
          note='Free help choosing a thesis topic that matters.'),
        R('EA Opportunities Board', 'Centre for Effective Altruism', None, 'https://www.effectivealtruism.org/opportunities', 's6-opps', kind='Website',
          note='Internships, fellowships and jobs, many open to students.'),
        R('EAGxAustralasia', 'Effective Altruism Australia', None, 'https://effectivealtruism.org.au/eagx/', 's6-eagx', kind='Event',
          note='The yearly EA conference for Australia and New Zealand.'),
    ],
),
]

# sanity checks for the user's rules
for s in SESSIONS:
    must_min = sum(i['mins'] for i in s['must'])
    links = len(s['must']) + len(s['more'])
    vids = sum(1 for i in s['must'] + s['more'] if i['kind'] == 'Video')
    assert len(s['must']) <= 4, s['title']
    assert links <= 8, s['title']
    assert must_min <= 60, (s['title'], must_min)
    assert 1 <= vids <= 2, (s['title'], vids)
    s['must_min'] = must_min


# 14 Dec 2026: the user took the session pages off the site until they finish them. While False, no
# fellowship-session-N.html is built, the session cards on fellowship.html are not links and the events/home
# fellowship boxes point at fellowship.html. Set True to bring them back.
SESSION_PAGES = False
