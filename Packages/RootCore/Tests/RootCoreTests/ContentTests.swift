import XCTest
@testable import RootCore

final class ContentTests: XCTestCase {
    static func bundle() throws -> ContentBundle {
        let url = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            .deletingLastPathComponent().deletingLastPathComponent()
            .appendingPathComponent("RootMind/Resources/rootmind-content.json")
        return try ContentBundle.decode(Data(contentsOf: url))
    }

    func testBundledContentIsValid() throws {
        let c = try Self.bundle()
        XCTAssertEqual(ContentValidator.problems(c), [])
        XCTAssertGreaterThanOrEqual(c.words.count, 480)
        XCTAssertGreaterThanOrEqual(c.roots.count, 40)
        XCTAssertGreaterThanOrEqual(c.paragraphs.count, 10)
        XCTAssertEqual(c.tiers.map(\.cumulative), [2000, 3500, 5500, 8000])
        XCTAssertTrue(c.credits.contains { $0.name == "ECDICT" && $0.license == "MIT" })
    }

    func testEveryRootHasAFamily() throws {
        let c = try Self.bundle()
        for r in c.roots { XCTAssertGreaterThanOrEqual(r.wordIds.count, 5, r.id) }
    }

    func testAccentDifferencesCarryBothTranscriptions() throws {
        let c = try Self.bundle()
        let schedule = c.words.filter(\.accentDiffers)
        XCTAssertGreaterThan(schedule.count, 10)
        XCTAssertTrue(schedule.allSatisfy { $0.ipaUS != $0.ipaUK })
    }

    func testValidatorCatchesBrokenSplit() throws {
        var c = try Self.bundle()
        c.words[0].morphemes.removeLast()
        XCTAssertFalse(ContentValidator.problems(c).isEmpty)
    }

    func testPlannerQueuesAndFamilyLinkage() throws {
        let c = try Self.bundle()
        let fsrs = FSRS()
        let now = Date(timeIntervalSince1970: 1_800_000_000)
        let spect = c.root("spect")!
        var cards: [String: CardSnapshot] = [:]
        // Three spect words learned 5 days ago, one known from the placement test.
        for id in spect.wordIds.prefix(3) {
            let s = fsrs.schedule(.fresh(now: now.addingTimeInterval(-5 * 86400)), rating: .good, now: now.addingTimeInterval(-5 * 86400))
            cards[id] = CardSnapshot(state: s)
        }
        cards[spect.wordIds[3]] = CardSnapshot(state: .fresh(now: now), known: true)
        let due = Planner.dueReviews(cards, before: now.addingTimeInterval(3600), now: now, fsrs: fsrs)
        XCTAssertEqual(Set(due), Set(spect.wordIds.prefix(3)))
        let fresh = Planner.newWords(order: c.words, cards: cards, tiers: [1, 2, 3, 4], count: 5)
        XCTAssertEqual(fresh.count, 5)
        XCTAssertFalse(fresh.contains(spect.wordIds[3]))
        XCTAssertFalse(fresh.contains(spect.wordIds[0]))
        let sib = Planner.familySibling(of: spect.wordIds[0], root: spect, cards: cards, excluding: [spect.wordIds[1]], now: now, fsrs: fsrs)
        XCTAssertEqual(sib, spect.wordIds[2])
        XCTAssertEqual(Planner.mastery(cards[spect.wordIds[3]]), .mastered)
        XCTAssertEqual(Planner.mastery(cards[spect.wordIds[0]]), .learning)
        XCTAssertEqual(Planner.mastery(nil), .unlearned)
        let sc = StudyCalendar()
        XCTAssertEqual(Planner.forecast(cards, now: now, days: 7, calendar: sc).reduce(0, +), 3)
    }

    func testEveryParagraphMakesTenBlanks() throws {
        let c = try Self.bundle()
        let vocab = Set(c.words.map(\.id))
        for p in c.paragraphs {
            let b = ClozeGenerator.blanks(ClozeGenerator.make(p.text, vocab: vocab))
            XCTAssertEqual(b.count, 10, p.id)
        }
    }
}

final class LeanFlowTests: XCTestCase {
    func testSpicyMnemonicIsOptional() throws {
        var c = try ContentTests.bundle()
        XCTAssertTrue(c.words.allSatisfy { $0.spicyMnemonic == nil }) // none shipped yet
        // A word that carries the optional field round-trips and validates.
        c.words[0].spicyMnemonic = "测试用"
        let data = try JSONEncoder().encode(c)
        let back = try ContentBundle.decode(data)
        XCTAssertEqual(back.words[0].spicyMnemonic, "测试用")
        XCTAssertNil(back.words[1].spicyMnemonic)
        XCTAssertEqual(ContentValidator.problems(back), [])
        c.words[0].spicyMnemonic = "  "
        XCTAssertFalse(ContentValidator.problems(c).isEmpty)
    }

    func testNoPlaceholderAffixMeanings() throws {
        let c = try ContentTests.bundle()
        let lib = AffixLibrary.entries(c)
        for e in lib {
            XCTAssertFalse(e.meanings.contains("词尾"), e.id)
            let keys = e.meanings.map { $0.replacingOccurrences(of: "…", with: "") }
            XCTAssertEqual(keys.count, Set(keys).count, "\(e.id) \(e.meanings)")
        }
        let inPrefix = lib.first { $0.id == "prefix:in" }!
        XCTAssertTrue(inPrefix.meanings.contains("在…上"))
        XCTAssertFalse(inPrefix.meanings.contains("在上"))
        XCTAssertEqual(lib.first { $0.id == "suffix:it" }?.meanings.contains("词尾"), false)
    }

    func testStreak() {
        let sc = StudyCalendar()
        let now = Date(timeIntervalSince1970: 1_800_000_000)
        let key = { (back: Int) in sc.dayKey(now.addingTimeInterval(-Double(back) * 86400)) }
        XCTAssertEqual(Planner.streak(activeDays: [], now: now, calendar: sc), 0)
        XCTAssertEqual(Planner.streak(activeDays: [key(0), key(1), key(2), key(4)], now: now, calendar: sc), 3)
        // Today not studied yet: the run up to yesterday still counts.
        XCTAssertEqual(Planner.streak(activeDays: [key(1), key(2)], now: now, calendar: sc), 2)
        XCTAssertEqual(Planner.streak(activeDays: [key(2), key(3)], now: now, calendar: sc), 0)
    }

    func testFinaleParagraphPrefersSessionWordsAndAvoidsRecent() throws {
        let c = try ContentTests.bundle()
        let paras = c.paragraphs
        let target = paras[3]
        let pick = Planner.finaleParagraph(paras, sessionWords: Set(target.targetWordIds), learned: [], recent: [])
        let sw = Set(target.targetWordIds)
        XCTAssertEqual(Set(pick?.targetWordIds ?? []).intersection(sw).count, sw.count)
        let again = Planner.finaleParagraph(paras, sessionWords: Set(target.targetWordIds), learned: [], recent: [target.id])
        XCTAssertNotEqual(again?.id, target.id)
        XCTAssertEqual(Planner.finaleParagraph(paras, sessionWords: [], learned: [], recent: [])?.id, paras[0].id)
        XCTAssertNil(Planner.finaleParagraph([], sessionWords: [], learned: [], recent: []))
    }
}
