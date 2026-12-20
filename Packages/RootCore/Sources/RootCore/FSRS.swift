import Foundation

/// The four answer buttons: 忘了 / 模糊 / 记得 / 秒杀.
public enum Rating: Int, Codable, CaseIterable, Sendable {
    case again = 1, hard = 2, good = 3, easy = 4

    public var label: String {
        switch self {
        case .again: return "忘了"
        case .hard: return "模糊"
        case .good: return "记得"
        case .easy: return "秒杀"
        }
    }

    /// Counts as "remembered on the first try" for the daily quota.
    public var isSuccess: Bool { self == .good || self == .easy }
}

public enum CardPhase: Int, Codable, Sendable {
    case new = 0, learning = 1, review = 2, relearning = 3
}

/// Memory state of one word (FSRS: stability in days, difficulty 1–10).
public struct MemoryState: Codable, Equatable, Sendable {
    public var phase: CardPhase
    public var stability: Double
    public var difficulty: Double
    public var due: Date
    public var lastReview: Date?
    public var reps: Int
    public var lapses: Int

    public init(phase: CardPhase, stability: Double, difficulty: Double, due: Date, lastReview: Date?, reps: Int, lapses: Int) {
        self.phase = phase
        self.stability = stability
        self.difficulty = difficulty
        self.due = due
        self.lastReview = lastReview
        self.reps = reps
        self.lapses = lapses
    }

    public static func fresh(now: Date) -> MemoryState {
        MemoryState(phase: .new, stability: 0, difficulty: 0, due: now, lastReview: nil, reps: 0, lapses: 0)
    }
}

/// FSRS-5 scheduler (formulas and default parameters from open-spaced-repetition, MIT), ported to Swift.
/// Simplifications for v0.1: one 10-minute (re)learning step for 忘了, no interval fuzz.
public struct FSRS: Sendable {
    public static let defaultWeights: [Double] = [
        0.40255, 1.18385, 3.173, 15.69105, 7.1949, 0.5345, 1.4604, 0.0046, 1.54575, 0.1192,
        1.01925, 1.9395, 0.11, 0.29605, 2.2698, 0.2315, 2.9898, 0.51655, 0.6621,
    ]
    public static let decay = -0.5
    public static let factor = 19.0 / 81.0

    public var w: [Double]
    /// Target retention (85–95 %, default 90 %).
    public var desiredRetention: Double
    public var maximumIntervalDays: Double
    public var relearnStep: TimeInterval

    public init(desiredRetention: Double = 0.9, weights: [Double] = FSRS.defaultWeights,
                maximumIntervalDays: Double = 36500, relearnStep: TimeInterval = 10 * 60) {
        self.w = weights
        self.desiredRetention = min(max(desiredRetention, 0.7), 0.99)
        self.maximumIntervalDays = maximumIntervalDays
        self.relearnStep = relearnStep
    }

    // MARK: formulas

    public func retrievability(elapsedDays t: Double, stability s: Double) -> Double {
        guard s > 0 else { return 0 }
        return pow(1 + FSRS.factor * max(t, 0) / s, FSRS.decay)
    }

    /// Interval in days at which recall probability falls to `desiredRetention`.
    public func intervalDays(stability s: Double) -> Double {
        let raw = s / FSRS.factor * (pow(desiredRetention, 1 / FSRS.decay) - 1)
        return min(max(raw, 1), maximumIntervalDays)
    }

    func initialStability(_ r: Rating) -> Double { max(w[r.rawValue - 1], 0.1) }

    func initialDifficulty(_ r: Rating) -> Double {
        clampD(w[4] - exp(w[5] * Double(r.rawValue - 1)) + 1)
    }

    func nextDifficulty(_ d: Double, _ r: Rating) -> Double {
        let delta = -w[6] * (Double(r.rawValue) - 3)
        let damped = d + delta * (10 - d) / 9
        return clampD(w[7] * initialDifficulty(.easy) + (1 - w[7]) * damped)
    }

    func recallStability(d: Double, s: Double, r: Double, rating: Rating) -> Double {
        let hardPenalty = rating == .hard ? w[15] : 1
        let easyBonus = rating == .easy ? w[16] : 1
        return s * (exp(w[8]) * (11 - d) * pow(s, -w[9]) * (exp(w[10] * (1 - r)) - 1) * hardPenalty * easyBonus + 1)
    }

    func forgetStability(d: Double, s: Double, r: Double) -> Double {
        let sf = w[11] * pow(d, -w[12]) * (pow(s + 1, w[13]) - 1) * exp(w[14] * (1 - r))
        return max(min(sf, s), 0.1)
    }

    func shortTermStability(s: Double, rating: Rating) -> Double {
        max(s * exp(w[17] * (Double(rating.rawValue) - 3 + w[18])), 0.1)
    }

    private func clampD(_ d: Double) -> Double { min(max(d, 1), 10) }

    // MARK: scheduling

    /// The state after answering `rating` at `now`.
    public func schedule(_ card: MemoryState, rating: Rating, now: Date) -> MemoryState {
        previewAll(card, now: now)[rating]!
    }

    /// All four outcomes, with intervals forced into the order 模糊 ≤ 记得 < 秒杀.
    public func previewAll(_ card: MemoryState, now: Date) -> [Rating: MemoryState] {
        var out: [Rating: MemoryState] = [:]
        var days: [Rating: Double] = [:]
        for rating in Rating.allCases {
            let (state, ivl) = rawNext(card, rating: rating, now: now)
            out[rating] = state
            if let ivl { days[rating] = ivl }
        }
        // Monotonic intervals (FSRS reference implementations do the same).
        if let h = days[.hard], let g = days[.good], h > g { days[.hard] = g }
        if let g = days[.good], let e = days[.easy], e <= g { days[.easy] = g + 1 }
        for (rating, d) in days {
            out[rating]!.due = now.addingTimeInterval(d.rounded() * 86400)
        }
        return out
    }

    private func rawNext(_ card: MemoryState, rating: Rating, now: Date) -> (MemoryState, Double?) {
        var next = card
        next.reps += 1
        next.lastReview = now
        switch card.phase {
        case .new:
            next.stability = initialStability(rating)
            next.difficulty = initialDifficulty(rating)
            if rating == .again {
                next.phase = .learning
                next.due = now.addingTimeInterval(relearnStep)
                return (next, nil)
            }
            next.phase = .review
            return (next, intervalDays(stability: next.stability))
        case .learning, .relearning:
            next.stability = shortTermStability(s: card.stability, rating: rating)
            next.difficulty = nextDifficulty(card.difficulty, rating)
            if rating == .again {
                next.due = now.addingTimeInterval(relearnStep)
                return (next, nil)
            }
            next.phase = .review
            return (next, intervalDays(stability: next.stability))
        case .review:
            let elapsed = card.lastReview.map { now.timeIntervalSince($0) / 86400 } ?? 0
            next.difficulty = nextDifficulty(card.difficulty, rating)
            if elapsed < 1 {
                // Same-day repeat (e.g. a family review): short-term update.
                next.stability = shortTermStability(s: card.stability, rating: rating)
            } else {
                let r = retrievability(elapsedDays: elapsed, stability: card.stability)
                next.stability = rating == .again
                    ? forgetStability(d: card.difficulty, s: card.stability, r: r)
                    : recallStability(d: card.difficulty, s: card.stability, r: r, rating: rating)
            }
            if rating == .again {
                next.lapses += 1
                next.phase = .relearning
                next.due = now.addingTimeInterval(relearnStep)
                return (next, nil)
            }
            return (next, intervalDays(stability: next.stability))
        }
    }
}

public enum IntervalFormatter {
    /// "10 分钟", "5 小时", "3 天", "2.5 个月", "1.2 年"
    public static func label(from now: Date, to due: Date) -> String {
        let secs = max(due.timeIntervalSince(now), 0)
        if secs < 3600 { return "\(max(Int((secs / 60).rounded()), 1)) 分钟" }
        if secs < 86400 * 0.95 { return "\(Int((secs / 3600).rounded())) 小时" }
        let days = secs / 86400
        if days < 30.5 { return "\(Int(days.rounded())) 天" }
        if days < 365 { return trimmed(days / 30.4) + " 个月" }
        return trimmed(days / 365) + " 年"
    }

    static func trimmed(_ v: Double) -> String {
        let r = (v * 10).rounded() / 10
        return r == r.rounded() ? String(Int(r)) : String(format: "%.1f", r)
    }
}
