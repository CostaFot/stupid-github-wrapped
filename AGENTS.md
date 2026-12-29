# stupid-github-wrapped — agent notes

Give it a public GitHub username, get a 2026 wrapped that takes the mick: tongue in
cheek, memeable, made to be shared. The name is a placeholder. The site is on Railway,
behind a password.

## What matters

- **The site doesn't go public until Costa has been through everything a user can see
  (COS-441).** While we work out how it looks and feels, AI-written is fine. The repo is
  public since 29 December 2026. The site has an address, but the password on it stays until
  that issue is done.
- **The share is an image that works on its own.** Someone scrolling past gets the joke
  without opening the site. "want yours?" is there for whoever does.
- Public GitHub data only. Every number in a joke is real.

## Layout

- `web/server.py`: the site, on http://localhost:8766. Plain Python, nothing to install; it
  needs `gh` logged in and `chromium`. `/` asks for a username, `/<username>` plays the
  report, `/<username>.png` is the share image. It runs `stats.py` once per person and keeps
  the facts and the image in `web/data/` (gitignored), or in the bucket on Railway. No
  refresh yet: delete the person's .json there to ask GitHub again.
- `web/scenes.js`: one drawing per joke line, by its number, all the same frog. A new line
  in `lines.md` needs a scene here too, or it gets the plain frog.
- `web/app.js`: the username box, the report, and the share image, which is the last joke of
  the report with the same drawing. The report opens as a sugary normal wrapped on purpose,
  until the first punchline knocks it over.
- `report()` in `draft/jokes.py`: the order the jokes play in, where each splits into setup
  and punchline, and `BEST`, which decides the one that goes on the image.
- `draft/stats.py USER > user.json`: the facts, from the GitHub API through the `gh`
  login, in about 8 seconds. Commits made by scheduled jobs are left out; commits made
  with an email that isn't on the account are kept, in the user's own repos.
- `draft/stats.py USER --light`: one call to GitHub instead of about 8, for when the
  allowance runs low. No commits or stargazers, so lines 25, 26, 28 to 32 and 36 can't fire.
- `draft/lines.md`: the joke lines, numbered, with Costa's verdicts and a clean version of
  each. Numbers are never reused. `jokes.py` reads the words from here.
- `draft/jokes.py user.json`: five of the lines that are true of that person, at random.
  `--all` prints every one that fits, `--clean` takes the swearing out. When a line fires is
  decided here.
- `draft/costafot.json`: Costa's profile on 22 December 2026, the one every draft was made
  with. Use it instead of asking GitHub again.
- `draft/cards/*.html`: one share image each, 1200×675. `draft/render.sh costafot.json`
  draws them all to `draft/out/` (gitignored) with headless Chromium.
- The cards are the first drafts, and the site doesn't use them. All but the poster are tied
  to Costa: his username is typed into those five, "stuff" and its
  17 into the gallery, three repo names and epitaphs into the graveyard. Undoing that is
  COS-448, after the report.
- Everyone shares one GitHub token with 5,000 calls an hour (no login, COS-447), so calls
  matter: `stats.py` prints how many it made. Count them there, because GitHub's own counter
  at `/rate_limit` jumps around.
- Someone with over 1,000 commits in one repo or 5,000 in total, such as torvalds, gets
  `too_many_commits` and none of the facts about commits. `jokes.py` skips a line when its
  facts aren't there.
- The drawings so far are our own. Whether to use Pepe or other memes is still open
  (COS-441).

## Railway

- https://wrapped-production-16df4159.up.railway.app, project `stupid-github-wrapped`, service
  `wrapped`, in Europe. A push to `main` that touches `web/`, `draft/` or the `Dockerfile`
  goes live by itself in about a minute. There is no staging.
- The bucket is called `pages`. Its keys reach the service as references
  (`${{pages.ACCESS_KEY_ID}}` and so on), so nobody has to copy them.
- Costa sets two variables himself: `GH_TOKEN`, a GitHub token that can only read public
  data, and `SITE_PASSWORD`. Without a password the site lets nobody in. Never print either.
- To try the live site without the password, go through the inside door from the container:
  `railway ssh --service wrapped -- python -c "..."` and open `http://127.0.0.1:8767/`. It's
  there for our own Chromium and can't be reached from outside.
- To try the container here: `podman build -t wrapped .`

## Board

Issues go in the Linear project **stupid-github-wrapped** (team COS), label `lab`; the
`board` skill has the commands. Follow-ups become issues there before the session ends.

What to do next, and what waits for what, is on the board and only there. Read the whole
issue first and move it to in progress before starting, so two sessions don't take the
same one. The name (COS-443) is Costa's decision: research it and suggest, don't pick. How
pages and hosting work is decided, and written down in a comment on COS-446.
