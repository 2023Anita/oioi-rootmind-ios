import Foundation

/// 易混词辨析 (RootMind/Resources/rootmind-confusables.json, schema oioi-rootmind/confusables v1), generated offline by
/// tools/build_confusables.py from content/confusables/*.txt. Shown on the study card back as 「易混词」.
public struct ConfusableLibrary: Codable, Sendable {
    public var schema: String
    public var version: Int
    public var groups: [ConfusableGroup]
    /// Bank word id → ids of the groups it belongs to (outside partners are never keys).
    public var wordToGroups: [String: [String]]

    public init(schema: String = "oioi-rootmind/confusables", version: Int = 1, groups: [ConfusableGroup]) {
        self.schema = schema
        self.version = version
        self.groups = groups
        var map: [String: [String]] = [:]
        for g in groups { for w in g.words where w.inBank { map[w.word, default: []].append(g.id) } }
        wordToGroups = map
    }

    public static let empty = ConfusableLibrary(groups: [])

    public static func decode(_ data: Data) throws -> ConfusableLibrary {
        try JSONDecoder().decode(ConfusableLibrary.self, from: data)
    }
}

public struct ConfusableGroup: Codable, Sendable, Hashable, Identifiable {
    public var id: String
    /// 一句话口诀.
    public var mnemonic: String
    public var words: [ConfusableWord]

    public init(id: String, mnemonic: String, words: [ConfusableWord]) {
        self.id = id
        self.mnemonic = mnemonic
        self.words = words
    }

    /// The group seen from one word's card: that word first, then its partners in file order.
    public func ordered(for wordId: String) -> [ConfusableWord] {
        words.filter { $0.word == wordId } + words.filter { $0.word != wordId }
    }
}

public struct ConfusableWord: Codable, Sendable, Hashable {
    public var word: String
    /// True when the word is in the word bank (its card can be opened); false for an outside partner such as `rise`.
    public var inBank: Bool
    /// 区分点.
    public var note: String
    public var example: String?

    public init(word: String, inBank: Bool, note: String, example: String? = nil) {
        self.word = word
        self.inBank = inBank
        self.note = note
        self.example = example
    }
}

/// Lookup by word id (built once).
public struct ConfusableIndex: Sendable {
    private let byWord: [String: [ConfusableGroup]]

    public init(_ lib: ConfusableLibrary) {
        let byId = Dictionary(lib.groups.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        var m: [String: [ConfusableGroup]] = [:]
        for (w, ids) in lib.wordToGroups { m[w] = ids.compactMap { byId[$0] } }
        byWord = m
    }

    /// The groups a bank word belongs to (empty = the card shows no 「易混词」 section).
    public func groups(for wordId: String) -> [ConfusableGroup] { byWord[wordId] ?? [] }
    public var coveredWordCount: Int { byWord.count }
}

/// Mirrors tools/check_confusables.py.
public enum ConfusableValidator {
    public static func problems(_ lib: ConfusableLibrary, content: ContentBundle) -> [String] {
        var p: [String] = []
        if lib.schema != "oioi-rootmind/confusables" { p.append("schema \(lib.schema)") }
        let ids = Set(content.allWords.map(\.id))
        var seen = Set<String>()
        var expect: [String: Set<String>] = [:]
        for g in lib.groups {
            let names = g.words.map(\.word)
            if !seen.insert(g.id).inserted { p.append("duplicate group \(g.id)") }
            if g.id != names.sorted().joined(separator: "_") { p.append("\(g.id): id != sorted words") }
            if !(2...4).contains(names.count) || Set(names).count != names.count { p.append("\(g.id): bad word list") }
            if g.mnemonic.trimmingCharacters(in: .whitespaces).isEmpty { p.append("\(g.id): empty mnemonic") }
            if !g.words.contains(where: \.inBank) { p.append("\(g.id): no bank word") }
            for w in g.words {
                if w.inBank != ids.contains(w.word) { p.append("\(g.id): \(w.word) inBank disagrees with the bank") }
                if w.note.trimmingCharacters(in: .whitespaces).isEmpty { p.append("\(g.id): \(w.word) has no note") }
                if w.inBank { expect[w.word, default: []].insert(g.id) }
            }
        }
        for k in lib.wordToGroups.keys where !ids.contains(k) { p.append("wordToGroups: \(k) not in the bank") }
        if lib.wordToGroups.mapValues(Set.init) != expect { p.append("wordToGroups out of sync with groups") }
        return p
    }
}
