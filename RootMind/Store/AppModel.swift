import Foundation
import SwiftData
import SwiftUI
import RootCore

enum Accent: String, CaseIterable, Identifiable {
    case us, uk
    var id: String { rawValue }
    var label: String { self == .us ? "美音" : "英音" }
    var flag: String { self == .us ? "🇺🇸" : "🇬🇧" }
    var voice: String { self == .us ? "en-US" : "en-GB" }
}

/// The bundled word bank plus the indexes the app needs, built once. Decoding the multi-MB JSON and indexing a few
/// thousand words is done off the main thread at launch (see AppLoader), so the first frame is not held up.
struct PreparedContent: Sendable {
    let content: ContentBundle
    let wordsById: [String: Word]
    let studyOrder: [Word]
    let rootsById: [String: Root]
    /// Every occurrence of each root id, in content order (`pot` appears twice: 能够；有力 / 罐).
    let rootSenses: [String: [Root]]
    let affixes: [AffixEntry]
    let affixesById: [String: AffixEntry]
    /// Words per tier level (the bank is static, so the word-bank page never walks 8,000 words on the main thread).
    let tierWordCounts: [Int: Int]
    /// Every word id (Complete the Words vocabulary).
    let vocabulary: Set<String>
    /// Prefix / suffix lists and how many distinct words each kind covers (前缀 / 后缀 headers).
    let affixesByKind: [Morpheme.Kind: [AffixEntry]]
    let affixCoverage: [Morpheme.Kind: Int]
    /// 学习顺序 orders (按词根 families, 按级别 order, 乱序 pool), built once off the main thread.
    let studyPlan: StudyPlan
    /// 易混词 groups per word (card back).
    let confusables: ConfusableIndex

    init(content: ContentBundle, confusables lib: ConfusableLibrary = .empty) {
        confusables = ConfusableIndex(lib)
        self.content = content
        wordsById = Dictionary(content.allWords.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        studyOrder = content.studyOrder
        rootsById = Dictionary(content.roots.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        rootSenses = Dictionary(grouping: content.roots, by: \.id)
        affixes = AffixLibrary.entries(content)
        affixesById = Dictionary(affixes.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        var counts: [Int: Int] = [:]
        for w in studyOrder { counts[w.tier, default: 0] += 1 }
        tierWordCounts = counts
        vocabulary = Set(wordsById.keys)
        var byKind: [Morpheme.Kind: [AffixEntry]] = [:]
        for e in affixes { byKind[e.kind, default: []].append(e) }
        affixesByKind = byKind
        affixCoverage = byKind.mapValues { Set($0.flatMap(\.wordIds)).count }
        studyPlan = StudyPlan(content)
    }

    static func loadBundled() -> PreparedContent {
        let url = Bundle.main.url(forResource: "rootmind-content", withExtension: "json")!
        // The bundled JSON is validated by RootCore's tests; a decode failure here is a build defect.
        let content = try! ContentBundle.decode(Data(contentsOf: url))
        // 易混词 (rootmind-confusables.json, checked against the bank by RootCore tests and CI).
        let curl = Bundle.main.url(forResource: "rootmind-confusables", withExtension: "json")!
        return PreparedContent(content: content, confusables: try! ConfusableLibrary.decode(Data(contentsOf: curl)))
    }
}

/// App state: the bundled content, the learner's records (SwiftData) and settings (UserDefaults).
@MainActor
final class AppModel: ObservableObject {
    let content: ContentBundle
    let wordsById: [String: Word]
    /// Root words and loose words, in new-word order (see ContentBundle.studyOrder).
    let studyOrder: [Word]
    let rootsById: [String: Root]
    private let rootSenses: [String: [Root]]
    /// Deduplicated prefix / suffix libraries (RootCore.AffixLibrary), prefixes first, biggest families first.
    let affixes: [AffixEntry]
    let affixesById: [String: AffixEntry]
    let tierWordCounts: [Int: Int]
    let affixesByKind: [Morpheme.Kind: [AffixEntry]]
    let affixCoverage: [Morpheme.Kind: Int]
    let studyPlan: StudyPlan
    let confusables: ConfusableIndex
    private let vocabularySet: Set<String>
    let container: ModelContainer
    var context: ModelContext { container.mainContext }
    let calendar = StudyCalendar()
    private let defaults: UserDefaults
    /// Fixed clock for UI tests / screenshots (nil = real time).
    var clock: () -> Date = { Date() }

    @Published private(set) var revision = 0 { didSet { memo = Memo() } }
    @Published var baseline: Int { didSet { defaults.set(baseline, forKey: Keys.baseline); recomputeToday() } }
    @Published var examDate: Date? { didSet { defaults.set(examDate?.timeIntervalSince1970 ?? 0, forKey: Keys.exam) } }
    @Published var targetRetention: Double { didSet { memo = Memo(); defaults.set(targetRetention, forKey: Keys.retention) } }
    @Published var accent: Accent { didSet { defaults.set(accent.rawValue, forKey: Keys.accent) } }
    @Published var sundayReviewOnly: Bool { didSet { defaults.set(sundayReviewOnly, forKey: Keys.sunday); recomputeToday() } }
    @Published var selectedTiers: Set<Int> { didSet { memo = Memo(); defaults.set(selectedTiers.sorted().map(String.init).joined(separator: ","), forKey: Keys.tiers) } }
    @Published var placementDone: Bool { didSet { defaults.set(placementDone, forKey: Keys.placement) } }
    /// 学习顺序 (default 按词根).
    @Published var studyOrderMode: StudyOrderMode {
        didSet { guard studyOrderMode != oldValue else { return }; memo = Memo(); defaults.set(studyOrderMode.rawValue, forKey: Keys.order) }
    }
    /// 「从这个根开始背」: the root family 按词根 takes next (nil = plan order).
    @Published var pinnedRoot: String? {
        didSet { guard pinnedRoot != oldValue else { return }; memo = Memo(); defaults.set(pinnedRoot, forKey: Keys.pinnedRoot) }
    }
    /// UI tests only (-uitest-cap N): at most N reviews and N new words per session, so the finale is reachable.
    var sessionCap: Int?
    /// UI tests only (-uitest-word ID): open this word's card at launch (card-back screenshots).
    var uiTestWordId: String?

    private var records: [String: CardRecord] = [:]
    private(set) var cards: [String: CardSnapshot] = [:] { didSet { memo = Memo() } }

    /// Derived values the Today / 词根 / 我的 screens read on every render. Computed at most once per change of the
    /// learner's records or settings (and per study day), never per view-body evaluation: with an 8,000-word bank the
    /// repeated sorts and scans kept the main thread busy enough after launch to stall UI-test snapshots.
    private struct Memo {
        var day = ""
        var due: [String]?
        /// Keyed by study order + count (the memo is also cleared when the order or the pinned root changes).
        var newIds: [String: [String]] = [:]
        var family: FamilyProgress??
        var forecast: [Int]?
        var streak: Int?
        var learned: Int?
        var mastered: Int?
        var averageRecall: Double??
        var forgetting: Int?
        var remainingNew: Int?
        var startedRoots: Int?
        var todayWords: Set<String>?
    }
    private var memo = Memo()

    /// Clears the memo when the study day has rolled over.
    private func memoForToday() {
        let key = todayKey
        if memo.day != key { memo = Memo(); memo.day = key }
    }

    enum Keys {
        static let baseline = "rm.baseline", exam = "rm.examDate", retention = "rm.retention", accent = "rm.accent"
        static let sunday = "rm.sundayReviewOnly", tiers = "rm.tiers", placement = "rm.placementDone"
        static let clozeRecent = "rm.clozeRecent", clozeDay = "rm.clozeDay"
        static let order = "rm.studyOrder", pinnedRoot = "rm.pinnedRoot"
        static let all = [baseline, exam, retention, accent, sunday, tiers, placement, clozeRecent, clozeDay, order, pinnedRoot]
    }

    /// Synchronous load (unit tests). The app itself prepares the content off the main thread (AppLoader).
    convenience init(inMemory: Bool = false, defaults: UserDefaults = .standard) {
        self.init(prepared: PreparedContent.loadBundled(), inMemory: inMemory, defaults: defaults)
    }

    init(prepared: PreparedContent, inMemory: Bool = false, defaults: UserDefaults = .standard) {
        content = prepared.content
        wordsById = prepared.wordsById
        studyOrder = prepared.studyOrder
        rootsById = prepared.rootsById
        rootSenses = prepared.rootSenses
        affixes = prepared.affixes
        affixesById = prepared.affixesById
        tierWordCounts = prepared.tierWordCounts
        affixesByKind = prepared.affixesByKind
        affixCoverage = prepared.affixCoverage
        studyPlan = prepared.studyPlan
        confusables = prepared.confusables
        vocabularySet = prepared.vocabulary
        try? FileManager.default.createDirectory(at: URL.applicationSupportDirectory, withIntermediateDirectories: true)
        let schema = Schema([CardRecord.self, DayRecord.self, ReviewLog.self])
        let config = ModelConfiguration("RootMind", schema: schema, isStoredInMemoryOnly: inMemory)
        container = try! ModelContainer(for: schema, configurations: [config])
        self.defaults = defaults
        let b = defaults.integer(forKey: Keys.baseline)
        baseline = b == 0 ? 40 : min(max(b, 10), 100)
        let e = defaults.double(forKey: Keys.exam)
        examDate = e > 0 ? Date(timeIntervalSince1970: e) : nil
        let r = defaults.double(forKey: Keys.retention)
        targetRetention = r == 0 ? 0.9 : min(max(r, 0.85), 0.95)
        accent = Accent(rawValue: defaults.string(forKey: Keys.accent) ?? "") ?? .us
        sundayReviewOnly = defaults.bool(forKey: Keys.sunday)
        let t = (defaults.string(forKey: Keys.tiers) ?? "").split(separator: ",").compactMap { Int($0) }
        selectedTiers = t.isEmpty ? [1, 2, 3, 4] : Set(t)
        placementDone = defaults.bool(forKey: Keys.placement)
        defaults.removeObject(forKey: "rm.spicyMnemonics")  // setting removed in b6
        studyOrderMode = StudyOrderMode(rawValue: defaults.string(forKey: Keys.order) ?? "") ?? .byRoot
        pinnedRoot = defaults.string(forKey: Keys.pinnedRoot)
        loadCards()
    }

    var fsrs: FSRS { FSRS(desiredRetention: targetRetention) }
    var now: Date { clock() }
    var todayKey: String { calendar.dayKey(now) }

    // MARK: records

    func reloadForSeed() {
        loadCards()
        revision += 1
    }

    private func loadCards() {
        let all = (try? context.fetch(FetchDescriptor<CardRecord>())) ?? []
        records = Dictionary(all.map { ($0.wordId, $0) }, uniquingKeysWith: { a, _ in a })
        cards = records.mapValues(\.snapshot)
    }

    private func save() {
        try? context.save()
        revision += 1
    }

    func dayRecords() -> [DayRecord] {
        (try? context.fetch(FetchDescriptor<DayRecord>(sortBy: [SortDescriptor(\.day)]))) ?? []
    }

    func dayRecord(_ key: String) -> DayRecord? {
        var d = FetchDescriptor<DayRecord>(predicate: #Predicate { $0.day == key })
        d.fetchLimit = 1
        return try? context.fetch(d).first
    }

    // MARK: today

    /// Makes sure today's quota decision exists (the daily 04:00 recompute, done lazily on first open).
    @discardableResult
    func refreshToday() -> DayRecord {
        let key = todayKey
        if let r = dayRecord(key) { return r }
        let r = DayRecord(day: key, baseline: baseline)
        context.insert(r)
        decide(into: r)
        // No @Published change here: this can run while a view body is being evaluated.
        try? context.save()
        return r
    }

    func recomputeToday() {
        guard let r = dayRecord(todayKey) else { return }
        decide(into: r)
        save()
    }

    private func decide(into r: DayRecord) {
        let history = dayRecords().filter { $0.day < r.day }.map(\.stat)
        let due = dueReviewIds().count
        let d = QuotaEngine.decide(QuotaInput(baseline: baseline, history: history, dueToday: due,
                                              isSunday: calendar.isSunday(now), sundayReviewOnly: sundayReviewOnly))
        r.apply(d, baseline: baseline, dueAtStart: due)
    }

    var today: DayRecord { refreshToday() }

    func dueReviewIds() -> [String] {
        memoForToday()
        if let d = memo.due { return d }
        let d = Planner.dueReviews(cards, before: calendar.endOfStudyDay(now), now: now, fsrs: fsrs)
        memo.due = d
        return d
    }

    var dueCount: Int { dueReviewIds().count }

    func remainingNewToday() -> Int { max(today.recommended - today.newLearned, 0) }

    func newWordIds(count: Int) -> [String] {
        memoForToday()
        let key = "\(studyOrderMode.rawValue):\(count)"
        if let ids = memo.newIds[key] { return ids }
        let ids = Planner.newWords(mode: studyOrderMode, plan: studyPlan, cards: cards, tiers: selectedTiers, count: count,
                                   dayKey: todayKey, pinnedRoot: pinnedRoot)
        memo.newIds[key] = ids
        return ids
    }

    /// 按词根 only: the family being worked through and its progress in the selected tiers (Today's 当前词根).
    var currentFamily: FamilyProgress? {
        guard studyOrderMode == .byRoot else { return nil }
        memoForToday()
        if let f = memo.family { return f }
        let f = Planner.currentFamily(plan: studyPlan, cards: cards, tiers: selectedTiers, pinnedRoot: pinnedRoot)
        memo.family = .some(f)
        return f
    }

    /// 「从这个根开始背」: switch to 按词根 (if needed) and take this family next.
    func startWithRoot(_ rootId: String) {
        studyOrderMode = .byRoot
        pinnedRoot = rootId
    }

    func estimatedMinutes(reviews: Int, new: Int) -> Int {
        let secs = Double(reviews) * 8 + Double(new) * 35
        return secs == 0 ? 0 : max(1, Int((secs / 60).rounded(.up)))
    }

    // MARK: answering

    func previews(for wordId: String) -> [Rating: String] {
        let state = cards[wordId]?.state ?? .fresh(now: now)
        let p = fsrs.previewAll(state, now: now)
        var out: [Rating: String] = [:]
        for r in Rating.allCases { out[r] = IntervalFormatter.label(from: now, to: p[r]!.due) }
        return out
    }

    /// Records one answer. Returns true when it was a lapse of an already-learned word.
    @discardableResult
    func answer(_ wordId: String, rating: Rating) -> Bool {
        let t = now
        let key = calendar.dayKey(t)
        let day = refreshToday()
        let record: CardRecord
        if let r = records[wordId] {
            record = r
        } else {
            record = CardRecord(wordId: wordId, state: .fresh(now: t))
            context.insert(record)
            records[wordId] = record
        }
        let before = record.state
        let wasNew = before.phase == .new
        if wasNew {
            day.newLearned += 1
        } else if record.lastSeenDay != key && (before.phase == .review || before.phase == .relearning) {
            day.firstTryTotal += 1
            if rating.isSuccess { day.firstTryGood += 1 }
        }
        if !wasNew { day.reviewsDone += 1 }
        record.state = fsrs.schedule(before, rating: rating, now: t)
        record.lastSeenDay = key
        cards[wordId] = record.snapshot
        context.insert(ReviewLog(wordId: wordId, date: t, day: key, rating: rating.rawValue, wasNew: wasNew))
        save()
        return rating == .again && before.phase == .review
    }

    /// The word's root in the sense it is used: a duplicated id (`pot`) is resolved by the meaning of the word's root
    /// morpheme, the same matching as PictureLibrary.mainRootPicture (first occurrence otherwise).
    func root(for word: Word) -> Root? {
        guard let list = rootSenses[word.rootId], !list.isEmpty else { return nil }
        if list.count == 1 { return list[0] }
        let senses = Set(word.morphemes.filter { $0.kind == .root }.compactMap(\.meaning))
        return list.first { senses.contains($0.meaning) } ?? list[0]
    }

    func familySibling(of wordId: String, excluding: Set<String>) -> String? {
        guard let w = wordsById[wordId], let root = rootsById[w.rootId] else { return nil }
        return Planner.familySibling(of: wordId, root: root, cards: cards, excluding: excluding, now: now, fsrs: fsrs)
    }

    func mastery(_ wordId: String) -> Mastery { Planner.mastery(cards[wordId]) }

    func markKnown(_ ids: [String]) {
        let t = now
        for id in ids where records[id] == nil {
            var s = MemoryState.fresh(now: t)
            s.phase = .review
            s.stability = 60
            s.difficulty = 3
            s.lastReview = t
            s.due = t.addingTimeInterval(60 * 86400)
            let r = CardRecord(wordId: id, state: s, known: true)
            context.insert(r)
            records[id] = r
            cards[id] = r.snapshot
        }
        placementDone = true
        save()
    }

    func resetAll() {
        try? context.delete(model: CardRecord.self)
        try? context.delete(model: DayRecord.self)
        try? context.delete(model: ReviewLog.self)
        try? context.save()
        for k in Keys.all { defaults.removeObject(forKey: k) }
        records = [:]
        cards = [:]
        baseline = 40
        examDate = nil
        targetRetention = 0.9
        accent = .us
        sundayReviewOnly = false
        selectedTiers = [1, 2, 3, 4]
        placementDone = false
        studyOrderMode = .byRoot
        pinnedRoot = nil
        refreshToday()
        revision += 1
    }

    // MARK: stats

    var learnedCount: Int {
        memoForToday()
        if let v = memo.learned { return v }
        let v = cards.values.filter { $0.known || $0.state.phase != .new }.count
        memo.learned = v
        return v
    }

    var masteredCount: Int {
        memoForToday()
        if let v = memo.mastered { return v }
        let v = cards.values.filter { Planner.mastery($0) == .mastered }.count
        memo.mastered = v
        return v
    }

    var selectedWordCount: Int { selectedTiers.reduce(0) { $0 + (tierWordCounts[$1] ?? 0) } }

    /// Selected-tier words not yet learned or marked known: the selected count minus the (few) cards that are taken,
    /// so this scans the learner's cards rather than the whole bank.
    var remainingNewCount: Int {
        memoForToday()
        if let v = memo.remainingNew { return v }
        var taken = 0
        for (id, c) in cards where c.known || c.state.phase != .new {
            if let w = wordsById[id], selectedTiers.contains(w.tier) { taken += 1 }
        }
        let v = max(selectedWordCount - taken, 0)
        memo.remainingNew = v
        return v
    }

    func forecast(days: Int = 7) -> [Int] {
        guard days == 7 else { return Planner.forecast(cards, now: now, days: days, calendar: calendar) }
        memoForToday()
        if let f = memo.forecast { return f }
        let f = Planner.forecast(cards, now: now, days: days, calendar: calendar)
        memo.forecast = f
        return f
    }

    var averageRecall: Double? {
        memoForToday()
        if let v = memo.averageRecall { return v }
        let learned = cards.values.filter { !$0.known && $0.state.phase != .new }
        let v: Double? = learned.isEmpty ? nil
            : learned.map { Planner.recall($0.state, now: now, fsrs: fsrs) }.reduce(0, +) / Double(learned.count)
        memo.averageRecall = .some(v)
        return v
    }

    var forgettingIfSkipped: Int {
        memoForToday()
        if let v = memo.forgetting { return v }
        let v = Planner.expectedForgettingIfSkipped(cards, now: now, fsrs: fsrs)
        memo.forgetting = v
        return v
    }

    /// Roots with at least one learned / known word (词根 tab header).
    var startedRootCount: Int {
        memoForToday()
        if let v = memo.startedRoots { return v }
        var roots = Set<String>()
        for (id, c) in cards where Planner.mastery(c) != .unlearned {
            if let w = wordsById[id], !w.rootId.isEmpty { roots.insert(w.rootId) }
        }
        memo.startedRoots = roots.count
        return roots.count
    }

    var daysToExam: Int? { examDate.flatMap { calendar.daysUntil($0, from: now) } }

    func rootProgress(_ root: Root) -> (mastered: Int, learning: Int, total: Int) {
        var m = 0, l = 0
        for id in root.wordIds {
            switch mastery(id) {
            case .mastered: m += 1
            case .learning: l += 1
            case .unlearned: break
            }
        }
        return (m, l, root.wordIds.count)
    }

    func learnedFamilyIds(_ root: Root) -> [String] { learnedIds(root.wordIds) }

    /// Learned (not placement-skipped) words among `ids`, due ones first.
    func learnedIds(_ ids: [String]) -> [String] {
        let due = Set(dueReviewIds())
        let learned = ids.filter { id in
            guard let c = cards[id] else { return false }
            return !c.known && c.state.phase != .new
        }
        return learned.filter { due.contains($0) } + learned.filter { !due.contains($0) }
    }

    func affix(for m: Morpheme) -> AffixEntry? {
        guard m.kind == .prefix || m.kind == .suffix else { return nil }
        return affixesById["\(m.kind.rawValue):\(m.text)"]
    }

    func vocabulary() -> Set<String> { vocabularySet }

    /// Every word in the bank (root words + loose words).
    var totalWordCount: Int { wordsById.count }

    // MARK: streak + session finale

    /// Study days with any answer or a new word learned.
    func activeDays() -> Set<String> {
        Set(dayRecords().filter { $0.newLearned > 0 || $0.reviewsDone > 0 }.map(\.day))
    }

    /// Words answered today (for the finale offered on the Today screen after the session was closed early).
    func todayWords() -> Set<String> {
        memoForToday()
        if let v = memo.todayWords { return v }
        let key = todayKey
        let logs = (try? context.fetch(FetchDescriptor<ReviewLog>(predicate: #Predicate { $0.day == key }))) ?? []
        let v = Set(logs.map(\.wordId))
        memo.todayWords = v
        return v
    }

    var streak: Int {
        memoForToday()
        if let v = memo.streak { return v }
        let v = Planner.streak(activeDays: activeDays(), now: now, calendar: calendar)
        memo.streak = v
        return v
    }

    /// Words already in the bank for a tier vs the tier's own size (L1 2000, L2 1500, L3 2000, L4 2500).
    func tierProgress(_ t: Tier) -> (collected: Int, target: Int) {
        let prev = content.tiers.filter { $0.level < t.level }.map(\.cumulative).max() ?? 0
        return (tierWordCounts[t.level] ?? 0, t.cumulative - prev)
    }

    var targetWordCount: Int { content.tiers.map(\.cumulative).max() ?? totalWordCount }

    private var clozeRecent: [String] {
        get { (defaults.string(forKey: Keys.clozeRecent) ?? "").split(separator: ",").map(String.init) }
        set { defaults.set(newValue.suffix(6).joined(separator: ","), forKey: Keys.clozeRecent) }
    }

    /// The Complete-the-Words paragraph that closes today's session (see Planner.finaleParagraph).
    func finaleParagraph(sessionWords: Set<String>) -> Paragraph? {
        let learned = Set(cards.filter { !$0.value.known && $0.value.state.phase != .new }.keys)
        return Planner.finaleParagraph(content.paragraphs, sessionWords: sessionWords, learned: learned, recent: clozeRecent)
    }

    var finaleDoneToday: Bool { defaults.string(forKey: Keys.clozeDay) == todayKey }

    func markFinaleDone(_ paragraphId: String) {
        clozeRecent = clozeRecent.filter { $0 != paragraphId } + [paragraphId]
        defaults.set(todayKey, forKey: Keys.clozeDay)
        revision += 1
    }
}
