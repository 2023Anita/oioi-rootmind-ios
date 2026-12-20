import Foundation
import RootCore

/// One sitting: due reviews first, then today's new words; 忘了 sends the card to the back of the queue, and a lapse
/// pulls one learned sibling from the same root into the queue (词族联动). Every card starts face down: a new word shows
/// only its morpheme blocks (先猜后揭 — guess from the parts, then reveal), a review shows only the word.
/// Today's session ends with one Complete-the-Words paragraph built from the words just studied.
@MainActor
final class StudySession: ObservableObject, Identifiable {
    struct Item: Equatable {
        var wordId: String
        var isNew: Bool
        var linkedFrom: String?
        var retry: Bool = false
    }

    enum Kind { case today, family(String), affix(String), extraNew(Int) }

    let id = UUID()
    let kind: Kind
    @Published private(set) var queue: [Item]
    @Published private(set) var index = 0
    @Published var revealed = false
    @Published private(set) var answered = 0
    @Published private(set) var newDone = 0
    @Published private(set) var good = 0
    let plannedNew: Int
    private weak var model: AppModel?

    init(model: AppModel, kind: Kind) {
        self.model = model
        self.kind = kind
        var items: [Item] = []
        switch kind {
        case .today:
            var due = model.dueReviewIds()
            var newCount = model.remainingNewToday()
            if let cap = model.sessionCap { due = Array(due.prefix(cap)); newCount = min(newCount, cap) }
            items = due.map { Item(wordId: $0, isNew: false) }
            items += model.newWordIds(count: newCount).map { Item(wordId: $0, isNew: true) }
        case .family(let rootId):
            if let root = model.rootsById[rootId] {
                let learned = model.learnedFamilyIds(root)
                if learned.isEmpty {
                    items = root.wordIds.filter { model.mastery($0) == .unlearned }.prefix(8).map { Item(wordId: $0, isNew: true) }
                } else {
                    items = learned.map { Item(wordId: $0, isNew: false) }
                }
            }
        case .affix(let affixId):
            if let entry = model.affixesById[affixId] {
                let learned = model.learnedIds(entry.wordIds)
                if learned.isEmpty {
                    items = entry.wordIds.filter { model.mastery($0) == .unlearned }.prefix(8).map { Item(wordId: $0, isNew: true) }
                } else {
                    items = learned.map { Item(wordId: $0, isNew: false) }
                }
            }
        case .extraNew(let n):
            items = model.newWordIds(count: n).map { Item(wordId: $0, isNew: true) }
        }
        queue = items
        plannedNew = items.filter(\.isNew).count
    }

    var isToday: Bool { if case .today = kind { return true } else { return false } }

    /// Words answered in this sitting (feeds the finale paragraph choice).
    private(set) var studiedWords: Set<String> = []

    var current: Item? { index < queue.count ? queue[index] : nil }
    var isFinished: Bool { index >= queue.count }
    var remaining: Int { max(queue.count - index, 0) }

    func answer(_ rating: Rating) {
        guard let item = current, let model else { return }
        let lapse = model.answer(item.wordId, rating: rating)
        studiedWords.insert(item.wordId)
        answered += 1
        if item.isNew && !item.retry { newDone += 1 }
        if rating.isSuccess { good += 1 }
        if rating == .again {
            var again = item
            again.retry = true
            again.isNew = false
            again.linkedFrom = nil
            queue.append(again)
        }
        if lapse {
            let inQueue = Set(queue[index...].map(\.wordId))
            if let sib = model.familySibling(of: item.wordId, excluding: inQueue) {
                let pos = min(index + 2, queue.count)
                queue.insert(Item(wordId: sib, isNew: false, linkedFrom: item.wordId), at: pos)
            }
        }
        index += 1
        revealed = false
    }
}
