import SwiftUI
import RootCore

/// 前缀 / 后缀 library list (inside the 词根 tab's segmented control).
struct AffixListView: View {
    @EnvironmentObject var model: AppModel
    let kind: Morpheme.Kind
    /// The biggest families first; the long tail (since content-3500: 130+ prefixes / 170+ suffixes) on request.
    /// Keeps the eager list small, so the view and UI-test accessibility snapshots stay fast.
    @State private var showAll = false
    static let initialCount = 40

    var body: some View {
        let _ = model.revision
        let entries = model.affixesByKind[kind] ?? []
        let words = model.affixCoverage[kind] ?? 0
        VStack(alignment: .leading, spacing: 10) {
            Text(kind == .prefix ? "前缀改方向、加否定：看到前缀，先猜词义的走向。" : "后缀定词性：看词尾就知道是名词、形容词还是动词。")
                .font(.system(size: 13)).foregroundStyle(Theme.sub)
            Text("已收录 \(entries.count) 个\(kind == .prefix ? "前缀" : "后缀") · 覆盖 \(words) 词 · 按词数排序")
                .font(.system(size: 13)).foregroundStyle(Theme.sub)
            // eager VStack: a LazyVStack nested in the tab ScrollView intermittently hung UI-test snapshots (CI, 2026-12-20)
            VStack(spacing: 8) {
                ForEach(showAll ? entries : Array(entries.prefix(Self.initialCount))) { e in
                    NavigationLink(value: e) {
                        AffixRow(entry: e, learned: e.wordIds.reduce(0) { $0 + (model.mastery($1) == .unlearned ? 0 : 1) })
                            .accessibilityElement(children: .combine)
                    }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("affix.\(e.id)")
                }
                if !showAll && entries.count > Self.initialCount {
                    Button("显示全部 \(entries.count) 个\(kind == .prefix ? "前缀" : "后缀")（其余每个只含少数词）") { showAll = true }
                        .font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.coral)
                        .padding(.vertical, 8)
                        .accessibilityIdentifier("affix.showAll")
                }
            }
        }
    }
}

struct AffixChip: View {
    let entry: AffixEntry
    var size: CGFloat = 17

    var body: some View {
        Text(entry.label)
            .font(.system(size: size, weight: .heavy))
            .foregroundStyle(.white)
            .padding(.horizontal, size * 0.6).padding(.vertical, size * 0.3)
            .background(Theme.color(for: entry.kind), in: RoundedRectangle(cornerRadius: size * 0.6, style: .continuous))
    }
}

/// "同 ad-" for an assimilated spelling.
private func variantNote(_ e: AffixEntry) -> String? {
    guard !e.variantOf.isEmpty else { return nil }
    return "同 " + e.variantOf.map { e.kind == .suffix ? "-\($0)" : "\($0)-" }.joined(separator: " / ")
}

/// Plain row (no model observation): the list passes the learned count, so one model change re-renders one list, not
/// 40 separately observing rows.
struct AffixRow: View {
    let entry: AffixEntry
    let learned: Int

    var body: some View {
        HStack(spacing: 12) {
            AffixChip(entry: entry)
                .frame(minWidth: 64, alignment: .leading)
            VStack(alignment: .leading, spacing: 3) {
                HStack(spacing: 6) {
                    if let pos = entry.pos {
                        Text("→ \(pos)").font(.system(size: 12, weight: .bold)).foregroundStyle(Theme.suffix)
                            .padding(.horizontal, 6).padding(.vertical, 1)
                            .background(Theme.suffix.opacity(0.12), in: Capsule())
                    }
                    Text(entry.meaning).font(.system(size: 14, weight: .medium)).foregroundStyle(Theme.ink).lineLimit(1)
                }
                HStack(spacing: 6) {
                    if let v = variantNote(entry) { Text(v).foregroundStyle(Theme.prefix) }
                    Text(entry.wordIds.prefix(3).joined(separator: " · ")).foregroundStyle(Theme.sub).lineLimit(1)
                }
                .font(.system(size: 11.5))
            }
            Spacer(minLength: 4)
            VStack(alignment: .trailing, spacing: 2) {
                Text("\(entry.wordIds.count) 词").font(.system(size: 13, weight: .bold)).foregroundStyle(Theme.ink)
                Text("已学 \(learned)").font(.system(size: 10.5)).foregroundStyle(Theme.faint)
            }
            Image(systemName: "chevron.right").font(.system(size: 11)).foregroundStyle(Theme.faint)
        }
        .padding(.horizontal, 12).padding(.vertical, 10)
        // List rows: hairline border instead of a blurred shadow (40+ blurred layers made the segment switch crawl
        // on the GPU-less CI simulator; Screenshots run 50660333229).
        .background(Color.white, in: RoundedRectangle(cornerRadius: 14))
        .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(Theme.line, lineWidth: 1))
    }
}

/// One prefix / suffix: its senses, the words of the bank that carry it, and a 复习这组 session.
struct AffixDetailView: View {
    @EnvironmentObject var model: AppModel
    let entry: AffixEntry
    var allowSession = true
    @State private var session: StudySession?
    @State private var detail: Word?
    /// -al / -ion / re- carry 200+ words since content-3500: the easiest 40 first, the rest on request.
    @State private var showAllWords = false
    static let initialWords = 40

    var body: some View {
        let _ = model.revision
        let words = entry.wordIds.compactMap { model.wordsById[$0] }
        let learned = model.learnedIds(entry.wordIds)
        let dueCount = Set(model.dueReviewIds()).intersection(entry.wordIds).count
        let unlearned = min(8, words.filter { model.mastery($0.id) == .unlearned }.count)
        let buttonTitle: String = learned.isEmpty ? "先学这一组（\(unlearned) 个新词）"
            : "复习这组（\(dueCount) 个到期 · 共 \(learned.count) 个已学）"
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                header(words.count)
                if allowSession && (!learned.isEmpty || unlearned > 0) {
                    Button(buttonTitle) {
                        session = StudySession(model: model, kind: .affix(entry.id))
                    }
                    .buttonStyle(PrimaryButtonStyle())
                    .accessibilityIdentifier("affix.review")
                }
                Text("含 \(entry.label) 的 \(words.count) 个词").font(.system(size: 14, weight: .bold)).foregroundStyle(Theme.ink)
                    .padding(.top, 4)
                VStack(spacing: 0) {
                    ForEach(showAllWords ? words : Array(words.prefix(Self.initialWords))) { w in
                        Button { detail = w } label: { row(w).accessibilityElement(children: .combine) }
                            .accessibilityIdentifier("affixword.\(w.id)")
                        Divider().padding(.leading, 12)
                    }
                    if !showAllWords && words.count > Self.initialWords {
                        Button("显示全部 \(words.count) 词") { showAllWords = true }
                            .font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.coral)
                            .padding(.vertical, 12)
                            .accessibilityIdentifier("affixword.showAll")
                    }
                }
                .background(Color.white, in: RoundedRectangle(cornerRadius: 14))
            }
            .padding(.horizontal, 18).padding(.bottom, 20)
        }
        .background(Theme.bg)
        .navigationTitle("\(entry.kind == .prefix ? "前缀" : "后缀") · \(entry.label)")
        .navigationBarTitleDisplayMode(.inline)
        .fullScreenCover(item: $session) { StudySessionView(session: $0) }
        .sheet(item: $detail) { WordDetailSheet(word: $0) }
    }

    private func header(_ count: Int) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .center, spacing: 14) {
                AffixChip(entry: entry, size: 30)
                VStack(alignment: .leading, spacing: 4) {
                    Text(entry.kind == .prefix ? "前缀 · 放在词根前" : "后缀 · 放在词尾")
                        .font(.system(size: 12)).foregroundStyle(Theme.sub)
                    if let pos = entry.pos {
                        Text("构成 \(posName(pos))").font(.system(size: 15, weight: .bold)).foregroundStyle(Theme.suffix)
                    }
                    if let v = variantNote(entry) {
                        Text(v + "（拼写随后面的字母同化）").font(.system(size: 12)).foregroundStyle(Theme.prefix)
                    }
                }
            }
            Text("含义").font(.system(size: 12, weight: .bold)).foregroundStyle(Theme.coral)
            FlowLayout(spacing: 6, lineSpacing: 6) {
                ForEach(entry.meanings, id: \.self) { Chip(text: $0) }
            }
            Text("已收录 \(count) 个词含 \(entry.label)，按词频由易到难排列。点词看完整词卡。")
                .font(.system(size: 12.5)).foregroundStyle(Theme.sub)
        }
        .card()
    }

    private func row(_ w: Word) -> some View {
        let sense = AffixLibrary.sense(of: w, kind: entry.kind, text: entry.text) ?? ""
        return HStack(spacing: 8) {
            Circle().fill(Theme.color(for: model.mastery(w.id))).frame(width: 8, height: 8)
            VStack(alignment: .leading, spacing: 4) {
                HStack(spacing: 6) {
                    Text(w.word).font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                    Text(w.pos + " " + w.meaning).font(.system(size: 12.5)).foregroundStyle(Theme.sub).lineLimit(1)
                }
                HStack(spacing: 4) {
                    ForEach(Array(w.morphemes.enumerated()), id: \.offset) { _, m in
                        Text(m.text)
                            .font(.system(size: 11, weight: m.kind == .link ? .regular : .bold))
                            .foregroundStyle(m.kind == .link ? Theme.sub : .white)
                            .padding(.horizontal, m.kind == .link ? 0 : 5).padding(.vertical, 1)
                            .background(m.kind == .link ? Color.clear : Theme.color(for: m.kind), in: RoundedRectangle(cornerRadius: 5))
                    }
                    if !sense.isEmpty {
                        Text("\(entry.label) = \(sense)").font(.system(size: 11)).foregroundStyle(Theme.color(for: entry.kind))
                            .padding(.leading, 4)
                    }
                }
            }
            Spacer(minLength: 0)
            Image(systemName: "chevron.right").font(.system(size: 11)).foregroundStyle(Theme.faint)
        }
        .padding(.vertical, 9).padding(.horizontal, 12)
    }

    private func posName(_ pos: String) -> String {
        pos.split(separator: "/").map { p -> String in
            switch p {
            case "n.": return "名词 n."
            case "adj.": return "形容词 adj."
            case "v.": return "动词 v."
            default: return String(p)
            }
        }.joined(separator: " / ")
    }
}
