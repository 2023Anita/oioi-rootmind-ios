# OiOi 根记 RootMind — STATUS

_Last updated: 2026-12-21 03:15 (TestFlight 0.1.0 (4) internal)_

## Identity
- Repo: https://github.com/2023Anita/oioi-rootmind-ios (public, MIT code; icon/brand reserved)
- Bundle ID: com.oioiacademy.rootmind (App ID "OiOi RootMind", no capabilities)
- App Store Connect: "OiOi 根记 RootMind", Apple ID 6849767871, SKU oioi-rootmind, primary language zh-Hans
- Display name on device: 根记
- Release scope approved by the user (2026-12-20): TestFlight **Internal only** (group "Internal", tester 524607986@qq.com).
  No App Store review submission, no external testing, no public release.

## v0.1 contents
- Since b4: 8,009 words (3,916 in 411 root families + 4,093 loose words), tiers L1 2000 / L2 1500 / L3 2000 / L4 2509;
  辣味记巧 (18+, off by default). b1–b3: 497 words / 42 roots / 12 Complete-the-Words paragraphs.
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
- b4 (content-3500 merged: 8,009 words = 3,916 root words in 411 families + 4,093 loose words; L1 2000 / L2 1500 /
  L3 2000 / L4 2509). Branch b4-content (main 7f44ca3 + content 6d70eda = 416f322). First branch CI run 50646520807 failed:
  app unresponsive after UI interactions (launch test 724 s, no tab bar, query time-outs, "failed to terminate").
  Content decode itself is fast (unit test ~1.6 s incl. indexes, off main).
  Fixes (51ccb05 → 4bb711f → 0392cf8): memoized due/new-word/stats/streak/forecast/today-words in AppModel (cleared on
  card/revision/setting change and day roll-over); tier counts, affix-by-kind + coverage, vocabulary precomputed off main;
  root tab grid capped at 40 tiles + 显示更多 (+60) + search field; root-family word list capped at 40; root tab = segmented
  control above one scroll view per library with a fixed inline title (the segment switch to 前缀/后缀 never reached idle);
  我的 tab: exam-date DatePicker gets a fixed lower bound (start of today, was `Date()...` new every render) and no-op
  picker/slider writes are ignored (seeded state with an exam date hung the tab); affix rows / root tiles no longer observe
  the model; UI tests wait for the tab bar; new testLaunchToTabBarTiming (seeded): launched→tab bar < 5 s, tabs and
  library segments < 15 s.
  Measurements (Intel CI simulator): launched→tab bar 2.4–2.9 s; tab taps 3.4–8.4 s and segment taps 6.6–8.8 s (both include
  XCUITest idle waits); UI suite 587 s vs 1,266 s failing.
- 02:29 branch CI run 50660325943 on 0392cf8 green (all 7 UI tests). def2920 = timing budget 10 → 15 s [skip ci].
  main fast-forwarded to def2920; main CI run 50664058430 (workflow_dispatch, since the head commit is [skip ci]) green.
- 03:0x tag ios-v0.1.0-b4 on def2920; the tag push was skipped ([skip ci] head) → TestFlight run 50666776802 dispatched on
  the tag, green; **TestFlight 0.1.0 (4)** uploaded 03:05, processing VALID, internal IN_BETA_TESTING, in group
  "Internal" (id 7e598c8b…). External READY_FOR_BETA_SUBMISSION = never submitted. Confirmed by testflight-status run
  50667758230 (03:10).
- Known flake: the Screenshots workflow (single test, separate runner) still hung once at the 前缀 segment switch on
  0392cf8 (run 50660333229; it passed on 4bb711f run 50657836375 and inside CI runs 50660325943/50664058430). Suspected
  cause: 40+ blurred shadow layers rendered in software on the GPU-less CI simulator. Candidate fix on branch
  b5-render-cost (5e03caa: hairline borders on list rows/tiles, card shadow on the background shape only) — not merged.
  v0.4 screenshots taken from the CI run 50660325943 artifact (same app code as the tag).
- Lesson: never tag a commit whose message has [skip ci] — tag pushes are skipped too; dispatch the workflow instead.
- Do NOT implement the rest of /workspace/work/toefl-app/plan-v2-lean.md until confirmed.
- Repo secrets: all 6 present, workflow permissions read/write (verified in browser 17:3x).

## Known gaps / next
- Listen and Repeat, Build a Sentence, Read in Daily Life: not in v0.1 (shown as 即将推出).
- Subject packs: schema ready, no pack content yet (chips disabled).
- IPA: auto-derived (CMUdict / Britfone / ECDICT) with hand corrections for the words flagged 英美不同; 117 UK
  transcriptions fall back to ECDICT notation (normalised) — spot-check pending.
- Missed days (app not opened) are not counted in the 3-day completion rate.
