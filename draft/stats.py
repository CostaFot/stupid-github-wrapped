#!/usr/bin/env python3
"""Pull a public GitHub user's year and print the facts the jokes run on.

    ./stats.py CostaFot > costafot.json

Uses the `gh` login for API access and drops anything from a private repo.
"""
import calendar, json, re, subprocess, sys, time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

YEAR = 2026
user = sys.argv[1]


def gh(*args):
    for wait in (5, 20, 60, 0):
        r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if not re.search("rate limit|50[234]|timeout", r.stderr, re.I) or not wait:
            sys.exit(r.stderr)
        time.sleep(wait)


Q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){id login createdAt websiteUrl followers{totalCount} following{totalCount}
 contributionsCollection(from:$f,to:$t){totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}
  commitContributionsByRepository(maxRepositories:100){repository{name isPrivate stargazerCount homepageUrl owner{login}} contributions{totalCount}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:CREATED_AT,direction:DESC}){nodes{name isFork createdAt pushedAt stargazerCount stargazers(first:100){nodes{login}} description primaryLanguage{name}}}}}"""
u = gh("graphql", "-f", "query=" + Q, "-f", "u=" + user, "-f", f"f={YEAR}-01-01T00:00:00Z", "-f", f"t={YEAR}-12-31T23:59:59Z")["data"]["user"]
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

# Read commits off each repo's default branch. Commit search would
# do it in one query, but it allows 30 calls a minute and trips the abuse limit.
# Commits made with an email that isn't on the account come back with no user, so in the
# user's own repos the author name decides, using the names on commits that are linked.
# A popular repo is mostly other people's commits (all of Linux, for torvalds), so there
# GitHub is asked for the user's only. PAGES of 100 is as far as it goes into one repo.
PAGES, POPULAR = 10, 200
stars = {(r["repository"]["owner"]["login"], r["repository"]["name"]): r["repository"]["stargazerCount"] for r in c["commitContributionsByRepository"]}
repos = {(r["repository"]["owner"]["login"], r["repository"]["name"]) for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"]}
repos |= {(u["login"], r["name"]) for r in new}
H = """%s:repository(owner:"%s",name:"%s"){name isFork isPrivate defaultBranchRef{target{...on Commit{history(first:100,after:%s,since:"%d-01-01T00:00:00Z",until:"%d-12-31T23:59:59Z"%s){pageInfo{hasNextPage endCursor} nodes{oid message committedViaWeb author{date name user{login}}}}}}}}"""
commits, cut, todo = {}, [], [(o, n, None, 1) for o, n in sorted(repos)]


def read(job):
    o, n, cur, _ = job
    everyone = o == u["login"] and stars.get((o, n), 0) < POPULAR
    r = gh("graphql", "-f", "query={" + H % ("r", o, n, json.dumps(cur), YEAR, YEAR, "" if everyone else f',author:{{id:"{u["id"]}"}}') + "}")["data"]["r"]
    return job, r


with ThreadPoolExecutor(6) as pool:
    while todo:
        done, todo = list(pool.map(read, todo)), []
        for (o, n, _, page), r in done:
            if r["isPrivate"] or r["isFork"] or not r["defaultBranchRef"]:
                continue
            h = r["defaultBranchRef"]["target"]["history"]
            for k in h["nodes"]:
                commits[k["oid"]] = {"commit": {"message": k["message"], "author": k["author"]}, "web": k["committedViaWeb"], "repository": {"name": r["name"]}, "own": o == u["login"]}
            if h["pageInfo"]["hasNextPage"]:
                if page < PAGES:
                    todo.append((o, n, h["pageInfo"]["endCursor"], page + 1))
                else:
                    cut.append(n)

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

live = [d["date"] for d in days if d["contributionCount"]]
mine = [r for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"] and r["repository"]["owner"]["login"] == u["login"]]
only = {r["name"] for r in u["repositories"]["nodes"] if [g["login"] for g in r["stargazers"]["nodes"]] == [u["login"]] and r["stargazerCount"] == 1}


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
    "new_repos_self_starred": sum(any(g["login"] == u["login"] for g in r["stargazers"]["nodes"]) for r in new),
    "no_description": sum(not r["description"] for r in new), "languages": Counter((r["primaryLanguage"] or {}).get("name") for r in new).most_common(),
    "one_day_wonders": [[r["name"], r["createdAt"][:10], r["stargazerCount"]] for r in new if r["createdAt"][:10] == r["pushedAt"][:10] and r["createdAt"][:10] < (date.today() - timedelta(14)).isoformat()],
    "top_repos": [[r["repository"]["owner"]["login"] + "/" + r["repository"]["name"], r["contributions"]["totalCount"], r["repository"]["stargazerCount"]] for r in c["commitContributionsByRepository"] if not r["repository"]["isPrivate"]][:10],
    "first_active": live[0] if live else None,
    "own_star_only": [[r["repository"]["name"], r["contributions"]["totalCount"]] for r in mine if r["repository"]["name"] in only][:3],
    "website": next(([r["repository"]["name"], r["contributions"]["totalCount"]] for r in mine[:1] if is_website(r["repository"])), None),
    "commits_read": len(commits), "not_read_to_the_end": cut, "robot_commits": robots, "commits_github_does_not_count": unlinked, "hours": dict(sorted(hours.items())), "offsets": Counter(w.strftime("%z") for w in when),
    "midnight_to_5": sum(hours[h] for h in range(5)), "nine_to_noon": sum(hours[h] for h in (9, 10, 11)),
    "messages": {"mention_readme": sum("readme" in m.lower() for m in first), "say_fix": sum(bool(re.search(r"\bfix", m, re.I)) for m in first), "revert": sum(m.lower().startswith("revert") for m in first),
                 "longest_subject": max((len(m) for m in first), default=0), "repeats": Counter(first).most_common(4), "shortest": sorted(set(first), key=len)[:8]},
    "juggled": [juggle[0], sorted(juggle[1])] if juggle else None,
}, sys.stdout, indent=1, default=dict)
