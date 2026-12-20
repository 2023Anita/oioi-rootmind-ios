# OiOi 根记 RootMind — STATUS

_Last updated: 2026-12-20 22:15 (TestFlight 0.1.0 (3) internal)_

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
- ff2ece0: chip/start-button/keyboard-tip fixes. CI run 50609104227 green (18:07); Screenshots run 50609110110 green,
  fixes confirmed visually (shots in /workspace/work/toefl-app/v01-shots/).
- 18:1x tag ios-v0.1.0-b1 on ff2ece0 pushed → TestFlight run 50611449420.
- 18:13 **TestFlight 0.1.0 (1)** uploaded (run 50611449420), processing VALID, internal IN_BETA_TESTING, in group
  "Internal" (created by the run, id 7e598c8b…, tester 524607986@qq.com). External state untouched (READY_FOR_BETA_SUBMISSION
  = never submitted). Confirmed by testflight-status run 50612211097.
- b2 (affixes, lean scope per 18:22 note — no new tab): content affixes deduped 223 → 165 (103 prefixes, 62 suffixes; merged
  meanings, variantOf e.g. a-/ac-/af- → ad-, suffix POS, wordIds) in tools/build_content.py; RootCore AffixLibrary
  (dedupe, word lookup, sense) + AffixTests + validator checks; 词根 tab segmented 词根/前缀/后缀, AffixListView,
  AffixDetailView (复习这组 = StudySession .affix); study-card prefix/suffix chip → medium sheet. UI test
  testAffixLibraryAndChipTap + screenshots 7-prefix-list / 8-prefix-detail / 9-suffix-list. Pushed to main as dc27caf.
- 18:45 CI run 50612877250 on dc27caf fully green first try (content, core-linux, ios build+unit+UI tests incl.
  testAffixLibraryAndChipTap). Screenshots run 50613215246 green (screenshots branch 81f97c6); 7/8/9 + 2-card reviewed
  visually, no layout bugs (shots in /workspace/work/toefl-app/v01-shots/). Content nits seen: -it meaning shown as
  "词尾" (not a real sense), in- lists both 在上 and 在…上.
- 18:48 tag ios-v0.1.0-b2 on dc27caf → TestFlight run 50615340305 green; **TestFlight 0.1.0 (2)** uploaded 18:54,
  processing VALID, internal IN_BETA_TESTING, in group "Internal" (id 7e598c8b…, access to all builds). External
  READY_FOR_BETA_SUBMISSION = never submitted. Confirmed by testflight-status run 50616249599 (18:58).
- b3 (UI polish): tier rows left-aligned; morpheme blocks use merged affix sense (db07bc3); root tree relaxation
  layout, no overlapping nodes, taller canvas (5147045); prefix/suffix lists use eager VStack to stop UI-snapshot hangs
  (c2f5d28). Main CI run 50632019891 on c2f5d28 green.
- 22:00 tag ios-v0.1.0-b3 on c2f5d28 → TestFlight run 50634564437 green; **TestFlight 0.1.0 (3)** uploaded 22:04/22:05,
  processing VALID, internal IN_BETA_TESTING, in group "Internal" (id 7e598c8b…). External READY_FOR_BETA_SUBMISSION =
  never submitted. Confirmed by testflight-status run 50635258783 (22:1x; first check 50635024777 ran before the build
  was visible).
- Do NOT implement the rest of /workspace/work/toefl-app/plan-v2-lean.md until confirmed.
- Repo secrets: all 6 present, workflow permissions read/write (verified in browser 17:3x).

## Known gaps / next
- Listen and Repeat, Build a Sentence, Read in Daily Life: not in v0.1 (shown as 即将推出).
- Subject packs: schema ready, no pack content yet (chips disabled).
- IPA: auto-derived (CMUdict / Britfone / ECDICT) with hand corrections for the words flagged 英美不同; 117 UK
  transcriptions fall back to ECDICT notation (normalised) — spot-check pending.
- Missed days (app not opened) are not counted in the 3-day completion rate.
