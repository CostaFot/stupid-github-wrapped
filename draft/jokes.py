#!/usr/bin/env python3
"""Pick the jokes that fit someone, from the facts stats.py printed.

    ./jokes.py costafot.json           five at random
    ./jokes.py costafot.json --all     every one that fits
    ./jokes.py costafot.json --clean   safe for work

The words live in lines.md: edit them there, and mark a line "kill" to stop it firing.
Here is only when each one fires, what goes in its { }, and the order the site plays them in.
"""
import json, random, re, string, sys
from datetime import date
from pathlib import Path

ODD = {"Batchfile", "AutoHotkey", "Visual Basic 6.0", "VBScript", "VBA", "COBOL", "Fortran", "Pascal", "Perl", "ActionScript",
       "Assembly", "Brainfuck", "ColdFusion", "Classic ASP", "Tcl", "Prolog", "PostScript", "CoffeeScript", "Vim Script", "MATLAB", "Makefile", "TeX", "Ada", "Scratch"}


def count(n, one, many=None):
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def day(iso, weekday=False):
    d = date.fromisoformat(iso)
    return f"{d:%A}" if weekday else f"{d.day} {d:%B}"


def fits(D, rng=random):
    """{line number: what goes in its { }}, for the lines that are true of this person."""
    year, total, new = D["days_so_far"], D["contributions"], D["new_repos"]
    out = {}
    joined = date.fromisoformat(D["joined"])
    age = (date.today() - joined).days / 365.25
    top = D["busiest_days"][0]

    def add(n, when, **values):
        if when:
            out[n] = {k: v() for k, v in values.items()}

    add(23, total and D["first_active"][5:7] != "01" and joined.year < int(top["date"][:4]), date=lambda: day(D["first_active"]))
    add(24, new >= 5 and D["new_repos_zero_stars"] > new / 2, zero=lambda: f"All {new} of your" if D["new_repos_zero_stars"] == new else f"{D['new_repos_zero_stars']} of your {new}")
    add(25, D.get("new_repos_self_starred", 0) >= 3, stars=lambda: D["new_repo_stars"], self=lambda: D["new_repos_self_starred"])
    own = D.get("own_star_only")
    add(26, own and own[0][1] >= 50, commits=lambda: count(own[0][1], "commit"), repo=lambda: own[0][0])
    dead = D["one_day_wonders"]
    add(27, len(dead) >= 3, dead=lambda: len(dead), pick=lambda: rng.choice(dead))
    if 27 in out:
        repo = out[27].pop("pick")
        out[27] |= {"repo": repo[0], "date": day(repo[1])}
    add(39, age >= 5 and 13 <= D["followers"] <= 99, followers=lambda: D["followers"], years=lambda: f"nearly {int(age) + 1}" if age % 1 > .75 else int(age))
    add(33, D["prs"] >= 10 and not D["reviews"], prs=lambda: count(D["prs"], "pull request"))
    add(34, D["website"] and D["website"][1] >= 30, commits=lambda: count(D["website"][1], "commit"))
    add(35, top["weekday"] in (0, 6) and top["contributionCount"] >= 10, weekday=lambda: day(top["date"], True), top=lambda: top["contributionCount"], date=lambda: day(top["date"]))
    langs = [name for name, _ in D["languages"] if name]
    odd = [name for name in langs if name in ODD]
    add(37, len(langs) >= 5 and odd, langs=lambda: len(langs), odd=lambda: odd[0])
    add(38, D["no_description"] >= 5 and D["no_description"] >= new / 2, blank=lambda: D["no_description"])
    add(40, 100 <= total < 3000, total=lambda: count(total, "contribution"))
    add(41, D["longest_streak"] >= 30, streak=lambda: D["longest_streak"])
    month, most = max(D["months"].items(), key=lambda x: x[1])
    add(42, total >= 100 and most / total >= .35, share=lambda: round(100 * most / total), month=lambda: f"{date(2026, list(D['months']).index(month) + 1, 1):%B}")
    add(43, not total)
    add(44, 0 < total <= 50, total=lambda: count(total, "contribution"), pace=lambda: count(round(year / total), "day"))
    add(45, total >= 3000, total=lambda: count(total, "contribution"), pace=lambda: round(total / year))
    add(46, total and D["followers"] >= 1000, followers=lambda: f"{D['followers']:,}")
    # 23 already covers a year that started late, so this is for going quiet after that.
    late = (date.fromisoformat(D["first_active"]) - date(int(top["date"][:4]), 1, 1)).days if total else 0
    add(47, total and D["longest_silence"] >= max(30, late + 1), silence=lambda: D["longest_silence"])
    add(48, age >= 10 and total <= 50, years=lambda: int(age))

    # These count commits, and stats.py only prints the commits when it read every one.
    read, m = D.get("commits_read", 0), D.get("messages")
    if read >= 20:
        said = [(msg, n) for msg, n in m["repeats"] if n >= 10 and len(msg) <= 40 and not re.match(r"initial commit|merge |bump |revert |.*(@|https?:)", msg, re.I)]
        add(28, said, commits=lambda: count(said[0][1], "commit"), message=lambda: said[0][0])
        short = m["shortest"][0]
        add(29, 0 < len(short) <= 3 and m["longest_subject"] >= 200, short=lambda: short, longest=lambda: f"{m['longest_subject']:,}")
        add(30, D["midnight_to_5"] >= max(20, read / 5), commits=lambda: count(D["midnight_to_5"], "commit"))
        add(31, read >= 100 and D["nine_to_noon"] < read / 20, commits=lambda: count(D["nine_to_noon"], "commit"))
        add(32, m["mention_readme"] >= 10 and m["mention_readme"] > m["say_fix"], readme=lambda: count(m["mention_readme"], "commit"), fix=lambda: f"{m['say_fix']} that say" + "s" * (m["say_fix"] == 1))
        add(36, D["juggled"] and len(D["juggled"][1]) >= 5, date=lambda: day(D["juggled"][0]), repos=lambda: len(D["juggled"][1]))
    add(49, not out, total=lambda: count(total, "contribution"))
    return out


def lines(path=Path(__file__).with_name("lines.md")):
    """{number: (line, clean line)} for the lines in lines.md that aren't killed."""
    rows = [[c.strip() for c in row.strip("|\n").split("|")] for row in path.open() if re.match(r"\| \d+ \|", row)]
    return {int(r[0]): (r[3], r[3] if r[4] == "same" else r[4]) for r in rows if len(r) == 6 and r[5] != "kill"}


TOTALS = (40, 43, 44, 45, 49)
# Best first: the first one that fits someone goes on their image. A first guess.
BEST = (26, 33, 28, 30, 39, 25, 27, 41, 43, 48, 31, 36, 37, 29, 32, 38, 34, 47, 45, 46, 42, 35, 24, 44, 23, 40, 49)


def split(line, values):
    """A line as (setup, punchline), each a list of [text, is it one of their facts]. The
    setup is the first sentence. Only our own words are searched for where it ends, since
    a commit message can have a full stop in it."""
    setup, punch = [], []
    now = setup
    for words, name, _, _ in string.Formatter().parse(line):
        end = re.search(r'[.?!]"?\s', words) if now is setup else None
        if end:
            setup.append([words[:end.end()].rstrip(), False])
            words, now = words[end.end():], punch
        if words.startswith("%") and now and now[-1][1]:
            now[-1][0], words = now[-1][0] + "%", words[1:]
        if words:
            now.append([words, False])
        if name:
            now.append([str(values[name]), True])
    return setup, punch


def report(D):
    """Every joke that fits, in the order the site plays them: how much they did, then the
    rest shuffled, then the one that goes on their image. Always the same for the same facts."""
    rng = random.Random(D["user"])
    text, found = lines(), fits(D, rng)
    chosen = [n for n in found if n in text]
    last = next((n for n in BEST if n in chosen), None)
    rng.shuffle(chosen)
    chosen.sort(key=lambda n: (n == last, n not in TOTALS))
    return [dict(zip(("n", "setup", "punch"), (n, *split(text[n][0], found[n])))) for n in chosen]


if __name__ == "__main__":
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    D = json.load(open(next(a for a in sys.argv[1:] if a not in flags)))
    text, found = lines(), fits(D)
    chosen = [n for n in found if n in text]
    if "--all" not in flags:
        chosen = random.sample(chosen, min(5, len(chosen)))
    for n in chosen:
        print(f"{n}  " + text[n]["--clean" in flags].format(**found[n]))
