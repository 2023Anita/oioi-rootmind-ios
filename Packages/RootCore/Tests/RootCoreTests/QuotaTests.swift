import XCTest
@testable import RootCore

final class QuotaTests: XCTestCase {
    func day(_ i: Int, rec: Int = 40, learned: Int = 40, tot: Int = 100, good: Int = 95, standing: Int = 40) -> DayStat {
        DayStat(day: "2026-12-\(10 + i)", recommended: rec, newLearned: learned, firstTryTotal: tot, firstTryGood: good, standing: standing)
    }

    func decide(_ h: [DayStat], b: Int = 40, due: Int = 50, sunday: Bool = false, sundayOnly: Bool = false) -> QuotaDecision {
        QuotaEngine.decide(QuotaInput(baseline: b, history: h, dueToday: due, isSunday: sunday, sundayReviewOnly: sundayOnly))
    }

    func testFirstDayUsesBaseline() {
        let d = decide([])
        XCTAssertEqual(d.recommended, 40)
        XCTAssertEqual(d.rule, .firstDay)
        XCTAssertEqual(d.range, 32...52)
    }

    func testThreePassingDaysIncreaseTenPercent() {
        let d = decide([day(1), day(2), day(3, good: 92)])
        XCTAssertEqual(d.rule, .increase)
        XCTAssertEqual(d.recommended, 44)
        XCTAssertEqual(d.changePercent, 10)
        XCTAssertEqual(d.vsBaselinePercent, 10)
        XCTAssertEqual(d.passStreak, 3)
        XCTAssertTrue(d.chips.contains("📈 连续 3 天达标"))
        XCTAssertEqual(d.summary, "近 3 天完成 100%、首次记住 94%，今天推荐 44 个")
    }

    func testTwoPassingDaysOnlyHold() {
        let d = decide([day(1, good: 85), day(2), day(3)])
        XCTAssertEqual(d.passStreak, 2)
        XCTAssertEqual(d.rule, .hold)
        XCTAssertEqual(d.recommended, 40)
    }

    func testRecallBandHolds() {
        let d = decide([day(1, good: 85), day(2, good: 84), day(3, good: 86)])
        XCTAssertEqual(d.rule, .holdRecallBand)
        XCTAssertEqual(d.recommended, 40)
    }

    func testLowRecallDecreasesFifteenPercent() {
        let d = decide([day(1, good: 75), day(2, good: 78), day(3, good: 70)])
        XCTAssertEqual(d.rule, .decrease)
        XCTAssertEqual(d.recommended, 34)
        XCTAssertEqual(d.changePercent, -15)
    }

    func testLowCompletionDecreasesButClampsAtEightyPercentOfBaseline() {
        let h = [day(1, learned: 10, standing: 34), day(2, learned: 12, standing: 34), day(3, learned: 15, standing: 34)]
        let d = decide(h)
        XCTAssertEqual(d.rule, .decrease)
        XCTAssertEqual(d.recommended, 32) // 34 × 0.85 = 28.9 → clamped to 0.8B = 32
    }

    func testIncreaseClampsAtOneThirtyPercent() {
        let h = [day(1, rec: 50, learned: 50, standing: 50), day(2, rec: 50, learned: 50, standing: 50), day(3, rec: 50, learned: 50, standing: 50)]
        XCTAssertEqual(decide(h).recommended, 52)
    }

    func testDailyChangeNeverExceedsTwentyPercent() {
        // Baseline raised from 40 to 100: yesterday's standing 40 is first clamped into the new range (80–130).
        let d = decide([day(1), day(2), day(3)], b: 100)
        XCTAssertEqual(d.range, 80...130)
        XCTAssertEqual(d.recommended, 88)
        let d2 = decide([day(1, standing: 100), day(2, standing: 100), day(3, standing: 100, good: 50)], b: 100)
        XCTAssertGreaterThanOrEqual(Double(d2.recommended), 100 * 0.8)
    }

    func testBacklogPausesNewWordsButKeepsTrend() {
        let d = decide([day(1), day(2), day(3)], due: 161)
        XCTAssertEqual(d.recommended, 0)
        XCTAssertEqual(d.standing, 44)
        XCTAssertTrue(d.overrides.contains(.backlog))
        XCTAssertEqual(decide([day(1), day(2), day(3)], due: 160).recommended, 44)
    }

    func testSundayReviewOnlyToggle() {
        XCTAssertEqual(decide([day(1)], sunday: true, sundayOnly: true).recommended, 0)
        XCTAssertEqual(decide([day(1)], sunday: true, sundayOnly: false).recommended, 40)
        XCTAssertEqual(decide([day(1)], sunday: false, sundayOnly: true).recommended, 40)
    }

    func testReviewOnlyDaysAreSkippedForCompletion() {
        let h = [day(1), day(2), DayStat(day: "2026-12-13", recommended: 0, newLearned: 0, firstTryTotal: 120, firstTryGood: 110, standing: 40), day(4)]
        let d = decide(h)
        XCTAssertEqual(d.rule, .increase)
    }

    func testExamPlannerSuggestsOnlyWhenBehind() {
        XCTAssertNil(ExamPlanner.suggestedBaseline(remaining: 400, daysLeft: 20, currentDaily: 40, sundayReviewOnly: false))
        XCTAssertEqual(ExamPlanner.suggestedBaseline(remaining: 1000, daysLeft: 20, currentDaily: 40, sundayReviewOnly: false), 50)
        XCTAssertEqual(ExamPlanner.suggestedBaseline(remaining: 900, daysLeft: 21, currentDaily: 40, sundayReviewOnly: true), 50)
    }
}
