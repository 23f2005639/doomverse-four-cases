#!/usr/bin/env python3
"""Four Cases: the website for one hour of web, crypto, forensics and OSINT. It needs Python 3.8 or newer and nothing else: no internet,
no installation.

    python3 start.py                 start it, on port 8080
    python3 start.py --port 9000     on another port
    python3 start.py --address IP    when it guesses the wrong address of this computer

What students play with is in rooms.py, what they read is in exercises.py. This file only serves the pages."""
import argparse
import html
import json
import re
import secrets
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

import internet
import rooms
import terminal
from exercises import BY, CLOSING, EXERCISES, OPENING, TOPICS, plan

HERE = Path(__file__).parent
TYPES = {".css": "text/css", ".js": "text/javascript", ".webp": "image/webp", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".txt": "text/plain"}
STATIC = {f"/static/{p.name}": (p.read_bytes(), TYPES.get(p.suffix, "application/octet-stream")) for p in (HERE / "static").iterdir()}
STATIC.update({f"/files/{n}": (d, "application/octet-stream") for n, d in terminal.FILES.items()})
CORE = [e for e in EXERCISES if e["minutes"]]
LOCK = threading.Lock()
VISITORS = {}  # cookie -> what the website remembers about one visitor, until it stops
SHOWN = set()  # the exercises whose steps the teacher has shown to everybody
esc = html.escape


def teacher_code():
    """The teacher's secret address. It is kept in a file, so it stays the same after a restart."""
    f = HERE / ".teacher-code"
    if not f.exists():
        f.write_text(secrets.token_hex(4))
    return f.read_text().strip()


CODE = teacher_code()


def visitor(key):
    """(cookie, memory) of this visitor; a new one if the cookie is unknown."""
    with LOCK:
        if key not in VISITORS:
            if len(VISITORS) >= 3000:  # shortcut: the oldest visitors are forgotten, raise it for more than a few hundred people
                for old in sorted(VISITORS, key=lambda k: VISITORS[k]["seen"])[:500]:
                    del VISITORS[old]
            key = secrets.token_urlsafe(12)
            VISITORS[key] = {"seen": 0, "here": False, "solved": set(), "passwords": {}}
        VISITORS[key]["seen"] = time.time()
        return key, VISITORS[key]


def counts():
    """(how many visitors solved each exercise, how many are here now)"""
    with LOCK:
        all_ = list(VISITORS.values())
    return {e["slug"]: sum(e["slug"] in v["solved"] for v in all_) for e in EXERCISES}, sum(v["here"] and time.time() - v["seen"] < 25 for v in all_)


# ---------------------------------------------------------------- pages
EMBLEM = ('<svg class="emblem" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor"><circle cx="32" cy="32" r="30" stroke-width="2"/><circle cx="32" cy="32" r="26.5" stroke-width="3" stroke-dasharray="3 10.9"/>'
          '<circle cx="32" cy="32" r="22.5" stroke-width="1.5"/><path d="M32 10v12M32 42v12" stroke-width="5" stroke-dasharray="1.6 1.2"/><path d="M10 32h9M45 32h9" stroke-width="2"/>'
          '<path d="M19 22h26v20H19z" stroke-width="2"/><path d="M24 27h7v10h-7zM33 27h7v10h-7z" fill="currentColor"/></svg>')


def marks(text):
    """`code`, **bold**, *slanted* in our own texts."""
    codes = []
    text = re.sub(r"`([^`]+)`", lambda m: codes.append(m[1]) or f"\0{len(codes) - 1}\0", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(text, quote=False)))
    return re.sub("\0(\\d+)\0", lambda m: f"<code>{esc(codes[int(m[1])])}</code>", text)


def frame(title, body, r, cls="", slug=""):
    solved = r.me["solved"]
    nav = "".join(f'<li{" class=now" if slug and BY[slug]["topic"] == t else ""}><span>{TOPICS[t][0]}</span>' + "".join(
        f'<a href="/{e["slug"]}" class="{"done " if e["slug"] in solved else ""}{"now " if e["slug"] == slug else ""}{"extra" if not e["minutes"] else ""}" title="{esc(e["title"])}"><i>{esc(e["title"])}</i></a>'
        for e in EXERCISES if e["topic"] == t) + "</li>" for t in TOPICS)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{esc(title)} · Four Cases</title>
<link rel="icon" href="/static/medal-web.webp"><link rel="stylesheet" href="/static/site.css"><script src="/static/site.js" defer></script></head><body class="{cls}" data-slug="{slug}">
<header class="head"><a class="word" href="/">{EMBLEM}Four Cases</a><ul class="dots" aria-label="The exercises">{nav}</ul></header>
<main>{body}</main>
<footer><p>Practice only. Nobody in here is real, and nothing in here can break. Outside of here, ask first: without permission it is a crime.</p><p>A student event. Not affiliated with or endorsed by Marvel, Disney or Google.</p></footer></body></html>"""


def home(r):
    solved = r.me["solved"]
    n = min(12, sum(e["slug"] in solved for e in EXERCISES))
    rows = ""
    for t, (name, line, _) in TOPICS.items():
        items = "".join(f'<li{" class=done" if e["slug"] in solved else ""}><a href="/{e["slug"]}">{esc(e["title"])}</a> <span>{esc(e["kind"])}</span>{"" if e["minutes"] else " <em>for the fast ones</em>"}</li>' for e in EXERCISES if e["topic"] == t)
        rows += f'<section class="case"><img src="/static/medal-{t}.webp" alt="" width="104" height="104"><div><h2>{name}</h2><p>{esc(line)}</p></div><ol>{items}</ol></section>'
    words = ["Doom’s mask is broken. Every exercise you solve brings back a piece.", "He is looking for the rest of his face.", "He can almost see you.", "The mask is whole. He knows your name now."]
    first = next((e["slug"] for e in EXERCISES if e["minutes"] and e["slug"] not in solved), "vault")
    return frame("One hour", f"""<section class="hero"><img class="mask" src="/static/mask-{n}.webp" alt="Doom’s mask, {n} of 12 pieces"><div><h1>Four cases.<br>One hour.</h1>
<p class="lede">Web, crypto, forensics, OSINT. In each one, somebody found what should have stayed hidden. Now you do it.</p><p><a class="btn" href="/{first}">{"Begin" if not solved else "Go on"}</a></p>
<p class="small">{words[0 if n < 4 else 1 if n < 8 else 2 if n < 12 else 3]}</p></div></section><div class="cases">{rows}</div>""", r, "home")


def lesson(slug, r):
    e = BY[slug]
    room, done = rooms.ROOMS[slug](r)
    if done:
        r.solve(slug)
    group = [x for x in EXERCISES if x["topic"] == e["topic"]]
    line = CORE if e["minutes"] else EXERCISES
    at = line.index(e)
    after = line[at + 1] if at + 1 < len(line) else None
    before = line[at - 1] if at else None
    links = (f'<a href="/{before["slug"]}">← {esc(before["title"])}</a>' if before else "<span></span>") + (f'<a href="/{after["slug"]}">{esc(after["title"])} →</a>' if after else '<a href="/">That was the hour. Look at the mask →</a>')
    letter = f"""<aside class="letter"><p>{marks(e["ask"])}</p><p><b>Try this first.</b> {marks(e["try_"])}</p>
<details><summary>Give me a hint</summary><p>{marks(e["hint"])}</p></details><div id="steps" hidden></div><p class="count" id="count" hidden></p></aside>"""
    return frame(e["title"], f"""<p class="where">{TOPICS[e["topic"]][0]}, {group.index(e) + 1} of {len(group)}{"" if e["minutes"] else ", for the fast ones"}</p><h1>{esc(e["title"])}</h1><div id="won">{won(slug) if done else ""}</div>
<div class="two">{letter}<div class="room">{room}</div></div><nav class="next">{links}</nav>""", r, "lesson", slug)


def won(slug):
    e = BY[slug]
    shown = f'<p class="flag">{rooms.flag(slug)}</p><p class="small">This is a <b>flag</b>: the proof that you got in. In the competition, you hand it in for points.</p>' if e.get("flag") else ""
    fix = f"<p><b>How to repair it:</b> {marks(e['fix'])}</p>" if e["fix"] else ""
    return f'<section class="won"><p class="lede">{rooms.WIN[slug]}</p>{shown}{fix}</section>'


def steps(slug):
    return "<h2>Step by step</h2><ol>" + "".join(f"<li>{marks(s)}</li>" for s in BY[slug]["steps"]) + "</ol>"


def join(r):
    """For the projector: the address, big, and a QR code for phones."""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Come in · Four Cases</title><link rel="stylesheet" href="/static/site.css">
<script src="/static/qrcode.js"></script><script src="/static/site.js" defer></script></head><body class="join"><main><div><h1>Come in.</h1><ol><li>Join the Wi-Fi of the class.</li><li>Phone says “no internet”? Stay connected. That is right.</li><li>Scan this, or type:</li></ol>
<p class="address">{esc(ADDRESS)}</p><p class="small"><b id="here">0</b> here now</p></div><div id="qr" data-text="{esc(ADDRESS)}"></div></main></body></html>"""


def teacher(r):
    solved, here = counts()
    out, was = "", ""
    when = {slug: (a, b) for slug, a, b in plan()}
    for e in EXERCISES:
        s, topic = e["slug"], e["topic"]
        if topic != was:
            out += f'<section class="story"><h2>{TOPICS[topic][0]}</h2><p><b>Open with:</b> {esc(TOPICS[topic][2])}</p></section>'
            was = topic
        a, b = when.get(s, ("", ""))
        same = f' Also in the Academy: {e["academy"]}.' if e["academy"] else ""
        out += f"""<section class="plan" id="{s}" data-from="{a}" data-to="{b}"><header><b>{f"{a} to {b} min" if e["minutes"] else "extra"}</b><h3><a href="/{s}" target="class">{esc(e["title"])}</a></h3><span>{esc(e["kind"])}</span><span><b data-solved="{s}">{solved[s]}</b> solved it</span></header>
<p><b>Say:</b> {marks(e["say"])}</p>{steps(s)}{f"<p><b>The repair:</b> {marks(e['fix'])}</p>" if e["fix"] else ""}<p class="small">Their task: {marks(e["ask"])}{same}</p>
<button class="btn dark" type="button" data-show="{s}" aria-pressed="{"true" if s in SHOWN else "false"}">{"Hide the steps again" if s in SHOWN else "Show the steps to everybody"}</button></section>"""
    end = when["photo"][1]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Teacher · Four Cases</title><link rel="stylesheet" href="/static/site.css"><script src="/static/site.js" defer></script></head>
<body class="teacher"><header class="clock"><p><b id="minute">Not started</b> <span id="should"></span></p><p><b id="here">{here}</b> here now</p><button class="btn" type="button" id="start">Start the hour</button></header><main><h1>Your hour</h1>
<p class="lede">Only you see this page. Keep it on your phone, and show the normal website on the projector. All the solutions are here.</p>
<section class="story"><h2>Before they come</h2><p>Put <a href="/join" target="class">the page with the QR code</a> on the projector. Then, for each exercise: tell it, let them try, and after half of the time show it on the big screen yourself. “Show the steps to everybody” puts the solution on every screen, for those who are stuck.</p></section>
<section class="plan" data-from="0" data-to="{OPENING}"><header><b>0 to {OPENING} min</b><h3>The opening</h3></header><p><b>Say:</b> Four true stories. In each one, somebody looked longer than the others at something that everybody had in front of them. One rule: with permission this is a job, without permission it is a crime. This website gives you permission. Our college website does not.</p></section>
{out}<section class="plan" data-from="{end}" data-to="{end + CLOSING}"><header><b>{end} to {end + CLOSING} min</b><h3>The closing</h3></header><p><b>Say:</b> What do you do first? A strange file: <code>file</code>. A text of nonsense: encoding, cipher or hash? A number in an address: change it. A photo: photo info. You know the first move now, in all four. The rest is in the Academy.</p></section>
<section class="story"><h2>When something goes wrong</h2><ul><li><b>A phone can’t open the page:</b> it left the Wi-Fi, because it has no internet. Switch off mobile data and join again.</li><li><b>Nobody can open it:</b> look at the window where the website runs. It shows the other addresses of this computer.</li><li><b>Running late?</b> Leave out The last voice first, then Exact words.</li></ul></section></main></body></html>"""


# ---------------------------------------------------------------- answers
def plain(text):
    text = re.sub(r"^practice\{(.*)\}$", r"\1", text.strip().lower().translate(rooms.STRAIGHT))
    return re.sub(r"[\s.,!?'\"]+", "", text)


def check(slug, said):
    """(right, what to say)"""
    e = BY[slug]
    if not e["answer"]:
        return False, ""
    if slug == "which":
        good = sum(a == b for a, b in zip(said, e["answer"]))
        return good == 4 and len(said) == 4, f"{good} of 4 are right."
    right = e["answer"] if isinstance(e["answer"], list) else [e["answer"]]
    if plain(said) in map(plain, right):
        return True, ""
    if slug == "shift":
        return False, "Is that a sentence? Turn on."
    return False, next((v for k, v in e["near"].items() if plain(k) == plain(said)), "Not this one. Look again.")


class Visit(BaseHTTPRequestHandler):
    protocol_version, timeout, server_version = "HTTP/1.1", 40, "CastleDoom/7.4"

    def log_message(self, *_):
        pass

    def do_GET(self):
        self.serve("GET")

    def do_HEAD(self):
        self.serve("HEAD")

    def do_POST(self):
        self.serve("POST")

    def serve(self, method):
        try:
            self.answer(method)
        except (ConnectionError, socket.timeout):
            self.close_connection = True

    def send(self, body, kind="text/html; charset=utf-8", status=200, more=()):
        body = body if isinstance(body, bytes) else body.encode("utf-8", "replace")
        self.send_response(status)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "SAMEORIGIN"), *more):
            self.send_header(k, v)
        self.end_headers()
        if self.method != "HEAD":
            self.wfile.write(body)

    def solve(self, slug):
        with LOCK:
            self.me["solved"].add(slug)

    def answer(self, method):
        self.method = "GET" if method == "GET" else method
        url = urlsplit(self.path)
        path = unquote(url.path)
        size = self.headers.get("Content-Length", "0")
        size = int(size) if size.isdigit() else 10**9
        if size > 20_000 or self.headers.get("Transfer-Encoding"):
            self.close_connection = True
            return self.send("Too long.", status=413, more=[("Connection", "close")])
        body = self.rfile.read(size).decode("utf-8", "replace") if size else ""
        if path in STATIC:
            return self.send(*STATIC[path], more=[("Cache-Control", "no-cache" if path.endswith((".css", ".js")) else "max-age=86400")])

        cookies = dict(re.findall(r"(\w+)=([\w-]+)", self.headers.get("Cookie", "")))
        key, self.me = visitor(cookies.get("who", ""))
        more = [("Cache-Control", "no-store")]
        if key != cookies.get("who"):
            more.append(("Set-Cookie", f"who={key}; Path=/; HttpOnly; SameSite=Lax"))
        self.path, self.host = path.rstrip("/") or "/", self.headers.get("Host", ADDRESS)
        self.q, self.form = dict(parse_qsl(url.query, max_num_fields=20)), {}
        origin = self.headers.get("Origin")
        self.own_form = method == "POST" and (not origin or urlsplit(origin).netloc == self.host)
        boss = secrets.compare_digest(cookies.get("teacher", ""), CODE)
        as_json = lambda data, status=200: self.send(json.dumps(data, ensure_ascii=False), "application/json; charset=utf-8", status, more)
        if method == "POST":
            if not self.own_form:
                return self.send("This form belongs to another website.", status=403, more=more)
            if "json" in self.headers.get("Content-Type", ""):
                try:
                    data = json.loads(body)
                    self.form = {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
                except ValueError:
                    return as_json({"login": False, "message": "The website could not read that."}, 400)
            else:
                self.form = dict(parse_qsl(body, keep_blank_values=True, max_num_fields=20))

        p, slug = self.path, self.path.split("/")[1]
        if p == "/":
            return self.send(home(self), more=more)
        if slug == "changepwd":
            return self.send(lesson("login", self), more=more)
        if p.lstrip("/") in BY or p in ("/login/reset", "/middleman/inside"):
            return self.send(lesson(slug, self), more=more)
        if slug == "net":
            shown = internet.page(p[4:], self.q.get("q", ""))
            return self.send(shown or internet.shell("nowhere.lv", "<p class='count'>This page does not exist. Doom says it never did.</p>", "scry"), status=200 if shown else 404, more=more)
        if p == "/join":
            return self.send(join(self), more=more)
        if p == "/state":
            solved, here = counts()
            self.me["here"] = self.me["here"] or not boss and self.q.get("n") != "join"
            n = self.q.get("n", "")
            if n in BY:
                return as_json({"solved": solved[n], "here": here, "steps": steps(n) if n in SHOWN else ""})
            return as_json({"here": here, "all": solved} if boss else {"here": here})
        if method == "POST" and p == "/check":
            n = self.form.get("n", "")
            if n not in BY:
                return as_json({"right": False, "say": ""}, 404)
            right, say = check(n, self.form.get("answer", "")[:200])
            if right:
                self.solve(n)
            return as_json({"right": right, "say": say, "won": won(n) if right else ""})
        if method == "POST" and p == "/api/login":  # the middleman's login: nobody knows this password, so it always says no
            return as_json({"login": False, "message": "Wrong username or password."})
        if method == "POST" and p == "/api/run":
            out, picture = terminal.run(self.form.get("line", ""))
            return as_json({"out": out, "picture": f"/files/{picture}" if picture else ""})
        if p == "/api/md5":
            return as_json({"md5": rooms.hashlib.md5(self.q.get("word", "").encode()).hexdigest()})
        if p == f"/teacher/{CODE}":
            return self.send("", status=303, more=[*more, ("Location", "/teacher"), ("Set-Cookie", f"teacher={CODE}; Path=/; HttpOnly; SameSite=Strict")])
        if slug == "teacher" and boss:
            if method == "POST":
                n = self.form.get("show", "")
                if n in BY:
                    (SHOWN.discard if n in SHOWN else SHOWN.add)(n)
                return as_json({"shown": n in SHOWN})
            return self.send(teacher(self), more=more)
        return self.send(frame("Nothing here", '<h1>Nothing here</h1><p class="lede">Good idea, to try an address. This one leads nowhere.</p><p><a class="btn" href="/">Back</a></p>', self), status=404, more=more)


class Server(ThreadingHTTPServer):
    daemon_threads, request_queue_size = True, 256  # a whole class opens it in the same second

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, socket.timeout)):
            super().handle_error(request, client_address)


def addresses():
    """The addresses of this computer in its networks. Nothing is sent: connecting a UDP socket only asks which way it would go."""
    found = []
    for target in ("192.168.29.1", "192.168.0.1", "192.168.1.1", "10.255.255.255", "172.16.0.1", "8.8.8.8", "192.168.43.1", "192.168.137.1"):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect((target, 9))
                ip = s.getsockname()[0]
            except OSError:
                continue
        if ip not in found and not ip.startswith("127.") and not re.match(r"100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.", ip):
            found.append(ip)
    return sorted(found, key=lambda ip: not ip.startswith("192.168.")) or ["127.0.0.1"]


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description="The website for one hour of web, crypto, forensics and OSINT.")
    ask.add_argument("--port", type=int, default=8080)
    ask.add_argument("--address", help="the address of this computer in the Wi-Fi, if the guess is wrong")
    ask = ask.parse_args()
    ips = [ask.address] if ask.address else addresses()
    ADDRESS = f"http://{ips[0]}:{ask.port}"
    try:
        server = Server(("0.0.0.0", ask.port), Visit)
    except OSError as e:
        sys.exit(f"Port {ask.port} is not free ({e.strerror}). Is the website running already? Try: python3 start.py --port {ask.port + 1}")
    print(f"""
  FOUR CASES is running. Keep this window open. Ctrl + C stops it.

  Projector:  {ADDRESS}/join      (QR code for the class)
  Students:   {ADDRESS}
  You only:   {ADDRESS}/teacher/{CODE}      (your notes and all the solutions)
""", flush=True)
    if len(ips) > 1:
        print("  Does it not open? This computer has other addresses too: " + ", ".join(ips[1:]) + "\n  Start again with: python3 start.py --address ADDRESS\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
else:
    ADDRESS = "http://127.0.0.1:8080"
