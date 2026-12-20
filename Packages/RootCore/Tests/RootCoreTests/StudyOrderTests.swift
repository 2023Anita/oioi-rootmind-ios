import XCTest
@testable import RootCore

final class StudyOrderTests: XCTestCase {
    private func word(_ w: String, root: String, tier: Int, freq: Int) -> Word {
        Word(id: w, word: w, pos: "n.", meaning: "义", rootId: root,
             morphemes: root.isEmpty ? [] : [Morpheme(text: w, kind: .root, meaning: "根")],
             derivation: "", mnemonic: Mnemonic(text: "记", homophone: false),
             example: Example(en: w, zh: "例", subject: "s"), ipaUS: "/x/", ipaUK: "/x/", accentDiffers: false,
             tier: tier, freqRank: freq, tags: [], packs: [], sources: [:], spicyMnemonic: nil)
    }

    private func root(_ id: String, _ words: [Word]) -> Root {
        Root(id: id, forms: [id], meaning: "义", gloss: id, origin: "L", wordIds: words.map(\.id))
    }

    /// spect: 4 L1 words; port: 2 L1 + 1 L4; dict: L2/L3 only; 6 loose words across tiers.
    private func makePlan() -> (StudyPlan, [Word]) {
        let spect = [word("spectacular", root: "spect", tier: 2, freq: 3000),
                     word("inspection", root: "spect", tier: 1, freq: 900),
                     word("inspect", root: "spect", tier: 1, freq: 800),
                     word("respect", root: "spect", tier: 1, freq: 300),
                     word("aspect", root: "spect", tier: 1, freq: 500)]
        let port = [word("export", root: "port", tier: 1, freq: 400),
                    word("transportation", root: "port", tier: 4, freq: 7000),
                    word("import", root: "port", tier: 1, freq: 450)]
        let dict = [word("predict", root: "dict", tier: 2, freq: 2500),
                    word("contradict", root: "dict", tier: 3, freq: 4000)]
        let loose = [word("table", root: "", tier: 1, freq: 100), word("system", root: "", tier: 1, freq: 50),
                     word("garden", root: "", tier: 1, freq: 700), word("whisper", root: "", tier: 2, freq: 2600),
                     word("lantern", root: "", tier: 3, freq: 4500), word("zenith", root: "", tier: 4, freq: 7500)]
        let roots = [root("dict", dict), root("port", port), root("spect", spect)]
        return (StudyPlan(roots: roots, words: dict + port + spect, looseWords: loose), dict + port + spect + loose)
    }

    private func learned(_ ids: [String]) -> [String: CardSnapshot] {
        let now = Date(timeIntervalSince1970: 1_800_000_000)
        var s = MemoryState.fresh(now: now)
        s.phase = .review; s.stability = 5; s.lastReview = now
        return Dictionary(uniqueKeysWithValues: ids.map { ($0, CardSnapshot(state: s)) })
    }

    func testFamilyOrderAndBaseFormFirst() {
        let (plan, _) = makePlan()
        XCTAssertEqual(plan.families.map(\.rootId), ["spect", "port", "dict"]) // most L1 words first
        // Base form (shortest L1 word) first, then tier, then frequency: inspect before inspection, rare L2 last.
        XCTAssertEqual(plan.families[0].words.map(\.id), ["aspect", "respect", "inspect", "inspection", "spectacular"])
        XCTAssertEqual(plan.loose.map(\.id).prefix(2), ["system", "table"])
    }

    func testByRootFinishesFamilyBeforeNext() {
        let (plan, _) = makePlan()
        let all: Set<Int> = [1, 2, 3, 4]
        let day1 = Planner.newWords(mode: .byRoot, plan: plan, cards: [:], tiers: all, count: 5, dayKey: "2026-12-21")
        // 4 family words, then one loose word in the 5th slot.
        XCTAssertEqual(day1, ["aspect", "respect", "inspect", "inspection", "system"])
        let day2 = Planner.newWords(mode: .byRoot, plan: plan, cards: learned(day1), tiers: all, count: 5, dayKey: "2026-12-22")
        XCTAssertEqual(day2.first, "spectacular") // spect is finished before port starts
        XCTAssertEqual(Array(day2.prefix(4)), ["spectacular", "export", "import", "transportation"])
        XCTAssertEqual(day2.last, "table")
        let p = Planner.currentFamily(plan: plan, cards: learned(day1), tiers: all, pinnedRoot: nil)
        XCTAssertEqual(p, FamilyProgress(rootId: "spect", learned: 4, total: 5))
    }

    func testByRootStartedFamilyStaysFirstAndPinnedRootJumpsQueue() {
        let (plan, _) = makePlan()
        let all: Set<Int> = [1, 2, 3, 4]
        let cards = learned(["export"]) // port started
        XCTAssertEqual(Planner.newWords(mode: .byRoot, plan: plan, cards: cards, tiers: all, count: 1, dayKey: "d"), ["import"])
        let pinned = Planner.newWords(mode: .byRoot, plan: plan, cards: cards, tiers: all, count: 2, dayKey: "d", pinnedRoot: "dict")
        XCTAssertEqual(pinned.first, "predict")
        XCTAssertEqual(Planner.currentFamily(plan: plan, cards: cards, tiers: all, pinnedRoot: "dict")?.rootId, "dict")
    }

    func testTierGating() {
        let (plan, words) = makePlan()
        let tier = Dictionary(uniqueKeysWithValues: words.map { ($0.id, $0.tier) })
        for mode in StudyOrderMode.allCases {
            let ids = Planner.newWords(mode: mode, plan: plan, cards: [:], tiers: [2, 3], count: 50, dayKey: "2026-12-21")
            XCTAssertEqual(Set(ids), Set(words.filter { [2, 3].contains($0.tier) }.map(\.id)), "\(mode)")
            XCTAssertTrue(ids.allSatisfy { [2, 3].contains(tier[$0]!) }, "\(mode)")
            XCTAssertEqual(Set(ids).count, ids.count, "\(mode): duplicates")
        }
        // Every mode eventually reaches every selected word exactly once.
        for mode in StudyOrderMode.allCases {
            XCTAssertEqual(Planner.newWords(mode: mode, plan: plan, cards: [:], tiers: [1, 2, 3, 4], count: 99, dayKey: "x").count,
                           words.count, "\(mode)")
        }
    }

    func testByTierNoL4WhileL1Remains() {
        let (plan, words) = makePlan()
        let tier = Dictionary(uniqueKeysWithValues: words.map { ($0.id, $0.tier) })
        let l1 = words.filter { $0.tier == 1 }.count
        let day1 = Planner.newWords(mode: .byTier, plan: plan, cards: [:], tiers: [1, 2, 3, 4], count: l1, dayKey: "d")
        XCTAssertTrue(day1.allSatisfy { tier[$0] == 1 }, "\(day1)")
        // Families stay together inside L1: spect's L1 words are contiguous among root words.
        let rootIds = Set(words.filter { !$0.rootId.isEmpty }.map(\.id))
        let rootOnly = day1.filter { rootIds.contains($0) }
        XCTAssertEqual(Array(rootOnly.prefix(4)), ["aspect", "respect", "inspect", "inspection"])
        let next = Planner.newWords(mode: .byTier, plan: plan, cards: learned(day1), tiers: [1, 2, 3, 4], count: 3, dayKey: "d")
        XCTAssertTrue(next.allSatisfy { tier[$0] == 2 }, "\(next)")
    }

    func testShuffledIsStableForADayAndChangesAcrossDays() {
        let (plan, _) = makePlan()
        let all: Set<Int> = [1, 2, 3, 4]
        let a = Planner.newWords(mode: .shuffled, plan: plan, cards: [:], tiers: all, count: 8, dayKey: "2026-12-21")
        let b = Planner.newWords(mode: .shuffled, plan: plan, cards: [:], tiers: all, count: 8, dayKey: "2026-12-21")
        XCTAssertEqual(a, b)
        // Learning some of the day's words keeps the rest in the same order.
        let rest = Planner.newWords(mode: .shuffled, plan: plan, cards: learned(Array(a.prefix(3))), tiers: all, count: 5,
                                    dayKey: "2026-12-21")
        XCTAssertEqual(rest, Array(a.dropFirst(3)))
        let days = (1...10).map { Planner.newWords(mode: .shuffled, plan: plan, cards: [:], tiers: all, count: 8, dayKey: "2026-12-\($0)") }
        XCTAssertGreaterThan(Set(days).count, 1)
        XCTAssertEqual(SeededGenerator.seed("2026-12-21"), SeededGenerator.seed("2026-12-21"))
    }

    /// The bundled bank: the plan builds fast, covers every word once, and 按词根 keeps a family together.
    func testBundledPlan() throws {
        let c = try ContentTests.bundle()
        let t0 = Date()
        let plan = StudyPlan(c)
        XCTAssertLessThan(Date().timeIntervalSince(t0), 3)
        XCTAssertEqual(plan.families.count, Set(c.roots.filter { !$0.wordIds.isEmpty }.map(\.id)).count)
        XCTAssertEqual(plan.tierOrder.count, c.allWords.count)
        XCTAssertEqual(Set(plan.tierOrder.map(\.id)).count, c.allWords.count)
        let first = plan.families[0]
        let day = Planner.newWords(mode: .byRoot, plan: plan, cards: [:], tiers: [1, 2, 3, 4], count: 4, dayKey: "2026-12-21")
        XCTAssertEqual(Array(day.prefix(3)), first.words.prefix(3).map(\.id))
        XCTAssertEqual(day.last, plan.loose[0].id) // a 4-word day still gets one loose word
        let l1 = Planner.newWords(mode: .byTier, plan: plan, cards: [:], tiers: [1, 2, 3, 4], count: 40, dayKey: "d")
        let index = c.wordIndex
        XCTAssertTrue(l1.allSatisfy { id in index[id]?.tier == 1 })
    }
}
