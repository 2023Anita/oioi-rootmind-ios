import Foundation
import SwiftUI
import UIKit
import RootCore

/// 画面记忆 (1.0.2): hand-drawn pictures bundled as a folder reference `Pictures/` (see project.yml), fully offline.
///
/// - `Pictures/roots-manifest.json` — one picture per root, in rootmind-content.json order. A root id listed twice
///   in the content (`pot`: 能够；有力 / 罐) has one entry per occurrence, told apart by `meaning`
///   (pot-power.webp / pot-drink.webp).
/// - `Pictures/words-manifest.json` (optional) — per-word pictures and the red 画面链 text chain. Accepted shapes:
///   `{"words": [{"id": "aspect", "file": "words/aspect.webp", "chain": "…", "idea": "…"}, …]}` (`word` may stand in
///   for `id`; `file` and `chain` are each optional) or `{"words": {"aspect": {…}, …}}`. When the file is absent the
///   app shows root pictures only.
///
/// Images are decoded lazily (WebP via UIImage, iOS 14+; the app targets 17) off the main thread and kept in a small
/// NSCache, so a session holds a handful of 600×600 bitmaps at most.
final class PictureLibrary: @unchecked Sendable {
    struct RootPicture: Hashable, Sendable {
        let id: String
        let meaning: String
        let file: String
        let idea: String
    }

    struct WordPicture: Hashable, Sendable {
        let id: String
        /// Relative to `Pictures/` (e.g. "words/aspect.webp"); nil = chain only.
        let file: String?
        let chain: String?
        let idea: String?
    }

    static let shared = PictureLibrary(bundle: .main)

    /// The bundled `Pictures` folder (nil if the folder reference is missing — then nothing is shown).
    let baseURL: URL?
    /// Root pictures in manifest (= content) order.
    let roots: [RootPicture]
    let rootsById: [String: [RootPicture]]
    let words: [String: WordPicture]
    let hasWordsManifest: Bool

    private let cache: NSCache<NSString, UIImage> = {
        let c = NSCache<NSString, UIImage>()
        c.countLimit = 24
        c.totalCostLimit = 32 * 1024 * 1024
        return c
    }()

    init(bundle: Bundle) {
        let base = bundle.url(forResource: "Pictures", withExtension: nil)
        baseURL = base
        var roots: [RootPicture] = []
        if let base, let data = try? Data(contentsOf: base.appendingPathComponent("roots-manifest.json")),
           let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
           let list = obj["roots"] as? [[String: Any]] {
            for e in list {
                guard let id = e["id"] as? String, let file = e["file"] as? String else { continue }
                roots.append(RootPicture(id: id, meaning: e["meaning"] as? String ?? "", file: file,
                                         idea: e["idea"] as? String ?? ""))
            }
        }
        self.roots = roots
        rootsById = Dictionary(grouping: roots, by: \.id)
        var words: [String: WordPicture] = [:]
        var hasWords = false
        if let base, let data = try? Data(contentsOf: base.appendingPathComponent("words-manifest.json")),
           let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any] {
            hasWords = true
            func add(_ e: [String: Any], key: String?) {
                guard let id = (e["id"] as? String) ?? (e["word"] as? String) ?? key else { return }
                let file = (e["file"] as? String).flatMap { $0.isEmpty ? nil : $0 }
                let chain = (e["chain"] as? String).flatMap { $0.isEmpty ? nil : $0 }
                guard file != nil || chain != nil else { return }
                words[id] = WordPicture(id: id, file: file, chain: chain, idea: e["idea"] as? String)
            }
            if let list = obj["words"] as? [[String: Any]] {
                list.forEach { add($0, key: nil) }
            } else if let dict = obj["words"] as? [String: [String: Any]] {
                dict.forEach { add($0.value, key: $0.key) }
            }
        }
        self.words = words
        hasWordsManifest = hasWords
    }

    // MARK: lookup

    /// The picture for one root occurrence; a duplicated id is resolved by its meaning (first entry otherwise).
    func rootPicture(id: String, meaning: String? = nil) -> RootPicture? {
        guard let list = rootsById[id], !list.isEmpty else { return nil }
        if let meaning, let hit = list.first(where: { $0.meaning == meaning }) { return hit }
        return list[0]
    }

    func rootPicture(for root: Root) -> RootPicture? { rootPicture(id: root.id, meaning: root.meaning) }

    /// The word's main root picture: its rootId, with the sense taken from its root morpheme's meaning
    /// (potential → pot 能够；有力 → pot-power, pottery → pot 罐 → pot-drink). Loose words have none.
    func mainRootPicture(for word: Word) -> RootPicture? {
        guard !word.isLoose, let list = rootsById[word.rootId], !list.isEmpty else { return nil }
        let senses = Set(word.morphemes.filter { $0.kind == .root }.compactMap(\.meaning))
        return list.first { senses.contains($0.meaning) } ?? list[0]
    }

    /// What the card back shows: the word's own picture if it has one, else its main root picture, else nothing.
    func cardPicture(for word: Word) -> (file: String, idea: String)? {
        if let w = words[word.id], let f = w.file { return (f, w.idea ?? "") }
        return mainRootPicture(for: word).map { ($0.file, $0.idea) }
    }

    /// The red 画面链 line (words manifest only).
    func chain(for wordId: String) -> String? { words[wordId]?.chain }

    func url(_ file: String) -> URL? { baseURL?.appendingPathComponent(file) }

    // MARK: images

    func cachedImage(_ file: String) -> UIImage? { cache.object(forKey: file as NSString) }

    /// Decodes (and caches) one picture; safe to call off the main thread.
    func image(_ file: String) -> UIImage? {
        if let hit = cache.object(forKey: file as NSString) { return hit }
        guard let url = url(file), let raw = UIImage(contentsOfFile: url.path) else { return nil }
        let img = raw.preparingForDisplay() ?? raw
        let cost = Int(img.size.width * img.scale * img.size.height * img.scale * 4)
        cache.setObject(img, forKey: file as NSString, cost: cost)
        return img
    }
}

/// A bundled picture, loaded lazily off the main thread; rounded paper card with the small 画面记忆 mark (card mock).
struct PictureView: View {
    let file: String
    var idea: String = ""
    var maxSide: CGFloat = 260
    var showMark = true
    @State private var image: UIImage?
    @State private var loadedFile: String?

    init(file: String, idea: String = "", maxSide: CGFloat = 260, showMark: Bool = true) {
        self.file = file; self.idea = idea; self.maxSide = maxSide; self.showMark = showMark
        let hit = PictureLibrary.shared.cachedImage(file)
        _image = State(initialValue: hit)
        _loadedFile = State(initialValue: hit == nil ? nil : file)
    }

    var body: some View {
        ZStack(alignment: .bottomTrailing) {
            Color(hex: 0xF8F3EA)
            if let image {
                Image(uiImage: image).resizable().interpolation(.high).aspectRatio(contentMode: .fit)
            }
            if showMark {
                Text("画面记忆").font(.system(size: 10)).foregroundStyle(Theme.sub.opacity(0.8))
                    .padding(.trailing, 12).padding(.bottom, 9)
            }
        }
        .aspectRatio(1, contentMode: .fit)
        .frame(maxWidth: maxSide, maxHeight: maxSide)
        .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
        .overlay(RoundedRectangle(cornerRadius: 20, style: .continuous).strokeBorder(Theme.line, lineWidth: 1))
        .frame(maxWidth: .infinity)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(idea.isEmpty ? "画面记忆" : "画面记忆：\(idea)")
        .accessibilityAddTraits(.isImage)
        .task(id: file) {
            if loadedFile == file, image != nil { return }
            if let hit = PictureLibrary.shared.cachedImage(file) {
                image = hit; loadedFile = file; return
            }
            let f = file
            let img = await Task.detached(priority: .userInitiated) { PictureLibrary.shared.image(f) }.value
            guard !Task.isCancelled else { return }
            image = img; loadedFile = f
        }
    }
}
