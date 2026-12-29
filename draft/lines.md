# Lines

AI-written. Verdict is keep, kill or nearly, and it's Costa's. COS-441 is the real pass
before launch.

## Second batch: hard by default

`jokes.py` reads this table. Edit the words here, and mark a line "kill" to stop it firing.
The names in `{ }` get filled in per person, and "same" means there's no swearing to take
out for clean mode. When a line fires is decided in `jokes.py`; the numbers are first
guesses.

23 to 42 are the first batch again, over the top and sweary (22 December). 43 to 48 are new,
for people the others miss: nothing all year, hardly anything, far too much. 49 is so that
nobody gets an empty report, and has no verdict yet.

| # | Was | Fires when | Line | Clean | Verdict |
|---|---|---|---|---|---|
| 23 | 1 | nothing in January, and they had an account | First sign of life this year: {date}. We had a search party out, you dickhead. | First sign of life this year: {date}. We had a search party out. | keep |
| 24 | 2 | 5+ new repos, more than half with no stars | {zero} new repos have zero stars. Nobody even hit the button by accident. | same | keep |
| 25 | 3 | starred 3+ of their own new repos | Your new repos got {stars} stars and {self} are from you. You looked at your own work, went "fuck yeah" and clicked. {self} times. | Your new repos got {stars} stars and {self} are from you. You looked at your own work, went "oh, nice" and clicked. {self} times. | keep |
| 26 | 4 | a repo with 50+ commits whose only star is the owner's | {commits} on {repo}. One star. We traced it. The star is coming from inside the house. | same | keep |
| 27 | 5 | 3+ repos last pushed the day they were made | {dead} repos never saw day two. {repo} lived from {date} to {date}. You sick fuck. | {dead} repos never saw day two. {repo} lived from {date} to {date}. You monster. | keep |
| 28 | 6 | the same message 10+ times, "Initial commit" and merges aside | {commits} say "{message}". What does that MEAN? Look at me. What the fuck does that MEAN? | {commits} say "{message}". What does that MEAN? Look at me. What does that MEAN? | keep |
| 29 | 7 | a message of 3 characters or fewer, and one of 200+ on one line | Your shortest commit message is "{short}" and your longest is {longest} characters on one line, like a fucking manifesto. | Your shortest commit message is "{short}" and your longest is {longest} characters on one line, like a manifesto. | keep |
| 30 | 8 | 1 in 5 commits or more between midnight and 5 am | {commits} between midnight and 5 am. What the fuck were you on, and is there any left? | {commits} between midnight and 5 am. Is someone keeping you there? | keep |
| 31 | 9 | 100+ commits, under 5% of them between 9 and noon | {commits} between 9 and noon, all year. We've dug up corpses with better mornings. | same | keep |
| 32 | 10 | 10+ README commits, and more of them than fixes | {readme} about the README, {fix} "fix". The shit doesn't work, but by God it's documented. | {readme} about the README, {fix} "fix". It doesn't work, but by God it's documented. | keep |
| 33 | 11 | 10+ pull requests opened, none reviewed | {prs} opened, 0 reviewed. You're the prick who's always in the toilet when it's time to buy a round. | {prs} opened, 0 reviewed. You're the one who's always in the toilet when it's time to buy a round. | keep |
| 34 | 12 | top repo is their own website, 30+ commits | {commits} on your own website. You moved one button 4 pixels left and back again, you mad bastard. | {commits} on your own website. You moved one button 4 pixels left and back again. | keep |
| 35 | 13 | busiest day is a weekend, 10+ contributions | Your biggest day was a {weekday}: {top} contributions on {date}. Do you know what other people do on a {weekday}? Fucking anything else. | Your biggest day was a {weekday}: {top} contributions on {date}. Do you know what other people do on a {weekday}? Anything else. | keep |
| 36 | 14 | 5+ repos in one day | On {date} you committed to {repos} different repos. Who was chasing you? | same | keep |
| 37 | 15 | new repos in 5+ languages, one of them odd | {langs} languages in your new repos. One was {odd}. In 2026. Who hurt you? | same | keep |
| 38 | 16 | 5+ new repos with no description, at least half of them | {blank} of your new repos have no description. Pick one and tell me what it does. No looking. Exactly, you have no fucking idea. | {blank} of your new repos have no description. Pick one and tell me what it does. No looking. Exactly, you have no idea. | keep |
| 39 | 17 | account 5+ years old, 13 to 99 followers | {followers} followers in {years} years. Jesus only had 12, but he shipped. | same | keep |
| 40 | 18 | 100+ contributions | {total}. We asked around. Nobody noticed shit. | {total}. We asked around. Nobody noticed a thing. | keep |
| 41 | 19 | 30+ days in a row | {streak} days in a row. Blink twice if the repo is making you do this. | same | keep |
| 42 | 20 | one month is 35% of the year or more, 100+ contributions | {share}% of your year happened in {month}. Whatever you were avoiding, it's still there. It has called twice. | same | keep |
| 43 |  | no contributions at all | 0 contributions. We rang the hospitals. We rang the fucking morgue. | 0 contributions. We rang the hospitals. We rang the morgue. | keep |
| 44 |  | 1 to 50 contributions | {total} all year. That's one every {pace}. Glaciers have overtaken you, you lazy shit. | {total} all year. That's one every {pace}. Glaciers have overtaken you. | keep |
| 45 |  | 3,000+ contributions | {total}. That's {pace} a day, every day. Has anyone told your family where the fuck you are? | {total}. That's {pace} a day, every day. Has anyone told your family where you are? | keep |
| 46 |  | 1,000+ followers | {followers} followers. They all watched you do this and nobody called a doctor. | same | keep |
| 47 |  | 30+ days without a contribution | You vanished for {silence} days. Your repos had already split up your stuff. | same | keep |
| 48 |  | account 10+ years old, 50 contributions or fewer | This account is {years} years old. If it was a dog, we'd be having a very hard conversation. | same | keep |
| 49 |  | nothing else fits | {total}. We read everything and couldn't find one thing to take the piss out of. Is this a witness protection thing? | {total}. We read everything and couldn't find one thing to laugh at. Is this a witness protection thing? |  |

## First batch: too polite

Costa kept 1 to 20, then asked for all of them again in a harder tone (22 December). They're
23 to 42 above.

| # | Fires when | Line | Verdict |
|---|---|---|---|
| 1 | nothing in January | Dry January: 0 commits. And the first half of February, to be safe. | rewritten |
| 2 | most new repos have no stars | 43 new repos, 32 with zero stars. You can star your own, you know. | rewritten |
| 3 | they starred their own repos | Your new repos got 31 stars. 7 of them were you. | rewritten |
| 4 | a repo's only star is their own | 199 commits on omarchy-inappropriate-clippy. 1 star. It was you. | rewritten |
| 5 | repos last pushed the day they were made | 12 repos never saw day two. RIP flagstone, 15 August to 15 August. | rewritten |
| 6 | the same lazy message, over and over | 17 commits that just say "stuff". 51 that say "updates". Pray nobody ever runs git blame. | rewritten |
| 7 | very short and very long messages | Shortest commit message: "." Longest: 4,787 characters, on one line. Pick a lane. | rewritten |
| 8 | lots of commits after midnight | 1 in 3 commits went in after midnight. You can tell which ones. | rewritten |
| 9 | hardly any before noon | 42 commits between 9 and noon. All year. | rewritten |
| 10 | more README commits than fixes | 155 commits about a README, 65 that say "fix". Beautifully documented, still broken. | rewritten |
| 11 | opens PRs, reviews none | 73 pull requests opened, 0 reviewed. So it's you. | rewritten |
| 12 | top repo is their own website | Your biggest project of the year was your own website. Of course it was. | rewritten |
| 13 | busiest day is a weekend | Busiest day: Saturday 29 August, 70 contributions. Everyone else was at the beach. | rewritten |
| 14 | many repos in one day | On 6 September you committed to 9 different repos. Finish something. Anything. | rewritten |
| 15 | lots of languages, one of them odd | 12 languages this year, including Batchfile. Nobody made you do that. | rewritten |
| 16 | new repos with no description | 32 of your 43 new repos have no description. What are they? Do you know? | rewritten |
| 17 | old account, few followers | 27 followers in ten years. At this pace you'll hit 100 in 2053. | rewritten |
| 18 | always | 1,422 contributions. The world is broadly the same. | rewritten |
| 19 | long streak | 76 days in a row. Your plants are dead. | rewritten |
| 20 | one month is most of the year | 37% of your year happened in September. What were you avoiding? | rewritten |

These two only work on Costa, so they're out: every line has to work on any profile.

| # | Line | Verdict |
|---|---|---|
| 21 | In March you made windows-rice. By August you were on Linux. Went well, then. | kill |
| 22 | 94 of your commits are a script counting your own applause. | kill |
