"""The Linux window for the forensics exercises. It only plays Linux: no command ever runs on this computer. It knows the three
files in files/, a few commands, and pipes."""
import re
import shlex
from pathlib import Path

FILES = {p.name: p.read_bytes() for p in sorted((Path(__file__).parent / "files").iterdir())}
KINDS = [(b"\x7fELF", "ELF 64-bit LSB shared object, x86-64, dynamically linked"), (b"%PDF", "PDF document, version 1.4, 1 page(s)"),
         (b"\x89PNG", "PNG image data, 560 x 315, 8-bit colormap, non-interlaced"), (b"PK\x03\x04", "Zip archive data")]
HELP = """ls                     which files are here
file NAME              what is it really? (it reads the first bytes, not the name)
strings NAME           every readable word in a file
view NAME              look at a picture
xxd NAME | head        the bytes themselves
cat, head, tail, wc    read a file, its first lines, its last lines, count them
... | grep WORD        keep only the lines with this word
... | tail -2          keep only the last two lines
The | hands the output of one command to the next one."""
JOKES = {"sudo": "Doom is root. You are not.", "su": "Doom is root. You are not.", "rm": "Nothing is ever deleted here. That is the whole lesson.", "exit": "There is no exit. There is only the next exercise.",
         "whoami": "a visitor (for now)", "vim": "You would never get out again.", "nano": "Look. Don’t touch.", "hack": "That only works in films."}


class Oops(Exception):
    """A wrong command, with the message that Linux would print."""


def text(data):
    return "".join(chr(b) if 32 <= b < 127 or b in (9, 10) else "\ufffd" for b in data)


def number(args, default):
    """-2, -n 2 or -n2: (the number, the other arguments)"""
    rest, n, args = [], default, list(args)
    while args:
        a = args.pop(0)
        if a == "-n" and args:
            a = "-n" + args.pop(0)
        got = re.fullmatch(r"-n?(\d+)", a)
        if got:
            n = int(got.group(1))
        else:
            rest.append(a)
    return n, rest


def one(name, args, given):
    """Run one command. given: what the command before it printed (bytes), or None."""
    def data(names):
        names = [n for n in names if not n.startswith("-")]
        if not names:
            if given is None:
                raise Oops(f"{name}: which file? Type ls to see them.")
            return given
        out = b""
        for n in names:
            n = n[2:] if n.startswith("./") else n
            if n not in FILES:
                raise Oops(f"{name}: {n}: No such file or directory")
            out += FILES[n]
        return out

    lines = lambda d: d.split(b"\n")[:-1] if d.endswith(b"\n") else d.split(b"\n")
    joined = lambda ls: b"".join(line + b"\n" for line in ls)
    if name == "ls":
        if any("l" in a for a in args if a.startswith("-")):
            return joined(f"-rw-r--r-- 1 visitor visitor {len(d):6} Oct 15 08:00 {n}".encode() for n, d in FILES.items())
        return joined(n.encode() for n in FILES)
    if name == "file":
        names = [a for a in args if not a.startswith("-")]
        if not names:
            raise Oops("file: which file? Type ls to see them.")
        kind = lambda d: next((k for magic, k in KINDS if d.startswith(magic)), "ASCII text")
        return joined(f"{n}: {kind(data([n]))}".encode() for n in (list(FILES) if names == ["*"] else names))
    if name == "strings":
        least, rest = number(args, 4)
        return joined(re.findall(rb"[\x20-\x7e\t]{%d,}" % max(1, min(least, 200)), data(rest)))
    if name in ("head", "tail"):
        n, rest = number(args, 10)
        got = lines(data(rest))
        return joined(got[:n] if name == "head" else got[-n:] if n else [])
    if name == "grep":
        flags = "".join(a[1:] for a in args if a.startswith("-"))
        words = [a for a in args if not a.startswith("-")]
        if not words:
            raise Oops("grep: which word? For example: strings brain.bin | grep doom")
        want = words[0].encode()
        fits = lambda line: (want.lower() in line.lower() if "i" in flags else want in line) != ("v" in flags)
        got = [line for line in lines(data(words[1:])) if fits(line)]
        return f"{len(got)}\n".encode() if "c" in flags else joined(got)
    if name == "cat":
        return data(args)
    if name == "wc":
        d = data(args)
        return f"{d.count(10)}\n".encode() if "-l" in args else f"{d.count(10)} {len(d.split())} {len(d)}\n".encode()
    if name in ("xxd", "hexdump"):
        d = data(args)[:16 * 400]
        row = lambda i, b: f"{i:08x}: {' '.join(b[k:k + 2].hex() for k in range(0, 16, 2)):<39}  {''.join(chr(c) if 32 <= c < 127 else '.' for c in b)}"
        return joined(row(i, d[i:i + 16]).encode() for i in range(0, len(d), 16))
    if name in ("echo", "pwd", "help"):
        return {"echo": " ".join(args), "pwd": "/home/visitor/evidence", "help": HELP}[name].encode() + b"\n"
    if name == "cd":
        return b""
    raise Oops(JOKES.get(name) or f"{name}: command not found. Type help to see what I know.")


def run(line):
    """(what is printed, the name of a picture to show or None)"""
    line = line.strip()[:300]
    if not line:
        return "", None
    try:
        parts, given = [shlex.split(p) for p in re.split(r"\|(?=(?:[^\"']|\"[^\"]*\"|'[^']*')*$)", line)], None
        if not all(parts):
            raise Oops("There is nothing on one side of the |")
        if parts[0][0] == "view":
            name = (parts[0][1:] or [""])[0]
            if name not in FILES:
                raise Oops("view: which picture? Type ls to see them.")
            if not FILES[name].startswith(b"\x89PNG"):
                raise Oops(f"view can not open {name} as a picture. Ask what it really is:  file {name}")
            return "", name
        for name, *args in parts:
            given = one(name, args, given)
        out = text(given)
        return (out if len(out) < 40000 else out[:40000] + "\n(and so on)"), None
    except Oops as e:
        return f"{e}\n", None
    except ValueError:
        return "There is a quote mark without its partner.\n", None
