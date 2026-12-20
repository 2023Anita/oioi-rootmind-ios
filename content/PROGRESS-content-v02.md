# RootMind content v0.2 — progress log

Branch: `content-3500` (clone at /workspace/work/toefl-app/content-v02/repo, based on main dc27caf). Never pushed to main.

## Plan
- Goal 1 (milestone): core bank ≈ 3,500 (existing 497 + ~3,000 new), tiers by position in the frequency-sorted bank
  (L1 ≤2000, L2 ≤3500, L3 ≤5500, L4 rest). Then goal 2: L3/L4 to ~8,000.
- Candidates: ECDICT `toefl` tag, minus `zk` (middle-school basics), minus pure inflections / British variants,
  ranked by min(frq, bnc) → `sel/core.tsv` (3,003). Proper nouns / names / sports & US-politics jargon skipped by hand.
- Tool changes on the branch (tools/, not app code): `#+ rootId` continuation headers; `content/words/noroot*.txt` →
  JSON `looseWords` (ignored by the current app decoder → app keeps working; app needs `rootId` optional + loading
  `looseWords` to show them); tier by bank position; example 12–25 words enforced for new files; tools/check_content.py
  (offline mirror of ContentValidator + extra checks).
- Generation: written by Hark directly (no external LLM — ModelScope token returns 401, OpenRouter free pools 429).
  Each batch: write → build+check → self-review pass (etymology real / TOEFL sense / example 12–25 natural / dups) → commit.

## Batches
- B1 (12.txt): +117 words into existing roots (spect, port, dict, duc, ject, mit, vert, tract, struct, fer, pos, cede, tain, cept, press, rupt, vis, graph, log, voc, mov). Reviewed: removed 'pose' (pausare, not ponere → no-root), opportunity re-glossed as port 'harbour'. Build+check pass. Total 614.
- B2 (13.txt): +115 words, 14 new roots. Review removed province (folk etym.), spontaneous (sponte ≠ spondere), exaggerate (agger), agriculture (ager) → later families/no-root. Total 729.
- B3 (14.txt): +133 words, 14 new roots. Review: allege removed (aleger/litigare), dialect re-glossed (Greek legein 'speak'). Total 729.
- B4 (15.txt): +127 words, 15 roots. Review: rigid/rigorous removed (rigere ≠ regere); republic/bankruptcy compound elements turned into root tokens so they don't pollute the prefix list. Total 975.
- B5 (16.txt): +119 words, 15 roots. Review: kingdom removed (Germanic -dom ≠ domus); agriculture/agricultural under cult with [agri] as a second root token.
- Spicy (user request 18:49): optional 11th column 辣味记巧 → JSON `spicyMnemonic` (app ignores until toggle exists). s01: 210 written for v0.1 files 01–04.
- B6 (17.txt): +102 words w/ spicy inline. Review: dup manuscript removed; anecdote noted as Greek cognate; manifest 2nd element hedged.

## How to continue (for any later run)
- Remaining core candidates: regenerate with the snippet in select.py / `sel/remaining.txt` (words in sel/core.tsv not yet in the JSON).
  Skip names/US-politics/sports jargon (harry, ken, wright, ford, catholic, democrat, congressional, touchdown, pitcher, solicitor…).
- New files: content/words/NN.txt (next = 18). Roots: `# id | forms | 中文 | gloss | origin`; extend an existing family with `#+ id`.
  No-root words: content/words/noroot-NN.txt, split and 推导 EMPTY. Line = 9 fields [+ flags [+ 辣味记巧]].
- Examples must be 12–25 words (aim 14–20) and contain the headword string exactly (use base form, not 'specifies').
- Words parked for no-root / other families: later_noroot.txt.
- Gate: ./commit.sh "msg" (build + check, commits only if both pass). Spicy back-fill: tools/merge_spicy.py spicy/sNN.txt.
- Spicy back-fill still missing for batches 1–5 (12.txt–16.txt).
- B7 (noroot-01.txt): +120 no-root words with spicy. Total root+loose 1291.
- B8 (18.txt): +118 words, spicy inline. Review removed threat (Germanic) and deliberate (libra ≠ liber).
- B9 (noroot-02.txt): +118 no-root words with spicy.
- Paragraphs: +30 (p13–p42), original, academic topics; builder checks 60–120 words and ≥4 bank words each.
- B10 (19.txt): +71 words, Greek-root families, spicy inline. Builder: root family minimum 5 → 4 (genuine small families).
- B11 (20.txt): +80 words, 13 roots, spicy inline.
- B12 (21.txt): +88 words extending existing families; builder: '#+ id | f1,f2' adds spellings.
- B13 (noroot-03.txt): +~160 no-root words with spicy. Policy: 'no-root' = no transparent English split (incl. monomorphemic Latin/Greek loans); etymology mentioned in 记巧 when it helps.
- B14 (22.txt): ~+115 words, 18 roots. Review: incentive (incinere) & optimal (optimus) removed; consider/desire marked 一说 (sidus etymology uncertain).

## Interim status — 2026-12-20 ~20:00 CST (session stopped before the 3,500 milestone)
- Branch content-3500 pushed to origin (last commit see `git log -1`); main untouched.
- Bank: 1,932 words = 1,535 root-family words + 397 no-root (looseWords); 1,435 new vs v0.1's 497.
- Roots 174 (v0.1: 42); affix list 154 prefixes / 155 suffixes (auto-built from splits; includes some compound
  elements such as agri-, bene-, sacr- given as prefixes with explicit meanings).
- Paragraphs 42 (v0.1: 12; +30 original, 70–100 words each).
- 辣味记巧: 1,365 / 1,932 (71%) — all v0.1 words, every word from batch 6 on; batches 1–5 (12–16.txt) still missing.
- Tiers: by position in the frequency-sorted bank → currently all 1,932 are L1 (L2 starts at #2,001).
- IPA: US 1,929 CMUdict / 3 ECDICT; UK 1,637 Britfone / 293 ECDICT-normalised (spot-check pending); 49 flagged 英美不同.
- Validation: tools/build_content.py + tools/check_content.py pass (0 problems). Swift RootCore tests not run locally
  (no Swift toolchain) — CI on the branch will run them.
- Still to do for the 3,500 milestone: ~1,570 words (remaining core candidates: regenerate list as in "How to continue").
  Then L3/L4 to 8,000 (candidate list beyond the toefl tag: gre/ielts/AWL by frequency).
- App follow-ups (not done, app code untouched): decode `looseWords` (rootId "" / empty morphemes) and optional
  `spicyMnemonic`; 辣味记巧 toggle (default off, 18+).

## Resume session 2 — 2026-12-20 evening (CST)
- B15 (23.txt) +89, 16 new roots; B16 (24.txt) +92, 19 roots; B17 (25.txt) +75, 16 roots; B18 (26.txt) +87 extending 40 families.
  Bank 2,275 after B18 (head 4b7a0b7). rival moved from noroot-03 into new root riv.
- B19–B25: noroot-04…09 (+~770 no-root), 27.txt (+75 family words). Bank 3,114 at ff17bf6.
- Helpers: lint.py FILE (example length / headword check), setex.py FILE < word\ten\tzh (replace examples).
- Spicy in new batches: bolder style (hookup/hangover/toilet/body humour, no explicit acts).

## MILESTONE — core 3,500 reached (2026-12-20 late evening CST)
- Commit c5930c5 on content-3500: 3,511 words = 1,948 root-family + 1,563 no-root (looseWords); 225 roots.
  B26–B28: noroot-10/11/12. Tiers by bank position: L1 2,000 / L2 1,500 / L3 11.
- build_content.py + check_content.py: 0 problems. Spicy 2,944/3,511 (84%).
- Next: spicy for 12–16.txt (bolder style pass), UK IPA spot-check, then L3/L4 (gre/ielts by frequency).

## Session 2 wrap-up — 2026-12-20 late night CST
- Head: see `git log -1` on content-3500 (pushed). Bank 3,639 = 1,948 root-family + 1,691 no-root; roots 225.
  Tiers: L1 2,000 / L2 1,500 / L3 139.
- Spicy: 3,639/3,639 (100%). 12–16.txt filled (s04, s05: 567 words) in the bolder style; style pass rewrote
  v0.1 files 01–04 (s06, 191 words). Older batches 17–22 / noroot-01–03 / 05–11.txt still carry the milder style.
- IPA: 453 UK fallbacks from ECDICT spot-checked (scripted scan for rhotic vowels, r-codas, stray symbols, double
  primary stress + 60-word random eyeball); 20 hand overrides added to IPA_OVERRIDES in tools/build_content.py.
- L3/L4: noroot-13 (+125) started L3. Remaining toefl-tag candidates: 236 in sel/remaining.txt (some names /
  jargon to skip). After that: ECDICT gre/ielts by frequency (regenerate with select.py pick({'gre','ielts'}, ...)).
- Lesson: write examples at 15–20 words up front; run ../lint.py FILE before build to catch <12-word examples.
- Next file names: 28.txt (root families), noroot-14.txt.

## Session 3 — 2026-12-20 night (CST)
Head 93c368c on content-3500 (pushed; main untouched). Both validators pass (build_content + check_content, 0 problems).
- Bank 3,848 = 2,496 root-family + 1,352 no-root; roots 403 (was 225). Tiers L1 2,000 / L2 1,500 / L3 348.
- Priority 1 (root coverage): no-root 1,691 → 1,230 on the old 3,639 words (−461; 46% → 34%). Now 1,352/3,848 (35%) incl. new L3 words.
  - tools/build_content.py MIN_FAMILY 4 → 2; tools/check_content.py family minimum 4 → 2 (app's Swift validator has no minimum).
  - 28.txt (250 moved, ~70 new small roots: prox, imit, real, milit, mar, tut, empt, bon, sphere, tempt, pact, phan, limin, vast, virt, journ, calc, sol, sacr, caut, nutr, typ…),
    29.txt (132: quant, evit, minere, count, rend, sure, front, cell, person, charact, estim + OE families draw/stand/set/come/see/look/lie/go/break/cast/hold/fold/load/whelm),
    30.txt (79: bind/bond/band/bundle, strike/stroke, summ, pred, range, entr, can/chann, chord, arcus, carr, wit, ton, chart, court, ward…),
    31.txt (29 moved so L3 newcomers have families).
  - Tooling: ../morph/apply_moves.py MOVES OUTFILE (moves lines "word | split | 推导 [| 记巧]" out of noroot files; headers copied).
  - Honesty notes: kept out on purpose — perform (folk), religious (re+ligare disputed; NB `religion` already sits in lig with 一说),
    authority (h is a false spelling), issue/system/official (opaque), consult/counsel (uncertain), adj+ly pairs.
  - Remaining no-root = mostly Germanic monosyllables and opaque loans; a further pass would give low value.
- Priority 2 (spicy bolder pass, morpheme-based): rewritten 05–11.txt (306) + 17–20.txt (323) = 632 lines (s07–s10).
  Still milder: 21–22.txt (148), noroot-01–11 (1,004 left there) and the 490 words moved into 28–31 from those files.
- Priority 3 (L3): +58 in root families (32.txt) + 151 no-root (noroot-14.txt). TOEFL-tag candidates finished
  (skipped names/jargon/Brit variants: democrat solicitor catholic harry ken ford wright touchdown pitcher congress(ional/man)
  cowboy cassette rap modem wan aluminium manoeuvre butt hazel dime rancher announcer badger mince hamlet lust).
  Next list: sel/next_gre_ielts.tsv (1,200 ECDICT gre/ielts by frequency, not yet hand-filtered; contains basics like case/program/type).
- Next file names: 33.txt (root families), noroot-15.txt.

## Session 4 — 2026-12-20 late night (CST)
- Priority 1 DONE: morpheme-based bolder 辣味记巧 for the 490 words in 28–31.txt (s11–s14), 21–22.txt (148, s15),
  noroot-01–11 (1,004, s16–s20; no-root jokes tied to meaning or a sound hook 音近…). All spicy now in the bold style.
  `religion` 推导 now starts with 一说. Checked: every spicy line contains its headword.
- Priority 2 (L3/L4 from sel/next_gre_ielts.tsv, hand-filtered): dropped zk-level basics (case, program, power, view, type,
  color, skin, stuff…), names/places (york, sydney), UK spellings (defence, licence, fibre, tyre, mould, storey, plough,
  sulphur, cosy, pretence, enquire…; US forms used where useful), UK legal/politics jargon (exchequer, barrister, magistrate,
  vicar, tenancy, writ, chancellor…), and topics unfit for jokes (suicide, abortion, cocaine, massacre, atrocity,
  assassination, religion-specific nouns such as mosque/pastor/prophet/crusade/bible).
  - 33.txt (+71) and 34.txt (+73) family words; new root aug (author/augment/auction). Subjects must be in SUBJECTS
    (map 法律→政治, 健康→医学, 科技/科学→物理, 商业/管理→经济, 艺术→艺术史, 文学→语言, 城市/交通/新闻/哲学→社会).
  - Later in session 4: 35.txt (+57), 36.txt (+65), 37.txt (+44; new roots centr, vest), noroot-15 (+71), noroot-16 (+79),
    noroot-17 (+78). All with bold spicy inline.
- STATUS at end of session 4: head = `git log -1` on content-3500 (pushed; main untouched). Bank 4,375 =
  2,795 root-family + 1,580 no-root; roots 406. Tiers L1 2,000 / L2 1,500 / L3 875 / L4 0. Spicy 4,375/4,375.
  build_content + check_content: 0 problems.
- NEXT: sel/next_gre_ielts_filtered_remaining.txt = 425 hand-kept candidates still to write (mostly no-root; a few have
  roots: breakthrough→break, envy→vis(invidia), redeem→empt, naive→nat, affiliation/meditation are NOT in existing roots).
  After that the 1,200-word list is exhausted → regenerate the next list from ECDICT (gre/ielts/cet6 by frequency) to
  continue toward 8,000 (≈3,200 more after the 425). Next file names: 38.txt, noroot-18.txt.
- Lesson (again): write English examples at 15–20 words; when padding a short example, pad the English AND the 中文 together.

## Session 5 — 2026-12-20 night (CST)
- Affix-table clean-up (commit 5a70ede): compound / combining elements that had leaked into the prefix or suffix list
  are now root tokens `[x](义)` (just, juris, ver, aque, anni, manu, main, coni, proli, parti, bank, seismo, topo,
  anthropo, archaeo, chrono, termino, method, physio, meteoro, pale, onto, loco, arti, magni, plat, oxy, patho, nitro,
  ideo, nav, pos, priv, pest, hom, demo, bureau, aristo, metro, cosmo, biblio, qual, sacr, hier, patri, sim, atmo,
  stereo, sun, broad, house, safe; suffix side fic, fact, fest, tect, lat, cip, graph(y), pul, euver, stat, gage, naut,
  pedia, soph, anthrop, ev, oti, libr, val, edy, point, down, up, back, angul, folio, robe, hydr, amin, ign).
  ect/icr/aign/agne → grey link letters. ne- → variant of neg- (Latin negative particle ne-/nec-/neg-); sur- = super-
  everywhere (surrogate re-split su(b)+~r+[rog]); sug/red/rap/ec now carry their base (sub/re/re/ex).
  Affix list: prefixes 154 → 129 (now 132 after genuine semi-, ambi-, mis- arrived), suffixes 180 → 177.
  Kept as prefixes on purpose: standard combining-form prefixes (auto bio geo tele micro photo hydro psycho eco aero
  astro, number prefixes uni bi tri du multi mill cent hemi pan proto, bene male equi homo hetero pen).
- 425 filtered candidates DONE: 38.txt (+11 family words), noroot-18…22 (+414).
- New candidate list: sel/next2.tsv (1,600 ECDICT gre/ielts/cet6 by min(frq,bnc), excluding bank + the old reviewed
  list) → hand/rule-filtered sel/next2_filtered.txt (1,077: dropped basics, UK spellings, names/religion/sex/violence
  terms, simple -ly adverbs) → sel/next2_remaining.txt = what is still to write (855 after this session).
  Written from it: 39.txt (+67 family), 40.txt (+66 family), noroot-23 (+87).
- STATUS end of session 5: head = `git log -1` on content-3500 (pushed; main untouched). Bank 5,018 = 2,938 root-family
  + 2,080 no-root; roots 406. Tiers L1 2,000 / L2 1,500 / L3 1,518 / L4 0. Spicy 5,018/5,018. Validators 0 problems.
- NEXT: continue sel/next2_remaining.txt (855) — first pull out family words (many: respectful-type derivatives fit
  existing roots), then no-root. Next files: 41.txt, noroot-24.txt. After that ≈2,100 more to 8,000 → extend next2
  beyond 1,600 (same filter). Lesson (3rd time): examples ≥15 words when drafting; lint before build.

## Session 6 — 2026-12-20 late night (CST)
- ALL commits carry "[skip ci]" (user 21:59: pushes to content-3500 were triggering macOS CI and competing with main's b3 build).
- next2 list FINISHED: family words → 41.txt, 42.txt, 43.txt; no-root → noroot-24 … noroot-30.
  Dropped from next2 (sel/skipped_next2.txt): obituary, dependant, cripple, tuberculosis, malaria, coma, caste, pagan.
- next3 list BUILT: sel/next3.tsv (3,400 ECDICT gre/ielts/cet6/toefl/ky by min(frq,bnc), excluding bank + next2 + old lists)
  → rule filter (gk basics, -ly of bank adjectives, inflections, UK spellings) sel/next3_auto.tsv (3,259)
  → hand drop list sel/next3_drop.txt (145: slurs, sex/body, religion-specific, death/tragic illness, UK forms, brands, obsolete)
  → sel/next3_filtered.txt (3,114) → sel/next3_remaining.txt = still to write (prune with `python3 rem.py sel/next3_remaining.txt`).
  Family words from the top ~2,200 of next3 → 44.txt … 49.txt (~470); then no-root from the top → noroot-31.
- New small forms/tokens this session: fus found, cede cest, estim esteem, punct poign, angl angul, nutr nour, frag fring, sal sil,
  mens meas, tract treat, caut cav, strict strait, bon boun, utter ut, techn tech, vast waste, phan phat, lax leash; one-off compound
  elements as root tokens ([not][with][still][hap][most][on][by][acr][baro][cide][sti][edi][facet][acu] …).
- Helpers: ../rem.py [list] (prunes a candidate list against the built JSON), ../affixdiff.sh REF (shows prefixes/suffixes new vs a
  commit — keep one-off elements out of the affix list; use ~link or [token](义)).
- Lesson (4th time!): draft English examples at 16–20 words; run ../lint.py before build.
- STATUS end of session 6: head = `git log -1` on content-3500 (pushed, every commit [skip ci]; main untouched).
  Bank 6,574 = 3,590 root-family + 2,984 no-root; roots 406; tiers L1 2,000 / L2 1,500 / L3 2,000 / L4 1,074.
  Spicy 6,574/6,574. build_content + check_content: 0 problems. Affix list: 141 prefixes / 178 suffixes.
  Files this session: 41–49.txt (family), noroot-24 … noroot-33.
  UK IPA: scripted scan of all session-6 words (rhotic marks, r-codas, double primary stress, ECDICT junk) + 40-word eyeball
  → 25 UK (+1 US: ferocious) overrides added to IPA_OVERRIDES.
- NEXT (≈1,426 to reach 8,000): continue sel/next3_remaining.txt from the top (2,401 left, ordered by frequency; prune first with
  `python3 rem.py sel/next3_remaining.txt`). Most remaining top words are no-root; still pull genuine family words into 50.txt+
  when they appear (e.g. repetitive/pet were already written as no-root — fine). Next files: 50.txt, noroot-34.txt.
  Keep dropping as you go: slurs/vulgar double meanings (prick dropped), sex/body, religion-specific, tragic/death terms.

## Session 7 — 2026-12-20/21 night (CST) — 8,000 REACHED
- Bank 8,009 = 3,916 root-family + 4,093 no-root (looseWords); roots 411 (+5: greg, err, verg, son, fix).
  Tiers L1 2,000 / L2 1,500 / L3 2,000 / L4 2,509. Spicy 8,009/8,009. build_content + check_content: 0 problems.
- Files: 50–55.txt (+~330 family words, pulled first from next3 by a root-form scan), noroot-34…47 (~1,105).
  All commits [skip ci]; main untouched.
- Dropped as unfit (sel/skipped_next3.txt; prune with `python3 drop.py`): bombardment calamity arson concussion.
- Builder change (tools/build_content.py): a word with no CMUdict/ECDICT US IPA may take a hand US value from
  IPA_OVERRIDES (needed for "courteously").
- UK IPA spot-check of the 1,435 session-7 words: scripted scan (rhotic marks, r-codas, double primary stress,
  ECDICT junk chars є ε ^ \\ "-" variants) → 40 UK overrides + 1 US (alternation); 40-word random eyeball OK.
- Whole-bank QA (8,009): duplicates 0; headword missing from example 0; empty fields 0; spicy without headword 0
  (fixed regulatory, representative); root-family spicy glosses not naming a real morpheme or its meaning: 15 → 0
  (re-tied due/duty/initial*/exit/union/unity/unique/unit/reliability/reunion/regulatory/representative).
  Example length: 479 examples outside 12–25 words, ALL in legacy v0.1 files 01–11.txt (exempt by LEGACY_FILES;
  mostly 8–11 words). Every file from 12.txt on is within 12–25. Optional follow-up: lengthen the 479 legacy examples.
- Remaining candidates: sel/next3_remaining.txt (964, not needed for 8,000).
- Lesson (5th time): drafts keep landing at 10–11 words — write 15+ word examples or run ../lint.py before build.
