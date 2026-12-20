import Foundation
import RootCore

/// Synthetic progress for UI tests and App Store-style screenshots only (launch argument -uitest-seed).
@MainActor
enum DemoSeed {
    static func apply(to model: AppModel) {
        let now = Date()
        model.clock = { now }
        model.examDate = Calendar.current.date(byAdding: .day, value: 96, to: now)
        let fsrs = model.fsrs
        // First four roots partly learned with a spread of strengths.
        var i = 0
        for root in model.content.roots.prefix(5) {
            for id in root.wordIds.prefix(root.id == "spect" ? 9 : 6) {
                let daysAgo = Double(2 + (i % 9))
                let t0 = now.addingTimeInterval(-daysAgo * 86400 - 3600)
                let rating: Rating = i % 4 == 0 ? .hard : .good
                var s = fsrs.schedule(.fresh(now: t0), rating: rating, now: t0)
                if i % 3 == 0 {
                    let t1 = s.due
                    if t1 < now { s = fsrs.schedule(s, rating: .easy, now: t1) }
                    if i % 6 == 0 { s.stability = 30; s.due = now.addingTimeInterval(20 * 86400) }
                }
                let r = CardRecord(wordId: id, state: s, lastSeenDay: "")
                model.context.insert(r)
                i += 1
            }
        }
        // Three good days → the quota goes up 10 %.
        for back in (1...6).reversed() {
            let day = model.calendar.dayKey(now.addingTimeInterval(-Double(back) * 86400))
            let r = DayRecord(day: day, baseline: 40)
            r.recommended = 40
            r.standing = 40
            r.newLearned = back == 5 ? 30 : 40
            r.firstTryTotal = 100
            r.firstTryGood = back <= 3 ? [92, 95, 93][back - 1] : 88
            r.reviewsDone = 120
            model.context.insert(r)
        }
        try? model.context.save()
        model.reloadForSeed()
    }
}
