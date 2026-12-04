# undervisited-radar-rank-the-next-roblox-breakout-r3

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/giandraharfan11-crypto/undervisited-radar-rank-the-next-roblox-breakout-r3/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/giandraharfan11-crypto/undervisited-radar-rank-the-next-roblox-breakout-r3/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A program that reads a snapshot of Roblox game records and ranks the
under-25,000-visit titles most likely to pass 100,000 visits within the
next 30 days. It scores each eligible game with a logistic model fitted
on the kit's 12 practice snapshots (recent level, growth, favorites
share, session length, age, spike-ness, recent trend), excludes games
released 60+ days ago (none broke out in practice), sizes the shortlist
to the expected number of breakouts, and answers with an empty list
when the platform is shrinking and no game looks plausible (a
no-breakout week scores 1 only on an empty list).

## Run it

```sh
python3 main.py
```

The program reads every `*.in` snapshot from `/input` (or `$INPUT_DIR`)
and writes `{"ranked": [...]}` to `/output` (or `$OUTPUT_DIR`), one
answer file per input. Python 3.13, standard library only, deterministic,
no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=6neab42c&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
