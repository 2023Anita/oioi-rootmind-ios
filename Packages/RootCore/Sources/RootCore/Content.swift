import Foundation

/// Bundled word bank (RootMind/Resources/rootmind-content.json, schema oioi-rootmind/content v1).
/// The schema already carries tiers L1–L4 and subject packs so later versions only add data.
public struct ContentBundle: Codable, Sendable {
    public var schema: String
    public var schemaVersion: Int
    public var contentVersion: String
    public var tiers: [Tier]
    public var packs: [Pack]
    public var roots: [Root]
    public var affixes: [Affix]
    public var words: [Word]
    /// Words without a reliable root split (rootId "", no morphemes). Optional: absent in content ≤ 0.1.0-b3.
    /// They take part in study, FSRS, quota and tier counts, but not in root trees or affix libraries.
    public var looseWords: [Word]
    public var paragraphs: [Paragraph]
    public var credits: [Credit]

    public static func decode(_ data: Data) throws -> ContentBundle {
        try JSONDecoder().decode(ContentBundle.self, from: data)
    }

    enum CodingKeys: String, CodingKey {
        case schema, schemaVersion, contentVersion, tiers, packs, roots, affixes, words, looseWords, paragraphs, credits
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        schema = try c.decode(String.self, forKey: .schema)
        schemaVersion = try c.decode(Int.self, forKey: .schemaVersion)
        contentVersion = try c.decode(String.self, forKey: .contentVersion)
        tiers = try c.decode([Tier].self, forKey: .tiers)
        packs = try c.decodeIfPresent([Pack].self, forKey: .packs) ?? []
        roots = try c.decode([Root].self, forKey: .roots)
        affixes = try c.decodeIfPresent([Affix].self, forKey: .affixes) ?? []
        words = try c.decode([Word].self, forKey: .words)
        looseWords = try c.decodeIfPresent([Word].self, forKey: .looseWords) ?? []
        paragraphs = try c.decodeIfPresent([Paragraph].self, forKey: .paragraphs) ?? []
        credits = try c.decodeIfPresent([Credit].self, forKey: .credits) ?? []
    }

    /// Root words and loose words together (root words first).
    public var allWords: [Word] { words + looseWords }

    /// New-word order: root words keep their families together in content order; loose words (most frequent first)
    /// are spread evenly between them, so a day mixes a few stand-alone words into the families.
    public var studyOrder: [Word] {
        guard !looseWords.isEmpty else { return words }
        let loose = looseWords.enumerated().sorted {
            let a = $0.element.freqRank ?? Int.max, b = $1.element.freqRank ?? Int.max
            return a == b ? $0.offset < $1.offset : a < b
        }.map(\.element)
        let n = Double(max(words.count, 1)), m = Double(loose.count)
        var keyed: [(Double, Int, Word)] = words.enumerated().map { (Double($0.offset) / n, 0, $0.element) }
        keyed += loose.enumerated().map { ((Double($0.offset) + 0.5) / m, 1, $0.element) }
        return keyed.sorted { $0.0 == $1.0 ? $0.1 < $1.1 : $0.0 < $1.0 }.map(\.2)
    }
}

public struct Tier: Codable, Sendable, Hashable {
    public var level: Int
    public var name: String
    public var cumulative: Int
    public var note: String
}

public struct Pack: Codable, Sendable, Hashable, Identifiable {
    public var id: String
    public var name: String
    public var emoji: String
    public var available: Bool
}

public struct Root: Codable, Sendable, Hashable, Identifiable {
    public var id: String
    public var forms: [String]
    public var meaning: String
    public var gloss: String
    public var origin: String
    public var wordIds: [String]
}

/// A prefix or suffix. Since content 0.1.0-b2 the bundle carries one entry per (kind, text) with merged meanings,
/// the base spelling it is a variant of (a-, ac-, af- → ad-), the part of speech a suffix forms, and its words.
/// The extra fields are optional so an older, un-merged list still decodes; `AffixLibrary` merges either form.
public struct Affix: Codable, Sendable, Hashable {
    public var kind: String
    public var text: String
    public var meaning: String
    public var meanings: [String]?
    public var variantOf: [String]?
    public var pos: String?
    public var wordIds: [String]?

    public init(kind: String, text: String, meaning: String, meanings: [String]? = nil, variantOf: [String]? = nil,
                pos: String? = nil, wordIds: [String]? = nil) {
        self.kind = kind; self.text = text; self.meaning = meaning
        self.meanings = meanings; self.variantOf = variantOf; self.pos = pos; self.wordIds = wordIds
    }
}

public struct Morpheme: Codable, Sendable, Hashable {
    public enum Kind: String, Codable, Sendable { case prefix, root, suffix, link }
    public var text: String
    public var kind: Kind
    public var meaning: String?
}

public struct Mnemonic: Codable, Sendable, Hashable {
    public var text: String
    /// 谐音 mnemonics are shown as "仅辅助".
    public var homophone: Bool
}

public struct Example: Codable, Sendable, Hashable {
    public var en: String
    public var zh: String
    public var subject: String
}

public struct Word: Codable, Sendable, Hashable, Identifiable {
    /// True for a loose word (no root split): shown without morpheme blocks and outside root trees.
    public var isLoose: Bool { rootId.isEmpty || morphemes.isEmpty }
    public var id: String
    public var word: String
    public var pos: String
    public var meaning: String
    public var rootId: String
    public var morphemes: [Morpheme]
    public var derivation: String
    public var mnemonic: Mnemonic
    public var example: Example
    public var ipaUS: String
    public var ipaUK: String
    public var accentDiffers: Bool
    public var tier: Int
    public var freqRank: Int?
    public var tags: [String]
    public var packs: [String]
    public var sources: [String: String]
    /// Optional 辣味记巧 (18+, adult-humour mnemonic). Absent in most words; shown only when the learner turns it on.
    public var spicyMnemonic: String?
}

public struct Paragraph: Codable, Sendable, Hashable, Identifiable {
    public var id: String
    public var title: String
    public var subject: String
    public var text: String
    public var targetWordIds: [String]
}

public struct Credit: Codable, Sendable, Hashable {
    public var name: String
    public var author: String
    public var license: String
    public var url: String
    public var use: String
}

public enum ContentValidator {
    /// Every problem found; empty means the bundle is usable.
    public static func problems(_ c: ContentBundle) -> [String] {
        var p: [String] = []
        if c.schema != "oioi-rootmind/content" { p.append("schema \(c.schema)") }
        var ids = Set<String>()
        let rootIds = Set(c.roots.map(\.id))
        let tierLevels = Set(c.tiers.map(\.level))
        let packIds = Set(c.packs.map(\.id))
        for w in c.looseWords {
            if !ids.insert(w.id).inserted { p.append("duplicate word \(w.id)") }
            if !w.rootId.isEmpty || !w.morphemes.isEmpty { p.append("\(w.id): loose word with a root split") }
            if !w.example.en.lowercased().contains(w.word.lowercased()) { p.append("\(w.id): example lacks the word") }
            if w.example.zh.isEmpty || w.meaning.isEmpty || w.mnemonic.text.isEmpty { p.append("\(w.id): empty field") }
            if let sp = w.spicyMnemonic, sp.trimmingCharacters(in: .whitespaces).isEmpty { p.append("\(w.id): empty spicy mnemonic") }
            if w.ipaUS.isEmpty || w.ipaUK.isEmpty { p.append("\(w.id): missing IPA") }
            if !tierLevels.contains(w.tier) { p.append("\(w.id): tier \(w.tier)") }
        }
        for w in c.words {
            if !ids.insert(w.id).inserted { p.append("duplicate word \(w.id)") }
            if !rootIds.contains(w.rootId) { p.append("\(w.id): unknown root \(w.rootId)") }
            if w.morphemes.map(\.text).joined() != w.word { p.append("\(w.id): morphemes do not spell the word") }
            if !w.morphemes.contains(where: { $0.kind == .root }) { p.append("\(w.id): no root morpheme") }
            for m in w.morphemes where m.kind != .link && (m.meaning ?? "").isEmpty { p.append("\(w.id): '\(m.text)' has no meaning") }
            if !w.example.en.lowercased().contains(w.word.lowercased()) { p.append("\(w.id): example lacks the word") }
            if w.example.zh.isEmpty || w.meaning.isEmpty || w.mnemonic.text.isEmpty { p.append("\(w.id): empty field") }
            if let sp = w.spicyMnemonic, sp.trimmingCharacters(in: .whitespaces).isEmpty { p.append("\(w.id): empty spicy mnemonic") }
            if w.ipaUS.isEmpty || w.ipaUK.isEmpty { p.append("\(w.id): missing IPA") }
            if !tierLevels.contains(w.tier) { p.append("\(w.id): tier \(w.tier)") }
            for pk in w.packs where !packIds.contains(pk) { p.append("\(w.id): pack \(pk)") }
        }
        let byRoot = Dictionary(grouping: c.words.map { ($0.rootId, $0.id) }, by: \.0).mapValues { $0.map(\.1) }
        for r in c.roots {
            for wid in r.wordIds where !ids.contains(wid) { p.append("root \(r.id): unknown word \(wid)") }
            let actual = byRoot[r.id] ?? []
            if actual != r.wordIds { p.append("root \(r.id): wordIds out of sync") }
        }
        var affixKeys = Set<String>()
        for a in c.affixes where !affixKeys.insert("\(a.kind):\(a.text)").inserted { p.append("duplicate affix \(a.kind) \(a.text)") }
        let library = AffixLibrary.entries(c)
        for e in library where e.wordIds.isEmpty { p.append("affix \(e.id): no words") }
        let libraryById = Dictionary(library.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        for a in c.affixes {
            if let ids = a.wordIds, let e = libraryById["\(a.kind):\(a.text)"], ids != e.wordIds {
                p.append("affix \(a.kind) \(a.text): wordIds out of sync")
            }
        }
        for w in c.words {
            for m in w.morphemes where m.kind == .prefix || m.kind == .suffix {
                if !affixKeys.contains("\(m.kind.rawValue):\(m.text)") { p.append("\(w.id): affix \(m.text) not in the affix list") }
            }
        }
        for para in c.paragraphs {
            for wid in para.targetWordIds where !ids.contains(wid) { p.append("paragraph \(para.id): unknown word \(wid)") }
            if ClozeGenerator.blanks(ClozeGenerator.make(para.text)).count < 8 { p.append("paragraph \(para.id): fewer than 8 blanks") }
        }
        return p
    }
}

public extension ContentBundle {
    func word(_ id: String) -> Word? { wordIndex[id] }
    var wordIndex: [String: Word] { Dictionary(allWords.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a }) }
    func root(_ id: String) -> Root? { roots.first { $0.id == id } }
}
