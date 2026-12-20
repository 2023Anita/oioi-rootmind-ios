import XCTest
import RootCore
@testable import RootMind

@MainActor
final class AppModelTests: XCTestCase {
    func makeModel() -> AppModel {
        let defaults = UserDefaults(suiteName: "rootmind.tests.\(UUID().uuidString)")!
        return AppModel(inMemory: true, defaults: defaults)
    }

    func testBundledContentLoadsAndValidates() {
        let m = makeModel()
        XCTAssertEqual(ContentValidator.problems(m.content), [])
        XCTAssertGreaterThanOrEqual(m.content.words.count, 480)
        XCTAssertNotNil(Bundle.main.url(forResource: "PrivacyInfo", withExtension: "xcprivacy"))
        XCTAssertEqual(Bundle.main.object(forInfoDictionaryKey: "ITSAppUsesNonExemptEncryption") as? Bool, false)
        let name = Bundle.main.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String ?? ""
        XCTAssertFalse(name.uppercased().contains("TOEFL"))
    }

    func testFirstDayQuotaAndSessionUpdatesStats() {
        let m = makeModel()
        let day = m.refreshToday()
        XCTAssertEqual(day.recommended, 40)
        let s = StudySession(model: m, kind: .today)
        XCTAssertEqual(s.plannedNew, 40)
        XCTAssertTrue(s.revealed)
        s.answer(.good)
        s.answer(.again)
        XCTAssertEqual(m.today.newLearned, 2)
        XCTAssertEqual(s.queue.count, 41) // the 忘了 card comes back at the end
        XCTAssertEqual(m.learnedCount, 2)
        XCTAssertEqual(m.remainingNewToday(), 38)
    }

    func testLapsePullsLearnedSiblingIntoQueue() {
        let m = makeModel()
        let spect = m.rootsById["spect"]!
        let ids = spect.wordIds
        m.clock = { Date().addingTimeInterval(-5 * 86400) }
        m.answer(ids[0], rating: .good)          // due again 2 days ago
        m.clock = { Date().addingTimeInterval(-1 * 86400) }
        m.answer(ids[1], rating: .easy)          // not due for 16 days
        m.answer(ids[2], rating: .easy)
        m.clock = { Date() }
        let s = StudySession(model: m, kind: .today)
        XCTAssertEqual(s.current?.wordId, ids[0])
        XCTAssertFalse(s.revealed)
        s.answer(.again)
        // One learned sibling from the same root is linked in right after the lapse.
        let linked = s.queue.filter { $0.linkedFrom == ids[0] }
        XCTAssertEqual(linked.count, 1)
        XCTAssertTrue([ids[1], ids[2]].contains(linked[0].wordId))
        XCTAssertEqual(m.today.firstTryTotal, 1)
        XCTAssertEqual(m.today.firstTryGood, 0)
    }

    func testPlacementMarksKnownWordsMastered() {
        let m = makeModel()
        let ids = Array(m.content.words.prefix(5).map(\.id))
        m.markKnown(ids)
        XCTAssertEqual(m.masteredCount, 5)
        XCTAssertTrue(m.placementDone)
        XCTAssertFalse(m.newWordIds(count: 10).contains(ids[0]))
        XCTAssertTrue(m.dueReviewIds().isEmpty)
    }

    func testBaselineChangeRecomputesToday() {
        let m = makeModel()
        m.refreshToday()
        m.baseline = 60
        XCTAssertEqual(m.today.recommended, 60)
        XCTAssertEqual(m.today.decision.range, 48...78)
    }

    func testResetClearsEverything() {
        let m = makeModel()
        m.answer(m.content.words[0].id, rating: .good)
        m.baseline = 70
        m.resetAll()
        XCTAssertEqual(m.learnedCount, 0)
        XCTAssertEqual(m.baseline, 40)
        XCTAssertEqual(m.today.newLearned, 0)
    }

    func testAffixLibraryAndAffixSession() {
        let m = makeModel()
        let a = m.affixes.filter { $0.kind == .prefix && $0.text == "a" }
        XCTAssertEqual(a.count, 1)
        let inPrefix = m.affixesById["prefix:in"]!
        let inspect = m.wordsById["inspect"]!
        XCTAssertEqual(m.affix(for: inspect.morphemes[0])?.id, "prefix:in")
        XCTAssertNil(m.affix(for: inspect.morphemes[1])) // the root block is not an affix
        let s = StudySession(model: m, kind: .affix(inPrefix.id))
        XCTAssertEqual(s.plannedNew, min(8, inPrefix.wordIds.count))
        XCTAssertTrue(s.queue.allSatisfy { inPrefix.wordIds.contains($0.wordId) })
    }
}
