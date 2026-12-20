# OiOi 根记 · RootMind

**学一个根，记一族词。** A word-root vocabulary app for the 2026 TOEFL iBT® (iPhone, SwiftUI, fully offline, no account).

- 词根积木卡：each word split into prefix / root / suffix blocks with Chinese meanings, a mnemonic (记巧) and an academic
  example sentence with subject tag; US + UK IPA, offline system voices (en-US / en-GB), 英美不同 badge.
- FSRS-5 spaced repetition (target retention 90 %, adjustable 85–95 %), four buttons 忘了 / 模糊 / 记得 / 秒杀 showing the
  next interval; a lapse pulls one learned sibling from the same root into today's queue (词族联动).
- Dynamic daily new-word quota from your baseline (see `Packages/RootCore/Sources/RootCore/Quota.swift`).
- Word-family tree with mastery colours, Complete the Words practice (C-test style), word bank tiers L1–L4,
  5-minute placement test, retention / forecast stats.

v0.1 content: 497 words under 42 roots, 12 Complete-the-Words paragraphs (`content/`).

## Build

```sh
brew install xcodegen && xcodegen generate && open RootMind.xcodeproj
cd Packages/RootCore && swift test          # core logic, also on Linux
sh tools/fetch_data.sh build/data && python3 tools/build_content.py --data build/data   # rebuild the word bank
```

CI: `.github/workflows/ci.yml` (content rebuild check, RootCore tests on Linux, app + unit + UI tests on the iOS simulator).
A tag `ios-v*` runs `ios-testflight.yml` (fastlane → TestFlight **internal testing only**).

## Content and data sources

| What | Source | License |
|---|---|---|
| Morpheme splits, mnemonics, example sentences, Complete-the-Words paragraphs | Original OiOi content (AI-assisted drafting, human review) | MIT (this repo) |
| US IPA | [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict), ARPAbet → IPA | BSD-2-Clause |
| UK IPA | [Britfone 3.0.1](https://github.com/JoseLlarena/Britfone) (Jose Llarena) | MIT |
| Frequency rank, exam tags, fallback UK IPA | [ECDICT](https://github.com/skywind3000/ECDICT) (skywind3000) | MIT |
| Scheduling algorithm | [FSRS](https://github.com/open-spaced-repetition) formulas and default parameters (FSRS-5), ported to Swift | MIT |

No content from commercial word books (e.g. New Oriental 红宝书 / 绿宝书) or other vocabulary apps is used.
Words without a reliable etymology are not force-split.

## Trademarks

Not affiliated with or endorsed by ETS. TOEFL® and TOEFL iBT® are registered trademarks of ETS.
本 App 与 ETS 无关联。

## License

Code and original content: MIT (see `LICENSE`). OiOi name, icon and artwork: all rights reserved (see `ART_LICENSE.md`).
