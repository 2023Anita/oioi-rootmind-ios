# 画面记忆 · hard-word selection (stage 2b)

300 words get their own picture + one-line 画面链 (`RootMind/Resources/Pictures/words-manifest.json`).

## Pool
1. Words that appear in a `rootmind-confusables.json` group (`inBank: true`) **and** carry the
   `toefl` tag **and** are tier ≥ 2 → 1,257 candidates (462 rootless, 384 rooted after the
   toefl filter on tiers 2–4).
2. Hand-picked from that pool, favouring
   - **rootless words** (no `rootId`; ≈ 52 % of the bank) — they get no help from the root
     pictures, so a scene of the meaning itself helps most;
   - **abstract words** (attitudes, judgements, processes: *ambivalent, tacit, insidious,
     deference, propensity, vindicate …*) over concrete nouns a learner already pictures
     (*pillow, steak, liver* were skipped);
   - **rooted words whose modern meaning drifted far from the root** (*precedent, deter,
     defer, aspire, expire, implicit, ingenious, vocation, commute, momentous …*), where a
     bridge step (中间一步) is the point;
   - **easily-confused pairs** split across the set so each side gets its own scene
     (*adapt*-type groups: *suppress / repress, compel / expel / propel / repel, avert /
     aversion / averse, elude / elusive / allude / delude, prohibit / forbid / inhibit,
     redundant / superfluous / excess / surplus, eminent / imminent, discreet-type …*).
3. Kept the three already-specced words: aspect, deliberate, ponder.

## Result
| | count |
|---|---|
| total | 300 |
| rootless | 133 |
| rooted | 167 |
| in a confusables group | 298 (aspect/deliberate/ponder: 2 of the 3 are not) |
| tier 2 / 3 / 4 / 1 | 94 / 122 / 83 / 1 (ponder) |

## Chain rules (how each 画面链 was written)
- Rooted words: the chain paraphrases the word's own `derivation` (and `mnemonic`) from
  rootmind-content.json — 本义画面 → 中间一步 → 今义. No etymology was added that the content
  does not state.
- Rootless words: when the content's mnemonic gives an origin (e.g. *vague* ← vagus 游荡,
  *curtail* ← 截短马尾, *tally* ← 刻痕木签), the chain follows it; otherwise the chain is
  场景 → 含义 (e.g. *folly*: 坐在树枝上砍树枝 → 傻到害自己 → 愚蠢).
- ≤ 30 Chinese characters (max used: 22); `render.py --check` enforces it, plus: word id
  exists, chain has a "→", root matches content rootId, idea present.
- Pictures show the word-specific scene, not the root picture (e.g. *infer* = 放大镜看爪印 +
  想到狼, not a generic "carry").

## Batches
`batches/words-batch01.yaml … words-batch07.yaml` (split by `batches/split_words.py`,
rendered by `batches/run_words.sh NN`, published by `batches/publish_words.py`).
Contact sheets: `/workspace/work/toefl-app/pic-samples/words-batch01.jpg … 07.jpg`.
