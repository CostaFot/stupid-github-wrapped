#!/usr/bin/env python3
"""Pull a public GitHub user's year and print the facts the jokes run on.

    ./stats.py CostaFot > costafot.json
    ./stats.py CostaFot --light          one call to GitHub, no commits or stars

Uses the `gh` login for API access and drops anything from a private repo. Everyone's
wrapped comes out of the same 5,000 calls an hour, so it prints how many it made.
"""
import calendar, json, re, subprocess, sys, time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

YEAR = 2026
light = "--light" in sys.argv
user = next(a for a in sys.argv[1:] if a != "--light")
calls = []


def gh(query, *args, halve=False):
    for wait in (5, 20, 60, 0):
        calls.append(1)
        r = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query, *args], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)["data"]
        slow = re.search("50[234]|timeout|something went wrong", r.stderr, re.I)
        if slow and halve:
            return None
        if not (slow or re.search("rate limit", r.stderr, re.I)) or not wait:
            sys.exit(r.stderr)
        time.sleep(wait)


def ask(parts):
    """Ask for several things in one call. GitHub gives up on a call after ten seconds, so
    one that was too much is asked again in halves."""
    data = gh("{" + " ".join(parts) + "}", halve=len(parts) > 1)
    if data is None:
        half = len(parts) // 2
        data = ask(parts[:half]) | ask(parts[half:])
    return data


def ask_all(parts, each):
    with ThreadPoolExecutor(6) as pool:
        return {k: v for d in pool.map(ask, [parts[i:i + each] for i in range(0, len(parts), each)]) for k, v in d.items()}


Q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){id login createdAt websiteUrl followers{totalCount} following{totalCount}
 contributionsCollection(from:$f,to:$t){totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}
  commitContributionsByRepository(maxRepositories:100){repository{name isPrivate createdAt stargazerCount homepageUrl owner{login}} contributions{totalCount}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:CREATED_AT,direction:DESC}){nodes{name isFork createdAt pushedAt stargazerCount description primaryLanguage{name}}}}}"""
u = gh(Q, "-f", "u=" + user, "-f", f"f={YEAR}-01-01T00:00:00Z", "-f", f"t={YEAR}-12-31T23:59:59Z")["user"]
c = u["contributionsCollection"]
today = datetime.now().date().isoformat()
days = [d for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"] if d["date"] <= today]
total = c["contributionCalendar"]["totalContributions"]

best = run = gap = quiet = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    quiet = 0 if d["contributionCount"] else quiet + 1
    best, gap = max(best, run), max(gap, quiet)
months = Counter()
for d in days:
    months[int(d["date"][5:7])] += d["contributionCount"]

new = [r for r in u["repositories"]["nodes"] if r["createdAt"][:4] == str(YEAR) and not r["isFork"]]
mine = [r for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"] and r["repository"]["owner"]["login"] == u["login"]]

# Read commits off each repo's default branch. Commit search would
# do it in one query, but it allows 30 calls a minute and trips the abuse limit.
# Commits made with an email that isn't on the account come back with no user, so in the
# user's own repos the author name decides, using the names on commits that are linked.
# A popular repo is mostly other people's commits (all of Linux, for torvalds), so there
# GitHub is asked for the user's only, which is slow: fewer of those go in one call.
# The jokes about commits need every commit. Someone with more than REPO in one repo or
# ALL in total doesn't get those jokes, so nothing more is read once that's known.
REPO, ALL, POPULAR = 1000, 5000, 200
stars = {(r["repository"]["owner"]["login"], r["repository"]["name"]): r["repository"]["stargazerCount"] for r in c["commitContributionsByRepository"]}
repos = {(r["repository"]["owner"]["login"], r["repository"]["name"]) for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"]}
repos = sorted(repos | {(u["login"], r["name"]) for r in new})
everyone = {(o, n) for o, n in repos if o == u["login"] and stars.get((o, n), 0) < POPULAR}
too_many = [r["repository"]["name"] for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"] and r["contributions"]["totalCount"] > REPO]
commits = None


def part(i, after=None):
    """What to ask about one repo: a page of its commits."""
    o, n = repos[i]
    whose = "" if (o, n) in everyone else f',author:{{id:"{u["id"]}"}}'
    page = f',after:"{after}"' if after else ""
    want = f"""name isFork isPrivate defaultBranchRef{{target{{...on Commit{{history(first:100{page},since:"{YEAR}-01-01T00:00:00Z",until:"{YEAR}-12-31T23:59:59Z"{whose}){{
 totalCount pageInfo{{endCursor}} nodes{{oid message committedViaWeb author{{date name user{{login}}}}}}}}}}}}}}"""
    return f'r{i}_{(after or "0").split()[-1]}:repository(owner:"{o}",name:"{n}"){{{want}}}'


def read(jobs):
    """{repo number: [answers]} for a list of (repo number, cursor)."""
    found = defaultdict(list)
    own = [part(i, after=a) for i, a in jobs if repos[i] in everyone]
    others = [part(i, after=a) for i, a in jobs if repos[i] not in everyone]
    for k, r in (ask_all(own, 10) | ask_all(others, 3)).items():
        found[int(k[1:].split("_")[0])].append(r)
    return found


def own_stars(made):
    """Which of these repos of theirs, {name: when it was made}, the user starred, and whether
    that's all of them. GitHub only says who starred a repo to someone who can write to it, so
    this reads what the user starred, newest first, back to when the oldest repo was made. A
    page is a call, so it gives up after ten."""
    found, after = set(), "null"
    for _ in range(10 if made else 0):
        page = gh(f"""{{user(login:"{u["login"]}"){{starredRepositories(first:100,after:{after},orderBy:{{field:STARRED_AT,direction:DESC}}){{
 pageInfo{{hasNextPage endCursor}} edges{{starredAt node{{name owner{{login}}}}}}}}}}}}""")["user"]["starredRepositories"]
        found |= {e["node"]["name"] for e in page["edges"] if e["node"]["owner"]["login"] == u["login"]} & set(made)
        if found == set(made) or not page["pageInfo"]["hasNextPage"] or page["edges"][-1]["starredAt"] < min(made.values()):
            return found, True
        after = json.dumps(page["pageInfo"]["endCursor"])
    return found, not made


if not light:
    own_star, all_stars = own_stars({r["name"]: r["createdAt"] for r in new if r["stargazerCount"]} | {r["repository"]["name"]: r["repository"]["createdAt"] for r in mine if r["repository"]["stargazerCount"] == 1})
if not light and not too_many:
    pages = read([(i, None) for i in range(len(repos))])
    pages = {i: p for i, p in pages.items() if not p[0]["isPrivate"] and not p[0]["isFork"] and p[0]["defaultBranchRef"]}
    first = {i: p[0]["defaultBranchRef"]["target"]["history"] for i, p in pages.items()}
    too_many = [repos[i][1] for i, h in first.items() if h["totalCount"] > REPO]
    if not too_many and sum(h["totalCount"] for h in first.values()) <= ALL:
        # A cursor is a commit and how many to skip, so the later pages don't have to wait for each other.
        more = [(i, f"{h['pageInfo']['endCursor'].split()[0]} {skip}") for i, h in first.items() for skip in range(99, h["totalCount"] - 1, 100)]
        for i, p in read(more).items():
            pages[i] += p
        commits = {}
        for i, p in sorted(pages.items()):
            for r in p:
                for k in r["defaultBranchRef"]["target"]["history"]["nodes"]:
                    commits[k["oid"]] = {"commit": {"message": k["message"], "author": k["author"]}, "web": k["committedViaWeb"], "repository": {"name": r["name"]}, "own": repos[i][0] == u["login"]}


def commit_facts(commits):
    names = {k["commit"]["author"]["name"] for k in commits.values() if (k["commit"]["author"]["user"] or {}).get("login") == u["login"]}
    linked = {h: k for h, k in commits.items() if (k["commit"]["author"]["user"] or {}).get("login") == u["login"]}
    commits = linked | {h: k for h, k in commits.items() if k["own"] and not k["commit"]["author"]["user"] and k["commit"]["author"]["name"] in names}
    unlinked = len(commits) - len(linked)

    # Scheduled jobs commit under your name too. Not your fault, so they don't count.
    said = Counter(i["commit"]["message"].split("\n")[0].strip() for i in commits.values())
    robots = {m: n for m, n in said.items() if n >= 7 and re.match(r"(chore|backup|ci|build)\b.*:", m)}
    commits = {k: i for k, i in commits.items() if i["commit"]["message"].split("\n")[0].strip() not in robots}
    when = [datetime.fromisoformat(i["commit"]["author"]["date"]) for i in commits.values()]
    first = [i["commit"]["message"].split("\n")[0].strip() for i in commits.values()]
    # A commit made on the website has no local time, so it says nothing about anyone's night.
    hours = Counter(w.hour for i, w in zip(commits.values(), when) if not i["web"])
    perday = defaultdict(set)
    for i, w in zip(commits.values(), when):
        perday[w.date().isoformat()].add(i["repository"]["name"])
    juggle = max(perday.items(), key=lambda x: len(x[1])) if perday else None
    return {
        "commits_read": len(commits), "robot_commits": robots, "commits_github_does_not_count": unlinked, "hours": dict(sorted(hours.items())), "offsets": Counter(w.strftime("%z") for w in when),
        "midnight_to_5": sum(hours[h] for h in range(5)), "nine_to_noon": sum(hours[h] for h in (9, 10, 11)),
        "messages": {"mention_readme": sum("readme" in m.lower() for m in first), "say_fix": sum(bool(re.search(r"\bfix", m, re.I)) for m in first), "revert": sum(m.lower().startswith("revert") for m in first),
                     "longest_subject": max((len(m) for m in first), default=0), "repeats": Counter(first).most_common(4), "shortest": sorted(set(first), key=len)[:8]},
        "juggled": [juggle[0], sorted(juggle[1])] if juggle else None,
    }


live = [d["date"] for d in days if d["contributionCount"]]


def host(url):
    return re.sub(r"^(https?://)?(www\.)?", "", (url or "").lower()).split("/")[0]


def is_website(r):
    site, name = host(u["websiteUrl"]), r["name"].lower()
    return name in (site, f"{u['login'].lower()}.github.io", "blog", "website", "portfolio", "personal-website", "personal-site") or bool(site) and host(r["homepageUrl"]) == site


json.dump({
    "user": u["login"], "joined": u["createdAt"][:10], "followers": u["followers"]["totalCount"], "following": u["following"]["totalCount"],
    "contributions": total, "prs": c["totalPullRequestContributions"], "issues": c["totalIssueContributions"], "reviews": c["totalPullRequestReviewContributions"],
    "days_so_far": len(days), "active_days": sum(d["contributionCount"] > 0 for d in days), "longest_streak": best, "longest_silence": gap,
    "weekend_pct": round(100 * sum(d["contributionCount"] for d in days if d["weekday"] in (0, 6)) / max(total, 1)),
    "busiest_days": sorted(days, key=lambda d: -d["contributionCount"])[:3], "months": {calendar.month_abbr[k]: v for k, v in sorted(months.items())},
    "new_repos": len(new), "new_repo_stars": sum(r["stargazerCount"] for r in new), "new_repos_zero_stars": sum(r["stargazerCount"] == 0 for r in new),
    "no_description": sum(not r["description"] for r in new), "languages": Counter((r["primaryLanguage"] or {}).get("name") for r in new).most_common(),
    "one_day_wonders": [[r["name"], r["createdAt"][:10], r["stargazerCount"]] for r in new if r["createdAt"][:10] == r["pushedAt"][:10] and r["createdAt"][:10] < (date.today() - timedelta(14)).isoformat()],
    "top_repos": [[r["repository"]["owner"]["login"] + "/" + r["repository"]["name"], r["contributions"]["totalCount"], r["repository"]["stargazerCount"]] for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"]][:10],
    "first_active": live[0] if live else None,
    "website": next(([r["repository"]["name"], r["contributions"]["totalCount"]] for r in mine[:1] if is_website(r["repository"])), None),
} | ({} if light else {
    "new_repos_self_starred": sum(r["name"] in own_star for r in new) if all_stars else 0,
    "own_star_only": [[r["repository"]["name"], r["contributions"]["totalCount"]] for r in mine if r["repository"]["stargazerCount"] == 1 and r["repository"]["name"] in own_star][:3],
    "too_many_commits": commits is None,
}) | (commit_facts(commits) if commits is not None else {}), sys.stdout, indent=1, default=dict)
print(f"{len(calls)} calls to GitHub", file=sys.stderr)
