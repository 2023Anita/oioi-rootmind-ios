import Foundation
import SwiftData
import RootCore

/// Learning state of one word. Only words the learner has met (or marked 认识) get a record.
@Model
final class CardRecord {
    @Attribute(.unique) var wordId: String
    var phaseRaw: Int
    var stability: Double
    var difficulty: Double
    var due: Date
    var lastReview: Date?
    var reps: Int
    var lapses: Int
    var known: Bool
    /// Study day of the last answer — the first answer of a day feeds the "首次记住率".
    var lastSeenDay: String

    init(wordId: String, state: MemoryState, known: Bool = false, lastSeenDay: String = "") {
        self.wordId = wordId
        self.phaseRaw = state.phase.rawValue
        self.stability = state.stability
        self.difficulty = state.difficulty
        self.due = state.due
        self.lastReview = state.lastReview
        self.reps = state.reps
        self.lapses = state.lapses
        self.known = known
        self.lastSeenDay = lastSeenDay
    }

    var state: MemoryState {
        get {
            MemoryState(phase: CardPhase(rawValue: phaseRaw) ?? .new, stability: stability, difficulty: difficulty,
                        due: due, lastReview: lastReview, reps: reps, lapses: lapses)
        }
        set {
            phaseRaw = newValue.phase.rawValue
            stability = newValue.stability
            difficulty = newValue.difficulty
            due = newValue.due
            lastReview = newValue.lastReview
            reps = newValue.reps
            lapses = newValue.lapses
        }
    }

    var snapshot: CardSnapshot { CardSnapshot(state: state, known: known) }
}

/// One study day: the quota decision made at the start of the day and what was actually done.
@Model
final class DayRecord {
    @Attribute(.unique) var day: String
    var baseline: Int
    var standing: Int
    var recommended: Int
    var newLearned: Int
    var reviewsDone: Int
    var firstTryTotal: Int
    var firstTryGood: Int
    var ruleRaw: String
    var overridesRaw: String
    /// -1 = no data
    var completion3: Double
    var recall3: Double
    var passStreak: Int
    var changePercent: Int
    var vsBaselinePercent: Int
    var dueAtStart: Int

    init(day: String, baseline: Int) {
        self.day = day
        self.baseline = baseline
        self.standing = baseline
        self.recommended = baseline
        self.newLearned = 0
        self.reviewsDone = 0
        self.firstTryTotal = 0
        self.firstTryGood = 0
        self.ruleRaw = QuotaRule.firstDay.rawValue
        self.overridesRaw = ""
        self.completion3 = -1
        self.recall3 = -1
        self.passStreak = 0
        self.changePercent = 0
        self.vsBaselinePercent = 0
        self.dueAtStart = 0
    }

    func apply(_ d: QuotaDecision, baseline: Int, dueAtStart: Int) {
        self.baseline = baseline
        standing = d.standing
        recommended = d.recommended
        ruleRaw = d.rule.rawValue
        overridesRaw = d.overrides.map(\.rawValue).joined(separator: ",")
        completion3 = d.completion3 ?? -1
        recall3 = d.recall3 ?? -1
        passStreak = d.passStreak
        changePercent = d.changePercent
        vsBaselinePercent = d.vsBaselinePercent
        self.dueAtStart = dueAtStart
    }

    var stat: DayStat {
        DayStat(day: day, recommended: recommended, newLearned: newLearned, firstTryTotal: firstTryTotal,
                firstTryGood: firstTryGood, standing: standing)
    }

    var decision: QuotaDecision {
        QuotaDecision(standing: standing, recommended: recommended, changePercent: changePercent,
                      vsBaselinePercent: vsBaselinePercent, completion3: completion3 < 0 ? nil : completion3,
                      recall3: recall3 < 0 ? nil : recall3, passStreak: passStreak,
                      rule: QuotaRule(rawValue: ruleRaw) ?? .hold,
                      overrides: overridesRaw.split(separator: ",").compactMap { QuotaRule(rawValue: String($0)) },
                      range: QuotaEngine.range(baseline: baseline))
    }
}

@Model
final class ReviewLog {
    var wordId: String
    var date: Date
    var day: String
    var rating: Int
    var wasNew: Bool

    init(wordId: String, date: Date, day: String, rating: Int, wasNew: Bool) {
        self.wordId = wordId
        self.date = date
        self.day = day
        self.rating = rating
        self.wasNew = wasNew
    }
}
