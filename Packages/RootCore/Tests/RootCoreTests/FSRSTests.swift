import XCTest
@testable import RootCore

final class FSRSTests: XCTestCase {
    let now = Date(timeIntervalSince1970: 1_800_000_000)
    let fsrs = FSRS()

    func testNewCardIntervalsMatchFSRS5Defaults() {
        let p = fsrs.previewAll(.fresh(now: now), now: now)
        XCTAssertEqual(IntervalFormatter.label(from: now, to: p[.again]!.due), "10 分钟")
        XCTAssertEqual(p[.hard]!.due.timeIntervalSince(now) / 86400, 1, accuracy: 0.001)
        XCTAssertEqual(p[.good]!.due.timeIntervalSince(now) / 86400, 3, accuracy: 0.001)
        XCTAssertEqual(p[.easy]!.due.timeIntervalSince(now) / 86400, 16, accuracy: 0.001)
        XCTAssertEqual(p[.again]!.phase, .learning)
        XCTAssertEqual(p[.good]!.phase, .review)
        XCTAssertEqual(p[.good]!.stability, 3.173, accuracy: 1e-9)
    }

    func testRetrievabilityIsTargetAtInterval() {
        for s in [1.0, 5.0, 40.0] {
            XCTAssertEqual(fsrs.retrievability(elapsedDays: fsrs.intervalDays(stability: s), stability: s), 0.9, accuracy: 1e-6)
        }
        let strict = FSRS(desiredRetention: 0.95)
        XCTAssertLessThan(strict.intervalDays(stability: 30), fsrs.intervalDays(stability: 30))
    }

    func testIntervalsAreMonotonicForReviewCard() {
        var card = fsrs.schedule(.fresh(now: now), rating: .good, now: now)
        let later = card.due
        let p = fsrs.previewAll(card, now: later)
        let d = Rating.allCases.dropFirst().map { p[$0]!.due }
        XCTAssertLessThanOrEqual(d[0], d[1])
        XCTAssertLessThan(d[1], d[2])
        card = p[.good]!
        XCTAssertGreaterThan(card.stability, 3.173)
        XCTAssertEqual(card.reps, 2)
    }

    func testLapseGoesToRelearningAndLowersStability() {
        let c1 = fsrs.schedule(.fresh(now: now), rating: .good, now: now)
        let c2 = fsrs.schedule(c1, rating: .again, now: c1.due)
        XCTAssertEqual(c2.phase, .relearning)
        XCTAssertEqual(c2.lapses, 1)
        XCTAssertLessThan(c2.stability, c1.stability)
        XCTAssertEqual(c2.due.timeIntervalSince(c1.due), 600, accuracy: 0.5)
        let c3 = fsrs.schedule(c2, rating: .good, now: c2.due)
        XCTAssertEqual(c3.phase, .review)
        XCTAssertGreaterThanOrEqual(c3.due.timeIntervalSince(c2.due), 86400 - 1)
    }

    func testDifficultyStaysInRange() {
        var c = MemoryState.fresh(now: now)
        var t = now
        for r in [Rating.again, .again, .hard, .again, .easy, .easy, .easy, .easy] {
            c = fsrs.schedule(c, rating: r, now: t)
            XCTAssertTrue((1...10).contains(c.difficulty))
            t = c.due
        }
    }

    func testIntervalLabels() {
        XCTAssertEqual(IntervalFormatter.label(from: now, to: now.addingTimeInterval(3 * 86400)), "3 天")
        XCTAssertEqual(IntervalFormatter.label(from: now, to: now.addingTimeInterval(75 * 86400)), "2.5 个月")
        XCTAssertEqual(IntervalFormatter.label(from: now, to: now.addingTimeInterval(3 * 3600)), "3 小时")
        XCTAssertEqual(IntervalFormatter.label(from: now, to: now.addingTimeInterval(400 * 86400)), "1.1 年")
    }

    func testStudyDayStartsAtFourAM() {
        var cal = Calendar(identifier: .gregorian)
        cal.timeZone = TimeZone(identifier: "Asia/Shanghai")!
        let sc = StudyCalendar(calendar: cal)
        let late = cal.date(from: DateComponents(year: 2026, month: 12, day: 21, hour: 2, minute: 30))!
        let morning = cal.date(from: DateComponents(year: 2026, month: 12, day: 21, hour: 4, minute: 1))!
        XCTAssertEqual(sc.dayKey(late), "2026-12-20")
        XCTAssertEqual(sc.dayKey(morning), "2026-12-21")
        XCTAssertTrue(sc.isSunday(late))
        XCTAssertFalse(sc.isSunday(morning))
        let exam = cal.date(from: DateComponents(year: 2027, month: 3, day: 26))!
        XCTAssertEqual(sc.daysUntil(exam, from: morning), 95)
    }
}
