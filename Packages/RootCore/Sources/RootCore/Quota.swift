import Foundation

/// One finished (or in-progress) study day, as the quota engine sees it.
public struct DayStat: Codable, Equatable, Sendable {
    public var day: String
    /// New words recommended that day after overrides (0 on a review-only day).
    public var recommended: Int
    public var newLearned: Int
    /// Reviews answered for the first time that day, and how many of those were 记得/秒杀.
    public var firstTryTotal: Int
    public var firstTryGood: Int
    /// The underlying trend value ("standing"), kept even on review-only days.
    public var standing: Int

    public init(day: String, recommended: Int, newLearned: Int, firstTryTotal: Int, firstTryGood: Int, standing: Int) {
        self.day = day
        self.recommended = recommended
        self.newLearned = newLearned
        self.firstTryTotal = firstTryTotal
        self.firstTryGood = firstTryGood
        self.standing = standing
    }

    public var completion: Double? {
        recommended > 0 ? min(Double(newLearned) / Double(recommended), 1) : nil
    }

    public var recall: Double? {
        firstTryTotal > 0 ? Double(firstTryGood) / Double(firstTryTotal) : nil
    }
}

public enum QuotaRule: String, Codable, Sendable {
    case firstDay, increase, hold, holdRecallBand, decrease, backlog, sunday
}

public struct QuotaInput: Sendable {
    public var baseline: Int
    /// Earlier days, oldest first (today excluded).
    public var history: [DayStat]
    /// Reviews due today (L).
    public var dueToday: Int
    public var isSunday: Bool
    public var sundayReviewOnly: Bool

    public init(baseline: Int, history: [DayStat], dueToday: Int, isSunday: Bool, sundayReviewOnly: Bool) {
        self.baseline = baseline
        self.history = history
        self.dueToday = dueToday
        self.isSunday = isSunday
        self.sundayReviewOnly = sundayReviewOnly
    }
}

public struct QuotaDecision: Equatable, Sendable {
    /// Trend value after today's rule (what tomorrow builds on).
    public var standing: Int
    /// New words to learn today (0 on backlog / Sunday review-only days).
    public var recommended: Int
    /// Change of the trend value vs. yesterday's, in percent.
    public var changePercent: Int
    /// Today's value vs. the baseline, in percent (the "基线 40 · ↑10%" badge).
    public var vsBaselinePercent: Int
    public var completion3: Double?
    public var recall3: Double?
    public var passStreak: Int
    public var rule: QuotaRule
    public var overrides: [QuotaRule]
    public var range: ClosedRange<Int>

    public init(standing: Int, recommended: Int, changePercent: Int, vsBaselinePercent: Int, completion3: Double?,
                recall3: Double?, passStreak: Int, rule: QuotaRule, overrides: [QuotaRule], range: ClosedRange<Int>) {
        self.standing = standing
        self.recommended = recommended
        self.changePercent = changePercent
        self.vsBaselinePercent = vsBaselinePercent
        self.completion3 = completion3
        self.recall3 = recall3
        self.passStreak = passStreak
        self.rule = rule
        self.overrides = overrides
        self.range = range
    }

    /// Reason chips for the Today screen.
    public var chips: [String] {
        var c: [String] = []
        if rule == .firstDay { c.append("🌱 刚开始，按基线") }
        if let cc = completion3 { c.append("✅ 近3天完成 \(pct(cc))") }
        if let r = recall3 { c.append("🧠 首次记住 \(pct(r))") }
        switch rule {
        case .increase: c.append("📈 连续 \(passStreak) 天达标")
        case .decrease: c.append("📉 先巩固 \(changePercent)%")
        case .holdRecallBand: c.append("⏸ 记住率 80–90%，保持")
        case .hold: if completion3 != nil { c.append("⏸ 保持") }
        default: break
        }
        if overrides.contains(.backlog) { c.append("📦 复习积压，今天只复习") }
        if overrides.contains(.sunday) { c.append("☀️ 周日只复习") }
        return c
    }

    /// One plain sentence, e.g. "近 3 天完成 100%、首次记住 92%，今天推荐 44 个".
    public var summary: String {
        var parts: [String] = []
        if let cc = completion3 { parts.append("近 3 天完成 \(pct(cc))") }
        if let r = recall3 { parts.append("首次记住 \(pct(r))") }
        let head = parts.isEmpty ? "还没有学习记录" : parts.joined(separator: "、")
        if overrides.contains(.backlog) { return head + "，到期复习太多，今天先只复习" }
        if overrides.contains(.sunday) { return head + "，今天是周日复习日" }
        return head + "，今天推荐 \(recommended) 个"
    }

    private func pct(_ v: Double) -> String { "\(Int((v * 100).rounded()))%" }
}

/// Dynamic daily new-word quota (design §3).
/// Rules on the last 3 study days with a new-word target: C ≥ 95 % and R ≥ 90 % on each of 3 consecutive days → +10 %;
/// C < 70 % or R < 80 % (3-day) → −15 %; R in 80–90 % → hold; otherwise hold. Daily change ≤ ±20 %, result clamped to
/// 0.8B–1.3B. Overrides (trend kept): reviews due today L > 4B → no new words; Sunday review-only when enabled.
public enum QuotaEngine {
    public static let window = 3

    public static func range(baseline b: Int) -> ClosedRange<Int> {
        let lo = Int((Double(b) * 0.8).rounded()), hi = Int((Double(b) * 1.3).rounded())
        return lo...max(lo, hi)
    }

    public static func decide(_ input: QuotaInput) -> QuotaDecision {
        let b = min(max(input.baseline, 10), 100)
        let bounds = range(baseline: b)
        let eligible = input.history.filter { $0.recommended > 0 }
        let last = Array(eligible.suffix(window))
        let previous = input.history.last?.standing ?? b
        let prev = min(max(previous, bounds.lowerBound), bounds.upperBound)

        var rule: QuotaRule = .hold
        var factor = 1.0
        var c3: Double?
        var r3: Double?
        var streak = 0
        if last.isEmpty {
            rule = .firstDay
        } else {
            let rec = last.reduce(0) { $0 + $1.recommended }
            let learned = last.reduce(0) { $0 + min($1.newLearned, $1.recommended) }
            c3 = Double(learned) / Double(max(rec, 1))
            let tot = last.reduce(0) { $0 + $1.firstTryTotal }
            let good = last.reduce(0) { $0 + $1.firstTryGood }
            r3 = tot > 0 ? Double(good) / Double(tot) : nil
            for d in eligible.reversed() {
                guard let c = d.completion, let r = d.recall, c >= 0.95, r >= 0.90 else { break }
                streak += 1
            }
            if streak >= window {
                rule = .increase
                factor = 1.10
            } else if c3! < 0.70 || (r3 ?? 1) < 0.80 {
                rule = .decrease
                factor = 0.85
            } else if let r = r3, r < 0.90 {
                rule = .holdRecallBand
            } else {
                rule = .hold
            }
        }
        var value = Double(prev) * factor
        value = min(max(value, Double(prev) * 0.8), Double(prev) * 1.2)
        var standing = Int(value.rounded())
        if rule == .firstDay { standing = b }
        standing = min(max(standing, bounds.lowerBound), bounds.upperBound)

        var overrides: [QuotaRule] = []
        var recommended = standing
        if input.dueToday > 4 * b {
            overrides.append(.backlog)
            recommended = 0
        }
        if input.isSunday && input.sundayReviewOnly {
            overrides.append(.sunday)
            recommended = 0
        }
        let change = Int(((Double(standing) / Double(max(prev, 1)) - 1) * 100).rounded())
        let vsBase = Int(((Double(standing) / Double(b) - 1) * 100).rounded())
        return QuotaDecision(standing: standing, recommended: recommended, changePercent: rule == .firstDay ? 0 : change,
                             vsBaselinePercent: vsBase, completion3: c3, recall3: r3, passStreak: streak, rule: rule,
                             overrides: overrides, range: bounds)
    }
}

/// Exam countdown check (design §3): never changes the baseline itself, only suggests one.
public enum ExamPlanner {
    /// Baseline needed to finish `remaining` new words in `daysLeft` days (assuming 1 review-only day in 7 when on),
    /// or nil when the current pace is enough.
    public static func suggestedBaseline(remaining: Int, daysLeft: Int, currentDaily: Int, sundayReviewOnly: Bool) -> Int? {
        guard remaining > 0, daysLeft > 0 else { return nil }
        let studyDays = sundayReviewOnly ? max(1, daysLeft * 6 / 7) : daysLeft
        let need = Int((Double(remaining) / Double(studyDays)).rounded(.up))
        guard need > currentDaily else { return nil }
        return min(max(need, 10), 100)
    }
}
