"""A small made-up internet for the OSINT exercises, shown in a frame: Doomscry (a search engine), Hearsay (a social network), Glimpse
(photos), The Haasenstadt Courier (a newspaper) and CrownAdvisor (reviews). Nobody in it is real."""
import html
import re
from urllib.parse import quote

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PEOPLE = {"janaholt": ("Jana Holt", "Bridge walker. Bird watcher. Bad singer."), "oskarwolk": ("Oskar Wolk", "Farmer’s son. Goat person."),
          "paveldren": ("Pavel Dren", "Nights are for music. Days are for soup now."), "rudi_b": ("Rudi Berg", "Soup critic. Unpaid."),
          "lenka.s": ("Lenka Sova", "Mittelburg and back, every day. I know every cow on the way."), "mirakoval": ("Mira Koval", "Baker at Koval’s Bakery. Bread, cats, more bread."),
          "hanna.v": ("Hanna Vesely", "Teacher. I share what I like."), "ilsavarga": ("Ilsa Varga", "Lives in Haasenstadt. Maps and old stamps."),
          "vik.rides": ("Viktor Maly", "Deliveries. In rain, or in more rain."), "jakub.m": ("Jakub Moravec", "New flat, new view, same cat."),
          "brann": ("Corporal Brann", "Castle guard. Third watch. Do not ask about the moat.")}
POSTS = [  # who, day, time, words, photo
    ("rudi_b", 6, "13:10", "Sunday soup at home. My own. I’m not allowed to rate it, says my wife. 4/10.", "sad-spoon"),
    ("janaholt", 6, "19:20", "Choir practice. They asked me to move my lips only.", ""),
    ("ilsavarga", 6, "10:00", "Twenty years in this town and I still get lost behind the mill.", ""),
    ("paveldren", 5, "23:15", "Played until eleven. The neighbours clapped, with a broom, against the ceiling.", ""),
    ("rudi_b", 5, "21:40", "The Gilded Goat’s new soup: 7/10. The bread saved it.", ""),
    ("jakub.m", 5, "12:50", "Built a shelf. It holds one book and my breath.", ""),
    ("rudi_b", 4, "19:05", "Dinner at the Copper Kettle. Best soup in town, I said it.", ""),
    ("oskarwolk", 4, "09:12", "Has anyone seen Bramble? Small white goat, one horn, eats letters. Last seen near the bakery.", "goat"),
    ("janaholt", 4, "08:05", "Saw a heron stand still for an hour. Best colleague I ever had.", ""),
    ("brann", 3, "23:50", "Quiet night on the walls. Two owls, one Doombot, no Fantastic Four.", ""),
    ("vik.rides", 3, "20:10", "The customer wrote “ring twice”. The door has no bell, it has a gargoyle. I rang the gargoyle twice.", ""),
    ("paveldren", 3, "17:30", "First day at the new job! Free soup for staff. Best boss in Haasenstadt. Photos on my Glimpse.", ""),
    ("ilsavarga", 3, "11:00", "Found a stamp with Doom’s face on it, upside down. The seller ran.", "stamp"),
    ("lenka.s", 3, "07:02", "So windy the singing birds have left. The 07:10 was on time anyway.", ""),
    ("oskarwolk", 2, "22:10", "Who sings on the bridge every night? Please stop. The goats can’t sleep.", ""),
    ("hanna.v", 2, "13:00", "Lunch at the Gilded Goat with the whole staff room. Nobody talked about school. Heaven.", ""),
    ("lenka.s", 2, "08:30", "The wind sings, the bridge sings, the kettle sings. Everybody sings here except me. Wind, please stop. Bridge, please stop.", ""),
    ("mirakoval", 2, "06:30", "Bread for the bridge painters this morning. They ate it standing on the bridge.", "painters"),
    ("paveldren", 1, "21:10", "Quit the mill today. Something new on Thursday.", ""),
    ("vik.rides", 1, "18:25", "Delivered a pizza to Haasen Castle. 400 steps. No tip, but he said it was adequate.", "pizza"),
    ("rudi_b", 1, "12:05", "The wind on the bridge took my hat. The soup was still good.", ""),
    ("janaholt", 1, "07:40", "The new bridge sings in the wind at dawn. Nobody believes me. Go and listen.", ""),
    ("jakub.m", 0, "20:15", "My cat sings when the wind blows. Badly. In the old bridge’s key.", ""),
    ("hanna.v", 0, "16:00", "They are painting the old bridge green. Again. Who decides these things?", ""),
    ("mirakoval", 0, "13:15", "Somebody ordered 900 rolls “for a small meeting with himself”.", ""),
    ("oskarwolk", 0, "05:50", "Father says I should get up earlier. I said it is already yesterday’s tomorrow. Now I do the turnips.", "turnip"),
]
PHOTOS = [  # who, photo, title, day, time, place, camera, words
    ("paveldren", "apron", "Day one, apron on", 3, "17:25", "The Copper Kettle, Market Square, Haasenstadt", "Doomfone 9", "Look at that soup pot."),
    ("mirakoval", "painters", "Breakfast on the bridge", 2, "06:28", "The old bridge, Haasenstadt", "Doomfone 12", "Eleven rolls, four painters."),
    ("vik.rides", "pizza", "Step 400 of 400", 1, "18:20", "Haasen Castle, the front door", "Doomfone 7", "It was still warm. I was not."),
    ("ilsavarga", "stamp", "Upside down", 3, "10:51", "(the owner switched the place off)", "Doomfone 12", "Worth nothing. Worth everything."),
]
NEWS = [  # day, title, words
    (6, "Sunday: nothing happened", "Doom rested. So did we."),
    (3, "The market moves to the river", "From Saturday the market stands by the river. The council decided it on Wednesday night, behind closed doors."),
    (2, "Cat promoted", "The cat of Koval’s Bakery is now Inspector of Bread. He has refused two loaves and slept on a third."),
    (1, "The old bridge gets a new coat", "Green, like the last one. The painter Otto Grell and his two sons paint the old bridge until Friday, if the wind lets them."),
]
PLACES = {"the-copper-kettle": ("The Copper Kettle", "Café on Market Square. Open 08:00 to 22:00, every day.", ["Best soup in town. The new waiter sings.", "Open late, which is rare here."]),
          "the-gilded-goat": ("The Gilded Goat", "Inn behind the bridge. Closed when the goat is tired.", ["The goat on the sign looks hungrier than me.", "Ask for the bread."])}

esc = html.escape


def first_name(who):
    return PEOPLE[who][0]


# every page of this internet: address -> (website, title, words for the search, picture)
PAGES = {}
for _who, (_name, _bio) in PEOPLE.items():
    PAGES[f"hearsay/{_who}"] = ("hearsay.lv", f"{_name} (@{_who})", _bio, "")
for _n, (_who, _day, _time, _words, _pic) in enumerate(POSTS):
    PAGES[f"hearsay/post/{_n}"] = ("hearsay.lv", f"{first_name(_who)} on Hearsay", _words, "")
for _n, (_who, _pic, _title, _day, _time, _place, _cam, _words) in enumerate(PHOTOS):
    PAGES[f"glimpse/{_n}"] = ("glimpse.lv", f"{_title}, a photo by {first_name(_who)}", _words, _pic)
for _n, (_day, _title, _words) in enumerate(NEWS):
    PAGES[f"courier/{_n}"] = ("courier.lv", _title, _words, "")
for _slug, (_name, _what, _reviews) in PLACES.items():
    PAGES[f"crowns/{_slug}"] = ("crownadvisor.lv", f"{_name}: reviews", " ".join([_what, *_reviews]), "")


def search(q):
    """[address]: words, "exact words", site:name and -word, as on a real search engine."""
    q = q.translate(str.maketrans("“”„«»", '"""""')).lower()[:200]
    exact = [w.strip() for w in re.findall(r'"([^"]+)"?', q) if w.strip()]
    rest = re.sub(r'"[^"]*"?', " ", q).split()
    sites = [w[5:] for w in rest if w.startswith("site:") and w[5:]]
    without = [w[1:] for w in rest if w.startswith("-") and w[1:]]
    words = [w.strip(".,!?@()") for w in rest if not w.startswith(("-", "site:"))]
    words = [w for w in words if w]
    found = []
    for n, (at, (site, title, text, _)) in enumerate(PAGES.items()):
        all_ = f"{title} {text}".lower()
        have = re.findall(r"[\w’']+", all_)
        if any(e not in all_ for e in exact) or any(w in have for w in without) or (sites and not any(s in site for s in sites)):
            continue
        hits = sum(3 * (have.count(w) > 0) + have.count(w) if len(w) > 2 else .1 * (w in have) for w in words)  # small words count for little
        if (words and hits < 1 and not exact) or not (words or exact or sites):
            continue
        found.append((-hits - 2 * (words != [] and all(w in title.lower() for w in words)), n, at))
    return [at for *_, at in sorted(found)]


def bold(text, q):
    out = esc(text)
    for w in sorted({w for w in re.findall(r"[\w’]{3,}", q.lower()) if w != "site"}, key=len, reverse=True)[:8]:
        out = re.sub(rf"(?i)\b({re.escape(w)})\b(?![^<]*>)", r"<b>\1</b>", out)
    return out


def shell(site, body, cls):
    """One page in the frame. data-at is what the frame's address bar shows."""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(site)}</title>'
            f'<link rel="stylesheet" href="/static/net.css"></head><body class="{cls}" data-at="{esc(site)}">{body}</body></html>')


def bar(name, line, home):
    return f'<header><a class="logo" href="{home}">{name}</a><span>{line}</span><a class="find" href="/net">Search with Doomscry</a></header>'


def post(n, link=True):
    who, day, time, words, pic = POSTS[n]
    when = f'<a href="/net/hearsay/post/{n}">{DAYS[day]}, {time}</a>' if link else f"{DAYS[day]}, {time}"
    img = f'<img src="/static/photo-{pic}.webp" alt="" loading="lazy">' if pic else ""
    more = '<p><a href="/net/glimpse/by/paveldren">glimpse.lv/paveldren</a></p>' if "my Glimpse" in words else ""
    return f'<article><p class="who"><a href="/net/hearsay/{who}">{first_name(who)}</a> <small>@{who} · {when}</small></p><p>{esc(words)}</p>{more}{img}</article>'


def page(path, q):
    """The page at this address of the small internet, or None."""
    path = path.strip("/")
    if not path:
        box = f'<form action="/net" class="{"top" if q else "middle"}"><a class="eye" href="/net">Doomscry</a><input name="q" value="{esc(q)}" aria-label="Search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="200"><button>Search</button></form>'
        if not q:
            return shell("doomscry.lv", box + '<p class="tricks"><b>"two words"</b> exactly these words &nbsp; <b>site:courier</b> only this website &nbsp; <b>-goat</b> without this word</p>', "scry")
        found = search(q)
        rows = "".join(f'<li><small>{PAGES[at][0]}</small><a href="/net/{at}">{esc(PAGES[at][1])}</a><p>{bold(PAGES[at][2], q)}</p></li>' for at in found[:30])
        count = f"{len(found)} page{'s' if len(found) != 1 else ''}" if found else "Nothing. Doom sees no such page."
        return shell(f"doomscry.lv/?q={quote(q)}", f'{box}<p class="count">{count}</p><ol>{rows}</ol>', "scry")
    site, _, rest = path.partition("/")
    if site == "hearsay":
        top = bar("Hearsay", "What people say. Mostly.", "/net/hearsay")
        if not rest:
            return shell("hearsay.lv", top + "".join(post(n) for n in range(len(POSTS))), "hear")
        if rest in PEOPLE:
            name, bio = PEOPLE[rest]
            mine = "".join(post(n) for n, p in enumerate(POSTS) if p[0] == rest)
            return shell(f"hearsay.lv/{rest}", f'{top}<section class="me"><h1>{name}</h1><p>@{rest}</p><p>{esc(bio)}</p></section>{mine}', "hear")
        n = rest[5:] if rest.startswith("post/") else ""
        if n.isdigit() and int(n) < len(POSTS):
            return shell(f"hearsay.lv/{POSTS[int(n)][0]}/{n}", top + post(int(n), False), "hear")
    if site == "glimpse":
        top = bar("Glimpse", "Photos, and what the camera wrote down", "/net/glimpse")
        tiles = lambda who: "".join(f'<a href="/net/glimpse/{n}"><img src="/static/photo-{p[1]}.webp" alt="{esc(p[2])}"><span>{esc(p[2])}</span></a>' for n, p in enumerate(PHOTOS) if who in ("", p[0]))
        who = rest[3:] if rest.startswith("by/") else ""
        if not rest or any(p[0] == who for p in PHOTOS):
            return shell(f"glimpse.lv/{who}", f'{top}{f"<h1>Photos by {first_name(who)}</h1>" if who else ""}<div class="tiles">{tiles(who)}</div>', "glim")
        if rest.isdigit() and int(rest) < len(PHOTOS):
            who, pic, title, day, time, place, cam, words = PHOTOS[int(rest)]
            return shell(f"glimpse.lv/{who}/{rest}", f'''{top}<figure><img src="/static/photo-{pic}.webp" alt="{esc(title)}"><figcaption><h1>{esc(title)}</h1>
<p>by <a href="/net/glimpse/by/{who}">{first_name(who)}</a></p><p>{esc(words)}</p><details><summary>Photo info</summary><dl><dt>Taken</dt><dd>{DAYS[day]}, {time}</dd><dt>Camera</dt><dd>{cam}</dd><dt>Place</dt><dd>{esc(place)}</dd></dl></details></figcaption></figure>''', "glim")
    if site == "courier" and (not rest or rest.isdigit() and int(rest) < len(NEWS)):
        shown = NEWS if not rest else [NEWS[int(rest)]]
        return shell(f"courier.lv/{rest}", bar("The Haasenstadt Courier", "Printed at 06:00", "/net/courier") + "".join(f"<article><small>{DAYS[d]} edition</small><h1>{esc(t)}</h1><p>{esc(w)}</p></article>" for d, t, w in shown), "cour")
    if site == "crowns" and rest in PLACES:
        name, what, reviews = PLACES[rest]
        return shell(f"crownadvisor.lv/{rest}", bar("CrownAdvisor", "Five crowns or the dungeon", f"/net/crowns/{rest}") + f"<article><h1>{name}</h1><p>{esc(what)}</p>" + "".join(f"<blockquote>{esc(r)}</blockquote>" for r in reviews) + "</article>", "crown")
    return None
