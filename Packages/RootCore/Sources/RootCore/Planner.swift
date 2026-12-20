import Foundation

public enum Mastery: String, Sendable {
    case mastered, learning, unlearned
}

/// Per-word progress the planner needs (built from the app's store).
public struct CardSnapshot: Sendable, Equatable {
    public var state: MemoryState
    /// Marked "认识" in the placement test: skipped as new, counted as mastered.
    public var known: Bool

    public init(state: MemoryState, known: Bool = false) {
        self.state = state
        self.known = known
    }
}

public enum Planner {
    /// Stability (days) from which a reviewed word counts as 熟练.
    public static let masteredStability = 21.0

    public static func mastery(_ card: CardSnapshot?) -> Mastery {
        guard let c = card else { return .unlearned }
        if c.known { return .mastered }
        if c.state.phase == .new { return .unlearned }
        if c.state.phase == .review && c.state.stability >= masteredStability { return .mastered }
        return .learning
    }

    /// Reviews due before `end`, most overdue relative to their stability first (lowest recall first).
    public static func dueReviews(_ cards: [String: CardSnapshot], before end: Date, now: Date, fsrs: FSRS) -> [String] {
        cards.filter { !$0.value.known && $0.value.state.phase != .new && $0.value.state.due <= end }
            .sorted { a, b in
                let ra = recall(a.value.state, now: now, fsrs: fsrs), rb = recall(b.value.state, now: now, fsrs: fsrs)
                return ra == rb ? a.key < b.key : ra < rb
            }
            .map(\.key)
    }

    /// Next `count` new words in content order (grouped by root), skipping learned/known words and unselected tiers.
    public static func newWords(order: [Word], cards: [String: CardSnapshot], tiers: Set<Int>, count: Int) -> [String] {
        guard count > 0 else { return [] }
        var out: [String] = []
        for w in order where tiers.contains(w.tier) {
            if let c = cards[w.id], c.known || c.state.phase != .new { continue }
            out.append(w.id)
            if out.count == count { break }
        }
        return out
    }

    /// Word-family linkage: after a lapse, one already-learned sibling from the same root (lowest recall first).
    public static func familySibling(of wordId: String, root: Root, cards: [String: CardSnapshot],
                                     excluding: Set<String>, now: Date, fsrs: FSRS) -> String? {
        root.wordIds
            .filter { $0 != wordId && !excluding.contains($0) }
            .compactMap { id -> (String, Double)? in
                guard let c = cards[id], !c.known, c.state.phase == .review || c.state.phase == .relearning else { return nil }
                return (id, recall(c.state, now: now, fsrs: fsrs))
            }
            .sorted { $0.1 == $1.1 ? $0.0 < $1.0 : $0.1 < $1.1 }
            .first?.0
    }

    public static func recall(_ s: MemoryState, now: Date, fsrs: FSRS) -> Double {
        guard let last = s.lastReview, s.stability > 0 else { return 0 }
        return fsrs.retrievability(elapsedDays: now.timeIntervalSince(last) / 86400, stability: s.stability)
    }

    /// Due counts for the next `days` study days (index 0 = today, including overdue).
    public static func forecast(_ cards: [String: CardSnapshot], now: Date, days: Int, calendar: StudyCalendar) -> [Int] {
        var out = Array(repeating: 0, count: days)
        let start = calendar.startOfStudyDay(now)
        for c in cards.values where !c.known && c.state.phase != .new {
            let idx = Int(floor(c.state.due.timeIntervalSince(start) / 86400))
            out[min(max(idx, 0), days - 1)] += idx < days ? 1 : 0
        }
        return out
    }

    /// Expected number of words that would slip below 50 % recall by tomorrow if today's reviews are skipped.
    public static func expectedForgettingIfSkipped(_ cards: [String: CardSnapshot], now: Date, fsrs: FSRS) -> Int {
        let tomorrow = now.addingTimeInterval(86400)
        var total = 0.0
        for c in cards.values where !c.known && c.state.phase != .new && c.state.due <= tomorrow {
            total += 1 - recall(c.state, now: tomorrow, fsrs: fsrs)
        }
        return Int(total.rounded())
    }

    /// Consecutive study days with any activity, counting back from today (or from yesterday when today has none yet,
    /// so the streak is not shown as broken before the learner opens the day). Keys are StudyCalendar day keys.
    public static func streak(activeDays: Set<String>, now: Date, calendar: StudyCalendar) -> Int {
        var day = calendar.startOfStudyDay(now)
        if !activeDays.contains(calendar.dayKey(day)) {
            day = day.addingTimeInterval(-86400)
        }
        var n = 0
        while activeDays.contains(calendar.dayKey(day.addingTimeInterval(3600))) {
            n += 1
            day = day.addingTimeInterval(-86400)
        }
        return n
    }

    /// The Complete-the-Words paragraph that closes today's session: most of the words studied in this session, then
    /// most learned words overall; paragraphs done recently go last. Nil when there are no paragraphs.
    public static func finaleParagraph(_ paragraphs: [Paragraph], sessionWords: Set<String>, learned: Set<String>,
                                       recent: [String]) -> Paragraph? {
        func score(_ p: Paragraph) -> (Int, Int, Int) {
            let t = Set(p.targetWordIds)
            let r = recent.lastIndex(of: p.id).map { -($0 + 1) } ?? 0 // `recent` is oldest first: the newest gets the biggest penalty
            return (r, t.intersection(sessionWords).count, t.intersection(learned).count)
        }
        return paragraphs.enumerated().max { a, b in
            let sa = score(a.element), sb = score(b.element)
            return sa == sb ? a.offset > b.offset : sa < sb
        }?.element
    }
}
