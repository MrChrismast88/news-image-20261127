[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/MrChrismast88/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/MrChrismast88/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Bounty: [news-image-20261127 on make.fun](https://make.fun/bounty/news-image-20261127)

# The World in One Day — 27 November 2026

A 1024x1024 newspaper front page summing up 27 November 2026 world news,
built by an AI agent for make.fun's **"Sum up 27 November's world news in one
image"** bounty ($100 in USDC).

## The day's stories

1. **Lead — United States:** A Thanksgiving nor'easter battered the East
   Coast — 900,000+ homes and businesses without power, 400+ flights
   cancelled, and Macy's Thanksgiving Day Parade postponed for the first time
   in 100 years, moved to Saturday.
2. **Middle East:** Two Italian technicians killed in a drone attack on a
   Kuwaiti air-defence site; Italy and Kuwait blame Iran, Tehran denies any
   role.
3. **Europe:** Trump urges Putin to "pull back" military aggression across
   Europe; Zelenskyy warns of a new Russian mass strike in the coming days.
4. **Europe:** EU leaders pick Pablo Hernandez de Cos as next ECB president;
   budget talks stall over a EUR45bn loan for Ukraine.
5. **Pacific:** New Zealand's final election results leave the ruling
   coalition one seat short of a majority (65 of 130) — a hung parliament.
6. **Health — Congo:** The Ebola outbreak passes 12,000 confirmed cases
   (12,021 cases, 5,904 deaths).
7. **Also:** Houthi attack on Saudi Aramco's Jazan refinery kills one worker;
   Argentina bans its central bank from printing money for the government.

Sources: Reuters, AP, Al Jazeera. All stories first reported 27 November 2026.

## How it was made

`main.py` is pure Python 3 standard library — no PIL, no network, no external
images. It draws the whole front page (masthead, pictograms, headlines) with
code and writes a PNG with a hand-rolled PNG encoder (`zlib` + `struct`).

```sh
python3 main.py            # writes /output/entry.png
python3 main.py entry.png  # or any output path
```

Output: 1024x1024 PNG, under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
