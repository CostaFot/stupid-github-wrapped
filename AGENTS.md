# stupid-github-wrapped — agent notes

Give it a public GitHub username, get a 2026 wrapped that takes the mick: tongue in
cheek, memeable, made to be shared. The name is a placeholder. There is no site yet, only
drafts of the jokes and the share images.

## What matters

- **Nothing a user can see goes public until Costa has been through it (COS-441).** While
  we work out how it looks and feels, AI-written is fine. The repo stays private and
  nothing gets a public URL until that issue is done.
- **The share is an image that works on its own.** Someone scrolling past gets the joke
  without opening the site. "want yours?" is there for whoever does.
- Public GitHub data only. Every number in a joke is real.

## Layout

- `draft/stats.py USER > user.json`: the facts, from the GitHub API through the `gh`
  login, in about 15 seconds. Commits made by scheduled jobs are left out; commits made
  with an email that isn't on the account are kept, in the user's own repos.
- `draft/lines.md`: the joke lines, numbered, with Costa's verdicts. Numbers are never
  reused.
- `draft/costafot.json`: Costa's profile on 22 December 2026, the one every draft was made
  with. Use it instead of asking GitHub again.
- `draft/cards/*.html`: one share image each, 1200×675. `draft/render.sh costafot.json`
  draws them all to `draft/out/` (gitignored) with headless Chromium.
- The cards are still tied to Costa: his username is typed into all five, "stuff" and its
  17 into the gallery, three repo names and epitaphs into the graveyard. `lines.md` has his
  numbers written into the lines. Undoing that is COS-445.
- `stats.py` doesn't finish in a minute on huge accounts such as torvalds.
- The drawings so far are our own. Whether to use Pepe or other memes is still open
  (COS-441).

## Board

Issues go in the Linear project **stupid-github-wrapped** (team COS), label `lab`; the
`board` skill has the commands. Follow-ups become issues there before the session ends.

What to do next, and what waits for what, is on the board and only there. Read the whole
issue first and move it to in progress before starting, so two sessions don't take the
same one. The name (COS-443) and how pages and hosting work (COS-447) are Costa's
decisions: research them and suggest, don't pick.
