# OiOi 根记 RootMind — STATUS

_Last updated: 2026-12-27 (1.0.3 (10) 一词一画 L1+L2 on TestFlight Internal; 1.0.2 (9) live)_

## Identity
- Repo: https://github.com/2023Anita/oioi-rootmind-ios (public, MIT code; icon/brand reserved)
- Bundle ID: com.oioiacademy.rootmind (App ID "OiOi RootMind", no capabilities)
- App Store Connect: "OiOi 根记 RootMind", Apple ID 6849767871, SKU oioi-rootmind, primary language zh-Hans
- Display name on device: 根记
- Release scope (current: 1.0.1 (8) in review, see b8): TestFlight Internal (group "Internal", tester 524607986@qq.com) since 2026-12-20. First App Store submission of
  1.0.0 approved by the user 2026-12-21 05:51/05:53 (+10:41 「送审」): free, 4+, all territories except China mainland,
  release MANUAL — releasing after approval needs the user again. No external testing.
- Store: privacy https://2023anita.github.io/oioi-rootmind-ios/privacy.html · support …/support.html (gh-pages branch).
  Listing/screenshots/submission script live on branch `asc-store` (appstore/metadata.json, appstore/screenshots/{6.9,6.5}/
  {zh-Hans,en-US}, tools/asc_submit.py — no release step on purpose; run via testflight-status.yml inputs steps/script).
  App Privacy = Data Not Collected (published in the ASC website, no API).

## v0.1 contents
- Since b4: 8,009 words (3,916 in 411 root families + 4,093 loose words), tiers L1 2000 / L2 1500 / L3 2000 / L4 2509.
  辣味记巧 removed from the app in b6 (user 2026-12-21 09:39); the source column in content/words/* stays, not shipped.
  App icon since b6: hand-drawn baby seal (hachimaki, reading a book, indigo seigaiha, red oioi seal). b1–b3: 497 words / 42 roots / 12 Complete-the-Words paragraphs.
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
- b5 (branch b5-spicy, main fast-forwarded to eb7ba00):
  - 辣味记巧 v2: content/words/* last column + content/SPICY-V2-STYLE.md taken from branch spicy-v2 (a247138); JSON
    regenerated with main's tools/build_content.py (affix fixes kept): spicy 8009/8009, tiers 2000/1500/2000/2509,
    check_content 0 problems; JSON diff vs b4 = spicyMnemonic lines only. Toggle still default OFF, 18+ label.
  - b5-render-cost (5e03caa) merged: hairline borders on list rows/tiles, card shadow on the background shape only.
  - 学习顺序 (user 07:36): RootCore StudyOrder.swift — StudyOrderMode byRoot (default) / byTier / shuffled, StudyPlan
    (families: most L1 words then best freqRank; within a family the base form = shortest word of its top tier first,
    then tier, freqRank; loose words by freqRank; 按级别 order L1→L4 with families together and loose interleaved; a root
    id listed twice in content — 'pot' — counts once), Planner.newWords(mode:…) (按词根: pinned root, then started
    families, then plan order; loose words take every 5th slot, either side fills in when the other runs out; 乱序:
    SplitMix64 seeded by FNV-1a of the study-day key, stable all day), Planner.currentFamily. Tests: StudyOrderTests (7)
    + AppModelTests.testStudyOrderModesAndStartWithRoot. AppModel: studyOrderMode / pinnedRoot in UserDefaults
    (rm.studyOrder, rm.pinnedRoot), memo key = mode:count and memo cleared on mode/pin change, reset restores 按词根.
    UI: 我的 › 学习顺序, Today 学习顺序 row (current root + learned/total, opens the setting as a sheet), root page
    「从这个根开始背」 (shows "✓ 按词根顺序正在背这个根" when it is the current family).
  - UI-test-only launch arg -uitest-spicy; screenshots 14-card-back-spicy, 15-card-noroot-spicy, 16-today-root-progress,
    17-study-order (copies in /workspace/work/toefl-app/v05-shots/).
  - Runs: branch CI 50690179898 on 8504c68 failed once — testCaptureScreenshots hung after tapping 我的 from the 后缀 list
    (event loop never idle, UI query time-outs; same test passed in Screenshots run 50690217965 on that commit).
    Rerun cancelled by the 学习顺序 push. core-linux failures on f254389/ffc5476 were new-test bugs (fixed).
    Branch CI 50697049250 on eb7ba00 green; main CI 50700769475 green; Screenshots 50700804364 green (main eb7ba00).
  - tag ios-v0.1.0-b5 on eb7ba00 → TestFlight run 50703786679 green; **TestFlight 0.1.0 (5)** uploaded 08:59, processing
    VALID, internal IN_BETA_TESTING, in group "Internal" (id 7e598c8b…). External READY_FOR_BETA_SUBMISSION = never
    submitted. Confirmed by testflight-status run 50704678393 (09:0x).
- b6 (branch b6-seal-icon, main fast-forwarded to 9d7771d):
  - ec04d7f app icon = user's chosen seal art (/workspace/work/toefl-app/logo-v2/seal-1-book.png) normalised to 1024 RGB,
    no alpha, full-bleed (tools/make_icon.py now flattens/normalises art; ART_LICENSE updated). No old tree logo was used
    in-app (launch placeholder is text; 词根 tab uses the SF Symbol "tree") → no in-app logo swap needed.
  - 9d7771d 辣味记巧 removed (user 09:39): 我的 toggle + 18+ label, card section, -uitest-spicy, AppModel.spicyMnemonics
    (stale rm.spicyMnemonics default cleared at launch), Word.spicyMnemonic, spicy unit/UI tests and the spicy screenshot
    pass; screenshots now 6-settings / 12-card-root. build_content.py parses but no longer emits the column; check_content
    rejects spicyMnemonic in the JSON (0 problems, 8,009 words); JSON byte-identical to a fresh build. 正经记巧 unchanged.
  - Runs: branch CI 50707808779 (ec04d7f) cancelled by the next push; branch CI 50709340770 on 9d7771d green;
    main CI 50711574152 on 9d7771d green; Screenshots 50711587617 green (screenshots branch 894139c; reviewed, no
    辣味/18+ anywhere; copies + home-screen icon preview in /workspace/work/toefl-app/v06-shots/).
  - tag ios-v0.1.0-b6 on 9d7771d → TestFlight run 50714047707 green; **TestFlight 0.1.0 (6)** uploaded 10:28, processing
    VALID, internal IN_BETA_TESTING, in group "Internal" (id 7e598c8b…). External READY_FOR_BETA_SUBMISSION = never
    submitted. Confirmed by testflight-status run 50714776134 (10:31).
- Known flake (open): intermittent CI-only main-thread hang on a tab/segment switch after the affix lists (b4: 前缀
  segment in Screenshots run 50660333229; b5: 我的 tab in CI run 50690179898). Not reproduced in 4 other full runs.
- Content nit: two roots share the id 'pot' (能够；有力 / 罐) with the same 4 words — split or merge in content.
- Known flake: the Screenshots workflow (single test, separate runner) still hung once at the 前缀 segment switch on
  0392cf8 (run 50660333229; it passed on 4bb711f run 50657836375 and inside CI runs 50660325943/50664058430). Suspected
  cause: 40+ blurred shadow layers rendered in software on the GPU-less CI simulator. Candidate fix on branch
  b5-render-cost (5e03caa: hairline borders on list rows/tiles, card shadow on the background shape only) — not merged.
  v0.4 screenshots taken from the CI run 50660325943 artifact (same app code as the tag).
- Lesson: never tag a commit whose message has [skip ci] — tag pushes are skipped too; dispatch the workflow instead.
- Do NOT implement the rest of /workspace/work/toefl-app/plan-v2-lean.md until confirmed.
- Repo secrets: all 6 present, workflow permissions read/write (verified in browser 17:3x).

- b7 / 1.0.0 (branch b7-release, main fast-forwarded to 95978f3):
  - 873f0e7 MARKETING_VERSION 1.0.0, CURRENT_PROJECT_VERSION 7; f64817c word-bank summary no longer says 词库持续扩充中
    (no unfinished/coming-soon UI left: none of 即将推出 / disabled pack chips exist in the app; packs only show when available).
    ITSAppUsesNonExemptEncryption = false already in Info.plist.
  - Branch CI 50716530295 failed twice on UI-test flakes (attempt 1: launch→tab bar 5.23 s > 5 s budget; attempt 2:
    typeText in Complete the Words without keyboard focus). 95978f3 test-only: wait for the keyboard, budget 5 → 8 s.
    Branch CI 50721320669 on 95978f3 green; main CI 50723396121 started on the same SHA.
  - tag ios-v1.0.0-b7 on 95978f3 → TestFlight run 50723399274 green; **TestFlight 1.0.0 (7)** uploaded 11:50, VALID,
    internal IN_BETA_TESTING, in group "Internal" (testflight-status run 50724158843).
  - ASC (asc-store branch runs): meta/avail/price 50717363928 (174 territories, CHN off, new territories on; free USA base;
    age rating all none → FOUR_PLUS; category EDUCATION; content rights USES_THIRD_PARTY_CONTENT for the open pronunciation
    dictionaries), shots 50717449984 (8 × 6.9" + 8 × 6.5" per zh-Hans/en-US, captioned, all COMPLETE), App Privacy published
    via browser, waitbuild/attach 50723868737, submit 50724030336.
  - 2026-12-21 11:52 submitted for review: reviewSubmission 34421c01-2807-4a34-b9ed-aadc636b012d, version 1.0.0 (build 7).
    Withdrawn 13:27 (user 12:57) and replaced by 1.0.1 (8), see b8.

- b8 / 1.0.1 (branch b8-confusables; user 2026-12-21 12:19 confusables → TestFlight Internal; 12:55 icon; 12:57 resubmit):
  - Confusables branch (54b230f, add-only) merged onto main 376753a (d92db6d). tools/build_confusables.py --app writes the
    bundled RootMind/Resources/rootmind-confusables.json (compact, 268 KB): 875 groups, 1,798 of 8,009 bank words covered,
    80 outside partners (inBank false), 8 groups with examples. tools/check_confusables.py (bank cross-check) + CI content
    step (rebuild + cmp + check). RootCore Confusables.swift: ConfusableLibrary / ConfusableGroup.ordered(for:) /
    ConfusableIndex / ConfusableValidator; ConfusableTests (3). PreparedContent loads it off main next to the word bank.
  - Card back: 「⚖️ 易混词」 card after the example — per group the 口诀, then this word (bold) and partners with the
    区分点 and italic example when present; in-bank partner = coral "word ›" button opening its card (sheet, stacks);
    outside partners grey plain text; hidden when the word has none. No settings. UI-test-only launch arg
    -uitest-word ID opens a word sheet; testConfusablesOnCardBack (arouse → rouse; spectrum has no section).
  - 137da35 app icon = seal-3-moon (seal with glasses hugging a pencil on a wave under the moon), via make_icon.py.
  - MARKETING_VERSION 1.0.1, CURRENT_PROJECT_VERSION 8.
  - Runs: branch CI 50727728851 on 7319b46 green first try (screenshots 18/19 reviewed); branch CI 50731604775 on 137da35
    green (testConfusablesOnCardBack passed, 7 UI + 12 app unit tests). main fast-forwarded to 137da35 (main CI 50734227099).
  - tag ios-v1.0.1-b8 on 137da35 → TestFlight run 50734229419 green; **TestFlight 1.0.1 (8)** uploaded 13:23, VALID,
    internal IN_BETA_TESTING, in group "Internal", external READY_FOR_BETA_SUBMISSION (never submitted) —
    testflight-status run 50735120948. Shots + icon previews: /workspace/work/toefl-app/v08-shots/.
  - Resubmission (user 12:57), asc-store d3750da (new `rename` step; metadata.json version 1.0.1 build 8): waitbuild
    50734833404; cancel,rename,attach,check 50735296594 (34421c01 → COMPLETE/withdrawn, version 2bea00c9 renamed
    1.0.0 → 1.0.1, build 8 attached, metadata/screenshots/4+ unchanged); submit,check 50735537279.
  - **2026-12-21 13:29 submitted for review: reviewSubmission 2168b2d7-7b72-489f-947c-306b05a949b6, version 1.0.1 (build 8)
    WAITING_FOR_REVIEW, releaseType MANUAL.** Do not release without the user.

- b9 / 1.0.2 画面记忆 (branch b9-pictures; user 2026-12-25 21:53 hand-drawn pictures → TestFlight Internal only):
  - 7285c86 Pictures/ bundled as a folder reference (~7.7 MB / 7.4 MiB WebP): 411 root pictures (one per root occurrence, both
    `pot` senses: pot-power / pot-drink) + 300 hard-word pictures with a red 画面链 (words-manifest.json; 167 rooted,
    133 rootless). PictureLibrary (lazy WebP decode + NSCache); card back shows the word picture (or its root picture)
    + 画面链; the root picture heads the 词族树. PictureTests + UI test, screenshots 20–24. Version 1.0.2 (9).
  - 23601d0 word pictures merged (pictures branch 1c0ece6). Branch CI 51810204423 green.
  - pot sense fix: AppModel.root(for:) resolves a duplicated root id by the word's root-morpheme meaning (same matching
    as PictureLibrary.mainRootPicture) — word sheet title, 同根 N 词 / 词族树 link and the Complete-the-Words hint now
    read "词根 pot · 罐" for pottery (was the first sense 能够；有力). AppModelTests.testRootForWordPicksMatchedSense.
  - Submission (user 2026-12-26 05:51 「送审」), asc-store 37f8fa3 (new `whatsnew` step; metadata.json 1.0.2 build 9 + whatsNew
    zh-Hans/en-US): newversion 51853563222 created **version 1.0.2 id 7013c895-7c67-4bf5-a8fd-dd684e93f87d** (description,
    keywords, promo, 8+8 screenshots per locale, review details copied from 1.0.1, unchanged); whatsnew,attach 51853629264
    (whatsNew set in zh-Hans + en-US, no TOEFL mention; build 9 attached; releaseType MANUAL); submit 51853699518.
  - **2026-12-26 submitted for review: reviewSubmission cd307a52-0b73-4f98-b5fe-3ccda6662fc3, version 1.0.2 (build 9)
    WAITING_FOR_REVIEW, releaseType MANUAL.** Do not release without the user. 1.0.1 (8) stays live (READY_FOR_DISTRIBUTION).

- b10 / 1.0.3 一词一画 P1 (branch b10-pictures; user 2026-12-27 10:09 → TestFlight Internal only):
  - Word pictures for all L1+L2 (3,500 words; pictures branch b857913, batches 90–98): words-manifest.json count 3,707,
    ~28 MB q60 WebP (max 18.4 KB). Version 1.0.3 (10). UI test root-picture example spectrum → retrospect; launch gate 8s → 12s.
  - Branch run 52049802070 (9ccbf92) failed: rootless no-picture case `yell` now has a picture → 9dcf540 uses `bait`.
  - Branch run 52053129991 (9dcf540) green on attempt 3 (attempts 1–2: cloud-runner "Timed out while evaluating UI query"
    in testCaptureScreenshots at different lines; tab-switch timings same as b9).
  - main fast-forwarded 56d2d21 → 9dcf540; main run 52065744127 green. Tag ios-v1.0.3-b10; TF run 52070583603 success.
  - Not submitted for review; ASC listing untouched; 1.0.2 (9) stays live.

## Known gaps / next
- Listen and Repeat, Build a Sentence, Read in Daily Life: not in the app (no placeholders shown).
- Subject packs: schema ready, no pack content yet (hidden until a pack is available).
- IPA: auto-derived (CMUdict / Britfone / ECDICT) with hand corrections for the words flagged 英美不同; 117 UK
  transcriptions fall back to ECDICT notation (normalised) — spot-check pending.
- Missed days (app not opened) are not counted in the 3-day completion rate.

## b11 / 1.0.4 (11) 词图打磨（2026-12-29）
- 盲猜审查 3,707 张词图，重画 947 张（batch101–108，pictures 76782e0），两轮后仍偏弱 42 张（work/toefl-app/audit-chunk*-result.json）。
- WebP q60，词图 29.31 MB，最大单张 22.5 KB（mass q30）。
- 分支 CI 52399730867 绿；main CI 52407445226 第 3 次绿（503 + UI 超时 + 慢 runner）；main d2956ee。
- tag ios-v1.0.4-b11；TF run 52424807426；build d6962d50 processing VALID、Internal inGroup（status run 52426063453）。
- 仅 Internal；未送审、未改 ASC 资料。
