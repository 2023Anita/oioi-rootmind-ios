# OiOi 根记 RootMind — STATUS

_Last updated: 2026-12-20 (v0.1 build in progress)_

## Identity
- Repo: https://github.com/2023Anita/oioi-rootmind-ios (public, MIT code; icon/brand reserved)
- Bundle ID: com.oioiacademy.rootmind (App ID "OiOi RootMind", no capabilities)
- App Store Connect: "OiOi 根记 RootMind", Apple ID 6849767871, SKU oioi-rootmind, primary language zh-Hans
- Display name on device: 根记
- Release scope approved by the user (2026-12-20): TestFlight **Internal only** (group "Internal", tester 524607986@qq.com).
  No App Store review submission, no external testing, no public release.

## v0.1 contents
- 497 words / 42 roots / 12 Complete-the-Words paragraphs; tiers by ECDICT frequency (L1 115, L2 96, L3 101, L4 185).
- Study card, FSRS-5 (Swift port, tests), dynamic daily quota (tests), word-family linkage, root tree, Complete the Words,
  word bank + placement test, curve/stats, settings (baseline, exam date, retention, accent, Sunday review-only, reset,
  credits, ETS disclaimer). SwiftData store, PrivacyInfo.xcprivacy, ITSAppUsesNonExemptEncryption = false.

## Build / release log
- 5c47451…5028575: first CI iterations (test arg order, UI selectors, SwiftData App Support dir, settings scroll, back button).
- 17:33 Screenshots run 50606291472 on 5028575 green → screenshots branch. Visual review found: morpheme chips on the
  study card wrap and overlap the formula line (FlowLayout rounding), keyboard "slide to type" tip covering the
  Complete-the-Words shot, start button hidden under the floating tab bar. Fixed next commit (1-pt tolerance in
  FlowLayout, start button moved under the quota card, simulator keyboard tip disabled in CI/screenshot workflows).
- 17:42 CI run 50606284088 on 5028575 fully green (content, core-linux, ios build+unit+UI tests).
- Repo secrets: all 6 present, workflow permissions read/write (verified in browser 17:3x).

## Known gaps / next
- Listen and Repeat, Build a Sentence, Read in Daily Life: not in v0.1 (shown as 即将推出).
- Subject packs: schema ready, no pack content yet (chips disabled).
- IPA: auto-derived (CMUdict / Britfone / ECDICT) with hand corrections for the words flagged 英美不同; 117 UK
  transcriptions fall back to ECDICT notation (normalised) — spot-check pending.
- Missed days (app not opened) are not counted in the 3-day completion rate.
