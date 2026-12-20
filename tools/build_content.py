#!/usr/bin/env python3
"""Build RootMind's bundled word bank (RootMind/Resources/rootmind-content.json).

Inputs
  content/words/*.txt      hand-written entries (morpheme split, mnemonic, example) — original OiOi content
  content/paragraphs.txt   hand-written Complete-the-Words paragraphs — original OiOi content
  --data DIR               third-party open data (not committed; downloaded by tools/fetch_data.sh):
     cmudict.dict          CMU Pronouncing Dictionary (BSD-2-Clause) — US IPA via ARPAbet
     britfone.csv          JoseLlarena/Britfone 3.0.1 (MIT) — British RP IPA
     ec.tsv                subset of skywind3000/ECDICT (MIT) — frequency rank, exam tags, fallback IPA
The generated JSON IS committed, so the iOS build never needs the raw data.

Line format (fields separated by " | "):
  # rootId | forms(comma) | 中文义 | English gloss | origin
  #+ rootId [| f1,f2]       (continue an existing root family in a later file, optionally adding spellings)
  content/words/noroot*.txt: same word line with EMPTY split and 推导 → "looseWords" (no genuine morphology)
  word | pos | 中文释义 | split | 推导 | 记巧 | subject | example | 例句译文 [| flags [| 辣味记巧]]
  辣味记巧 (optional, 18+, shown only behind an app toggle) → JSON "spicyMnemonic"; flags may be empty.
split: tokens joined by "+"; [root] marks a root token, ~x a linking letter, token(义) overrides the meaning.
flags: 谐 = homophone mnemonic (shown as 仅辅助).
辣味记巧 (optional, 18+, off by default in the app): an 11th field, or a 10th field that is not just flags.
A leading 🌶 / "辣:" marker is stripped. Emitted as word.spicyMnemonic only when present.
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PREFIX = {
    "in": "向内", "im": "向内", "ex": "向外", "e": "向外", "ef": "向外", "re": "回；再", "pro": "向前", "pre": "预先",
    "sub": "在下", "sus": "在下", "suc": "在下", "suf": "在下", "sup": "在下", "con": "一起", "com": "一起",
    "cor": "彻底", "de": "向下；离开", "dis": "分开", "di": "分开", "dif": "分开", "ad": "朝向", "a": "朝向",
    "ac": "朝向", "af": "朝向", "ap": "朝向", "as": "朝向", "at": "朝向", "ob": "对着", "o": "对着", "op": "对着",
    "oc": "对着", "of": "对着", "per": "穿过；完全", "trans": "穿过", "tra": "穿过", "inter": "之间",
    "enter": "之间", "intro": "向内", "retro": "向后", "contra": "相反", "contro": "相反", "post": "在后",
    "super": "在上", "circum": "环绕", "ab": "离开", "abs": "离开", "se": "分开", "un": "不", "ir": "不",
    "uni": "一", "du": "二", "multi": "多", "tele": "远", "auto": "自己", "bio": "生命", "geo": "大地",
    "photo": "光", "dia": "穿过", "para": "旁边", "topo": "地方", "seismo": "地震", "infra": "下面",
    "equi": "相等", "en": "使", "bene": "好", "magni": "大", "manu": "手", "arti": "技艺", "homo": "相同",
    "hetero": "不同", "oxy": "酸", "hydro": "水", "patho": "病", "eco": "家；环境", "psycho": "心灵",
    "anthropo": "人", "archaeo": "古", "chrono": "时间", "termino": "界限", "physio": "身体", "meteoro": "高空",
    "loco": "地方", "plat": "平", "parti": "部分", "ana": "按照", "mis": "错",
}
SUFFIX = {
    "ion": "名词", "tion": "名词", "ation": "名词", "ive": "形容词", "ous": "形容词", "uous": "形容词",
    "ent": "形容词/名词", "ence": "名词", "ency": "名词", "ance": "名词", "ant": "人/形容词", "able": "能…的",
    "ible": "能…的", "ble": "能…的", "al": "形容词", "ial": "形容词", "ic": "…的", "ics": "学科", "ure": "名词",
    "ory": "…的；场所", "ary": "名词/形容词", "or": "人/物", "er": "人/物", "ator": "人", "ate": "动词/形容词",
    "ity": "名词", "acity": "名词", "ify": "使…", "ist": "人", "ile": "…的；物", "ment": "名词", "acious": "多…的",
    "acle": "名词", "rum": "名词", "y": "名词", "ing": "形容词", "ed": "…的", "ule": "小", "ula": "小",
    "ulum": "小物", "el": "小", "atile": "能…的", "imen": "名词", "ix": "名词", "us": "名词", "ier": "人",
    "ism": "名词", "ency": "名词", "ern": "形容词", "est": "形容词", "entum": "名词", "esis": "名词",
    "ar": "…的", "at": "名词", "id": "形容词/名词", "ue": "名词", "it": "…的；物", "orium": "场所", "ty": "名词",
    "on": "名词", "ure": "名词", "io": "名词", "re": "名词", "enza": "名词", "ure": "名词", "ate": "动词/形容词",
    "ics": "学科", "logy": "学说", "ite": "…的；物", "ute": "动词", "ir": "名词",
    "ly": "副词", "ium": "名词", "et": "名词（小）", "in": "词尾", "tle": "名词", "t": "词尾", "ce": "名词", "cle": "名词（物）", "le": "词尾", "itude": "名词", "il": "…的", "one": "名词词尾", "an": "…的；人", "th": "名词", "ety": "名词", "ensil": "名词（物）", "ish": "使…", "izen": "人", "acy": "名词", "age": "名词", "s": "词尾", "se": "词尾", "ony": "名词", "ain": "名词", "is": "名词", "ition": "名词", "ister": "人", "ster": "名词", "ry": "名词；场所", "ably": "副词", "ibly": "副词", "ious": "形容词", "ee": "被…者", "ize": "使…化", "ise": "使…化", "ness": "名词", "ful": "充满…的",
    "less": "无…的", "ward": "向…", "ance": "名词", "ancy": "名词", "ence": "名词", "ism": "主义；名词", "ual": "形容词",
    "ative": "形容词", "itive": "形容词", "ory": "…的；场所", "cy": "名词", "ia": "名词", "ian": "人/形容词",
    "ery": "名词；场所", "ship": "名词", "hood": "名词", "dom": "名词", "en": "使…", "ency": "名词", "ure": "名词",
    "ic": "…的", "ical": "形容词", "ically": "副词", "ally": "副词", "ily": "副词", "ty": "名词", "ies": "名词",
    "ized": "…化的", "ed": "…的", "ing": "形容词/名词", "ant": "人/形容词", "ent": "形容词/名词", "ient": "形容词/名词",
    "ion": "名词", "ments": "名词", "ure": "名词", "ive": "形容词", "um": "名词", "a": "名词", "ice": "名词",
    "ine": "…的；物", "ile": "…的；物", "oid": "似…的", "some": "…的", "ary": "名词/形容词",
}
# Stem extensions: shown grey (no meaning) when they are not the last token.
STEM_EXT = {"er", "it", "ul", "iv", "il", "et", "at", "abul", "icul", "tu", "ent", "ic", "ist", "ion", "es",
            "i", "u", "o", "acul", "abil", "ibil", "un", "til", "t", "ur", "is", "in", "an", "ar", "ul", "ific",
            "itim", "anc", "im", "str", "estr", "e", "r", "iz", "os", "log", "h", "ab", "ens", "ic", "at", "ul", "itud", "ific", "id"}
KIND_PREFIX, KIND_ROOT, KIND_SUFFIX, KIND_LINK = "prefix", "root", "suffix", "link"

# Words whose US and UK pronunciations differ in a way a learner hears (beyond rhoticity / vowel quality).
ACCENT_DIFF = {"missile", "fertile", "versatile", "mobile", "immobile", "projectile", "process", "excursion",
               "version", "credulous", "module", "pendulum", "evolution", "inventory", "dictionary", "auditory",
               "stationary", "dictate", "controversy", "status", "modulate", "deduce", "induce", "produce", "reduce",
               "introduce", "duplicate"}
# Hand-checked corrections (noun/verb variant picked wrongly, syllabification quirks, old ECDICT notation).
IPA_OVERRIDES = {  # session 6 UK spot-check
    # session 7 UK spot-check (scripted scan of 1,435 new words)
    "alternation": {"us": "ˌɔltɚˈneɪʃən"},
    "utilitarian": {"uk": "ˌjuːtɪlɪˈteəriən"},
    "egalitarian": {"uk": "ɪˌgælɪˈteəriən"},
    "misrepresentation": {"uk": "ˌmɪsreprɪzenˈteɪʃən"},
    "misrepresent": {"uk": "ˌmɪsreprɪˈzent"},
    "gregarious": {"uk": "grɪˈgeəriəs"},
    "uncommitted": {"uk": "ˌʌnkəˈmɪtɪd"},
    "inversely": {"uk": "ɪnˈvɜːsli"},
    "disfigure": {"uk": "dɪsˈfɪgə"},
    "unobstructed": {"uk": "ˌʌnəbˈstrʌktɪd"},
    "undifferentiated": {"uk": "ˌʌndɪfəˈrenʃieɪtɪd"},
    "uncooperative": {"uk": "ˌʌnkəʊˈɒpərətɪv"},
    "airtight": {"uk": "ˈeətaɪt"},
    "barbarian": {"uk": "bɑːˈbeəriən"},
    "agrarian": {"uk": "əˈgreəriən"},
    "glitch": {"uk": "glɪtʃ"},
    "skewer": {"uk": "ˈskjuːə"},
    "dilution": {"uk": "daɪˈluːʃən"},
    "childcare": {"uk": "ˈtʃaɪldkeə"},
    "painkiller": {"uk": "ˈpeɪnkɪlə"},
    "sarcastic": {"uk": "sɑːˈkæstɪk"},
    "untold": {"uk": "ʌnˈtəʊld"},
    "fanfare": {"uk": "ˈfænfeə"},
    "cardiologist": {"uk": "ˌkɑːdiˈɒlədʒɪst"},
    "jeweler": {"uk": "ˈdʒuːələ"},
    "lipid": {"uk": "ˈlɪpɪd"},
    "grueling": {"uk": "ˈgruːəlɪŋ"},
    "forebear": {"uk": "ˈfɔːbeə"},
    "virulent": {"uk": "ˈvɪrələnt"},
    "subdivide": {"uk": "ˌsʌbdɪˈvaɪd"},
    "hummingbird": {"uk": "ˈhʌmɪŋbɜːd"},
    "omelet": {"uk": "ˈɒmlət"},
    "lenient": {"uk": "ˈliːniənt"},
    "carelessly": {"uk": "ˈkeələsli"},
    "zenith": {"uk": "ˈzenɪθ"},
    "unassuming": {"uk": "ˌʌnəˈsjuːmɪŋ"},
    "reschedule": {"uk": "ˌriːˈʃedjuːl"},
    "anaerobic": {"uk": "ˌæneəˈrəʊbɪk"},
    "sporadically": {"uk": "spəˈrædɪkli"},
    "lackluster": {"uk": "ˈlæklʌstə"},
    "courteously": {"us": "ˈkɝtiəsli", "uk": "ˈkɜːtiəsli"},
    "ferocious": {"us": "fəˈroʊʃəs"},
    "superficially": {"uk": "ˌsuːpəˈfɪʃəli", "us": "ˌsupɚˈfɪʃəli"},
    "redistribution": {"uk": "ˌriːdɪstrɪˈbjuːʃən"},
    "inhibitor": {"uk": "ɪnˈhɪbɪtə"},
    "overdue": {"uk": "ˌəʊvəˈdjuː"},
    "discernible": {"uk": "dɪˈsɜːnəbl"},
    "ethos": {"uk": "ˈiːθɒs"},
    "onlooker": {"uk": "ˈɒnlʊkə"},
    "beholder": {"uk": "bɪˈhəʊldə"},
    "nonconformist": {"uk": "ˌnɒnkənˈfɔːmɪst"},
    "interstellar": {"uk": "ˌɪntəˈstelə"},
    "bystander": {"uk": "ˈbaɪstændə"},
    "hyperactivity": {"uk": "ˌhaɪpərækˈtɪvəti"},
    "superimpose": {"uk": "ˌsuːpərɪmˈpəʊz"},
    "unexplored": {"uk": "ˌʌnɪkˈsplɔːd"},
    "unfounded": {"uk": "ʌnˈfaʊndɪd"},
    "revitalization": {"uk": "ˌriːˌvaɪtəlaɪˈzeɪʃən"},
    "shortcoming": {"uk": "ˈʃɔːtkʌmɪŋ"},
    "firework": {"uk": "ˈfaɪəwɜːk"},
    "mogul": {"uk": "ˈməʊɡl"},
    "unnoticed": {"uk": "ʌnˈnəʊtɪst"},
    "prehistoric": {"uk": "ˌpriːhɪˈstɒrɪk"},
    "underwater": {"uk": "ˌʌndəˈwɔːtə"},
    "foreseeable": {"uk": "fɔːˈsiːəbl"},
    "unbroken": {"uk": "ʌnˈbrəʊkən"},
    "export": {"us": "ɪkˈspɔrt"}, "dictate": {"us": "ˈdɪkteɪt"}, "perfect": {"us": "ˈpɝfɪkt", "uk": "ˈpɜːfɪkt"},
    "construct": {"uk": "kənˈstrʌkt"}, "divert": {"uk": "daɪˈvɜːt"}, "complex": {"uk": "ˈkɒmpleks"},
    "content": {"uk": "ˈkɒntent"}, "compress": {"us": "kəmˈprɛs"}, "inventory": {"us": "ˈɪnvənˌtɔri"},
    "auditorium": {"uk": "ˌɔːdɪˈtɔːriəm"}, "accredit": {"us": "əˈkrɛdɪt"}, "superfluous": {"us": "suˈpɝfluəs"},
    "modulate": {"us": "ˈmɑdʒəˌleɪt"}, "corrupt": {"us": "kəˈrʌpt"}, "inaudible": {"us": "ɪnˈɔdəbəl"},
    "irrevocable": {"us": "ɪˈrɛvəkəbəl"}, "immobile": {"us": "ɪˈmoʊbəl"}, "seismograph": {"us": "ˈsaɪzməˌgræf"},
    "audible": {"us": "ˈɔdəbəl"}, "addict": {"uk": "ˈædɪkt"}, "module": {"uk": "ˈmɒdjuːl"},
    "pendulum": {"uk": "ˈpendjələm"}, "credulous": {"uk": "ˈkredjʊləs"}, "excursion": {"uk": "ɪkˈskɜːʃən"},
    "version": {"uk": "ˈvɜːʃən"}, "projectile": {"uk": "prəˈdʒektaɪl"}, "process": {"uk": "ˈprəʊses"},
    # content-3500 spot-check (2026-12-20): CMUdict compounds with two primary stresses, ECDICT oddities
    "formulate": {"uk": "ˈfɔːmjʊleɪt"}, "navigation": {"us": "ˌnævəˈɡeɪʃən"}, "duration": {"us": "dʊˈreɪʃən"},
    "regeneration": {"us": "riˌdʒɛnəˈreɪʃən"}, "somewhat": {"us": "ˈsʌmˌwʌt"}, "widespread": {"us": "ˌwaɪdˈsprɛd"},
    "thereby": {"us": "ˌðɛrˈbaɪ"}, "downtown": {"us": "ˌdaʊnˈtaʊn"}, "worldwide": {"us": "ˌwɝldˈwaɪd"},
    "nationwide": {"us": "ˌneɪʃənˈwaɪd"}, "realization": {"us": "ˌriələˈzeɪʃən"},
    "postwar": {"us": "ˌpoʊstˈwɔr", "uk": "ˌpəʊstˈwɔː"}, "homemade": {"us": "ˌhoʊmˈmeɪd", "uk": "ˌhəʊmˈmeɪd"},
    "underestimate": {"us": "ˌʌndɚˈɛstəˌmeɪt"}, "postgraduate": {"us": "ˌpoʊstˈɡrædʒuət", "uk": "ˌpəʊstˈɡrædʒuət"},
    "contender": {"uk": "kənˈtendə"}, "millionaire": {"uk": "ˌmɪljəˈneə"},
    "traverse": {"us": "trəˈvɝs", "uk": "trəˈvɜːs"}, "efficacy": {"us": "ˈɛfɪkəsi"}, "illiterate": {"us": "ɪˈlɪtɚət"},
}
EXAMPLE_MIN, EXAMPLE_MAX = 12, 25
MIN_FAMILY = 2  # a root family needs at least this many words (v0.1: 5; 4 until session 3; 2–3 allowed when the root is also seen in common words named in 记巧)
# v0.1 files (01–11) predate the 12–25-word example rule.
LEGACY_FILES = {f"{i:02d}.txt" for i in range(1, 12)}
SUBJECTS = {"生物", "地质", "天文", "心理", "艺术史", "经济", "历史", "社会", "环境", "物理", "化学", "考古",
            "语言", "医学", "教育", "人类学", "政治", "地理", "数学", "农业"}
VOWELS = set("aeiouɪʊəɛæʌɒɔɑɜɐɚɝ")
ONSETS = {"p", "b", "t", "d", "k", "g", "f", "v", "θ", "ð", "s", "z", "ʃ", "ʒ", "h", "m", "n", "l", "ɹ", "w", "j",
          "tʃ", "dʒ"} | {a + b for a in "pbkgf" for b in ("l", "ɹ")} | {"tɹ", "dɹ", "θɹ", "ʃɹ"} | \
         {"s" + c for c in ("p", "t", "k", "m", "n", "l", "w", "f")} | {"spl", "spɹ", "stɹ", "skɹ", "skw", "skj", "spj"} | \
         {"tw", "dw", "kw", "gw", "sw", "θw"} | {c + "j" for c in ("p", "b", "t", "d", "k", "g", "m", "n", "f", "v", "h", "l", "s", "z")}


ERRORS = []


class Skip(Exception):
    pass


def die(msg):
    ERRORS.append(msg)
    raise Skip(msg)


def fatal_if_errors():
    if ERRORS:
        for e in ERRORS:
            print("build_content: " + e, file=sys.stderr)
        sys.exit(f"build_content: {len(ERRORS)} error(s)")


def load_data(data_dir):
    us, uk, ec = {}, {}, {}
    with open(os.path.join(data_dir, "cmudict.dict"), encoding="utf-8") as f:
        for line in f:
            line = line.split("#")[0].strip()
            if not line:
                continue
            head, *phones = line.split()
            w = re.sub(r"\(\d+\)$", "", head).lower()
            us.setdefault(w, []).append(arpabet_tokens(phones))
    with open(os.path.join(data_dir, "britfone.csv"), encoding="utf-8") as f:
        for line in f:
            w, _, p = line.rstrip("\n").partition(",")
            w = w.strip().lower()
            w = re.sub(r"\(\d+\)$", "", w)
            uk.setdefault(w, []).append(p.split())
    with open(os.path.join(data_dir, "ec.tsv"), encoding="utf-8") as f:
        for line in f:
            w, phon, tag, bnc, frq = line.rstrip("\n").split("\t")
            ec[w] = {"phonetic": phon, "tag": tag, "bnc": int(bnc or 0), "frq": int(frq or 0)}
    return us, uk, ec


ARPA = {"AA": "ɑ", "AE": "æ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ", "EH": "ɛ", "EY": "eɪ", "IH": "ɪ", "IY": "i",
        "OW": "oʊ", "OY": "ɔɪ", "UH": "ʊ", "UW": "u", "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "F": "f", "G": "g",
        "HH": "h", "JH": "dʒ", "K": "k", "L": "l", "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "ɹ", "S": "s",
        "SH": "ʃ", "T": "t", "TH": "θ", "V": "v", "W": "w", "Y": "j", "Z": "z", "ZH": "ʒ"}


def arpabet_tokens(phones):
    out = []
    for ph in phones:
        m = re.fullmatch(r"([A-Z]+)([012]?)", ph)
        base, st = m.group(1), m.group(2)
        if base == "AH":
            sym = "ə" if st in ("0", "") else "ʌ"
        elif base == "ER":
            sym = "ɚ" if st in ("0", "") else "ɝ"
        else:
            sym = ARPA[base]
        out.append({"1": "ˈ", "2": "ˌ"}.get(st, "") + sym)
    return out


def pick_variant(variants, pos):
    """Noun/verb stress pairs (CONtract / conTRACT): follow the first part of speech of the entry."""
    if len(variants) == 1:
        return variants[0]
    kinds = re.findall(r"(n|v|adj|adv|prep)\.", pos)
    if len(set(k for k in kinds if k in ("n", "v", "adj"))) < 2 or not ({"n", "adj"} & set(kinds) and "v" in kinds):
        return variants[0]
    def sidx(toks):
        n = 0
        for t in toks:
            if t.startswith("ˈ"):
                return n
            if is_vowel(t):
                n += 1
        return 0
    first = kinds[0]
    ordered = sorted(variants, key=sidx)
    return ordered[-1] if first == "v" else ordered[0]


def is_vowel(tok):
    t = tok.lstrip("ˈˌ")
    return bool(t) and t[0] in VOWELS


def syllabify(tokens, uk):
    return britfone_ipa(tokens, uk)


def britfone_ipa(tokens, uk=True):
    """Britfone marks stress on the vowel; move it to the start of the syllable (maximal legal onset)."""
    out = list(tokens)
    i = 0
    res = []
    for idx, tok in enumerate(out):
        res.append(tok)
    # Walk and relocate stress marks.
    toks = [t for t in out]
    final = []
    for idx, tok in enumerate(toks):
        mark = ""
        if tok[0] in "ˈˌ":
            mark, tok = tok[0], tok[1:]
        if mark:
            # consonants immediately before this vowel in `final`
            j = len(final)
            while j > 0 and not is_vowel(final[j - 1]) and final[j - 1][0] not in "ˈˌ":
                j -= 1
            cluster = final[j:]
            k = 0
            for start in range(len(cluster) + 1):
                if start == len(cluster) or "".join(cluster[start:]) in ONSETS:
                    k = start
                    break
            final.insert(j + k, mark)
        final.append(tok)
    s = "".join(final)
    return tidy(s, uk=uk)


def tidy(s, uk):
    s = s.replace("ɹ", "r").replace("ɫ", "l").replace("ɡ", "g")
    if uk:
        s = s.replace("ɛ", "e").replace("ɐ", "ʌ")
    return s.replace("(", "").replace(")", "")


def ecdict_ipa(p):
    """ECDICT uses an older British notation; normalise it to the modern IPA used by Britfone."""
    s = p.replace("'", "ˈ").replace(",", "ˌ").replace(".", "ˌ").replace("ә", "ə").replace(":", "ː").replace("ɡ", "g")
    s = s.replace("əə", "ə").replace("ɒː", "ɔː").replace("əː", "ɜː")
    for a, b in (("əu", "əʊ"), ("ai", "aɪ"), ("ei", "eɪ"), ("au", "aʊ"), ("oi", "ɔɪ"), ("iə", "ɪə"), ("uə", "ʊə"), ("ɛə", "eə")):
        s = s.replace(a, b)
    s = re.sub(r"i(?!ː)(?=.)", "ɪ", s)
    s = re.sub(r"(?<![aɪeəʊ])u(?!ː)", "ʊ", s)
    s = re.sub(r"ɔ(?!ː)", "ɒ", s)
    return s.replace("(", "").replace(")", "")


def stress_index(ipa):
    """Number of vowel nuclei before the primary stress (rough)."""
    if "ˈ" not in ipa:
        return 0
    before = ipa.split("ˈ")[0]
    n, prev = 0, False
    for ch in before:
        v = ch in VOWELS
        if v and not prev:
            n += 1
        prev = v
    return n


def parse_split(spec, root_forms, word, line_no):
    morphemes = []
    tokens = spec.split("+")
    seen_root = False
    for ti, tok in enumerate(tokens):
        tok = tok.strip()
        meaning = None
        m = re.fullmatch(r"(.+?)\((.+)\)", tok)
        if m:
            tok, meaning = m.group(1), m.group(2)
            # "=sub,在下" → "在下（=sub）"
            mm2 = re.fullmatch(r"=([^,，]+)[,，](.+)", meaning)
            if mm2:
                meaning = f"{mm2.group(2)}（={mm2.group(1)}）"
            elif meaning.startswith("="):
                meaning = PREFIX.get(meaning[1:], meaning)
        if tok.startswith("[") and tok.endswith("]"):
            form = tok[1:-1]
            morphemes.append({"text": form, "kind": KIND_ROOT, "meaning": meaning})
            seen_root = True
        elif tok.startswith("~"):
            morphemes.append({"text": tok[1:], "kind": KIND_LINK, "meaning": None})
        else:
            kind = KIND_SUFFIX if seen_root else KIND_PREFIX
            last = ti == len(tokens) - 1
            if kind == KIND_SUFFIX and tok == "e" and last and meaning is None:
                morphemes.append({"text": "e", "kind": KIND_LINK, "meaning": None})
                continue
            if kind == KIND_SUFFIX and not last and tok in STEM_EXT and meaning is None:
                morphemes.append({"text": tok, "kind": KIND_LINK, "meaning": None})
                continue
            if meaning is not None and GENERIC_ENDING.match(meaning):
                # "名词词尾" → "名词"; a bare "词尾" carries no sense, so the token is shown grey like a linking letter.
                if not GENERIC_ENDING.match(meaning).group(1):
                    morphemes.append({"text": tok, "kind": KIND_LINK, "meaning": None})
                    continue
                meaning = GENERIC_ENDING.match(meaning).group(1)
            if meaning is None:
                table = SUFFIX if kind == KIND_SUFFIX else PREFIX
                meaning = table.get(tok)
                if meaning is None:
                    die(f"line {line_no}: no meaning for {kind} '{tok}' in {word}")
                g = GENERIC_ENDING.match(meaning)
                if g:  # table entries "词尾" / "名词词尾" get the same treatment as explicit ones
                    if not g.group(1):
                        morphemes.append({"text": tok, "kind": KIND_LINK, "meaning": None})
                        continue
                    meaning = g.group(1)
            morphemes.append({"text": tok, "kind": kind, "meaning": meaning})
    joined = "".join(mm["text"] for mm in morphemes)
    if joined != word:
        die(f"line {line_no}: split '{spec}' joins to '{joined}', not '{word}'")
    if not seen_root:
        die(f"line {line_no}: no root token in {word}")
    return morphemes


TIER_CUTS = (2000, 3500, 5500)  # cumulative bank sizes of L1 / L2 / L3; the rest is L4 (up to ~8000)


def tier_for(position):
    """Tier by the word's position in the whole bank sorted by ECDICT frequency rank (1-based)."""
    for level, cut in enumerate(TIER_CUTS, start=1):
        if position <= cut:
            return level
    return 4


def assign_tiers(all_words):
    order = sorted(all_words, key=lambda w: (w["freqRank"] or 10**9, w["id"]))
    for i, w in enumerate(order, start=1):
        w["tier"] = tier_for(i)


def build(args):
    us, uk, ec = load_data(args.data)
    roots, words = [], []
    seen = set()
    line_no = 0
    current = None
    loose = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "words", "*.txt"))):
        is_loose = os.path.basename(path).startswith("noroot")
        for raw in open(path, encoding="utf-8"):
            line_no += 1
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#+"):
                # "#+ rootId" continues an already declared root family (new words in a later file).
                rid, _, extra = line[2:].partition("|")
                rid = rid.strip()
                current = next((r for r in roots if r["id"] == rid), None)
                if current is None:
                    ERRORS.append(f"line {line_no}: '#+ {rid}' names an undeclared root")
                else:  # "#+ rootId | f1,f2" adds spelling variants of the root
                    for f in (x.strip() for x in extra.split(",")):
                        if f and f not in current["forms"]:
                            current["forms"].append(f)
                continue
            if line.startswith("#"):
                rid, forms, zh, en, origin = [x.strip() for x in line[1:].split("|")]
                current = {"id": rid, "forms": forms.split(","), "meaning": zh, "gloss": en, "origin": origin}
                roots.append(current)
                continue
            try:
                if is_loose:
                    process_line(line, path, line_no, None, seen, loose, us, uk, ec)
                    continue
                process_line(line, path, line_no, current, seen, words, us, uk, ec)
            except Skip:
                pass
    fatal_if_errors()
    for r in roots:
        r["wordIds"] = [w["id"] for w in words if w["rootId"] == r["id"]]
        if len(r["wordIds"]) < MIN_FAMILY:
            ERRORS.append(f"root {r['id']} has only {len(r['wordIds'])} words")
    fatal_if_errors()
    assign_tiers(words + loose)
    finish(args, roots, words, seen, loose)


def process_line(line, path, line_no, current, seen, words, us, uk, ec):
    if True:
        if True:
            parts = [x.strip() for x in line.split("|")]
            if len(parts) not in (9, 10, 11):
                die(f"{os.path.basename(path)} line {line_no}: {len(parts)} fields: {line[:60]}")
            w, pos, zh, split, deriv, mnemonic, subject, example, example_zh = parts[:9]
            flags, spicy = split_extras(parts[9:])
            if w in seen:
                die(f"duplicate word {w}")
            seen.add(w)
            if subject not in SUBJECTS:
                die(f"unknown subject {subject} for {w}")
            if w.lower() not in example.lower():
                die(f"example for {w} does not contain the word: {example}")
            nwords = len(re.findall(r"[A-Za-z][A-Za-z'-]*", example))
            if not (EXAMPLE_MIN <= nwords <= EXAMPLE_MAX) and os.path.basename(path) not in LEGACY_FILES:
                die(f"example for {w} has {nwords} words (want {EXAMPLE_MIN}–{EXAMPLE_MAX})")
            if current is None:
                if split or deriv:
                    die(f"line {line_no}: no-root word {w} must have an empty split and derivation")
                morphemes = []
            else:
                morphemes = parse_split(split, current["forms"], w, line_no)
            for mm in morphemes:
                if mm["kind"] == KIND_ROOT and mm["meaning"] is None:
                    if mm["text"] in current["forms"] or mm["text"] == "logy":
                        mm["meaning"] = current["meaning"]
                    else:
                        die(f"root token {mm['text']} of {w} not in forms of {current['id']}")
            info = ec.get(w, {})
            rank = min([r for r in (info.get("frq", 0), info.get("bnc", 0)) if r] or [0])
            if w in us:
                ipa_us, us_src = syllabify(pick_variant(us[w], pos), uk=False), "CMUdict"
            elif info.get("phonetic"):
                ipa_us, us_src = ecdict_ipa(info["phonetic"]), "ECDICT"
            elif "us" in IPA_OVERRIDES.get(w, {}):
                ipa_us, us_src = IPA_OVERRIDES[w]["us"], "hand"
            else:
                die(f"no US IPA for {w}")
            if w in uk:
                ipa_uk, uk_src = britfone_ipa(pick_variant(uk[w], pos)), "Britfone"
            elif info.get("phonetic"):
                ipa_uk, uk_src = ecdict_ipa(info["phonetic"]), "ECDICT"
            else:
                ipa_uk, uk_src = ipa_us, "CMUdict"
            ov = IPA_OVERRIDES.get(w, {})
            if "us" in ov:
                ipa_us, us_src = ov["us"], us_src + "+checked"
            if "uk" in ov:
                ipa_uk, uk_src = ov["uk"], uk_src + "+checked"
            differs = w in ACCENT_DIFF or stress_index(ipa_us) != stress_index(ipa_uk)
            words.append({
                "id": w, "word": w, "pos": pos, "meaning": zh, "rootId": current["id"] if current else "",
                "morphemes": morphemes, "derivation": deriv,
                "mnemonic": {"text": mnemonic, "homophone": "谐" in flags},
                "example": {"en": example, "zh": example_zh, "subject": subject},
                "ipaUS": ipa_us, "ipaUK": ipa_uk, "accentDiffers": differs,
                "tier": 0, "freqRank": rank or None,
                "tags": [t for t in info.get("tag", "").split() if t in ("toefl", "ielts", "gre", "cet6", "cet4")],
                "packs": [], "sources": {"ipaUS": us_src, "ipaUK": uk_src},
            })
            if spicy:
                words[-1]["spicyMnemonic"] = spicy


FLAG_CHARS = set("谐")


def split_extras(extra):
    """Optional trailing fields: [flags] or [flags, 辣味记巧] or [辣味记巧] (a 10th field that is not only flags)."""
    flags, spicy = "", ""
    if len(extra) == 2:
        flags, spicy = extra
    elif len(extra) == 1:
        if set(extra[0].replace(",", "").replace(" ", "")) <= FLAG_CHARS:
            flags = extra[0]
        else:
            spicy = extra[0]
    spicy = re.sub(r"^(🌶️?|辣[:：])\s*", "", spicy.strip())
    return flags, spicy


# Assimilated / shortened spellings of a base prefix (a-, ac-, af- … are all ad-). Explicit "（=x）" markers in the
# morpheme meanings are honoured as well; this map fills in the common cases the splits do not mark.
VARIANT_OF = {
    "a": "ad", "ac": "ad", "af": "ad", "ag": "ad", "al": "ad", "an": "ad", "ap": "ad", "ar": "ad", "as": "ad", "at": "ad",
    "abs": "ab", "col": "com", "cor": "com", "con": "com", "co": "com", "im": "in", "il": "in", "ir": "in",
    "di": "dis", "dif": "dis", "e": "ex", "ef": "ex", "oc": "ob", "of": "ob", "op": "ob", "o": "ob",
    "su": "sub", "suc": "sub", "suf": "sub", "sup": "sub", "sus": "sub", "sou": "sub",
    "tra": "trans", "tran": "trans", "contro": "contra", "pur": "pro",
}
VARIANT_RE = re.compile(r"[（(]\s*=\s*([a-z-]+)\s*[)）]")
POS_NOUN_WORDS = ("名词", "人", "物", "小", "学科", "场所")


def suffix_pos(meanings, words_with):
    """Part of speech a suffix forms: from its meanings (名词 → n., …的 → adj., 使… → v.), else from its words."""
    out = []
    for m in meanings:
        for part in re.split(r"[/；;，,]", m):
            part = part.strip()
            tag = None
            if "形容词" in part or part.endswith("的"):
                tag = "adj."
            elif "动词" in part or part.startswith("使"):
                tag = "v."
            elif any(k in part for k in POS_NOUN_WORDS):
                tag = "n."
            if tag and tag not in out:
                out.append(tag)
    if not out and words_with:
        counts = {}
        for w in words_with:
            first = w["pos"].split("/")[0].split("&")[0].strip()
            counts[first] = counts.get(first, 0) + 1
        out = [max(sorted(counts), key=lambda k: counts[k])]
    return "/".join(out) or None


GENERIC_ENDING = re.compile(r"^(名词|动词|形容词)?词尾$")


def meaning_key(m):
    """在上 and 在…上 are the same sense: compare without ellipses."""
    return m.replace("…", "").replace("...", "")


def add_meaning(meanings, part):
    """Adds a sense unless it is already there (ellipsis-insensitive; the 在…上 spelling wins). "名词词尾" → "名词";
    a bare "词尾" carries no sense and is dropped."""
    part = part.strip()
    if not part:
        return
    m = GENERIC_ENDING.match(part)
    if m:
        if not m.group(1):
            return
        part = m.group(1)
    key = meaning_key(part)
    for i, old in enumerate(meanings):
        if meaning_key(old) == key:
            if "…" in part and "…" not in old:
                meanings[i] = part
            return
    meanings.append(part)


def canonical_morpheme_meanings(words, affixes):
    """A word's prefix/suffix block uses the affix's merged spelling of the same sense (在上 → 在…上)."""
    canon = {}
    for a in affixes:
        for m in a["meanings"]:
            canon[(a["kind"], a["text"], meaning_key(m))] = m
    for w in words:
        for m in w["morphemes"]:
            if m["kind"] in (KIND_PREFIX, KIND_SUFFIX) and m["meaning"] and "（" not in m["meaning"]:
                m["meaning"] = canon.get((m["kind"], m["text"], meaning_key(m["meaning"])), m["meaning"])


def build_affixes(words):
    """One entry per (kind, text): merged meanings, base spelling it varies from, part of speech, its words."""
    groups = {}
    for w in words:
        for m in w["morphemes"]:
            if m["kind"] not in (KIND_PREFIX, KIND_SUFFIX):
                continue
            g = groups.setdefault((m["kind"], m["text"]), {"meanings": [], "variantOf": [], "wordIds": []})
            raw = m["meaning"] or ""
            for v in VARIANT_RE.findall(raw):
                if v not in g["variantOf"]:
                    g["variantOf"].append(v)
            clean = VARIANT_RE.sub("", raw).strip()
            for part in re.split(r"[；;/]", clean):
                add_meaning(g["meanings"], part)
            if w["id"] not in g["wordIds"]:
                g["wordIds"].append(w["id"])
    rank = {w["id"]: (w["tier"], w["freqRank"] or 10**9, w["id"]) for w in words}
    byid = {w["id"]: w for w in words}
    out = []
    for (kind, text), g in sorted(groups.items()):
        base = VARIANT_OF.get(text) if kind == KIND_PREFIX else None
        if base and base != text and base not in g["variantOf"]:
            g["variantOf"].append(base)
        ids = sorted(g["wordIds"], key=lambda i: rank[i])
        e = {"kind": kind, "text": text, "meaning": "；".join(g["meanings"]), "meanings": g["meanings"],
             "variantOf": g["variantOf"], "wordIds": ids}
        if kind == KIND_SUFFIX:
            e["pos"] = suffix_pos(g["meanings"], [byid[i] for i in ids])
        out.append(e)
    return out


def finish(args, roots, words, seen, loose):
    paragraphs = parse_paragraphs(set(seen))
    fatal_if_errors()
    affixes = build_affixes(words)
    canonical_morpheme_meanings(words, affixes)
    doc = {
        "schema": "oioi-rootmind/content", "schemaVersion": 1, "contentVersion": args.version,
        "tiers": [
            {"level": 1, "name": "基础", "cumulative": 2000, "note": "最高频通用词 · 测试后可跳过"},
            {"level": 2, "name": "核心", "cumulative": 3500, "note": "听力约 95% 覆盖 · 推荐起点"},
            {"level": 3, "name": "进阶", "cumulative": 5500, "note": "阅读 95%+、听力约 98% 覆盖"},
            {"level": 4, "name": "冲刺", "cumulative": 8000, "note": "阅读接近 98% 覆盖 · 冲刺顶分"},
        ],
        "packs": [
            {"id": "biomed", "name": "生物/医学", "emoji": "🧬", "available": False},
            {"id": "geology", "name": "地质", "emoji": "🪨", "available": False},
            {"id": "astronomy", "name": "天文", "emoji": "🔭", "available": False},
            {"id": "psychology", "name": "心理", "emoji": "🧠", "available": False},
            {"id": "arthistory", "name": "艺术史", "emoji": "🎨", "available": False},
            {"id": "economics", "name": "经济", "emoji": "📈", "available": False},
            {"id": "campus", "name": "校园生活", "emoji": "🏫", "available": False},
            {"id": "usuk", "name": "英美差异", "emoji": "🇬🇧🇺🇸", "available": False},
        ],
        "roots": roots,
        "affixes": affixes,
        "words": words,
        # Words with no genuine Latin/Greek/Germanic analysis (empty morphemes, rootId ""). Kept out of "words" so
        # app builds that require a root keep decoding the bundle unchanged; a later app version can merge them in.
        "looseWords": loose,
        "paragraphs": paragraphs,
        "credits": CREDITS,
    }
    out = os.path.join(ROOT, "RootMind", "Resources", "rootmind-content.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    tiers = {t: sum(1 for w in words if w["tier"] == t) for t in (1, 2, 3, 4)}
    print(f"spicyMnemonic: {sum(1 for w in words + loose if w.get('spicyMnemonic'))}/{len(words) + len(loose)}")
    print(f"no-root (looseWords): {len(loose)}; tiers incl. loose "
          f"{ {t: sum(1 for w in words + loose if w['tier'] == t) for t in (1, 2, 3, 4)} }")
    print(f"wrote {out}: {len(words)} words, {len(roots)} roots, {len(paragraphs)} paragraphs, tiers {tiers}, "
          f"accentDiffers {sum(w['accentDiffers'] for w in words)}, UK from ECDICT {sum(w['sources']['ipaUK'] == 'ECDICT' for w in words)}")


def lemma(t, vocab):
    """Same rule as RootCore.Lemmatizer: the word-bank headword for an inflected token, or None."""
    cands = [t]
    for suf, rep in (("ies", "y"), ("ied", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("d", ""),
                     ("ing", ""), ("ing", "e")):
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            cands.append(t[: len(t) - len(suf)] + rep)
    for c in cands:
        if c in vocab:
            return c
    return None


def parse_paragraphs(vocab):
    path = os.path.join(ROOT, "content", "paragraphs.txt")
    paras, cur = [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if line.startswith("## "):
            pid, title, subject = [x.strip() for x in line[3:].split("|")]
            cur = {"id": pid, "title": title, "subject": subject, "text": "", "targetWordIds": []}
            paras.append(cur)
        elif line.strip() and cur is not None:
            cur["text"] = (cur["text"] + " " + line.strip()).strip()
    for p in paras:
        toks = re.findall(r"[A-Za-z]+", p["text"].lower())
        p["targetWordIds"] = sorted({lemma(t, vocab) for t in toks if lemma(t, vocab)})
        n = len(re.findall(r"[A-Za-z']+", p["text"]))
        if not (60 <= n <= 120):
            ERRORS.append(f"paragraph {p['id']} has {n} words (want 60–120)")
        if len(p["targetWordIds"]) < 4:
            ERRORS.append(f"paragraph {p['id']} uses only {p['targetWordIds']} from the word bank")
    return paras


CREDITS = [
    {"name": "ECDICT", "author": "skywind3000 (Linwei)", "license": "MIT",
     "url": "https://github.com/skywind3000/ECDICT", "use": "词频排名、考试标签、个别英式音标补充"},
    {"name": "CMU Pronouncing Dictionary", "author": "Carnegie Mellon University", "license": "BSD-2-Clause",
     "url": "https://github.com/cmusphinx/cmudict", "use": "美式音标（ARPAbet 转 IPA）"},
    {"name": "Britfone 3.0.1", "author": "Jose Llarena", "license": "MIT",
     "url": "https://github.com/JoseLlarena/Britfone", "use": "英式音标（RP）"},
    {"name": "FSRS", "author": "open-spaced-repetition (Jarrett Ye et al.)", "license": "MIT",
     "url": "https://github.com/open-spaced-repetition", "use": "复习调度算法（FSRS-5 公式与默认参数，Swift 自行移植）"},
    {"name": "词根拆分、记巧、例句、补全短文", "author": "OiOi Academy（原创，AI 辅助起草、人工审校）", "license": "MIT（随代码）",
     "url": "https://github.com/2023Anita/oioi-rootmind-ios", "use": "全部学习内容；未使用任何商业词书内容"},
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--version", default="0.1.0")
    build(ap.parse_args())
