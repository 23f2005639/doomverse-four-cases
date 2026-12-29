# Four Cases

One hour of hacking for beginners: **web, crypto, forensics and OSINT**. You teach it, and everybody tries it on their own phone or laptop. No login, no internet, nothing to install.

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
| `…:8080/teacher/…` | **Only you.** What to say, all the solutions, and a clock. Open it on your phone. |

`Ctrl + C` stops it. Only trying it alone? Open `http://localhost:8080`.

## In the classroom

1. Connect your laptop to the router, by cable or Wi-Fi. The router needs no internet.
2. Run `python3 start.py`. Leave the window open, the lid open and the charger in.
3. Put the `/join` page on the projector. Students join the **same Wi-Fi** and scan the code.
4. For each exercise: tell the story, let them try, then show it on the big screen.

On your teacher page, **Show the steps to everybody** puts the solution on every screen, for those who are stuck. You also see how many have solved it.

## The hour

| Minutes | Exercise | What it teaches |
|---|---|---|
| 0 to 3 | Opening | Look longer than the others. And always ask first. |
| 3 to 7 | Doom's scroll | IDOR: change a number in the address |
| 7 to 12 | The hidden citizen | SQL injection |
| 12 to 15 | Your name as code | XSS |
| 15 to 21 | I forgot Doom's password | A reset link that is only the email in Base64 |
| 21 to 26 | The man in the middle | Change the website's answer from `false` to `true` |
| 26 to 29 | The last voice | Prompt injection |
| 29 to 32 | Which one is it? | Encoding, cipher or hash |
| 32 to 36 | The shift Doom forgot | Caesar cipher |
| 36 to 41 | The Doombot's brain | `file`, `strings`, `grep` |
| 41 to 45 | After the end | Text hidden behind a picture |
| 45 to 48 | Exact words | Searching well |
| 48 to 54 | Photo info | What a photo tells about you |
| 54 to 57 | Closing | The first move in all four topics |

For the fast ones: **The helmet shop** and **Guess and compare**. Running late? Leave out The last voice, then Exact words.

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

`exercises.py` has every text, solution and minute: change it there. `rooms.py` has the rooms with the mistakes left in on purpose. `start.py` is the server. `python3 test.py` plays every exercise and checks the rest.

The mistakes can't hurt your computer: no command is run, no file is opened by name, and the database can only be read. Still, use it in your classroom, not on the internet.

**Keep this repository private.** The solutions are in it.

A student event. Not affiliated with or endorsed by Marvel, Disney or Google. Pictures and fonts: [CREDITS.md](CREDITS.md).
