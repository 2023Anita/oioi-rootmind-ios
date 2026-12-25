import SwiftUI
import RootCore

/// 词根 tab: segmented 词根 / 前缀 / 后缀 libraries.
struct RootListView: View {
    enum Library: String, CaseIterable, Identifiable {
        case roots = "词根", prefixes = "前缀", suffixes = "后缀"
        var id: String { rawValue }
    }

    @EnvironmentObject var model: AppModel
    @State private var library: Library = .roots
    /// Since content-3500 the bank has 400+ roots. The grid shows the first `rootLimit` (content order: the most
    /// productive families first) and grows on request; search reaches any root. A long grid — lazy or not — kept the
    /// main thread and the accessibility snapshot busy enough to stall UI tests (CI run 50646520807, 411 tiles).
    @State private var rootLimit = RootListView.initialRoots
    @State private var query = ""
    static let initialRoots = 40
    static let pageSize = 60

    var body: some View {
        let _ = model.revision
        NavigationStack {
            // The segmented control sits above the list, and each library has its own scroll view with a fixed inline
            // title. Swapping a 400-tile grid for a list inside ONE scroll view while the large title changed with it
            // left the main thread busy for minutes on CI (UI tests: "event loop idle notification not received").
            VStack(spacing: 0) {
                Picker("词库", selection: $library) {
                    ForEach(Library.allCases) { Text($0.rawValue).tag($0) }
                }
                .pickerStyle(.segmented)
                .accessibilityIdentifier("lib.segment")
                .padding(.horizontal, 18).padding(.top, 6).padding(.bottom, 8)
                switch library {
                case .roots:
                    ScrollView {
                        VStack(alignment: .leading, spacing: 10) { rootGrid }
                            .padding(.horizontal, 18).padding(.bottom, 16)
                    }
                    .scrollDismissesKeyboard(.immediately)
                    .id(Library.roots)
                case .prefixes:
                    ScrollView {
                        AffixListView(kind: .prefix).padding(.horizontal, 18).padding(.bottom, 16)
                    }
                    .id(Library.prefixes)
                case .suffixes:
                    ScrollView {
                        AffixListView(kind: .suffix).padding(.horizontal, 18).padding(.bottom, 16)
                    }
                    .id(Library.suffixes)
                }
            }
            .background(Theme.bg)
            .navigationTitle("词根")
            .navigationBarTitleDisplayMode(.inline)
            .navigationDestination(for: Root.self) { RootTreeView(root: $0) }
            .navigationDestination(for: AffixEntry.self) { AffixDetailView(entry: $0) }
        }
    }

    private func matches(_ roots: [Root]) -> [Root] {
        let q = query.trimmingCharacters(in: .whitespaces).lowercased()
        guard !q.isEmpty else { return roots }
        return roots.filter { r in
            r.id.lowercased().contains(q) || r.forms.contains { $0.lowercased().contains(q) }
                || r.meaning.contains(q) || r.gloss.lowercased().contains(q)
        }
    }

    @ViewBuilder
    private var rootGrid: some View {
        let all = model.content.roots
        let found = matches(all)
        let shown = Array(found.prefix(rootLimit))
        Text("学一个根，记一族词。").font(.system(size: 13)).foregroundStyle(Theme.sub)
        Text("已开始 \(model.startedRootCount) / \(all.count) 个词根 · 已收录 \(model.totalWordCount) 词")
            .font(.system(size: 13)).foregroundStyle(Theme.sub)
        HStack(spacing: 6) {
            Image(systemName: "magnifyingglass").foregroundStyle(Theme.faint)
            TextField("搜词根、变体或含义（如 spect / 看）", text: $query)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .font(.system(size: 14))
                .accessibilityIdentifier("root.search")
            if !query.isEmpty {
                Button { query = "" } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(Theme.faint) }
                    .accessibilityLabel("清除")
            }
        }
        .padding(.horizontal, 12).padding(.vertical, 9)
        .background(Color.white, in: RoundedRectangle(cornerRadius: 12))
        if found.isEmpty {
            Text("没有找到「\(query)」").font(.system(size: 13)).foregroundStyle(Theme.sub).padding(.vertical, 8)
        }
        // Two columns of a capped list: eager rows are cheap at this size and keep UI-test snapshots fast.
        VStack(spacing: 10) {
            ForEach(Array(stride(from: 0, to: shown.count, by: 2)), id: \.self) { i in
                HStack(alignment: .top, spacing: 10) {
                    tileLink(shown[i])
                    if i + 1 < shown.count {
                        tileLink(shown[i + 1])
                    } else {
                        Color.clear.frame(maxWidth: .infinity, maxHeight: 1)
                    }
                }
            }
        }
        if found.count > shown.count {
            Button("显示更多词根（还有 \(found.count - shown.count) 个）") { rootLimit += Self.pageSize }
                .font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.coral)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 8)
                .accessibilityIdentifier("root.more")
        }
    }

    private func tileLink(_ root: Root) -> some View {
        NavigationLink(value: root) {
            RootTile(root: root, progress: model.rootProgress(root)).accessibilityElement(children: .combine)
        }
        .buttonStyle(.plain)
        .frame(maxWidth: .infinity)
        .accessibilityIdentifier("root.\(root.id)")
    }
}

/// Plain tile (no model observation); the grid passes the family progress.
struct RootTile: View {
    let root: Root
    let progress: (mastered: Int, learning: Int, total: Int)

    var body: some View {
        let p = progress
        VStack(alignment: .leading, spacing: 6) {
            HStack(alignment: .firstTextBaseline) {
                Text(root.id).font(.system(size: 20, weight: .heavy)).foregroundStyle(Theme.root)
                Spacer()
                Text("\(p.mastered + p.learning)/\(p.total)").font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
            Text(root.meaning + " · " + root.gloss).font(.system(size: 13, weight: .medium)).foregroundStyle(Theme.ink).lineLimit(1)
            Text(root.forms.joined(separator: " / ")).font(.system(size: 11)).foregroundStyle(Theme.sub).lineLimit(1)
            GeometryReader { g in
                HStack(spacing: 0) {
                    Rectangle().fill(Theme.green).frame(width: g.size.width * CGFloat(p.mastered) / CGFloat(max(p.total, 1)))
                    Rectangle().fill(Theme.amber).frame(width: g.size.width * CGFloat(p.learning) / CGFloat(max(p.total, 1)))
                    Rectangle().fill(Theme.line)
                }
                .clipShape(Capsule())
            }
            .frame(height: 6)
        }
        .padding(12)
        // Grid tiles: hairline border instead of a blurred shadow (see AffixRow).
        .background(Color.white, in: RoundedRectangle(cornerRadius: 16))
        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(Theme.line, lineWidth: 1))
    }
}

/// Word-family tree (mockup s3).
struct RootTreeView: View {
    @EnvironmentObject var model: AppModel
    let root: Root
    var allowSession = true
    @State private var session: StudySession?
    @State private var detail: Word?
    /// Big families (fac / sist: 77 words) list the first 40, the rest on request.
    @State private var showAllWords = false
    static let initialWords = 40

    var body: some View {
        let _ = model.revision
        let words = root.wordIds.compactMap { model.wordsById[$0] }
        let shown = Array(words.prefix(12))
        let learned = model.learnedFamilyIds(root)
        let dueCount = Set(model.dueReviewIds()).intersection(root.wordIds).count
        let unlearned = min(8, words.filter { model.mastery($0.id) == .unlearned }.count)
        let buttonTitle: String = learned.isEmpty ? "先学这一族（\(unlearned) 个新词）"
            : "这一族一起复习（\(dueCount) 个到期 · 共 \(learned.count) 个已学）"
        ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                Text("学 1 个词根，解锁 \(words.count) 个托福词 · 来源：\(root.origin)").font(.system(size: 13)).foregroundStyle(Theme.sub)
                if let pic = PictureLibrary.shared.rootPicture(for: root) {
                    // 画面记忆: the root's own picture heads the family (1.0.2).
                    VStack(spacing: 6) {
                        PictureView(file: pic.file, idea: pic.idea, maxSide: 220)
                            .accessibilityIdentifier("tree.picture")
                        if !pic.idea.isEmpty {
                            Text("\(root.id) · \(root.meaning)：\(pic.idea)")
                                .font(.system(size: 12.5)).foregroundStyle(Theme.sub)
                                .multilineTextAlignment(.center)
                                .fixedSize(horizontal: false, vertical: true)
                                .frame(maxWidth: .infinity)
                        }
                    }
                    .padding(.vertical, 4)
                }
                tree(shown)
                    .frame(height: 520)
                legend
                if allowSession {
                    Button(buttonTitle) {
                        session = StudySession(model: model, kind: .family(root.id))
                    }
                    .buttonStyle(PrimaryButtonStyle())
                    .accessibilityIdentifier("tree.review")
                    let isNext = model.studyOrderMode == .byRoot && model.currentFamily?.rootId == root.id
                    Button(isNext ? "✓ 按词根顺序正在背这个根" : "从这个根开始背") { model.startWithRoot(root.id) }
                        .buttonStyle(PrimaryButtonStyle(color: Theme.ink))
                        .disabled(isNext || unlearned == 0)
                        .accessibilityIdentifier("tree.startHere")
                }
                Text("全部 \(words.count) 词").font(.system(size: 14, weight: .bold)).foregroundStyle(Theme.ink).padding(.top, 6)
                VStack(spacing: 0) {
                    ForEach(showAllWords ? words : Array(words.prefix(Self.initialWords))) { w in
                        Button { detail = w } label: {
                            HStack {
                                Circle().fill(Theme.color(for: model.mastery(w.id))).frame(width: 8, height: 8)
                                Text(w.word).font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                                Text(w.pos + " " + w.meaning).font(.system(size: 13)).foregroundStyle(Theme.sub).lineLimit(1)
                                Spacer()
                                Image(systemName: "chevron.right").font(.system(size: 11)).foregroundStyle(Theme.faint)
                            }
                            .padding(.vertical, 10).padding(.horizontal, 12)
                            .accessibilityElement(children: .combine)
                        }
                        Divider().padding(.leading, 12)
                    }
                    if !showAllWords && words.count > Self.initialWords {
                        Button("显示全部 \(words.count) 词") { showAllWords = true }
                            .font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.coral)
                            .padding(.vertical, 12)
                            .accessibilityIdentifier("tree.showAll")
                    }
                }
                .background(Color.white, in: RoundedRectangle(cornerRadius: 14))
            }
            .padding(.horizontal, 18).padding(.bottom, 20)
        }
        .background(Theme.bg)
        .navigationTitle("词族树 · \(root.id)")
        .navigationBarTitleDisplayMode(.inline)
        .fullScreenCover(item: $session) { StudySessionView(session: $0) }
        .sheet(item: $detail) { WordDetailSheet(word: $0) }
    }

    /// Radial start positions, then a few hundred relaxation passes that push overlapping node boxes apart, keep them
    /// off the central root circle and inside the canvas. Node sizes are estimated from the label text.
    private func positions(_ words: [Word], in size: CGSize) -> [CGPoint] {
        let n = words.count
        guard n > 0, size.width > 0, size.height > 0 else { return [] }
        let c = CGPoint(x: size.width / 2, y: size.height / 2)
        let sizes: [CGSize] = words.map { nodeSize($0) }
        var pts: [CGPoint] = (0..<n).map { i in
            let angle = -Double.pi / 2 + Double(i) / Double(n) * 2 * Double.pi
            let rx = Double(size.width / 2 - 58), ry = Double(size.height / 2 - 30)
            let wobble = (n > 8 && i % 2 == 1) ? 0.72 : 1.0
            return CGPoint(x: c.x + CGFloat(cos(angle) * rx * wobble), y: c.y + CGFloat(sin(angle) * ry * wobble))
        }
        let gap: CGFloat = 6
        let hub: CGFloat = 59 + 8
        for _ in 0..<400 {
            var moved = false
            for i in 0..<n {
                for j in (i + 1)..<n {
                    let dx = pts[j].x - pts[i].x, dy = pts[j].y - pts[i].y
                    let ox = (sizes[i].width + sizes[j].width) / 2 + gap - abs(dx)
                    let oy = (sizes[i].height + sizes[j].height) / 2 + gap - abs(dy)
                    guard ox > 0, oy > 0 else { continue }
                    moved = true
                    if ox < oy {
                        let s: CGFloat = dx >= 0 ? 1 : -1
                        pts[i].x -= s * ox / 2; pts[j].x += s * ox / 2
                    } else {
                        let s: CGFloat = dy >= 0 ? 1 : -1
                        pts[i].y -= s * oy / 2; pts[j].y += s * oy / 2
                    }
                }
            }
            for i in 0..<n {
                // keep the box off the root circle: nearest point of the box to the centre must be >= hub away
                let hw = sizes[i].width / 2, hh = sizes[i].height / 2
                let nx = min(max(c.x, pts[i].x - hw), pts[i].x + hw)
                let ny = min(max(c.y, pts[i].y - hh), pts[i].y + hh)
                let vx = nx - c.x, vy = ny - c.y
                let d = (vx * vx + vy * vy).squareRoot()
                if d < hub {
                    moved = true
                    var ux = pts[i].x - c.x, uy = pts[i].y - c.y
                    let l = max((ux * ux + uy * uy).squareRoot(), 0.001)
                    ux /= l; uy /= l
                    pts[i].x += ux * (hub - d + 1); pts[i].y += uy * (hub - d + 1)
                }
                pts[i].x = min(max(pts[i].x, hw + 2), size.width - hw - 2)
                // no room beside the circle (narrow canvas): slide vertically away from it instead
                let nx2 = min(max(c.x, pts[i].x - hw), pts[i].x + hw)
                let ny2 = min(max(c.y, pts[i].y - hh), pts[i].y + hh)
                let d2 = ((nx2 - c.x) * (nx2 - c.x) + (ny2 - c.y) * (ny2 - c.y)).squareRoot()
                if d2 < hub {
                    moved = true
                    pts[i].y += (pts[i].y >= c.y ? 1 : -1) * (hub - d2 + 1)
                }
                pts[i].y = min(max(pts[i].y, hh + 2), size.height - hh - 2)
            }
            if !moved { break }
        }
        return pts
    }

    private func nodeNote(_ w: Word) -> String {
        let m = model.mastery(w.id)
        let pre = w.morphemes.first { $0.kind == .prefix }
        return m == .unlearned ? "未学 · \(short(w.meaning))"
            : (pre.map { "\($0.text) \(short($0.meaning ?? "")) · \(short(w.meaning))" } ?? short(w.meaning))
    }

    /// Rough rendered size of a node: bold 13.5 pt word over a 10 pt note, 9 pt side padding, capped at 120 pt wide.
    private func nodeSize(_ w: Word) -> CGSize {
        func width(_ s: String, latin: CGFloat, cjk: CGFloat) -> CGFloat {
            s.unicodeScalars.reduce(0) { $0 + ($1.value > 0x2E80 ? cjk : latin) }
        }
        let wordW = width(w.word, latin: 8.4, cjk: 13.5)
        let noteW = width(nodeNote(w), latin: 5.6, cjk: 10)
        return CGSize(width: min(120, max(wordW, noteW) + 22), height: 50)
    }

    private func tree(_ words: [Word]) -> some View {
        GeometryReader { g in
            // three 120-pt columns do not fit on the narrowest phones; show 10 nodes there so none overlap
            let nodes: [Word] = g.size.width < 350 ? Array(words.prefix(10)) : words
            let pts = positions(nodes, in: g.size)
            let c = CGPoint(x: g.size.width / 2, y: g.size.height / 2)
            ZStack {
                Path { p in
                    for pt in pts { p.move(to: c); p.addLine(to: pt) }
                }
                .stroke(Color(hex: 0xE2C9B4), lineWidth: 2)
                VStack(spacing: 2) {
                    Text(root.id).font(.system(size: 26, weight: .heavy))
                    Text(root.meaning).font(.system(size: 13))
                    Text(root.gloss).font(.system(size: 11)).opacity(0.9)
                }
                .foregroundStyle(.white)
                .frame(width: 118, height: 118)
                .background(Circle().fill(Theme.root).shadow(color: Theme.root.opacity(0.4), radius: 12, y: 6))
                .position(c)
                ForEach(Array(nodes.enumerated()), id: \.offset) { i, w in
                    node(w).position(pts[i])
                        .onTapGesture { detail = w }
                }
            }
        }
    }

    private func node(_ w: Word) -> some View {
        let m = model.mastery(w.id)
        let note = nodeNote(w)
        return VStack(spacing: 1) {
            Text(w.word).font(.system(size: 13.5, weight: .bold))
            Text(note).font(.system(size: 10)).foregroundStyle(Theme.sub).lineLimit(1)
        }
        .foregroundStyle(m == .unlearned ? Theme.faint : Theme.ink)
        .padding(.horizontal, 9).padding(.vertical, 6)
        .background(Color.white, in: RoundedRectangle(cornerRadius: 12))
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .strokeBorder(Theme.color(for: m), style: StrokeStyle(lineWidth: 2, dash: m == .unlearned ? [4, 3] : []))
        )
        .shadow(color: Theme.ink.opacity(0.08), radius: 6, y: 2)
        .frame(maxWidth: 120)
    }

    private func short(_ raw: String) -> String {
        // drop "（=ad）" variant markers before cutting, so a note never ends in a half bracket
        let s = raw.replacingOccurrences(of: "[（(]\\s*=\\s*[a-z-]+\\s*[)）]", with: "", options: .regularExpression)
            .trimmingCharacters(in: .whitespaces)
        let first = s.split(whereSeparator: { "；;，,".contains($0) }).first.map(String.init) ?? s
        return first.count > 6 ? String(first.prefix(6)) : first
    }

    private var legend: some View {
        HStack(spacing: 14) {
            legendItem(Theme.green, "熟练", dashed: false)
            legendItem(Theme.amber, "学习中", dashed: false)
            legendItem(Theme.faint, "未学", dashed: true)
        }
        .frame(maxWidth: .infinity)
    }

    private func legendItem(_ c: Color, _ t: String, dashed: Bool) -> some View {
        HStack(spacing: 4) {
            RoundedRectangle(cornerRadius: 3)
                .strokeBorder(c, style: StrokeStyle(lineWidth: dashed ? 1 : 5, dash: dashed ? [2, 2] : []))
                .frame(width: 10, height: 10)
            Text(t).font(.system(size: 11)).foregroundStyle(Theme.sub)
        }
    }
}
