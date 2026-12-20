import Foundation

/// One prefix or suffix as the app shows it in the 前缀 / 后缀 libraries.
public struct AffixEntry: Sendable, Hashable, Identifiable {
    public var kind: Morpheme.Kind
    public var text: String
    /// Distinct senses, in first-seen order (in-: 向内；不 …).
    public var meanings: [String]
    /// Base spellings this one is a variant of (a- → ["ad"]).
    public var variantOf: [String]
    /// Part of speech a suffix forms (-ion "n.", -ive "adj."); nil for prefixes.
    public var pos: String?
    /// Words of the bank that contain it, easiest first (tier, then frequency rank).
    public var wordIds: [String]

    public var id: String { "\(kind.rawValue):\(text)" }
    public var meaning: String { meanings.joined(separator: "；") }
    /// "in-" for a prefix, "-ion" for a suffix.
    public var label: String { kind == .suffix ? "-\(text)" : "\(text)-" }

    public init(kind: Morpheme.Kind, text: String, meanings: [String], variantOf: [String] = [], pos: String? = nil,
                wordIds: [String] = []) {
        self.kind = kind; self.text = text; self.meanings = meanings; self.variantOf = variantOf; self.pos = pos
        self.wordIds = wordIds
    }
}

public enum AffixLibrary {
    /// Merges entries that share (kind, text): meanings are split on ；/; and "/", de-duplicated in order, and a
    /// "（=ad）" marker inside a meaning becomes a `variantOf` entry. Order of first appearance is kept.
    public static func dedupe(_ affixes: [Affix]) -> [Affix] {
        var order: [String] = []
        var merged: [String: Affix] = [:]
        for a in affixes {
            let key = "\(a.kind):\(a.text)"
            var senses = a.meanings ?? []
            var variants = a.variantOf ?? []
            let (clean, marked) = splitVariants(a.meaning)
            for v in marked where !variants.contains(v) { variants.append(v) }
            for part in splitMeanings(clean) where !senses.contains(part) { senses.append(part) }
            if var m = merged[key] {
                var ms = m.meanings ?? []
                for s in senses where !ms.contains(s) { ms.append(s) }
                var vs = m.variantOf ?? []
                for v in variants where !vs.contains(v) { vs.append(v) }
                var ids = m.wordIds ?? []
                for id in a.wordIds ?? [] where !ids.contains(id) { ids.append(id) }
                m.meanings = ms; m.variantOf = vs; m.wordIds = ids.isEmpty ? nil : ids
                m.meaning = ms.joined(separator: "；")
                if m.pos == nil { m.pos = a.pos }
                merged[key] = m
            } else {
                order.append(key)
                merged[key] = Affix(kind: a.kind, text: a.text, meaning: senses.joined(separator: "；"), meanings: senses,
                                    variantOf: variants, pos: a.pos, wordIds: a.wordIds)
            }
        }
        return order.compactMap { merged[$0] }
    }

    /// Ids of the words whose morphemes contain this prefix/suffix, easiest first.
    public static func wordIds(kind: Morpheme.Kind, text: String, in words: [Word]) -> [String] {
        words.filter { w in w.morphemes.contains { $0.kind == kind && $0.text == text } }
            .sorted { ($0.tier, $0.freqRank ?? Int.max, $0.id) < ($1.tier, $1.freqRank ?? Int.max, $1.id) }
            .map(\.id)
    }

    /// The sense the affix carries in one word (in- in "independent" = 不).
    public static func sense(of word: Word, kind: Morpheme.Kind, text: String) -> String? {
        word.morphemes.first { $0.kind == kind && $0.text == text }?.meaning
            .map { splitVariants($0).0.trimmingCharacters(in: .whitespaces) }
    }

    /// Deduplicated library for the whole bundle; word lists are always recomputed from the words themselves.
    /// Sorted by kind, then by number of words (largest family first), then alphabetically.
    public static func entries(_ c: ContentBundle) -> [AffixEntry] {
        // One pass over the words (the bank has thousands): affix key → words containing it, easiest first.
        var byKey: [String: [Word]] = [:]
        for w in c.words {
            var seen = Set<String>()
            for m in w.morphemes where m.kind == .prefix || m.kind == .suffix {
                let key = "\(m.kind.rawValue):\(m.text)"
                if seen.insert(key).inserted { byKey[key, default: []].append(w) }
            }
        }
        return dedupe(c.affixes).compactMap { a -> AffixEntry? in
            guard let kind = Morpheme.Kind(rawValue: a.kind), kind == .prefix || kind == .suffix else { return nil }
            let ids = (byKey["\(kind.rawValue):\(a.text)"] ?? [])
                .sorted { ($0.tier, $0.freqRank ?? Int.max, $0.id) < ($1.tier, $1.freqRank ?? Int.max, $1.id) }
                .map(\.id)
            return AffixEntry(kind: kind, text: a.text, meanings: a.meanings ?? [a.meaning], variantOf: a.variantOf ?? [],
                              pos: kind == .suffix ? a.pos : nil, wordIds: ids)
        }
        .sorted { l, r in
            if l.kind != r.kind { return l.kind == .prefix }
            if l.wordIds.count != r.wordIds.count { return l.wordIds.count > r.wordIds.count }
            return l.text < r.text
        }
    }

    static func splitMeanings(_ s: String) -> [String] {
        s.split(whereSeparator: { "；;/".contains($0) }).map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
    }

    /// "朝向（=ad）" → ("朝向", ["ad"]).
    static func splitVariants(_ s: String) -> (String, [String]) {
        var out = s
        var found: [String] = []
        let pattern = try! NSRegularExpression(pattern: "[（(]\\s*=\\s*([a-z-]+)\\s*[)）]")
        let ns = s as NSString
        for m in pattern.matches(in: s, range: NSRange(location: 0, length: ns.length)).reversed() {
            found.insert(ns.substring(with: m.range(at: 1)), at: 0)
            out = (out as NSString).replacingCharacters(in: m.range, with: "")
        }
        return (out, found)
    }
}
