# Four Cases

Fifteen hacking questions for beginners: **web, crypto, forensics and OSINT**. Pick the ones you like, show them with your slides, and everybody tries them on their own phone or laptop. No login, no internet, nothing to install.

![The home page. Every solved exercise brings back a piece of Doom's mask.](readme.webp)

## Start it

You need [Python](https://www.python.org/downloads/) 3.8 or newer. Nothing else.

```
git clone https://github.com/23f2005639/doomverse-four-cases
cd doomverse-four-cases
python3 start.py
```

On Windows, write `python start.py`. If Windows asks about the firewall, click **Allow**.

It prints three addresses:

| Address | For whom |
|---|---|
| `…:8080/join` | The projector. A big QR code for the class. |
| `…:8080` | The students. |
| `…:8080/teacher/…` | **Only you.** All the questions with their solutions. Open it on your phone. |

`Ctrl + C` stops it. Only trying it alone? Open `http://localhost:8080`.

## In the classroom

1. Connect your laptop to the router: by cable into a **LAN** port (not the one called WAN or Internet), or by Wi-Fi. The router needs no internet, but it must be in its normal *router mode*, not in *access point mode*.
   Connect first, then start the website.
2. Run `python3 start.py`. It finds the right address by itself. Leave the window open, the lid open and the charger in.
3. Put the `/join` page on the projector. Students join the **same Wi-Fi** and scan the code.
4. Open the question you want to show. Let them try it, then solve it on the big screen.

On your teacher page, **Show the solution to everybody** puts it on every screen, for those who are stuck. You also see how many have solved it.

## The questions

| Topic | Question | What it shows |
|---|---|---|
| Web | Doom’s scroll | IDOR |
| Web | The hidden citizen | SQL injection |
| Web | Your name as code | XSS |
| Web | I forgot Doom’s password | Broken password reset: the link is only the email in Base64 |
| Web | The man in the middle | Changing the answer: `false` becomes `true` on the way |
| Web | The last voice | Prompt injection |
| Web | The helmet shop | Trusting the browser |
| Crypto | Which one is it? | Encoding, cipher or hash |
| Crypto | The shift Doom forgot | Caesar cipher |
| Crypto | The open lock | RSA: a public key, a private key, and why `n` must be huge |
| Crypto | Guess and compare | Hash cracking |
| Forensics | The Doombot’s brain | Text inside a program: `file`, `strings`, `grep` |
| Forensics | After the end | Text hidden behind a picture |
| OSINT | Exact words | Searching well |
| OSINT | Photo info | What a photo tells |

Use them in any order. You don't need all of them.

## With Burp Suite

The man in the middle has its own middleman on the page, so phones can play too. The real tool works as well: send your browser through Burp, log in as `doom`, catch the answer to `POST /api/login` and change `"login": false` to `true`.

## When something goes wrong

| Problem | Do this |
|---|---|
| A phone can't open the page | It left the Wi-Fi because there is no internet. Switch off mobile data and join again. |
| Nobody can open it | The computer may have two addresses. The window shows the others: `python3 start.py --address 192.168.…` Don't use the router's *guest* Wi-Fi: devices can't see each other there. |
| "Port 8080 is not free" | `python3 start.py --port 9000` |
| The browser says "Not secure" | That is normal here. The website has no certificate. |

## What is inside

`exercises.py` has every question and solution: change them there. `rooms.py` has the rooms with the mistakes left in on purpose. `start.py` is the server. `python3 test.py` plays every question and checks the rest.

The mistakes can't hurt your computer: no command is run, no file is opened by name, and the database can only be read. Still, use it in your classroom, not on the internet.

**Keep this repository private.** The solutions are in it.

A student event. Not affiliated with or endorsed by Marvel, Disney or Google. Pictures and fonts: [CREDITS.md](CREDITS.md).
