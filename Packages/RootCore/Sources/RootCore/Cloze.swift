import Foundation

/// Inflected token → word-bank headword (same rule as tools/build_content.py `lemma`).
public enum Lemmatizer {
    static let rules: [(String, String)] = [("ies", "y"), ("ied", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"),
                                             ("d", ""), ("ing", ""), ("ing", "e")]

    public static func lemma(_ token: String, in vocab: Set<String>) -> String? {
        let t = token.lowercased()
        if vocab.contains(t) { return t }
        for (suf, rep) in rules where t.hasSuffix(suf) && t.count - suf.count >= 3 {
            let cand = String(t.dropLast(suf.count)) + rep
            if vocab.contains(cand) { return cand }
        }
        return nil
    }
}

public struct ClozeBlank: Equatable, Sendable, Identifiable {
    public var id: Int
    public var word: String
    /// Letters shown (the first half, rounded down, at least 1).
    public var shown: String
    /// Letters the learner types.
    public var answer: String
    /// Word-bank headword, when the word is in the bank (used for the root hint).
    public var lemma: String?
}

public enum ClozeToken: Equatable, Sendable {
    case text(String)
    case blank(ClozeBlank)
}

/// TOEFL 2026 "Complete the Words": the first sentence stays intact; from the second sentence on, the second half of
/// every second word is removed (one-letter words and mid-sentence capitalised names are skipped and not counted).
public enum ClozeGenerator {
    public static func make(_ paragraph: String, vocab: Set<String> = [], maxBlanks: Int = 10) -> [ClozeToken] {
        var tokens: [ClozeToken] = []
        let firstEnd = firstSentenceEnd(paragraph)
        let head = String(paragraph[..<firstEnd])
        let tail = String(paragraph[firstEnd...])
        tokens.append(.text(head))
        var counter = 0
        var blanks = 0
        var buffer = ""
        var word = ""
        var sentenceStart = true
        func flushWord() {
            guard !word.isEmpty else { return }
            let w = word
            word = ""
            // Capitalised words count only at the start of a sentence (names like "China" are skipped).
            let eligible = w.count >= 2 && (!w.first!.isUppercase || sentenceStart)
            sentenceStart = false
            if eligible { counter += 1 }
            if eligible && counter % 2 == 0 && blanks < maxBlanks {
                if !buffer.isEmpty { tokens.append(.text(buffer)); buffer = "" }
                let keep = max(w.count / 2, 1)
                tokens.append(.blank(ClozeBlank(id: blanks, word: w, shown: String(w.prefix(keep)),
                                                answer: String(w.dropFirst(keep)), lemma: Lemmatizer.lemma(w, in: vocab))))
                blanks += 1
            } else {
                buffer += w
            }
        }
        for ch in tail {
            if ch.isLetter && ch.isASCII {
                word.append(ch)
            } else {
                flushWord()
                buffer.append(ch)
                if ".!?".contains(ch) { sentenceStart = true }
            }
        }
        flushWord()
        if !buffer.isEmpty { tokens.append(.text(buffer)) }
        return tokens
    }

    public static func blanks(_ tokens: [ClozeToken]) -> [ClozeBlank] {
        tokens.compactMap { if case .blank(let b) = $0 { return b } else { return nil } }
    }

    /// Number of correct answers (case-insensitive, surrounding spaces ignored).
    public static func score(_ tokens: [ClozeToken], answers: [Int: String]) -> Int {
        blanks(tokens).filter { isCorrect($0, answers[$0.id] ?? "") }.count
    }

    public static func isCorrect(_ blank: ClozeBlank, _ typed: String) -> Bool {
        typed.trimmingCharacters(in: .whitespaces).lowercased() == blank.answer.lowercased()
    }

    static func firstSentenceEnd(_ s: String) -> String.Index {
        var idx = s.startIndex
        while idx < s.endIndex {
            let ch = s[idx]
            let next = s.index(after: idx)
            if ".!?".contains(ch) && (next == s.endIndex || s[next] == " ") {
                return next
            }
            idx = next
        }
        return s.endIndex
    }
}
