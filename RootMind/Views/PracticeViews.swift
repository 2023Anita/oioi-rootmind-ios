import SwiftUI
import RootCore

struct PracticeView: View {
    @EnvironmentObject var model: AppModel

    var body: some View {
        let _ = model.revision
        let paras = model.content.paragraphs.sorted { learnedCount($0) > learnedCount($1) }
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    Text("对准 2026 新托福题型").font(.system(size: 13)).foregroundStyle(Theme.sub)
                    taskRow("Complete the Words", "补全字母 · 每天 1 段", available: true)
                    taskRow("Listen and Repeat", "跟读打分 · v0.5", available: false)
                    taskRow("Build a Sentence", "拖拽拼句 · v0.5", available: false)
                    taskRow("Read in Daily Life", "校园短文 · v1.x", available: false)
                    Text("Complete the Words · \(paras.count) 段").font(.system(size: 15, weight: .bold)).foregroundStyle(Theme.ink).padding(.top, 8)
                    ForEach(paras) { p in
                        NavigationLink(value: p) {
                            VStack(alignment: .leading, spacing: 4) {
                                HStack {
                                    Text(p.title).font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                                    Spacer()
                                    Chip(text: p.subject)
                                }
                                Text("含你学过的 \(learnedCount(p)) / \(p.targetWordIds.count) 个词库词")
                                    .font(.system(size: 12)).foregroundStyle(Theme.sub)
                            }
                            .card()
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("para.\(p.id)")
                    }
                }
                .padding(.horizontal, 18).padding(.bottom, 16)
            }
            .background(Theme.bg)
            .navigationTitle("题型")
            .navigationDestination(for: Paragraph.self) { CompleteWordsView(paragraph: $0) }
        }
    }

    private func learnedCount(_ p: Paragraph) -> Int { p.targetWordIds.filter { model.mastery($0) != .unlearned }.count }

    private func taskRow(_ title: String, _ sub: String, available: Bool) -> some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.system(size: 15, weight: .bold))
                Text(sub).font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
            Spacer()
            Text(available ? "可练" : "即将推出").font(.system(size: 11, weight: .bold))
                .foregroundStyle(available ? Theme.deltaFg : Theme.faint)
        }
        .foregroundStyle(available ? Theme.ink : Theme.faint)
        .card()
    }
}

/// TOEFL 2026 "Complete the Words" (mockup s4).
struct CompleteWordsView: View {
    @EnvironmentObject var model: AppModel
    let paragraph: Paragraph
    @State private var tokens: [ClozeToken] = []
    @State private var answers: [Int: String] = [:]
    @State private var active: Int?
    @State private var checked = false
    @State private var input = ""
    @State private var started = Date()
    @FocusState private var focused: Bool

    var body: some View {
        let blanks = ClozeGenerator.blanks(tokens)
        let filled = blanks.filter { (answers[$0.id] ?? "").count == $0.answer.count }.count
        VStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Text("新托福 · Reading").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        Spacer()
                        TimelineView(.periodic(from: started, by: 1)) { ctx in
                            Text("⏱ " + elapsed(ctx.date)).font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink)
                        }
                    }
                    Text("Complete the Words").font(.system(size: 24, weight: .bold)).foregroundStyle(Theme.ink)
                    Text(checked ? "答对 \(ClozeGenerator.score(tokens, answers: answers)) / \(blanks.count)" : "补全缺失字母 · 本段 \(blanks.count) 空，已填 \(filled)")
                        .font(.system(size: 13)).foregroundStyle(checked ? Theme.coral : Theme.sub)
                        .accessibilityIdentifier("cloze.status")
                    FlowLayout(spacing: 0, lineSpacing: 10) {
                        ForEach(Array(pieces().enumerated()), id: \.offset) { _, piece in
                            pieceView(piece)
                        }
                    }
                    .card()
                    hintBox(blanks)
                    HStack(spacing: 10) {
                        Button(checked ? "重做" : "检查答案") {
                            if checked { reset() } else { checked = true; focused = false }
                        }
                        .buttonStyle(PrimaryButtonStyle())
                        .accessibilityIdentifier("cloze.check")
                    }
                    .padding(.top, 4)
                    if checked {
                        Text("原文：" + paragraph.text).font(.system(size: 12)).foregroundStyle(Theme.sub).lineSpacing(3)
                    }
                }
                .padding(.horizontal, 18).padding(.bottom, 20)
            }
            TextField("", text: $input)
                .keyboardType(.asciiCapable)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .focused($focused)
                .frame(width: 1, height: 1)
                .opacity(0.02)
                .accessibilityIdentifier("cloze.input")
                .onChange(of: input) { _, v in typed(v, blanks) }
        }
        .background(Theme.bg)
        .navigationBarTitleDisplayMode(.inline)
        .onDisappear { focused = false }
        .onAppear {
            if tokens.isEmpty {
                tokens = ClozeGenerator.make(paragraph.text, vocab: model.vocabulary())
                started = Date()
                activate(ClozeGenerator.blanks(tokens).first?.id)
            }
        }
    }

    private func elapsed(_ d: Date) -> String {
        let s = Int(d.timeIntervalSince(started))
        return String(format: "%d:%02d", s / 60, s % 60)
    }

    private enum Piece { case text(String), blank(ClozeBlank) }

    /// Text split into words so the flow layout can wrap; a blank stays attached to its trailing punctuation via its own piece.
    private func pieces() -> [Piece] {
        var out: [Piece] = []
        for t in tokens {
            switch t {
            case .blank(let b): out.append(.blank(b))
            case .text(let s):
                var cur = ""
                for ch in s {
                    cur.append(ch)
                    if ch == " " { out.append(.text(cur)); cur = "" }
                }
                if !cur.isEmpty { out.append(.text(cur)) }
            }
        }
        return out
    }

    @ViewBuilder
    private func pieceView(_ p: Piece) -> some View {
        switch p {
        case .text(let s):
            Text(s).font(.system(size: 16.5)).foregroundStyle(Theme.ink)
        case .blank(let b):
            let typed = answers[b.id] ?? ""
            let isActive = active == b.id && !checked
            let correct = ClozeGenerator.isCorrect(b, typed)
            HStack(spacing: 0) {
                Text(b.shown).font(.system(size: 16.5)).foregroundStyle(Theme.ink)
                Text(slot(typed, b.answer.count))
                    .font(.system(size: 16.5, weight: .bold, design: .monospaced))
                    .foregroundStyle(checked ? (correct ? Theme.green : Theme.red) : (isActive ? Theme.coral : Theme.green))
                    .padding(.horizontal, 2)
                    .background(isActive ? Color(hex: 0xFFF1EC) : Color.clear)
                    .overlay(alignment: .bottom) {
                        Rectangle().fill(isActive ? Theme.coral : Theme.ink).frame(height: isActive ? 3 : 2)
                    }
            }
            .contentShape(Rectangle())
            .onTapGesture { activate(b.id) }
            .accessibilityIdentifier("blank.\(b.id)")
            .padding(.trailing, 4)
        }
    }

    private func slot(_ typed: String, _ n: Int) -> String {
        if checked && typed.count < n { return typed + String(repeating: "·", count: n - typed.count) }
        return typed + String(repeating: "_", count: max(n - typed.count, 0))
    }

    @ViewBuilder
    private func hintBox(_ blanks: [ClozeBlank]) -> some View {
        if let id = active, let b = blanks.first(where: { $0.id == id }), !checked {
            VStack(alignment: .leading, spacing: 4) {
                if let lemma = b.lemma, let w = model.wordsById[lemma], let root = model.rootsById[w.rootId] {
                    let parts = w.morphemes.filter { $0.kind != .link }.map { "\($0.text) = \($0.meaning ?? "")" }.joined(separator: " ＋ ")
                    Text("🌱 提示：\(parts)")
                    let learned = root.wordIds.filter { $0 != w.id && model.mastery($0) != .unlearned }.prefix(3)
                    Text(learned.isEmpty ? "「\(root.id) 词族」：\(root.meaning)（\(root.gloss)）"
                                         : "你在「\(root.id) 词族」学过：" + learned.joined(separator: " · "))
                        .foregroundStyle(Color(hex: 0xFFB38A))
                } else {
                    Text("💡 提示：这个词还差 \(b.answer.count) 个字母，先看前后文的词性。")
                }
            }
            .font(.system(size: 13.5))
            .foregroundStyle(.white)
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Theme.ink, in: RoundedRectangle(cornerRadius: 14))
        }
    }

    private func activate(_ id: Int?) {
        guard !checked else { return }
        active = id
        input = id.flatMap { answers[$0] } ?? ""
        focused = id != nil
    }

    private func typed(_ v: String, _ blanks: [ClozeBlank]) {
        guard let id = active, let b = blanks.first(where: { $0.id == id }) else { return }
        let clean = String(v.lowercased().filter { $0.isLetter }.prefix(b.answer.count))
        if clean != v { input = clean; return }
        answers[id] = clean
        if clean.count == b.answer.count, let next = blanks.first(where: { $0.id > id && (answers[$0.id] ?? "").count < $0.answer.count }) {
            activate(next.id)
        }
    }

    private func reset() {
        answers = [:]
        checked = false
        started = Date()
        activate(ClozeGenerator.blanks(tokens).first?.id)
    }
}
