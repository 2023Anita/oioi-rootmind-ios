import XCTest
import RootCore
@testable import RootMind

@MainActor
final class AppModelTests: XCTestCase {
    /// The bundle is decoded once for the whole test run (several MB since content-3500).
    static let prepared = PreparedContent.loadBundled()

    func makeModel() -> AppModel {
        let defaults = UserDefaults(suiteName: "rootmind.tests.\(UUID().uuidString)")!
        return AppModel(prepared: Self.prepared, inMemory: true, defaults: defaults)
    }

    /// Launch cost of the bigger bank: decode + indexes run off the main thread in the app (AppLoader); this
    /// measures them on the simulator and keeps them well inside a launch budget.
    func testContentLoadTime() {
        let t0 = Date()
        let p = PreparedContent.loadBundled()
        let ms = Int(Date().timeIntervalSince(t0) * 1000)
        print("RootMind content load: \(ms) ms for \(p.wordsById.count) words")
        XCTAssertGreaterThanOrEqual(p.wordsById.count, 5000)
        XCTAssertLessThan(ms, 8000)
    }

    func testBundledContentLoadsAndValidates() {
        let m = makeModel()
        XCTAssertEqual(ContentValidator.problems(m.content), [])
        XCTAssertGreaterThanOrEqual(m.content.words.count, 3000)
        XCTAssertGreaterThanOrEqual(m.content.looseWords.count, 2000)
        XCTAssertEqual(m.totalWordCount, m.content.allWords.count)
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
        XCTAssertFalse(s.revealed) // 先猜后揭: new words start face down too
        s.revealed = true
        s.answer(.good)
        XCTAssertFalse(s.revealed) // the next card is face down again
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

    func testSessionCapAndFinaleParagraph() {
        let m = makeModel()
        m.sessionCap = 2
        let s = StudySession(model: m, kind: .today)
        XCTAssertTrue(s.isToday)
        XCTAssertEqual(s.queue.count, 2)
        s.answer(.good)
        s.answer(.good)
        XCTAssertTrue(s.isFinished)
        XCTAssertEqual(s.studiedWords.count, 2)
        XCTAssertEqual(m.todayWords(), s.studiedWords)
        let p = m.finaleParagraph(sessionWords: s.studiedWords)
        XCTAssertNotNil(p)
        XCTAssertFalse(m.finaleDoneToday)
        m.markFinaleDone(p!.id)
        XCTAssertTrue(m.finaleDoneToday)
        // The paragraph just done is not offered again next time.
        XCTAssertNotEqual(m.finaleParagraph(sessionWords: s.studiedWords)?.id, p!.id)
        XCTAssertFalse(StudySession(model: m, kind: .extraNew(1)).isToday)
    }


    func testTierProgressAndStreak() {
        let m = makeModel()
        let targets = m.content.tiers.map { m.tierProgress($0).target }
        XCTAssertEqual(targets, [2000, 1500, 2000, 2500])
        let collected = m.content.tiers.map { m.tierProgress($0).collected }
        XCTAssertEqual(collected.reduce(0, +), m.totalWordCount)
        XCTAssertEqual(Array(collected.prefix(2)), [2000, 1500]) // L1 / L2 complete since content-3500
        XCTAssertGreaterThan(collected[2], 1000)
        XCTAssertEqual(m.targetWordCount, 8000)
        XCTAssertEqual(m.streak, 0)
        m.answer(m.content.words[0].id, rating: .good)
        XCTAssertEqual(m.streak, 1)
    }

    /// Derived counts are memoized (Today / 词根 / 我的 read them every render); they must match a full scan and
    /// follow answers and tier changes.
    func testMemoizedStatsMatchFullScan() {
        let m = makeModel()
        func scanRemaining() -> Int {
            m.studyOrder.filter { w in
                guard m.selectedTiers.contains(w.tier) else { return false }
                guard let c = m.cards[w.id] else { return true }
                return c.state.phase == .new && !c.known
            }.count
        }
        XCTAssertEqual(m.selectedWordCount, m.totalWordCount)
        XCTAssertEqual(m.remainingNewCount, scanRemaining())
        XCTAssertEqual(m.startedRootCount, 0)
        let first = m.newWordIds(count: 3)
        XCTAssertEqual(first.count, 3)
        m.answer(first[0], rating: .good)
        XCTAssertFalse(m.newWordIds(count: 3).contains(first[0]))
        XCTAssertEqual(m.learnedCount, 1)
        XCTAssertEqual(m.remainingNewCount, scanRemaining())
        m.selectedTiers = [2]
        XCTAssertEqual(m.selectedWordCount, m.studyOrder.filter { $0.tier == 2 }.count)
        XCTAssertEqual(m.remainingNewCount, scanRemaining())
        XCTAssertTrue(m.newWordIds(count: 5).allSatisfy { m.wordsById[$0]?.tier == 2 })
        m.selectedTiers = [1, 2, 3, 4]
        let rootWord = m.content.words[0]
        m.answer(rootWord.id, rating: .good)
        XCTAssertGreaterThanOrEqual(m.startedRootCount, 1)
        XCTAssertEqual(m.forecast().reduce(0, +), m.learnedCount)
        m.resetAll()
        XCTAssertEqual(m.learnedCount, 0)
        XCTAssertEqual(m.dueReviewIds(), [])
        XCTAssertEqual(m.remainingNewCount, m.totalWordCount)
    }

    /// 学习顺序: default 按词根, persisted, memo keyed by mode, 「从这个根开始背」 takes the root next.
    func testStudyOrderModesAndStartWithRoot() {
        let suite = "rootmind.tests.\(UUID().uuidString)"
        let defaults = UserDefaults(suiteName: suite)!
        let m = AppModel(prepared: Self.prepared, inMemory: true, defaults: defaults)
        XCTAssertEqual(m.studyOrderMode, .byRoot)
        let byRoot = m.newWordIds(count: 10)
        XCTAssertEqual(byRoot.count, 10)
        // 按词根: the day opens inside one family; one loose word in the 5th slot.
        let fam = m.currentFamily
        XCTAssertNotNil(fam)
        XCTAssertEqual(m.wordsById[byRoot[0]]?.rootId, fam?.rootId)
        XCTAssertEqual(byRoot.filter { m.wordsById[$0]!.isLoose }.count, 2)
        XCTAssertTrue(m.wordsById[byRoot[4]]!.isLoose)
        m.studyOrderMode = .shuffled
        let shuffled = m.newWordIds(count: 10)
        XCTAssertNotEqual(shuffled, byRoot)
        XCTAssertEqual(m.newWordIds(count: 10), shuffled)
        XCTAssertNil(m.currentFamily)
        m.studyOrderMode = .byTier
        XCTAssertTrue(m.newWordIds(count: 50).allSatisfy { m.wordsById[$0]?.tier == 1 })
        // Persisted across launches.
        let again = AppModel(prepared: Self.prepared, inMemory: true, defaults: defaults)
        XCTAssertEqual(again.studyOrderMode, .byTier)
        // 从这个根开始背: back to 按词根 with that family next.
        let target = m.content.roots.first { r in r.id != fam?.rootId && r.wordIds.count >= 3 }!
        m.startWithRoot(target.id)
        XCTAssertEqual(m.studyOrderMode, .byRoot)
        XCTAssertEqual(m.currentFamily?.rootId, target.id)
        XCTAssertEqual(m.wordsById[m.newWordIds(count: 3)[0]]?.rootId, target.id)
        m.resetAll()
        XCTAssertEqual(m.studyOrderMode, .byRoot)
        XCTAssertNil(m.pinnedRoot)
        defaults.removePersistentDomain(forName: suite)
    }

    /// The duplicated root id `pot` (能够；有力 / 罐): the word sheet title and 同根 link use the word's own sense,
    /// matched like the root picture (PictureLibrary.mainRootPicture), not the first occurrence.
    func testRootForWordPicksMatchedSense() throws {
        let m = makeModel()
        let pottery = try XCTUnwrap(m.wordsById["pottery"])
        let potential = try XCTUnwrap(m.wordsById["potential"])
        XCTAssertEqual(m.root(for: pottery)?.meaning, "罐")
        XCTAssertEqual(m.root(for: potential)?.meaning, "能够；有力")
        if let pic = PictureLibrary(bundle: .main).mainRootPicture(for: pottery) {
            XCTAssertEqual(pic.meaning, m.root(for: pottery)?.meaning, "title sense differs from the picture's sense")
        }
        // Non-duplicated roots resolve to the same entry as rootsById; loose words have none.
        for w in m.studyOrder.prefix(300) where !w.isLoose && w.rootId != "pot" {
            XCTAssertEqual(m.root(for: w), m.rootsById[w.rootId], w.id)
        }
    }
}
