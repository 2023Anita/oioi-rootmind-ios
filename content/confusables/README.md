# 易混词辨析 (confusables) — replaces the removed 辣味记巧

Original content (no copying from 新东方/红宝书/online lists). One group per line:

    w1,w2[,w3[,w4]] | 一句话口诀 | w1=区分点 ; w2=区分点 [| w1: English example ; ...]

- Words not in the bank (content/words) carry a trailing `*` (outside partner); every group has ≥1 bank word.
- 口诀 ≤30, 区分点 ≤25 (CJK chars + ceil(other non-space chars / 2)); example ≤12 words.
- Files: 01 前缀陷阱/同根近形 · 02 后缀陷阱 · 03 同音/近音 · 04 意思易混（近义辨析） · 05–09 形近词 A–Z.
- Build/validate: `python3 tools/build_confusables.py` → build/confusables.json
  (`groups` + `wordToGroups` wordId → [groupId]; groupId = sorted words joined by `_`).
  `--app` also writes RootMind/Resources/rootmind-confusables.json (bundled, shown on the card back as 「易混词」);
  CI rebuilds and compares it, then runs `tools/check_confusables.py` against rootmind-content.json.
