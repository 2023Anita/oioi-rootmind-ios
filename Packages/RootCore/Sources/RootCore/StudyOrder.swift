import Foundation

/// 学习顺序: how new words are picked each day.
public enum StudyOrderMode: String, CaseIterable, Codable, Sendable, Identifiable {
    /// 按词根 (default): finish one root family before the next; a small share of loose words every day.
    case byRoot
    /// 按级别: all of L1 (families kept together, loose words interleaved by frequency), then L2, L3, L4.
    case byTier
    /// 乱序: random among the selected tiers, seeded by the study day so the day's list is stable across relaunches.
    case shuffled

    public var id: String { rawValue }
    public var label: String {
        switch self {
        case .byRoot: return "按词根"
        case .byTier: return "按级别"
        case .shuffled: return "乱序"
        }
    }
    public var detail: String {
        switch self {
        case .byRoot: return "一个词根家族背完再换下一个；每天穿插少量无词根词"
        case .byTier: return "先背完 L1，再 L2、L3、L4；同根词仍排在一起"
        case .shuffled: return "在已选级别里随机抽词，当天顺序固定"
        }
    }
}

/// One root family in study order.
public struct StudyFamily: Sendable, Equatable {
    public var rootId: String
    /// Every word of the family (all tiers), base form first, then by tier, then by frequency.
    public var words: [Word]
}

/// Precomputed orders the planner works from (built once, off the main thread).
public struct StudyPlan: Sendable {
    /// Root families, most L1 words and most frequent first.
    public let families: [StudyFamily]
    public let familyIndex: [String: Int]
    /// Loose (no-root) words, most frequent first.
    public let loose: [Word]
    /// 按级别 order over the whole bank (filtered by the selected tiers at query time).
    public let tierOrder: [Word]
    /// Every word in content order (the pool 乱序 shuffles).
    public let pool: [Word]

    public static let looseEvery = 5

    public init(_ c: ContentBundle) {
        self.init(roots: c.roots, words: c.words, looseWords: c.looseWords)
    }

    public init(roots: [Root], words: [Word], looseWords: [Word]) {
        func freq(_ w: Word) -> Int { w.freqRank ?? Int.max }
        let byRoot = Dictionary(grouping: words.filter { !$0.isLoose }, by: \.rootId)
        var fams: [(fam: StudyFamily, key: (Int, Int, Int))] = []
        // Content order of the roots (a root id listed twice counts once), then any root id only the words carry.
        var seen = Set<String>()
        let rootOrder = (roots.map(\.id) + byRoot.keys.sorted()).filter { seen.insert($0).inserted }
        for (pos, rid) in rootOrder.enumerated() {
            guard let ws = byRoot[rid], !ws.isEmpty else { continue }
            fams.append((fam: StudyFamily(rootId: rid, words: Self.familyOrder(ws)),
                         key: (-ws.filter { $0.tier == 1 }.count, ws.map(freq).min() ?? Int.max, pos)))
        }
        fams.sort { $0.key < $1.key }
        families = fams.map(\.fam)
        familyIndex = Dictionary(families.enumerated().map { ($0.element.rootId, $0.offset) }, uniquingKeysWith: { a, _ in a })
        let looseAll = looseWords + words.filter(\.isLoose)
        loose = looseAll.enumerated().sorted {
            let a = freq($0.element), b = freq($1.element)
            return a == b ? $0.offset < $1.offset : a < b
        }.map(\.element)
        var order: [Word] = []
        for t in Set((words + looseAll).map(\.tier)).sorted() {
            let rootPart = families.flatMap { $0.words.filter { $0.tier == t } }
            order += Self.interleave(rootPart, loose.filter { $0.tier == t })
        }
        tierOrder = order
        pool = words + looseWords
    }

    /// Within a family: the base form (shortest word of the family's most common tier, most frequent on ties) first,
    /// then by tier, then by frequency rank, then shorter words.
    static func familyOrder(_ ws: [Word]) -> [Word] {
        func freq(_ w: Word) -> Int { w.freqRank ?? Int.max }
        let rest = ws.sorted {
            ($0.tier, freq($0), $0.word.count, $0.id) < ($1.tier, freq($1), $1.word.count, $1.id)
        }
        guard let topTier = rest.first?.tier,
              let base = rest.filter({ $0.tier == topTier })
                .min(by: { ($0.word.count, freq($0), $0.id) < ($1.word.count, freq($1), $1.id) }) else { return rest }
        return [base] + rest.filter { $0.id != base.id }
    }

    /// Spreads `b` evenly between the items of `a`.
    static func interleave(_ a: [Word], _ b: [Word]) -> [Word] {
        guard !b.isEmpty else { return a }
        guard !a.isEmpty else { return b }
        let n = Double(a.count), m = Double(b.count)
        var keyed: [(Double, Int, Word)] = a.enumerated().map { (Double($0.offset) / n, 0, $0.element) }
        keyed += b.enumerated().map { ((Double($0.offset) + 0.5) / m, 1, $0.element) }
        return keyed.sorted { $0.0 == $1.0 ? $0.1 < $1.1 : $0.0 < $1.0 }.map(\.2)
    }
}

/// Progress through the family 按词根 is working on.
public struct FamilyProgress: Sendable, Equatable {
    public var rootId: String
    public var learned: Int
    public var total: Int
}

public extension Planner {
    static func isFresh(_ id: String, _ cards: [String: CardSnapshot]) -> Bool {
        guard let c = cards[id] else { return true }
        return !c.known && c.state.phase == .new
    }

    /// Families in the order 按词根 works through them: the pinned root (「从这个根开始背」) first, then families already
    /// started, then the rest in plan order. Only families with words in the selected tiers.
    static func familyQueue(plan: StudyPlan, cards: [String: CardSnapshot], tiers: Set<Int>, pinnedRoot: String?) -> [StudyFamily] {
        var pinned: [StudyFamily] = [], started: [StudyFamily] = [], rest: [StudyFamily] = []
        for f in plan.families {
            let sel = f.words.filter { tiers.contains($0.tier) }
            guard !sel.isEmpty else { continue }
            if f.rootId == pinnedRoot { pinned.append(f); continue }
            let fresh = sel.filter { isFresh($0.id, cards) }.count
            if fresh > 0 && fresh < sel.count { started.append(f) } else { rest.append(f) }
        }
        return pinned + started + rest
    }

    /// Next `count` new words for a study order.
    /// - byRoot: about 1 in `StudyPlan.looseEvery` slots goes to loose words (most frequent first); the rest come from
    ///   the family queue, one family finished before the next. Either side fills in when the other runs out.
    /// - byTier: `StudyPlan.tierOrder` filtered by the selected tiers.
    /// - shuffled: the selected-tier pool shuffled with a seed from `dayKey` (stable all day), fresh words only.
    static func newWords(mode: StudyOrderMode, plan: StudyPlan, cards: [String: CardSnapshot], tiers: Set<Int>,
                         count: Int, dayKey: String, pinnedRoot: String? = nil) -> [String] {
        guard count > 0 else { return [] }
        switch mode {
        case .byTier:
            return Array(plan.tierOrder.lazy.filter { tiers.contains($0.tier) && isFresh($0.id, cards) }.map(\.id).prefix(count))
        case .shuffled:
            var rng = SeededGenerator(seed: SeededGenerator.seed(dayKey))
            let pool = plan.pool.filter { tiers.contains($0.tier) }.shuffled(using: &rng)
            return Array(pool.lazy.filter { isFresh($0.id, cards) }.map(\.id).prefix(count))
        case .byRoot:
            let looseTarget = count >= 2 ? max(1, count / StudyPlan.looseEvery) : 0
            let loose = Array(plan.loose.lazy.filter { tiers.contains($0.tier) && isFresh($0.id, cards) }.map(\.id).prefix(count))
            var rootIds: [String] = []
            for f in familyQueue(plan: plan, cards: cards, tiers: tiers, pinnedRoot: pinnedRoot) {
                for w in f.words where tiers.contains(w.tier) && isFresh(w.id, cards) {
                    rootIds.append(w.id)
                    if rootIds.count == count { break }
                }
                if rootIds.count == count { break }
            }
            let nLoose = min(loose.count, max(looseTarget, count - rootIds.count))
            let nRoot = min(rootIds.count, count - nLoose)
            // Loose words take every `looseEvery`-th slot (5th, 10th, …), so the day opens with the family.
            var out: [String] = [], r = 0, l = 0
            while out.count < nRoot + nLoose {
                let looseSlot = (out.count + 1) % StudyPlan.looseEvery == 0
                if (looseSlot && l < nLoose) || r >= nRoot { out.append(loose[l]); l += 1 } else { out.append(rootIds[r]); r += 1 }
            }
            return out
        }
    }

    /// The family 按词根 is on now (the first family in the queue with fresh words), with its selected-tier progress.
    static func currentFamily(plan: StudyPlan, cards: [String: CardSnapshot], tiers: Set<Int>, pinnedRoot: String?) -> FamilyProgress? {
        for f in familyQueue(plan: plan, cards: cards, tiers: tiers, pinnedRoot: pinnedRoot) {
            let sel = f.words.filter { tiers.contains($0.tier) }
            let fresh = sel.filter { isFresh($0.id, cards) }.count
            if fresh > 0 { return FamilyProgress(rootId: f.rootId, learned: sel.count - fresh, total: sel.count) }
        }
        return nil
    }
}

/// SplitMix64: a small deterministic generator (Swift's default generator is not seedable).
public struct SeededGenerator: RandomNumberGenerator, Sendable {
    private var state: UInt64
    public init(seed: UInt64) { state = seed }
    public mutating func next() -> UInt64 {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }
    /// FNV-1a of the string (stable across launches, unlike `hashValue`).
    public static func seed(_ s: String) -> UInt64 {
        var h: UInt64 = 0xCBF2_9CE4_8422_2325
        for b in s.utf8 { h = (h ^ UInt64(b)) &* 0x0000_0100_0000_01B3 }
        return h
    }
}
